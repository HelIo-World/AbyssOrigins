"""Lens collision check from real Unity 60 Hz transforms and actual art meshes.
Numbers for instanced foliage are rest-pose (allow clearance for wind)."""
import sys,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Reach import *
folder=D.parent/'Proof'/sys.argv[sys.argv.index('--')+1]
paths={n:np.loadtxt(folder/(n+'.csv'),delimiter=',') for n in ('follow','current')}
def corridor(s):
    k=paths['current'][::25,2:5]
    m=paths['follow'][::16,2:5]
    v=np.vstack([k,m])
    take=np.zeros(len(s),bool)
    for a in v:
        dx=s[:,0]-a[0];dy=s[:,1]-a[1];dz=s[:,2]-a[2]
        take|=(dx*dx+dy*dy+dz*dz)<(1.21+s[:,3]*.804)**2
    return s[take]
def foliage():
    offset=0;pr=[];tr=[];ledger=[]
    for file in sorted(OUT.glob('*0.meshbin')):
        name=file.stem[:-1]
        if name=='Calm':continue
        s=corridor(np.fromfile(OUT/(name+'.bytes'),'<f4').reshape(-1,12))
        if not len(s):continue
        a,b=binary(file.stem)
        y=s[:,4:7]
        ref=np.zeros_like(y);ref[:,2]=1.
        ref[np.abs(y[:,2])>=.85]=(1.,0.,0.)
        u=np.cross(y,ref)
        u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-5)
        v=np.cross(u,y);cs=np.cos(s[:,7:8]);sn=np.sin(s[:,7:8])
        basis=np.stack([u*cs-v*sn,y,v*cs+u*sn],1)
        pos=s[:,None,:3]+s[:,None,3:4]*(a['position'][None]@basis)
        near=np.zeros(len(pos),bool)
        for k in paths.values():
            for pt in k[::18,2:5]:
                dx=np.maximum(np.maximum(pos.min(axis=1)-pt,pt-pos.max(axis=1)),0.)
                near|=(dx*dx).sum(axis=1)<.83**2
        pos=pos[near].reshape(-1,3)
        if not len(pos):continue
        pr.append(pos)
        tr.append((b[None,:,:]+offset+np.arange(near.sum())[:,None,None]*len(a)).reshape(-1,3))
        offset+=len(pos);ledger.append((sum(len(x) for x in tr),name))
    return BVHTree.FromPolygons(np.concatenate(pr).tolist(),np.concatenate(tr).tolist(),all_triangles=True),ledger
def trace(tree,label,ledger=None,limit=2.):
    breaks=np.array([x[0] for x in ledger]) if ledger is not None else None
    for key,x in paths.items():
        arr=[]
        for j,t,u,v,w,q,r,h,l in x:
            p=Vector([u,v,w]);f=Vector([q,r,h])
            a,_,idx,depth=tree.find_nearest(p,limit)
            b,_,bid,front=tree.ray_cast(p,f,limit)
            def part(id):
                if id is None:return '-'
                if ledger is None:return label
                return ledger[np.searchsorted(breaks,id,'right')][-1]
            arr.append((round(t,4),round(depth if depth is not None else limit,4),part(idx),round(front if front is not None else limit,4),part(bid)))
        with (folder/(key+'-'+label+'.csv')).open('w',encoding='utf8',newline='') as f:
            csv.writer(f).writerows(arr)
        low=min(arr,key=lambda a:a[1]);hit=min(arr,key=lambda a:a[3])
        print('ORIGIN clearance',key,label,low,'gaze',hit,'under .23m',len([r for r in arr if r[1]<.23]),flush=True)
for k,x in paths.items():
    dt=np.diff(x[:,1])
    d=np.linalg.norm(np.diff(x[:,2:5],axis=0),axis=1)/dt
    a=np.degrees(np.linalg.norm(np.diff(x[:,5:8],axis=0),axis=1)/dt)
    print('ORIGIN peak',k,'speed',d.max().round(3),'at',x[d.argmax(),1],'rotation',a.max().round(3),'at',x[a.argmax(),1],flush=True)
trace(bvh(*binary('Vale')),'solid',json.loads((D/'Vale-sets.json').read_text(encoding='utf8')))
trace(bvh(*binary('Brook')),'brook')
tree,ledger=foliage()
trace(tree,'plant',ledger,.8)

