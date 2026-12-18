from pathlib import Path
from math import *
import struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
project=Path(__file__).resolve().parents[2]
art=project/'Art/LayersFlora'
arrangement=json.loads((art/'GroveLayout.json').read_text())
output=project/'Proof/LayersFlora/BankCheck.json'
cache={}
dtype=np.dtype([('p','<f4',3),('n','<f4',3),('c','u1',4),('t','<f2',4),('a','<f2',2)])
def load(q):
    if q in cache:return cache[q]
    file=project/'Assets/Moss/Goblet/Mesh'/(q+'.meshbin')
    if not file.is_file():
        file=project/'Assets/Moss/LayersFlora/Mesh'/(q+'.meshbin')
    with open(file,'rb') as f:
        tag,n,count,stride=struct.unpack('<4sIII',f.read(16))
        assert tag==b'MSH1' and stride==dtype.itemsize
        raw=np.fromfile(f,dtype=dtype,count=n)
        p=raw['p'].astype(np.float32)
        faces=np.fromfile(f,dtype='<i4').reshape((-1,3))
        cache[q]=p,faces,np.stack((p.min(axis=0),p.max(axis=0)))
        return cache[q]
def turn(a):
    s=sin(a);c=cos(a)
    return np.asarray([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

# Group the trim pieces by *actual* closed triangle intersection rather
# than nearest centre, to detect flakes floating a few mm off the parent.
proof=project/'Proof/LayersFlora'
pins=[]
def inspect(q,mode):
    p,f,box=load(q)
    p,mapping=np.unique(p.round(5),axis=0,return_inverse=True)
    f=mapping.reshape(-1)[f]
    parents=list(range(len(p)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    def connect(a,b):
        if a!=b:parents[b]=a
    for a,b,c in f.tolist():
        leader=root(a)
        connect(leader,root(b));connect(leader,root(c))
    links=np.asarray([root(i) for i in range(len(p))],dtype=np.int32)
    tags=links[f[:,0]]
    order=np.argsort(tags)
    splits=np.flatnonzero(np.diff(tags[order]))+1
    units=[]
    for idx in np.split(order,splits):
        faces=f[idx]
        raw=np.unique(faces)
        pts=p[raw]
        low=pts.min(axis=0);high=pts.max(axis=0)
        body=tree(pts,np.searchsorted(raw,faces))
        units.append((low,high,body,len(faces),pts))
    units.sort(key=lambda t:-t[3])
    lo=np.stack([c[0] for c in units]);hi=np.stack([c[1] for c in units])
    alive={0} if mode<6 else set(np.flatnonzero(lo[:,1]<-.006).tolist())
    if mode>=6:
        # Prove that each connected group of walk-over chips has at
        # least one buried vertex when posed on the actual height field.
        loose=set(range(len(units)))
        while loose:
            todo=[loose.pop()]
            for i in todo:
                a,b,t,_,_=units[i]
                for j in list(loose):
                    if (hi[j]<a).any() or (lo[j]>b).any():continue
                    if t.overlap(units[j][2]):
                        todo.append(j);loose.remove(j)
            pts=np.concatenate([units[i][4] for i in todo])
            p=pts[np.argmin(pts[:,1])]
            pins.append(f'{mode} {q[-1]} {p[0]} {p[1]} {p[2]}')
    rounds=[]
    while 1:
        arrived=[]
        for j,(a,b,t,_,pts) in enumerate(units):
            if j in alive:continue
            overlaps=np.flatnonzero(((hi>=a)&(lo<=b)).all(1))
            for i in overlaps:
                if i not in alive:continue
                if t.overlap(units[i][2]):
                    arrived.append(j)
                    break
        if not arrived:break
        rounds.append(len(arrived));alive.update(arrived)
    issues=[(int(n),np.round((a+b)*.5,3).tolist()) for j,(a,b,t,n,p) in enumerate(units) if j not in alive]
    print(q,len(units),'pieces',len(issues),'detached',str(issues[:2])[:170],flush=True)
    return len(issues)
fail=0
for i,q in enumerate('Pearl Tiers Hoar Teeth Ledge Spines Scales Hearth Fleece'.split()):
    for n in range(2):fail+=inspect(q+str(n),i)
print('total loose',fail,flush=True)
assert fail==0
(proof/'ColdPins.txt').write_text('\n'.join(pins)+'\n')

# Shoals grow on BOTH levels of a stem. Seats are sampled on both shells,
# rejecting recesses which are too deep or face sideways. This table is
# for the editor. It is independent of the route and any light setup.
def fit(x,z,d,angle,width,height):
    c,s=cos(angle),sin(angle)
    return ((d*s+x*c+z*s)/width)**2+((d*c-x*s+z*c)/height)**2
tables=[]
for name,w,h,top in [('Spiral',2.68,2.51,15),('Crooked',2.95,2.57,12),('Chute',4.23,3.76,12),('Slate',2.39,1.46,2.7),('Crystal',1.85,1.56,5),('Elder',2.65,2.48,9)]:
    models=[tree(*load(name+q)[:2]) for q in ('','Far')]
    count=np.zeros(4,np.int64)
    n=0
    for a in np.arange(0,360,3.75 if name=='Crooked' else 7.5):
        A=radians(float(a));s,c=sin(A),cos(A)
        for y in (.48,.74,1.04,1.3,1.67,2.05,2.48,2.89,3.32,3.74,4.19,4.76):
            if y>top-.37:continue
            d=[]
            for mesh in models:
                hit,normal,idx,r=mesh.ray_cast((s*8,y,c*8),(-s,0,-c),8)
                if hit is None or abs(s*normal.x+c*normal.z)<.53:break
                d.append(8-r)
            count[0]+=len(d)==2
            if len(d)!=2 or max(d)-min(d)>.093:continue
            count[1]+=1
            D=(d[0]+d[1])*.5-.017
            for m in range(32,9,-1):
                k=m*.05
                # The additional 26 cm in the collision hull remains clear.
                if max(fit(x*k,z*k,D,A,w+.102,h+.102) for z in (-.232,.421) for x in (-.45,.45))>1.:continue
                if y-.515*k<-.1 or y+.515*k>top-.02:continue
                if abs(d[0]-d[1])*.5+.017>.116*k:continue
                tables.append(f'{name}\t{a:.2f}\t{D:.6f}\t{y:.3f}\t{k:.3f}')
                n+=1
                break
    print(name,count[:2],n,'socket matches',flush=True)
    if not n:print('No slots on',name)
(art/'Saddles.tsv').write_text('\n'.join(tables)+'\n')
