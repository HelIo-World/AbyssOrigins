"""Build only the static Vale regions, using the exact shipped mesh stream.
Local tools: 64-bit Python with NumPy, MSVC cl.exe, x64 Windows SDK.
Run from the project root. No Unity import or source mesh is changed.
"""
from pathlib import Path
import argparse
import ctypes as c
import hashlib
import json
import os
import shutil
import struct
import subprocess
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'Assets/Moss/Models/Vale.meshbin'
OUT=ROOT/'TempBuild/TerrainStream'
PROOF=ROOT/'Proof/TerrainStreamBake'


def reducer():
    src=ROOT/'Art/TerrainStreamReduce.cpp'
    tool=shutil.which('cl.exe')
    if not tool:raise RuntimeError('MSVC x64 cl.exe is required')
    compiler=Path(tool)
    msvc=compiler.parents[3]
    sdk=Path(os.environ['ProgramFiles(x86)'])/'Windows Kits/10'
    versions=sorted(x.name for x in (sdk/'Include').iterdir() if (x/'ucrt').is_dir())
    if not versions:raise RuntimeError('Windows SDK not found')
    version=versions[-1]
    dll=OUT/'reduce.dll'
    subprocess.run([tool,'/nologo','/std:c++17','/O2','/EHsc','/LD','/MT','/W4','/WX',
        '/I'+str(msvc/'include'),'/I'+str(sdk/'Include'/version/'ucrt'),
        str(src),'/Fo:reduce.obj','/Fe:reduce.dll','/link','/LIBPATH:'+str(msvc/'lib/x64'),
        '/LIBPATH:'+str(sdk/'Lib'/version/'ucrt/x64'),'/LIBPATH:'+str(sdk/'Lib'/version/'um/x64')],
        cwd=OUT,check=True)
    lib=c.CDLL(str(dll))
    op=lib.reduce_tile
    op.argtypes=[c.c_void_p,c.c_int,c.c_void_p,c.c_int,c.c_double,c.c_double,c.c_void_p,c.c_void_p]
    op.restype=c.c_int
    return op


def source():
    data=SOURCE.read_bytes()
    tag,nv,nt,stride=struct.unpack_from('<4sIII',data)
    assert tag==b'MSH1' and stride==40 and len(data)==16+40*nv+12*nt
    raw=np.frombuffer(data,np.uint8,nv*40,16).reshape(nv,40)
    pos=raw[:,:12].copy().view('<f4')
    faces=np.frombuffer(data,'<i4',nt*3,16+40*nv).reshape(-1,3)
    return raw,pos,faces,hashlib.sha256(data).digest()


def split(points,indices,cap):
    if len(indices)<=cap:
        yield indices
        return
    centers=points[indices]
    # Downweight the vertical span of very tall trees. Separate the high
    # canopy when possible instead of reaching its full detail from ground.
    extent=np.ptp(centers,axis=0)*[1.,.56,1.]
    axis=np.argmax(extent)
    order=indices[np.argsort(centers[:,axis],kind='stable')]
    k=len(order)//2
    yield from split(points,order[:k],cap)
    yield from split(points,order[k:],cap)


def regions(centers):
    # Sparse outer reaches share larger groups; never merge opposite sides
    # into a single AABB that encloses the playable clearing.
    cuts=[-21,-10,0,10,21]
    x,z=np.searchsorted(cuts,centers[:,[0,2]],side='right').T
    canopy=(centers[:,1]>9.5)&(x>0)&(x<5)&(z>0)&(z<5)
    key=x+6*z+canopy*36
    for i in np.unique(key):
        values=np.flatnonzero(key==i)
        yield from split(centers,values,27000)


def compact(tri):
    selected,index=np.unique(tri,return_inverse=True)
    assert 0<len(selected)<65535
    return selected,index.reshape(-1,3).astype('<i4')


def mesh(raw,pos,tri):
    ids,indices=compact(tri)
    p=pos[ids]
    out=struct.pack('<ii6f',len(p),len(indices),*p.min(0),*p.max(0))
    out+=raw[ids].tobytes()+indices.astype('<u2').tobytes()
    return out


def edges(tri):
    edges=np.sort(np.concatenate((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]])),axis=1).astype('u8')
    codes,counts=np.unique((edges[:,0]<<32)|edges[:,1],return_counts=True)
    return codes[counts!=2],counts[counts!=2]


def write_packet(idx,level,meshes,triangles):
    blob=struct.pack('<i',len(meshes))+b''.join(meshes)
    target=OUT/('%03d.%s'%(idx,level))
    target.write_bytes(blob)
    return struct.pack('<ii32s',len(blob),triangles,hashlib.sha256(blob).digest()),len(blob)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quality',type=float,default=1.,help='Maximum contraction score in multiples of the base tolerance')
    parser.add_argument('--free-landmarks',action='store_true',help='Reproduce the original unprotected trial')
    args=parser.parse_args()
    assert .1<=args.quality<=3.
    OUT.mkdir(exist_ok=True,parents=True)
    PROOF.mkdir(exist_ok=True,parents=True)
    reduce=reducer()
    raw,pos,faces,digest=source()
    centers=pos[faces].mean(1)
    groups=list(regions(centers))
    assert np.array_equal(np.sort(np.concatenate(groups)),np.arange(len(faces)))
    records=[]
    region_ids=np.empty(len(faces),np.int32)
    for i,group in enumerate(groups):region_ids[group]=i
    # Any vertex used by different parents remains fixed at both levels.
    lo=np.full(len(pos),len(groups),np.int32)
    hi=np.full(len(pos),-1,np.int32)
    for i in range(3):
        np.minimum.at(lo,faces[:,i],region_ids)
        np.maximum.at(hi,faces[:,i],region_ids)
    attr=raw[:,28:40].copy().view('<f2')
    shore=(attr[:,2]==31)&(np.abs(attr[:,4])<.24)
    # Narrow pale altar edges, standing markers and mossy stones alternate
    # with dark backdrops. Preserve their silhouettes at every distance.
    landmarks=np.isin(attr[:,2],(33,34,39))
    if args.free_landmarks:landmarks[:]=False
    lock=(lo!=hi)|shore|landmarks
    index=bytearray(struct.pack('<4s32sii',b'VSR1',digest,len(groups),SOURCE.stat().st_size))
    for k,group in enumerate(groups):
        field=faces[group]
        ids,local=compact(field)
        vertices=raw[ids].copy()
        pts=pos[ids]
        bottom,top=pts.min(0),pts.max(0)
        pins=lock[ids].astype('u1')
        proxies=np.empty_like(local)
        distance=np.linalg.norm(np.maximum(np.maximum(bottom-[-.5,2.,5.],[-.5,2.,5.]-top),0))
        # Less aggressive in the central clearing. These are cost tolerances,
        # not a claim of a bound on the final projected or geometric error.
        tolerance=(.018+min(.029,max(0,distance-13)*.0019))*args.quality
        count=reduce(vertices.ctypes.data,len(vertices),local.ctypes.data,len(local),
                     tolerance,.19,pins.ctypes.data,proxies.ctypes.data)
        assert 0<count<=len(local) and (len(local)-count)%2==0
        proxy=ids[proxies[:count]]
        before,degree=edges(field)
        after,other=edges(proxy)
        assert np.array_equal(before,after) and np.array_equal(degree,other), 'Boundary mismatch '+str(k)
        assert np.all(np.isin(ids[pins>0],proxy))
        assert np.all(attr[proxy[:,0],2]==attr[proxy[:,1],2]) and np.all(attr[proxy[:,0],2]==attr[proxy[:,2],2])
        chunks=list(split(centers,group,11000))
        assert np.array_equal(np.sort(np.concatenate(chunks)),np.sort(group))
        near=[mesh(raw,pos,faces[np.sort(a)]) for a in chunks]
        far=[mesh(raw,pos,proxy)]
        a,fs=write_packet(k,'far',far,count)
        b,ns=write_packet(k,'near',near,len(group))
        index+=struct.pack('<6fi',*bottom,*top,len(chunks))+a+b
        records.append(dict(region=k,near=len(group),far=count,leaves=len(chunks),near_bytes=ns,
                       far_bytes=fs,lower=bottom.tolist(),upper=top.tolist(),pinned=int(pins.sum()),
                       boundary=len(before),tolerance=float(tolerance)))
    (OUT/'regions.idx').write_bytes(index)
    totals={key:sum(r[key] for r in records) for key in
            ('near','far','leaves','near_bytes','far_bytes','pinned','boundary')}
    assert totals['near']==len(faces)
    totals.update(source=digest.hex(),source_bytes=SOURCE.stat().st_size,regions=len(groups),
                  mixed_level_seams=int((lo!=hi).sum()),shore_pins=int(shore.sum()),detail_pins=int(landmarks.sum()),
                  index_sha256=hashlib.sha256(index).hexdigest(),quality=args.quality)
    sheet=dict(summary=totals,groups=records)
    (PROOF/'layout.json').write_text(json.dumps(sheet,indent=2)+'\n',encoding='utf8')
    print(json.dumps(totals,indent=2))

if __name__=='__main__':
    main()
