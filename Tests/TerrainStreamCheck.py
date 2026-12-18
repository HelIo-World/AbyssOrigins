"""Re-read every generated tile and compare it to its source, independently
of Unity. Float attributes are compared as raw bytes, including half precision.
Only the sampled point-to-surface distances are approximate quality indicators.
"""
from pathlib import Path
import hashlib
import json
import struct
import sys
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Art'))
from TerrainStreamBake import source,edges,OUT,PROOF
from TrailCheck import offset,pairs


def decode(source_indices,raw,filename,descriptor,expected):
    data=filename.read_bytes()
    size,n,sha=descriptor
    assert len(data)==size and hashlib.sha256(data).digest()==sha
    count=struct.unpack_from('<i',data)[0]
    assert count==expected
    first=4
    faces=[]
    for _ in range(count):
        nv,nt,*bounds=struct.unpack_from('<ii6f',data,first)
        first+=32
        vertices=np.frombuffer(data,'V40',nv,first)
        first+=nv*40
        fi=np.frombuffer(data,'<u2',3*nt,first).reshape(-1,3)
        first+=6*nt
        assert nv<=65535 and fi.max()<nv
        ids=np.fromiter((source_indices[x.tobytes()] for x in vertices),np.int32,len(vertices))
        p=raw[ids,:12].copy().view('<f4')
        assert np.array_equal(p.min(0),bounds[:3]) and np.array_equal(p.max(0),bounds[3:])
        faces.append(ids[fi])
    result=np.concatenate(faces)
    assert first==len(data) and n==len(result)
    return result


def distance(points,tri):
    if not len(points):return np.array([],float)
    dist=cKDTree(tri.reshape(-1,3)).query(points)[0]
    best=dist**2
    for i,j in pairs(tri,points,dist):
        for first in range(0,len(i),75000):
            selected=i[first:first+75000]
            delta=offset(tri[j[first:first+75000]],points[selected])
            np.minimum.at(best,selected,np.einsum('ij,ij->i',delta,delta))
    return np.sqrt(best)


def summary(d):
    return dict(samples=len(d),mean_mm=float(d.mean()*1000),p95_mm=float(np.quantile(d,.95)*1000),
                p99_mm=float(np.quantile(d,.99)*1000),max_mm=float(d.max()*1000))


def main():
    raw,pos,original,digest=source()
    pos=pos.astype('d')
    ids={x.tobytes():i for i,x in enumerate(raw)}
    assert len(ids)==len(raw)
    def key(f):
        a,b,c=f.astype(np.int64).T
        return (a*len(raw)+b)*len(raw)+c
    idx=(OUT/'regions.idx').read_bytes()
    tag,sha,n,size=struct.unpack_from('<4s32sii',idx,0)
    assert tag==b'VSR1' and sha==digest and len(idx)==44+n*108
    layout=json.loads((PROOF/"layout.json").read_text("utf8"))["summary"]
    index=hashlib.sha256(idx).hexdigest()
    assert layout["index_sha256"]==index and layout["source"]==digest.hex() and size==16+raw.nbytes+original.nbytes
    attr=raw[:,28:].copy().view("<f2")
    tag=attr[:,2]
    shore=(tag==31)&(np.abs(attr[:,4])<.24)
    detail=np.isin(tag,(33,34,39))&(layout.get("detail_pins",0)>0)
    assert int(shore.sum())==layout["shore_pins"] and int(detail.sum())==layout.get("detail_pins",0)
    seen_near=np.zeros(len(raw),np.int32)
    seen_far=np.zeros(len(raw),np.int32)
    detail_faces=0
    near_all=[]
    errors=[]
    totals=[]
    far_count=0
    first=44
    for i in range(n):
        *bounds,count=struct.unpack_from('<6fi',idx,first)
        far=decode(ids,raw,OUT/('%03d.far'%i),struct.unpack_from('<ii32s',idx,first+28),1)
        near=decode(ids,raw,OUT/('%03d.near'%i),struct.unpack_from('<ii32s',idx,first+68),count)
        first+=108
        far_count+=len(far)
        near_all.append(near)
        p=pos[near]
        assert np.array_equal(p.min((0,1)),bounds[:3]) and np.array_equal(p.max((0,1)),bounds[3:])
        before=edges(near); after=edges(far)
        assert all(np.array_equal(x,y) for x,y in zip(before,after))
        assert np.isin(far,near).all()
        seen_near[np.unique(near)]+=1
        seen_far[np.unique(far)]+=1
        assert np.all(tag[far]==tag[far[:,0:1]])
        # An artist-authored landmark must retain both the raw attributes
        # and the original triangle order within each face, at both levels.
        marked=near[detail[near[:,0]]]
        other=far[detail[far[:,0]]]
        assert np.array_equal(np.sort(key(marked)),np.sort(key(other)))
        detail_faces+=len(marked)
        removed=np.setdiff1d(near,far)
        assert not np.any((shore|detail)[removed])
        if not len(removed):continue
        # All contracted endpoints, plus regularly sampled triangle centres in
        # both directions. This deliberately does not claim a Hausdorff bound.
        a=pos[near]
        b=pos[far]
        sample=np.vstack((pos[removed],a[::9].mean(axis=1)))
        err=np.r_[distance(sample,b),distance(b[::7].mean(axis=1),a)]
        errors.append(err)
        totals.append(dict(region=i,collapsed_vertices=len(removed),**summary(err)))
    assert np.array_equal(np.sort(key(np.concatenate(near_all))),np.sort(key(original)))
    locked=(seen_near>1)|detail|shore
    assert np.array_equal(seen_near[locked],seen_far[locked])
    assert int((seen_near>1).sum())==layout["mixed_level_seams"]
    metrics=dict(source=digest.hex(),index_sha256=index,source_vertices=len(raw),source_faces=len(original),near_faces=len(original),
                 seams_exact=int((seen_near>1).sum()),shore_preserved=int(shore.sum()),
                 landmark_vertices=int(detail.sum()),landmark_faces_exact=detail_faces,
                 near_faces_exact=True,regions=n,matched_boundaries=n,far_faces=far_count,
                 comparison=summary(np.concatenate(errors)),per_region=totals)
    (PROOF/'geometry.json').write_text(json.dumps(metrics,indent=2)+'\n',encoding='utf8')
    print('Vale all regions matched, triangles',len(original),far_count,metrics['comparison'])

if __name__=='__main__':
    main()
