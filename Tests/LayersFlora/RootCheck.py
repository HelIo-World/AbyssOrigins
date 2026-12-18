"""Check assembled stem topology without access to any construction code.
Merge the duplicated stream seams, then trace every branch and decorative
sprout through real triangle contacts down to its load-bearing roots."""
from pathlib import Path
import math,struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree

project=Path(__file__).resolve().parents[2]
arrangement=json.loads((project/'Art/LayersFlora/GroveLayout.json').read_text())
output=project/'Proof/LayersFlora/RootCheck.json'
dtype=np.dtype([('p','<f4',3),('n','<f4',3),('c','u1',4),('t','<f2',4),('a','<f2',2)])
def loaded(name):
    origin='Goblet' if name.endswith('Far') or name in ['Basin','Fan','Bud'] else 'LayersFlora'
    src=project/f'Assets/Moss/{origin}/Mesh'/f'{name}.meshbin'
    with src.open('rb') as f:
        tag,n,count,stride=struct.unpack('<4sIII',f.read(16))
        assert tag==b'MSH1' and stride==dtype.itemsize
        raw=np.fromfile(f,dtype=dtype,count=n)
        p=raw['p'].astype(np.float32)
        k=raw['t'][:,2].astype(int)
        faces=np.fromfile(f,dtype='<i4').reshape((-1,3))
        assert len(faces)==count and 0<=faces.min()<=faces.max()<len(p)
        assert np.isfinite(p).all()
        return p,k,faces

def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
spans=[];vertices=[];triangles=[];offset=0
for name in arrangement['sections']:
    p,k,f=loaded(name)
    vertices.append(p);triangles.append(f+offset);offset+=len(p)
    spans.append((p[:,1].min(),p[:,1].max(),len(f)))

p=np.concatenate(vertices)
f=np.concatenate(triangles)
# Exact duplicate vertices are generated at the streaming seams. Tolerate
# float rounding when grouping those only, not when detecting intersections.
q,unique,mapping=np.unique(np.round(p,3),axis=0,return_index=True,return_inverse=True)
p=p[unique]
f=mapping.reshape(-1)[f]
print(len(p),'points',len(f),'faces',flush=True)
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
print(len(units),'independent meshes')
print('tall components',sum(hi[:,1]-lo[:,1]>1200),flush=True)
# A component needs to reach below the transition into stone and extend
# above the upper lip of the forest in order to be called a host.
alive=set(np.flatnonzero((lo[:,1]<-900)&(hi[:,1]>1450)).tolist())
assert len(alive)==12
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
print('supported',len(alive),'contacts',rounds,flush=True)
issues=[]
for i,(a,b,t,n,pts) in enumerate(units):
    if i in alive:continue
    neighbors=np.flatnonzero(((hi>=a-3.)&(lo<=b+3.)).all(1))
    near=[units[k][2] for k in neighbors if k in alive]
    gap=min((j.find_nearest(v)[3] for j in near for v in pts),default=999)
    issues.append(dict(id=i,n=n,gap=round(gap,4),extent=np.round(b-a,3).tolist(),where=np.round((b+a)*.5,3).tolist()))
print('Remaining',len(issues),flush=True)
print('By size',[(n,sum(z['n']==n for z in issues)) for n in sorted(set(x['n'] for x in issues))])
for c in issues[:5]:print(c)
for c in sorted(issues,key=lambda a:-a['gap'])[:3]:print(c)
output.write_text(json.dumps(dict(units=len(units),supported=len(alive),contacts=rounds,unlinked=issues),indent=1))
assert not issues
