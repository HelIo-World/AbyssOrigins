"""Validate the delivered Unity binary mesh, transform and draw envelope.
Execute with Blender in background. Traversal and gameplay do not import this."""
from pathlib import Path
import math,struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree

project=Path(__file__).resolve().parents[2]
arrangement=json.loads((project/'Art/LayersFlora/GroveLayout.json').read_text())
output=project/'Proof/LayersFlora/Rainwood.json'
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
roots=tree(np.concatenate(vertices),np.concatenate(triangles))
forms=[[loaded(species+suffix) for suffix in ('Far','Middle','Ridge','')]
        for species in ('Basin','Fan','Bud')]
floats=[];breaches=[];perches=[];kindSizes={};outward=0.
for j,c in enumerate(arrangement['crowns']):
    if j%96==0:print(j,'heads checked',flush=True)
    a=math.radians(c['yaw']);u=math.sin(a);v=math.cos(a)
    yaw=np.asarray([[v,0,u],[0,1,0],[-u,0,v]],'f')
    scale=np.asarray([c[k] for k in ('sx','sy','sz')],'f')
    position=np.asarray([c[k] for k in ('x','y','z')],'f')
    variants=forms[c['kind']]
    below=position[1];above=position[1]
    for i,(p,k,f) in enumerate(variants):
        if i==3 and c['family']<12:continue
        q=p*scale@yaw.T+position
        bark=f[(k[f[:,0]]==101)]
        support=bark[p[bark,1].min(axis=1)<p[bark,1].min()*.852]
        assert len(support)
        if not tree(q,support).overlap(roots):
            floats.append((j,i,c['kind']))
        water=f[k[f[:,0]]==109]
        if len(water) and tree(q,water).overlap(roots):
            breaches.append((j,i,c['kind']))
        below=min(below,q[:,1].min()-.75);above=max(above,q[:,1].max()+.75)
        outward=max(outward,np.linalg.norm(q[:,[0,2]],axis=1).max())
    perches.append((below,above,len(variants[2][2])))
    kindSizes[int(c['kind'])]=[len(o[2]) for o in variants]
# Exact conservative sweep. A crown crossing into the distance band,
# regardless of camera azimuth, costs at least the far LOD. The renderer
# upgrades only if doing so stays inside the fixed budget.
def max_overlap(intervals):
    events=[(float(a)-392,-k) for a,b,k in intervals]+[(float(b)+392,k) for a,b,k in intervals]
    peak=now=0;at=None
    for y,k in sorted(events):
        now-=k
        if now>peak:peak=now;at=y
    return {'triangles':int(peak),'altitude':round(float(at),2)}
runs={'stems':max_overlap(spans),'rims':max_overlap(perches),'all':max_overlap(spans+perches)}
print('Envelope',runs,'Reach',outward,'Triangles',kindSizes)
print('No direct calyx / root contact',len(floats),floats[:30])
print('Intercepted water disks',len(breaches),breaches[:30])
output.write_text(json.dumps(dict(costs=runs,farRadius=round(float(outward),2),triangles=kindSizes,
            crowns=len(perches),unsupported=floats,intercepted=breaches),indent=1))
assert runs['all']['triangles']<=470000
assert not floats
assert not breaches
