"""Fit the flight corridors against the actual shelf and shaft geometry.
Blender -b. First refresh Migration, the Boughs sweep and the lower quarry.
Default rechecks the published lane table. --emit writes just a candidate.
"""
from pathlib import Path
from math import *
import struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
project=Path(__file__).resolve().parents[2]
art=project/'Art/LayersFlora'
arrangement=json.loads((art/'GroveLayout.json').read_text())
output=project/'Proof/LayersFlora/FlightClearance.json'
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

from collections import Counter
import hashlib
out=output.parent
flight=project/'Assets/Moss/LayersFlora/FourthFlight.cs'
source=out/'FlightSeeds.tsv'
lower=project/'Proof/LayerSky/Lower.bin'
catalog=project/'Proof/Goblet/Sweep'
seed=catalog/'seed.dat'
line=np.fromfile(catalog/'line.bin','<f4').reshape(-1,3)
strip=np.fromfile(art/'InnerShore.bin',dtype='<f4').reshape(-1,4)
height,radius,edge=strip[:,:3].T
turns,tail=divmod(len(strip)-1,2048)
assert turns>0 and not tail
seeds=np.loadtxt(source,delimiter='\t')
assert len(seeds)==377
obstacles=[]
cacheTrees={}
def store(name,lo,hi,tests):
    if hi[1]<-1462 or lo[1]>2130:return
    if np.linalg.norm(np.maximum(abs(hi),abs(lo))[[0,2]])<72:return
    obstacles.append((name,lo,hi,tests))
def global_shape(name,p,f):
    t=tree(p,f)
    store(name,p.min(axis=0),p.max(axis=0),[(t,None,None,1.)])
for key in arrangement['sections']:
    p,f,_=load(key)
    global_shape('stem',p,f)
# The lower stone vaults replace the wet trunks below the root breaks.
with lower.open('rb') as src:
    for j in range(24):
        n,m=struct.unpack('<ii',src.read(8))
        p=np.fromfile(src,'<f4',count=n*15).reshape(n,15)[:,:3]
        f=np.fromfile(src,'<i4',count=m*3).reshape(m,3)
        if p[:,1].max()>-1462:global_shape('vault',p,f)
    assert not src.read(1)

def add(label,names,at,basis,guard=0.,solid=True):
    bounds=np.vstack([load(name)[2] for name in names])
    lo=bounds.min(0);hi=bounds.max(0)
    w=(hi-lo)*.5
    center=(lo+hi)*.5@basis.T+at
    radius=w@np.abs(basis.T)+guard
    tests=[]
    if solid:
        inverse=np.linalg.inv(basis).T
        stretch=1./min(np.linalg.norm(basis,axis=0))
        for key in names:
            if key not in cacheTrees:
                p,f,_=load(key);cacheTrees[key]=tree(p,f)
            tests.append((cacheTrees[key],at,inverse,stretch))
    store(label,center-radius,center+radius,tests)
for c in arrangement['crowns']:
    name=('Basin','Fan','Bud')[c['kind']]
    names=(name+'Far',name+'Middle',name+'Ridge')
    if c['family']>=12:names+=(name,)
    at=np.array([c[k] for k in ('x','y','z')])
    scale=np.array([c[k] for k in ('sx','sy','sz')])
    add('crown',names,at,turn(radians(c['yaw']))*scale)
# Include Boughs, Kazura and tilted flowers that share these placements.
# Whole bounds here also include wind and the outside of the leaves.
count=0
for row in seed.read_text('utf-8-sig').splitlines():
    fields=row.split()
    name=fields[2]
    x,y,z,c,s,h,sz,cz,_,_,_,_,_,_,_,a,b=map(float,fields[3:])
    add('fixture',(name,name+'Far'),np.array([x,y,z]),np.array([[c,a,s],[0,h,0],[sz,b,cz]]),.31,False)
    count+=1
for name,station in [('Cradle',570),('Cluster',774),('Thorns',976)]:
    add('fixture',(name+'0',name+'1'),line[4*station],turn(-pi/2-station*pi/512),.31,False)
    count+=1
lows=np.asarray([item[1] for item in obstacles])
highs=np.asarray([item[2] for item in obstacles])
# Keep every wing clear throughout each ellipse. At most 0.501m between a
# point on the path and the nearest of 192 samples, including the 2f heave.
# The independent additive heave has a 0.214m bound. The body and swept
# wing radius is at most 1.08*1.128. Reserve the rest for the scenery.
guard=2.63
samples=192
def wing_bound(name):
    # Conservative triangle inequality about each of Tidevine.hlsl's two
    # hinges. The feather tips also lag by up to 172 mm along local -z.
    src=project/'Assets/Moss/LayersFlora/Mesh'/(name+'.meshbin')
    with src.open('rb') as f:
        _,n,_,_=struct.unpack('<4sIII',f.read(16))
        a=np.fromfile(f,dtype=dtype,count=n)
    q=abs(a['p'][a['t'][:,2]==154]).astype('f8')
    xy=np.where(q[:,0]<.365,.102+np.hypot(q[:,0]-.079,q[:,1]-.063),
                .498+np.hypot(q[:,0]-.464,q[:,1]-.152))
    return float(np.hypot(xy,q[:,2]+.172).max())
reach=max(wing_bound('Windbird'+str(i)) for i in (0,1))
assert reach<=1.08

theta=np.arange(samples)*2*pi/samples
def trajectories(seed):
    tier,k,n,x,y,z,rx,rz,w,r,phase=seed
    at=np.array([x,y,z])
    radial=np.array([rx,0,rz])
    across=np.array([rz,0,-rx])
    paths=[]
    for m in range(int(n)):
        off=(1 if m%2==0 else -1)*((m+1)//2)
        span=(w+2.23*off)*np.sin(theta)
        orbit=(r+2.373*off)*np.cos(theta)
        tr=at+np.outer(orbit,radial)+np.outer(span,across)
        tr[:,1]+=2.4*np.sin(theta*2+phase)+.397*m
        paths.extend(tr)
    return np.asarray(paths),radial
active=[]
reasons=Counter()
def clash(points):
    rr=np.linalg.norm(points[:,[0,2]],axis=1)
    if rr.min()<80.34 or rr.max()>144.66:return 'extent'
    lo=points.min(0);hi=points.max(0)
    # Track the closest radial bank samples including the ground below the
    # lip, and neighbor bearings so diagonal approaches are also guarded.
    az=np.rint(np.arctan2(points[:,2],points[:,0])*(1024/pi)).astype(int)%2048
    for lap in range(turns):
        start=lap*2048
        if height[start+2048]>hi[1]+58 or height[start]<lo[1]-8:continue
        for side in (-11,-6,0,6,11):
            ids=(az+side)%2048+start
            diff=height[ids]-points[:,1]
            if ((diff>-8)&(diff<58)&(rr>edge[ids]-7.5)).any():return 'shelf'
    for index in np.flatnonzero(np.all((highs>=lo-guard)&(lows<=hi+guard),axis=1)):
        name,a,b,tests=obstacles[index]
        near=points[np.all((points>=a-guard)&(points<=b+guard),axis=1)]
        if not len(near):continue
        if not tests:return name
        for t,at,inv,scale in tests:
            qs=near if at is None else (near-at)@inv
            if any(t.find_nearest(q,guard*scale)[0] is not None for q in qs):return name
    # A phase-independent check. Even flocks running opposite directions
    # can never occupy the same swept volume, whatever the weather clock.
    for a,b,other in active:
        if hi[1]<a[1]-4.25 or lo[1]>b[1]+4.25:continue
        if (hi<a-4.25).any() or (lo>b+4.25).any():continue
        pick=points[np.all((points>=a-4.25)&(points<=b+4.25),axis=1)]
        for j in range(0,len(pick),64):
            d=pick[j:j+64,None,:]-other
            if np.einsum('ijk,ijk->ij',d,d).min()<4.25**2:return 'flock'
    return None
def solve():
    grid={}
    denied=[];tested=0
    candidates=[0]+[dx for d in range(1,27) for dx in (-d,d)]
    # First try a single radial move. Lower and upper crowns overlap near
    # the garden. A lateral drift or a second climbing shelf can keep the
    # whole flock there without ever fading a bird into another position.
    offsets=[(dx,0,0) for dx in candidates]
    options=[(dx,dt,dh) for dx in range(-24,19,3) for dt in range(-24,25,4) for dh in range(-15,16,5) if dt or dh]
    offsets.extend(sorted(options,key=lambda q:q[0]**2+q[1]**2+2*q[2]**2))
    distant=[(dx,dt,dh) for dx in range(-25,18,3) for dt in range(-42,43,6) for dh in range(-24,25,6) if abs(dt)>24 or abs(dh)>15]
    offsets.extend(sorted(distant,key=lambda q:q[0]**2+q[1]**2+2*q[2]**2))
    # The throat under the upper ceiling has continuous vertical columns.
    # Allow an excursion on their far side, still in the same 64m stratum.
    detours=[(dx,dt,dh) for dx in range(-24,16,3) for dt in range(-60,61,5) for dh in range(-24,25,6) if abs(dt)>42]
    offsets.extend(sorted(detours,key=lambda q:q[0]**2+q[1]**2+2*q[2]**2))
    # A close bank can now lie between two branch fans. Try the neighbouring
    # opening on the same aerial tier before excluding an entire flock.
    around=[(dx,dt,dh) for dx in range(-33,24,3) for dt in range(-85,86,5) for dh in range(-27,28,3)
            if abs(dt)>60 or abs(dh)>24 or dx<-25 or dx>18]
    offsets.extend(sorted(around,key=lambda q:q[0]**2+q[1]**2+2*q[2]**2))
    for idx,seed in enumerate(seeds):
        tier,k=map(int,seed[:2])
        assert -22<=tier<=33 and 0<=k<16
        shape,axis=trajectories(seed)
        tangent=np.array([axis[2],0,-axis[0]])
        for j,(dx,dt,dh) in enumerate(offsets):
            p=shape+(dx*axis+dt*tangent+[0,dh,0])
            obstacle=clash(p)
            tested+=1
            if j==0 and obstacle:reasons[obstacle]+=1
            if not obstacle:
                if j:grid[tier,k]=(dx,dt,dh)
                active.append((p.min(0),p.max(0),p))
                break
        else:
            grid[tier,k]=(127,0,0)
            denied.append((tier,k))
    print('Flight adjustments',len(grid),'blocked',len(denied),denied[:12],dict(reasons),flush=True)
    return grid,denied,tested
grid,blocked,tested=solve()
mat='\n'.join('        Turn(%3d,%2d,%3d,%3d,%3d);'%(*key,*lane) for key,lane in grid.items())
summary=dict(requested=len(seeds),kept=len(active),reasons=dict(reasons),attempts=tested,blocked=blocked,
             table=hashlib.sha256(mat.encode()).hexdigest(),moved=len(grid)-len(blocked),
             obstacles=dict(Counter(a[0] for a in obstacles)),placements=count,guard=guard,wing_bound=reach,
             horizontalDetours=sum(int(bool(t)) for _,t,_ in grid.values()),climbingDetours=sum(int(bool(d)) for _,_,d in grid.values()),samples=sum(len(c) for _,_,c in active))
print('Flight clearance',summary,flush=True)
assert len(active)>=.90*len(seeds)
if '--emit' in sys.argv:(out/'FlightRows.txt').write_text(mat,encoding='utf8')
else:
    assert mat in flight.read_text('utf8'),'Refresh flight corridors and rerun Migration'
    output.write_text(json.dumps(summary,indent=1))
