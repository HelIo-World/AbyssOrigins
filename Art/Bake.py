"""Local broad contact / sky accessibility. The eye surface owns its second UV set."""
from Form import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import hashlib
def diffuse(faces,values,n=2):
    e=np.concatenate((faces[:,:2],faces[:,1:],faces[:,[2,0]]))
    a,b=np.concatenate([e,e[:,::-1]]).T
    count=np.maximum(1.,np.bincount(a,minlength=len(values)))
    for _ in range(n):
        d=np.column_stack([np.bincount(a,weights=v[b],minlength=len(values))/count for v in values.T])
        values=.437*values+.563*d
    return values
def measure(pos,normal,occluders,steps,near=24,far=143,epsilon=.8):
    batch=60000
    out=np.zeros((len(pos),2))
    for row in range(0,len(pos),batch):
        p=pos[row:row+batch];N=normal[row:row+batch]
        base=norm(np.cross(N,np.where((abs(N[:,2])>.88)[:,None],[0.,1.,0.],[0.,0.,1.])))
        binorm=np.cross(N,base)
        origin=[Vector(pt) for pt in p+epsilon*N]
        weights=out[row:row+batch]
        trace=occluders.ray_cast
        # Owen-like progressive disc, reused over a patch. 2 radii retain soft
        # contact gradients under cuffs, bangs and loose layers of wool.
        for j in range(steps):
            u=(.28+j)/steps
            a=(j*.61803398874989484)%1.*(2*pi)
            d=N*sqrt(1.-u)+(cos(a)*base+sin(a)*binorm)*sqrt(u)
            depth=np.fromiter((trace(o,Vector(v),far)[3] or far for o,v in zip(origin,d)),float,len(p))
            weights[:,0]+=soft(.3,near,depth)
            weights[:,1]+=soft(.3,far,depth)
        weights/=steps
    return out
def occlusion(parts,steps):
    groups=[o for o in parts if o['kind'] not in (11,12,20) and np.mean(o['ink'])>0.]
    pos=np.concatenate([o['p'] for o in groups])
    nrm=np.concatenate([normalise(o) for o in groups])
    lengths=np.cumsum([0]+[len(o['p']) for o in groups])
    f=np.concatenate([triangles(o['f'])+k for k,o in zip(lengths,groups)])
    checksum=hashlib.sha256(pos.astype('f').tobytes()+f.tobytes()+nrm.astype('f').tobytes()+Path(__file__).read_bytes()).hexdigest()[:14]
    path=D/'cache'/('occlusion_%d_'%steps+checksum+'.npy')
    if path.exists():
        levels=np.load(path)
    else:
        t=time.perf_counter()
        tree=BVHTree.FromPolygons(pos.tolist(),f.tolist(),all_triangles=True)
        levels=diffuse(f,measure(pos,nrm,tree,steps),3)
        levels=np.clip(levels,0.,1.)
        path.parent.mkdir(exist_ok=True)
        np.save(path,levels.astype('f'))
        print('ORIGIN contacts',len(pos),steps,round(time.perf_counter()-t,2),flush=True)
    for i,o in enumerate(groups):
        o['aux']=levels[lengths[i]:lengths[i+1]]

