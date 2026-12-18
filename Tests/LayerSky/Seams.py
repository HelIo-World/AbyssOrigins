"""Query front contours at physical water centre-lines before and after mesh changes."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Art'/'LayerSky'))
from Concretions import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import Acid
for far in [False,True]:
    reset()
    Acid.make(far)
    solid=[o for o in data if o['kind'] not in WATER]
    p=np.vstack([space(o) for o in solid])
    idx=np.cumsum([0]+[len(o['p']) for o in solid])
    f=np.vstack([triangles(o['f'])+start for start,o in zip(idx,solid)])
    key=np.concatenate([np.full(len(triangles(o['f'])),j,'i') for j,o in enumerate(solid)])
    occ=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    def contour(x,y):
        hit,n,i,d=occ.ray_cast(Vector((x,y,-25)),Vector((0.,0.,1.)),52.)
        return (hit.z,solid[key[i]]['name']) if hit else (30.,'-')
    print('Far',far)
    for n,part in enumerate([s for s in data if s['kind']==CHUTE][:6]):
        pos=space(part);uv=part['uv']
        flow=np.unique(uv[:,1])
        blocked=[]
        for t in flow:
            path=pos[uv[:,1]==t]
            x,y,z=path[len(path)//2]
            hit,name=contour(x,y)
            if y>.43 and hit < z-.03:blocked.append([round(float(y),1),round(float(z),2),round(hit,2),name])
        print('Outlet',n,'block',len(blocked),'/',len(flow),blocked[::max(1,len(blocked)//3)])
    print('throat',[(y,[(x,round(contour(x,y)[0],2)) for x in (-2,-1,0,1,2)]) for y in [34.6,34.91,35.23,35.73]])
