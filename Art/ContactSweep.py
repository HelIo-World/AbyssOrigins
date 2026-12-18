"""Off-line mesh contact check. Reconstruct the same 4 influences and targets
from the shipped streams at the sampled instants, without approximating a paw
as one capsule, and check actual triangles with Blender's BVH.
"""
import sys,json,struct
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent
art=base.parent/'Assets/Moss/Models'
opts=sys.argv[sys.argv.index('--')+1:]
proof=base.parent/'Proof'/opts[0]
prefix=opts[2] if len(opts)>2 else ''
info=json.loads((base/'Blocks.json').read_text(encoding='utf8'))
with open(art/'Traveler.meshbin','rb') as src:
    hdr,n,f,stride=struct.unpack('<4sIII',src.read(16))
    raw=np.fromfile(src,'<f4',n*10).reshape(n,10)
    p=raw[:,:3].copy()
    uv_y=raw.view('<f2').reshape(n,20)[:,15].astype('f')
    faces=np.fromfile(src,'<i4',f*3).reshape(f,3)
skin=np.fromfile(art/'TravelerBinding.bytes','u1',offset=44).reshape(n,16)
ids=skin[:,:4].astype(int)
w=skin[:,4:8].astype('f')/255.
targets=skin[:,8:].copy().view('<f2').astype('f')
with open(proof/(prefix+'poses.bin'),'rb') as src:
    count,bones,rate=struct.unpack('<IIf',src.read(12))
    data=np.fromfile(src,'<f4').reshape(count,-1)
    poses=data[:,:bones*12].reshape(count,bones,3,4)
world=np.concatenate((p,np.ones((n,1),'f')),axis=1)
start=0
groups={}
for i,name,group,code,num,lo,hi in info:
    s='L' if lo[0]+hi[0]<0 else 'R'
    mask=[]
    if name.startswith(('Foot','Toe split')):mask+=['foot'+s]
    if name.startswith(('Sidelock','Loose curl','Silk filament')):mask+=['hair'+s]
    if name.startswith(('Soft arm','Palm pad','Pearl claw')):mask+=['arm'+s]
    if name.startswith('Soft arm'):
        distal=np.flatnonzero(uv_y[start:start+num]>=.68)+start
        groups.setdefault('paw'+s,[]).extend(distal)
    if name.startswith('Chest and'):mask+=['chest']
    if name.startswith('Rose cloth'):mask+=['belt']
    if name.startswith('Trousers'):mask+=['pants'+s]
    if name.startswith('Leg wrap'):mask+=['leg'+s]
    if name.startswith('Gathered ankle'):mask+=['hem'+s]
    if name=='Tail':mask+=['tail']
    if group.startswith('10'):mask+=['drop'+s]
    if group.startswith('13'):mask+=['bag'+s]
    for k in mask:groups.setdefault(k,[]).extend(range(start,start+num))
    start+=num
assert start==n
def structure(k):
    v=np.array(groups[k])
    table=np.full(n,-1,dtype=int);table[v]=np.arange(len(v))
    ij=table[faces]
    return v,ij[(ij>=0).all(axis=1)]
parts={k:structure(k) for k in groups}
seams=[]
for key in ('leg','pants'):
    def common(s):
        v=parts[key+s][0]
        return v[np.abs(p[v,0])<.000001]
    left=common('L')
    right=common('R')
    assert np.max(np.abs(p[left]-p[right]))<.000001
    seams.append((left,right))
positions=np.unique(np.concatenate([v for v,f in parts.values()]))
idx=ids[positions]
weighted=world[positions,None,:]*w[positions,:,None]
rest=np.zeros_like(p)
def sample(frame):
    pal=poses[frame]
    rest[positions]=np.einsum('nkij,nkj->ni',pal[idx],weighted)
    return rest
pairs=[('pawL','pawR'),('legL','legR'),('footL','footR'),('hairL','hairR'),('dropL','dropR')]
for s in ['L','R']:
    pairs.extend([(a+s,b+s if b not in ('belt','chest','tail') else b) for a,b in (
        ('arm','hair'),('arm','belt'),('paw','chest'),('pants','belt'),('drop','bag'),
        ('hair','bag'),('hair','belt'),('drop','belt'),('arm','drop'),('arm','bag'),('leg','tail'),('leg','hem'))])
edges={}
touched=set(k for a,b in pairs for k in [a,b])
static={k:parts[k][1].tolist() for k in touched}
dataPoints=[]
hMap=np.fromfile(art/'Cove.bytes','<f4')[65536:65536+513*513].reshape(513,513)
def clearance(v,d):
    x,z=v[:,0],v[:,2]-(d-.469)
    co=np.cos(np.radians(17.));si=np.sin(np.radians(17.))
    a=(x*co-z*si-1.25)*8+256;b=(x*si+z*co-.05)*8+256
    i=a.astype(int);j=b.astype(int)
    u=a-i;v1=b-j
    y=(1-v1)*((1-u)*hMap[j,i]+u*hMap[j,i+1])+v1*((1-u)*hMap[j+1,i]+u*hMap[j+1,i+1])
    return 1000*np.min(v[:,1]+.492-y)
def trace(frame):
    pts=sample(frame)
    record={'frame':frame,'seamMicrons':float(1e6*max(np.max(np.abs(pts[u]-pts[v])) for u,v in seams))}
    def compact(k):
        v,f=parts[k]
        P=pts[v]
        return P.min(0),P.max(0),P
    geo={k:compact(k) for k in touched}
    trees={}
    def tree(k):
        if k not in trees:trees[k]=BVHTree.FromPolygons(geo[k][-1].tolist(),static[k],all_triangles=True)
        return trees[k]
    for a,b in pairs:
        l,r,_=geo[a];q,t,_=geo[b]
        overlaps=[] if np.any((l>t)|(q>r)) else tree(a).overlap(tree(b))
        if a=='legL' and b=='legR' and overlaps:
            # Touch at the sewn boundary is required. Count only triangle
            # pairs that do not share a coincident control point here.
            def shared(pair):
                ai,bi=pair
                P=geo[a][2][parts[a][1][ai]]
                Q=geo[b][2][parts[b][1][bi]]
                return np.min(np.max(np.abs(P[:,None]-Q[None]),axis=2))<1e-6
            overlaps=[k for k in overlaps if not shared(k)]
        record[a+'_'+b]=len(overlaps)
        if overlaps and (a,b) in (('legL','tail'),('legL','legR')):
            faces_a=parts[a][1][np.array(overlaps)[:,0]]
            centers=geo[a][2][faces_a].mean(axis=1)
            stats=edges.setdefault(a+'_'+b,[np.ones(3),-np.ones(3)])
            stats[0]=np.minimum(stats[0],centers.min(axis=0))
            stats[1]=np.maximum(stats[1],centers.max(axis=0))
    for s in ('L','R'):
        v,f=parts['leg'+s];P=pts[v]
        tri=P[f]
        # Extremely steep local distortion of the lower trim is a warning.
        aa=tri[:,0]-tri[:,1];bb=tri[:,2]-tri[:,1]
        A=np.cross(aa,bb)
        ref=np.cross(p[v][f[:,0]]-p[v][f[:,1]],p[v][f[:,2]]-p[v][f[:,1]])
        record['reversed'+s]=int(np.count_nonzero((A*ref).sum(1)<0))
        record['stretch'+s]=round(float(np.max(np.linalg.norm(aa,axis=1)/np.maximum(.0005,np.linalg.norm(p[v][f[:,0]]-p[v][f[:,1]],axis=1)))),2)
        d=float(contacts[frame,1-(s=='L')+1])+poses[frame,11 if s=='L' else 25,2,3]+(poses[frame,11 if s=='L' else 25,2,:3]@np.array([-.089 if s=='L' else .089,.06,0.]))
        record['sole'+s]=round(float(clearance(pts[parts['foot'+s][0]],d)),3)
    return record
contacts=np.loadtxt(proof/(prefix+'contacts.csv'),delimiter=',',skiprows=1)
for i in range(0,count,int(opts[1]) if len(opts)>1 else 8):
    dataPoints.append(trace(i))
    if i%160==0:print('ORIGIN mesh',i,'/',count,flush=True)
path=proof/(prefix+'surface.json')
report={}
for k in dataPoints[0]:
    series=np.asarray([entry[k] for entry in dataPoints])
    report[k]=[float(series.min()),float(series[0]),float(series.max()),dataPoints[int(np.argmax(series))]['frame'],int(np.count_nonzero(series))]
outlines={k:np.round(1000*np.array(v),2).tolist() for k,v in edges.items()}
path.write_text(json.dumps(dict(report=report,edges=outlines,frames=dataPoints),indent=1))
print('ORIGIN boundaries mm',outlines,flush=True)
print('ORIGIN mesh sweep',report,flush=True)

