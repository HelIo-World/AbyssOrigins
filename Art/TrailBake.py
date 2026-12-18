"""Rebuild the western bank collision field and camera tree from the shipped meshes.
Run from the project root with Python, NumPy, SciPy and Pillow. All units are metres.
The terrain is the actual triangulated surface, shared between foot and lens queries.
"""
from pathlib import Path
import hashlib
import json
import struct

import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'Assets/Moss/Models'
OUT = ROOT / 'Assets/Resources'
PROOF = ROOT / 'Proof/TrailGround'
CELL = 0.02
X0, Z0 = -16., -9.
X1, Z1 = 4., 21.
NX, NZ = (round((b-a)/CELL)+1 for a,b in [(X0,X1), (Z0,Z1)])
START = (-1.25, -.05)


def source(name):
    path = SRC / (name+'.meshbin')
    with path.open('rb') as stream:
        tag, nv, nt, stride = struct.unpack('<4sIII', stream.read(16))
        assert tag == b'MSH1' and stride == 40
        vertices = np.fromfile(stream, '<f4', count=nv*10).reshape(-1,10)[:,:3].copy()
        faces = np.fromfile(stream, '<i4', count=nt*3).reshape(-1,3)
        assert len(faces) == nt and not stream.read(1)
    groups = json.loads((ROOT / 'Art' / (name+'-sets.json')).read_text(encoding='utf8'))
    assert groups[-1][0] == nt
    return vertices, faces, groups


def raster(verts, tris, blockers=False):
    # Columns in the 2 cm sample grid. Interpolate each projected triangle at
    # the *actual* XZ address. For blockers also emit the edges of thin or
    # vertical triangles so no wall disappears between adjacent grid sites.
    p = verts[tris].astype('d')
    p = p[(p[:,:,0].min(1) <= X1) & (p[:,:,0].max(1) >= X0)
        & (p[:,:,2].min(1) <= Z1) & (p[:,:,2].max(1) >= Z0)]
    p[:,:,[0,2]] = (p[:,:,[0,2]] - (X0,Z0))/CELL
    if blockers:
        # Sample all edges at intervals of at most one grid spacing.
        for a,b in [(0,1),(1,2),(2,0)]:
            edge = p[:,b]-p[:,a]
            n = np.ceil(np.max(np.abs(edge)*[1,1/CELL,1],axis=1)).astype(int).clip(1)
            for first in range(0,len(n),8000):
                s = slice(first,first+8000)
                i = np.arange(first,min(first+8000,len(n))).repeat(n[s])
                t = (np.arange(len(i))-(n[s].cumsum()-n[s]).repeat(n[s]))/n[i]
                u,y,v = (p[i,a]+t[:,None]*edge[i]).T
                u,v = np.rint(u).astype(int), np.rint(v).astype(int)
                keep = (u>=0)&(u<NX)&(v>=0)&(v<NZ)
                yield u[keep]+NX*v[keep],y[keep]
    lo = np.maximum(np.ceil(p.min(1)[:,[0,2]]).astype(int),0)
    hi = np.minimum(np.floor(p.max(1)[:,[0,2]]).astype(int),[NX-1,NZ-1])
    du,dv = (hi-lo+1).clip(0).T
    a = p[:,0]
    b,c = p[:,1]-a,p[:,2]-a
    det = b[:,0]*c[:,2]-b[:,2]*c[:,0]
    n = du*dv
    n[np.abs(det)<1e-10] = 0
    total = n.cumsum()
    first = 0
    while first<len(n):
        end = max(first+1,np.searchsorted(total,total[first]+400000,side='right'))
        count = n[first:end]
        idx = np.arange(first,end).repeat(count)
        off = np.arange(len(idx))-(count.cumsum()-count).repeat(count)
        u,v = lo[idx,0]+off%du[idx], lo[idx,1]+off//du[idx]
        dx,dz = u-a[idx,0], v-a[idx,2]
        t = (dx*c[idx,2]-dz*c[idx,0])/det[idx]
        w = (dz*b[idx,0]-dx*b[idx,2])/det[idx]
        keep = (t>=-1e-8)&(w>=-1e-8)&(t+w<=1.00000001)
        y = a[idx,1]+t*b[idx,1]+w*c[idx,1]
        yield u[keep]+NX*v[keep],y[keep]
        first = end


def grid(verts,tris):
    field = np.full(NX*NZ, -np.inf)
    for i,y in raster(verts,tris):
        np.maximum.at(field,i,y)
    return field.reshape(NZ,NX)


def clearance(v,f,groups,water,for_map=False):
    h = grid(v,f[:groups[0][0]])
    assert np.all(np.isfinite(h))
    wet = h<=water+.035
    solid = np.zeros((3,NZ*NX),bool)
    land = h.ravel()
    for i,y in raster(v,f[groups[0][0]:],True):
        q = y-land[i]
        # Lower leg, hip & paws, head & ears. Extend the vertical tests by
        # the height a 24-degree slope can gain over that radius.
        for k,(low,high) in enumerate(((.016,.36),(.12,.92),(.63,1.42))):
            solid[k,i[(q>=low)&(q<=high)]] = True
    solid = solid.reshape(3,NZ,NX)
    def grow(mask,radius):
        return nd.distance_transform_edt(~mask)*CELL < radius
    footprints = [grow(m,r) for m,r in zip(solid,(.245,.303,.379))]
    rock = np.logical_or.reduce(footprints)
    # A foot-length average catches true inclines without treating a slight
    # triangle crease as a cliff. Also bound the local tangent under the root.
    dz,dx = np.gradient(nd.gaussian_filter(h,2.2),CELL)
    incline = np.hypot(dx,dz)
    steep = (incline>np.tan(np.deg2rad(24))) | (np.hypot(*np.gradient(h,CELL))>.53)
    # Across the irregular outer strips, a long skinny face can be steeper
    # than either neighbouring grid derivative. Reject those faces by their
    # actual geometric normal, including every one of their projected edges.
    ground_faces = f[:groups[0][0]]
    a,b,c = v[ground_faces].astype('d').transpose(1,0,2)
    normals = np.cross(b-a,c-a)
    unsafe = normals[:,1] < np.cos(np.deg2rad(27))*np.linalg.norm(normals,axis=1)
    hard = np.zeros(NX*NZ,bool)
    for i,_ in raster(v,ground_faces[unsafe],True):
        hard[i] = True
    hard = hard.reshape(NZ,NX)
    shore = grow(wet,.26)
    climb = grow(steep,.135) | grow(hard,.224)
    zz,xx = np.ogrid[Z0:Z1+CELL/2:CELL,X0:X1+CELL/2:CELL]
    # Stay inside the planted clearing. The stream cuts off the opposite bank.
    edge = ((xx+6.)/9.7)**6 + ((zz-5.7)/14.32)**6 >= 1.
    clear = ~(rock|shore|climb|edge)
    iz,ix = round((START[1]-Z0)/CELL),round((START[0]-X0)/CELL)
    label,count = nd.label(clear)
    assert label[iz,ix] != 0
    good = label==label[iz,ix]
    # Smooth outward normals for sliding while keeping the zero set inside
    # the clear region. This also excludes narrow disconnected slivers.
    signed = (nd.distance_transform_edt(good)-nd.distance_transform_edt(~good))*CELL
    field = np.minimum(nd.gaussian_filter(signed,1.4),signed)-.022
    traversable = field>=0
    areas,n = nd.label(traversable)
    traversable = areas==areas[iz,ix]
    field = np.where(traversable,field,np.minimum(field,-.001))
    if not for_map:
        print('Connected areas before/after filtering',count,n,flush=True)
        print('Travel area',round(traversable.sum()*CELL**2,2),'m²',flush=True)
    colors = np.zeros((*h.shape,3),np.uint8)
    colors[:] = [53,65,63]
    colors[climb] = [109,92,71]
    colors[shore] = [76,114,130]
    colors[wet] = [71,150,174]
    colors[rock] = [89,82,78]
    colors[solid.any(axis=0)] = [44,44,39]
    colors[traversable] = [147,202,140]
    colors[traversable & (field>.25)] = [188,226,164]
    colors[traversable & (field>.5)] = [214,233,175]
    if for_map:
        return colors, traversable
    colors[iz-6:iz+7,ix-6:ix+7] = [211,68,39]
    pic=Image.fromarray(colors[::-1])
    draw=ImageDraw.Draw(pic,'RGBA')
    for x in range(int(X0)+1,int(X1)):
        u=round((x-X0)/CELL)
        draw.line((u,0,u,NZ),(18,24,25,94 if x==0 else 27))
        if not x%2: draw.text((u+4,NZ-23),str(x),fill='white')
    for z in range(int(Z0)+1,int(Z1)):
        v0=round((Z1-z)/CELL)
        draw.line((0,v0,NX,v0),(18,24,25,94 if z==0 else 27))
        if not z%2: draw.text((6,v0-16),str(z),fill='white')
    pic.save(PROOF/'bank.png')
    iv,iu = np.nonzero(traversable)
    return np.rint(field*1000).astype('<i2'),dict(
        cell= CELL, area=round(len(iu)*CELL**2,4), grid=[NX,NZ],
        x=[X0+iu.min()*CELL,X0+iu.max()*CELL], z=[Z0+iv.min()*CELL,Z0+iv.max()*CELL],
        y=[h[traversable].min(),h[traversable].max()],
        slope_degrees_at_foot_scale=float(np.rad2deg(np.arctan(incline[traversable].max()))),
        face_grade_limit_degrees=27, closest_unsafe_face=float(nd.distance_transform_edt(~hard)[traversable].min()*CELL),
        spawn=[*START], spawn_clearance=float(field[iz,ix]),
        components_before_filter=int(count), components_after_filter=int(n),
        tested_solid_footprints=[int(m.sum()) for m in solid])


def tree(vertices,faces,land_count):
    # Parent followed by left and right subtrees. An internal node's first
    # integer skips its entire subtree, avoiding a managed stack at runtime.
    # Leaves index contiguous runs of triangle triples in the reordered table.
    corners=vertices[faces]
    low=corners.min(1)
    high=corners.max(1)
    center=(low+high)*.5
    order=np.arange(len(faces),dtype='i4')
    nodes=[]
    def split(a,b):
        key=len(nodes)
        nodes.append(None)
        chunk=order[a:b]
        lo,hi=low[chunk].min(0),high[chunk].max(0)
        start,count=a,b-a
        if count>12:
            axis=(hi-lo).argmax()
            mid=count//2
            chunk[:]=chunk[np.argpartition(center[chunk,axis],mid)]
            split(a,a+mid)
            split(a+mid,b)
            start,count=len(nodes),0
        nodes[key]=struct.pack('<6fii',*lo,*hi,start,count)
    split(0,land_count)
    ground_nodes=len(nodes)
    split(land_count,len(faces))
    return b''.join(nodes),ground_nodes,faces[order]


def main():
    PROOF.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    v,f,groups=source('Vale')
    w,b,channels=source('Brook')
    assert groups[0][2]=='Carved meadow' and channels[0][2]=='Meander'
    b=b[:channels[0][0]]
    w=w[:b.max()+1]
    sdf,report=clearance(v,f,groups,grid(w,b))
    print(json.dumps(report,indent=2),flush=True)
    total_v=np.vstack((v,w))
    total_f=np.vstack((f,b+len(v)))
    nodes,ground_nodes,sorted_faces=tree(total_v,total_f,groups[0][0])
    dest=OUT/'Trail.bytes'
    staging=PROOF/'Trail.new'
    with staging.open('wb') as stream:
        stream.write(struct.pack('<4s6i3f',b'TRL1',len(total_v),len(total_f),len(nodes)//32,
                                 ground_nodes,NX,NZ,X0,Z0,1./CELL))
        total_v.astype('<f4',copy=False).tofile(stream)
        sorted_faces.astype('<i4',copy=False).tofile(stream)
        stream.write(nodes)
        sdf.tofile(stream)
    staging.replace(dest)
    report.update(vertices=len(total_v),faces=len(total_f),nodes=len(nodes)//32,raw_bytes=dest.stat().st_size,
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          (SRC/'Vale.meshbin',SRC/'Brook.meshbin',dest)})
    (PROOF/'survey.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('Trail tree',len(total_f),'faces',len(nodes)//32,'nodes',dest.stat().st_size,'bytes')


if __name__=='__main__':
    main()
