"""Two independent world-space visibility radii. Keep brush UVs and bank distance."""
from Geo import *
from Bake import measure,diffuse
from mathutils.bvhtree import BVHTree
import hashlib
def paint(parts,steps=32):
    x=np.concatenate([world(o['p']) for o in parts])*1000.
    n=np.concatenate([normalise(o)*flipYZ for o in parts])
    offsets=np.cumsum([0]+[len(o['p']) for o in parts])
    f=np.concatenate([triangles(o['f'])+k for k,o in zip(offsets,parts)])
    h=hashlib.sha256()
    for obj in (x,n,f):h.update(obj.tobytes())
    h.update(Path(__file__).read_bytes());h.update((D/'Bake.py').read_bytes())
    code=h.hexdigest()[:17]
    path=D/'cache'/('gather_%d_'%steps+code+'.npy')
    if path.exists():levels=np.load(path)
    else:
        print('ORIGIN contact gather',len(x),code,'rays',steps*len(x),flush=True)
        t=time.perf_counter()
        tree=BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
        levels=measure(x,n,tree,steps,near=347.,far=2817.,epsilon=7.75)
        d=diffuse(f,levels,2)
        levels=np.clip(mix(levels,d,np.array([.481,.714])),0.,1.)
        path.parent.mkdir(exist_ok=True)
        np.save(path,levels.astype('f'))
        levels=levels.astype('f')
        print('ORIGIN contact seconds',round(time.perf_counter()-t,1),flush=True)
    for i,o in enumerate(parts):
        local=levels[offsets[i]:offsets[i+1]]
        o['ink']=local[:,0]
        o['aux']=np.column_stack((o['aux'][:,0],local[:,1]))
    print('ORIGIN contact gather',len(x),steps,'p10/p50/p90',np.round(np.percentile(levels,[10,50,90],axis=0),3),flush=True)

