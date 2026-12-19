"""A numerical audit of the placed shoreline and every installed cup LOD.
Detect contacts against the route, Shallow and other planted model bounds.
Run with Blender in background, from the Unity project root."""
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
def shifted(name,at,yaw,size):
    p,tri,box=load(name)
    return (p*size)@turn(yaw).T+at,tri
strip=np.fromfile(art/'InnerShore.bin',dtype='<f4').reshape(-1,4)
station=np.arange(len(strip))*.5
height,radius,edge=strip[:,:3].T
a=station*pi/512.
axis=np.stack((np.cos(a),np.sin(a)),axis=-1)
shore=axis*edge[:,None]
# Inflate the elevation envelope below the lip, to allow the cliff edge and
# the player camera to sit slightly below and behind a standing character.
bands={}
for key in range(-148,265):
    pick=np.flatnonzero((height>=8*key-12.)&(height<=8*(key+1)+25.))
    bands[key]=shore[pick],pick,axis[pick]
best={'platform':(1e9,),'stalk':(1e9,)}
def clearance(p,what,kind):
    # Sort by 8m slices and clip individual runs down to the few vertices
    # capable of lowering the global nearest result.
    high=np.linalg.norm(p[:,[0,2]],axis=1)>85.
    p=p[high]
    for y in range(int(floor(p[:,1].min()/8)),int(floor(p[:,1].max()/8))+1) if len(p) else ():
        shore,pick,axis=bands[y]
        if not len(pick):continue
        points=p[(p[:,1]>=y*8)&(p[:,1]<(y+1)*8)]
        if not len(points):continue
        points=points[:,[0,2]]
        lo=points.min(axis=0);hi=points.max(axis=0)
        step=min(27.,best[kind][0]+.2)
        ids=np.flatnonzero(np.all((shore>lo-step)&(shore<hi+step),axis=1))
        for i in ids:
            r=shore[i];direction=axis[i]
            select=points[np.all((points>r-step)&(points<r+step),axis=1)]
            if not len(select):continue
            q=r-select
            # Positive if inside the ring. A point already on the plateau
            # would otherwise report a deceptively high edge clearance.
            sq=np.sum(q*q,axis=-1)
            sq[np.dot(q,direction)<-.85]*=-1.
            low=float(np.min(sq))
            gap=copysign(sqrt(abs(low)),low)
            if gap<best[kind][0]:
                best[kind]=gap,float(pick[i]*.5),what,y
                step=max(.3,gap+.1)
fixtures=[]
complete='--full' in sys.argv
catalog=project/'Proof/Goblet/Sweep'
if complete:output=project/'Proof/LayersFlora/FullBankCheck.json'
def add(names,at,basis):
    bounds=np.vstack([load(name)[2] for name in names])
    lo=bounds.min(0);hi=bounds.max(0)
    w=(hi-lo)*.5
    center=(lo+hi)*.5@basis.T+at
    radius=w@np.abs(basis.T)+.31
    fixtures.append((names,at,basis,center-radius,center+radius))
if complete:
    # Include every instance placed at runtime, including tilted foliage and
    # secondary prop clusters painted procedurally outside the walkable map.
    seed=catalog/'seed.dat'
    line=np.fromfile(catalog/'line.bin','<f4').reshape(-1,3)
    for row in seed.read_text('utf-8-sig').splitlines():
        fields=row.split()
        name=fields[2]
        x,y,z,c,s,h,sz,cz,_,_,_,_,_,_,_,a,b=map(float,fields[3:])
        add((name,name+'Far'),np.array([x,y,z]),np.array([[c,a,s],[0,h,0],[sz,b,cz]]))
else:
    for row in (art/'InnerSites.tsv').read_text().splitlines():
        name,*data=row.split('\t')
        x,y,z,yaw,size=map(float,data)
        add((name,name+'Far'),np.array([x,y,z]),size*turn(radians(yaw)))
for name,s in [('Cradle',570),('Cluster',774),('Thorns',976)]:
    angle=s*pi/512.
    at=line[4*s] if complete else np.array([radius[2*s]*cos(angle),height[2*s],radius[2*s]*sin(angle)])
    add((name+'0',name+'1'),at,turn(-pi/2-angle))
lower=np.array([a[3] for a in fixtures]);upper=np.array([a[4] for a in fixtures])
overlap=[];tests=0
def inspect(p,faces,label):
    global tests
    lo=p.min(axis=0);hi=p.max(axis=0)
    ids=np.flatnonzero(np.all((lo<upper)&(hi>lower),axis=1))
    if len(ids)==0:return
    raw=p[faces]
    fmin=raw.min(axis=1);fmax=raw.max(axis=1)
    for i in ids:
        names,at,basis,low,high=fixtures[i]
        # Broad-phase holder groups span 260m. Keep only triangles around
        # the particular planted item before handing them to the exact BVH.
        hits=faces[np.all((fmax>=low)&(fmin<=high),axis=1)]
        if not len(hits):continue
        unique,small=np.unique(hits,return_inverse=True)
        trunk=tree(p[unique],small.reshape((-1,3)))
        for name in names:
            local,tri,_=load(name)
            plant=local@basis.T+at
            tests+=1
            if trunk.overlap(tree(plant,tri)):
                overlap.append((label,int(i),name))
for tag in arrangement['sections']:
    p,faces,_=load(tag)
    inspect(p,faces,tag)
    points=p[np.linalg.norm(p[:,[0,2]],axis=1)>89]
    # The same inner shoreline rule applies to a horizontal buttress.
    if len(points):
        sector=np.floor(np.arctan2(points[:,2],points[:,0])*8).astype(int)
        for k in np.unique(sector):
            clearance(points[sector==k],tag,'stalk')
print('Stem envelope',best['stalk'],len(overlap),flush=True)
steps=0
for i,c in enumerate(arrangement['crowns']):
    if not complete and c['family']<12:continue
    pos=np.asarray([c[k] for k in ('x','y','z')],'f')
    scale=np.asarray([c[k] for k in ('sx','sy','sz')],'f')
    for suffix in ('Ridge','Middle','Far',''):
        if suffix=='' and c['family']<12:continue
        label=('Basin','Fan','Bud')[c['kind']]+suffix
        p,faces=shifted(label,pos,radians(c['yaw']),scale)
        inspect(p,faces,label+str(i))
        clearance(p,label+str(i),'platform')
        steps+=1
    if i%80==0:print('Bank',i,best['platform'],flush=True)
print('Nearest',best,'narrow-phase tests',tests,'direct overlap',len(overlap),overlap[:12])
output.write_text(json.dumps(dict(items=len(fixtures),checkedForms=steps,nearest=best,
                 overlaps=overlap,tests=tests),indent=1))
assert min(k[0] for k in best.values())>=11.95,'Bank clearance'
assert not overlap,'Landmark contact'