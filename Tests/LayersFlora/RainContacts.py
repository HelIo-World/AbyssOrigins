"""Trace every waterfall against the organic stem network and surrounding cups.
Background Blender, --publish rebuilds the table after any crown rearrangement."""
from pathlib import Path
import math,struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree

project=Path(__file__).resolve().parents[2]
arrangement=json.loads((project/'Art/LayersFlora/GroveLayout.json').read_text())
output=project/'Art/LayersFlora/RainContacts.json'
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

positions=[]
stopper=[]
def collect(p,k,f,station):
    faces=f[np.isin(k[f[:,0]],[101,109])]
    tr=np.unique(faces)
    coords=p[tr]
    stopper.append((coords.min(0),coords.max(0),tree(coords,np.searchsorted(tr,faces)),station))
for j,c in enumerate(arrangement['crowns']):
    a=math.radians(c['yaw']);u=math.sin(a);v=math.cos(a)
    yaw=np.asarray([[v,0,u],[0,1,0],[-u,0,v]],'f')
    scale=np.asarray([c[k] for k in ('sx','sy','sz')],'f')
    position=np.asarray([c[k] for k in ('x','y','z')],'f')
    p,k,f=forms[c['kind']][0]
    points=p*scale@yaw.T+position
    collect(points,k,f,j)
    if not c['kind']:
        lines=points[k==110].reshape((4,14,4,3)).mean(axis=2)
        positions.append((j,lines))
boundsLo=np.array([t[0] for t in stopper])
boundsHi=np.array([t[1] for t in stopper])
hits=[]
for j,lines in positions:
    for lane,curve in enumerate(lines):
        intersect=((boundsHi>=curve.min(0)-.4)&(boundsLo<=curve.max(0)+.4)).all(-1)
        ids=np.where(intersect)[0].tolist()
        ids.remove(j)
        volumes=[(i,stopper[i][2]) for i in ids]+[(-1,roots)]
        for a,b in zip(curve[2:],curve[3:]):
            step=b-a
            D=np.linalg.norm(step)
            impacts=[]
            for i,t in volumes:
                x,n,f,d=t.ray_cast(a,step,float(D))
                if x is not None:
                    impacts.append((d,i,np.asarray(x),np.asarray(n)))
            if impacts:
                d,i,x,n=min(impacts,key=lambda o:o[0])
                hits.append((j,lane,i,tuple(x),tuple(n),round(float((curve[0,1]-x[1])/(curve[0,1]-curve[-1,1])),3)))
                break

# Local outflow direction identifies the stream in every authored LOD.
def lane_id(p):
    x,y,z=p.T
    return np.where(np.abs(x)>np.abs(z),np.where(x>0,1,2),np.where(z>0,3,0))
for k,(p,kind,f) in enumerate(forms[0]):
    line=p[kind==110]
    lane=lane_id(line)
    assert np.all(np.bincount(lane)>0)
    if k<3:assert not np.any(lane.reshape((4,-1))!=np.arange(4)[:,None])
    print('LOD',k,'lane vertices',np.bincount(lane).tolist())
from collections import Counter
print(len(positions)*4,'falls',len(hits),'contacts')
print('by target',Counter(arrangement['crowns'][i]['kind'] if i>=0 else -1 for j,l,i,x,n,t in hits))
print('receiving',Counter(Counter(i for j,l,i,x,n,t in hits if i>=0).values()))
packed=[]
for j,lane,i,x,n,t in hits:
    c=arrangement['crowns'][j]
    target=arrangement['crowns'][i] if i>=0 else None
    depth=(c['y']-x[1]+.228)/c['sy']
    assert .06<depth<40 and 0<=lane<=3 and i!=j
    size=math.sqrt(c['sx']*c['sz'])*[1.69,1.34,1.46,1.17][lane]
    # A nearly vertical surface gets spray; only the horizontal decks
    # of wet cups and fans receive a ground-plane wavelet.
    wet=target and target['kind']<2 and abs(n[1])>.62 and abs(target['y']-x[1])<3.7*target['sy']
    packed.append(dict(source=j,lane=lane,deck=i,depth=round(depth,6),
        x=round(x[0],5),y=round(x[1],5),z=round(x[2],5),radius=round(size,4) if wet else 0.0))
print('wet landings',sum(o['radius']>0 for o in packed))
import hashlib
sign=hashlib.sha256((project/'Art/LayersFlora/GroveLayout.json').read_bytes()).hexdigest()
snapshot=json.dumps(dict(signature=sign,contacts=packed),indent=1)
if '--publish' in sys.argv:output.write_text(snapshot)
assert output.read_text()==snapshot
print('Contact table valid',len(packed))
