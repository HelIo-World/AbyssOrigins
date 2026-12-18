"""Survey the same surface selection as GobletSight before engine import.
Checks do not replace the two physics sphere casts in GobletBuild.Grove().
"""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from Library import ASSET,PROOF,header
from mathutils.bvhtree import BVHTree
import numpy as np

def shape(name):
    v,f=header(ASSET/'Mesh'/(name+'Far.meshbin'))
    n=v['paint'][:,2].view('<u2')
    id=(n.astype(int)-0x5400)//16+64
    assert np.array_equal(id,v['paint'][:,2].astype(int))
    idx=np.isin(id,[108,102]) if name=='Spring' else (
        np.isin(id,[102,103,108,112,114])|((id==113)&(v['paint'][:,3]!=-3.)))
    pts=v['position'].astype(float)
    raw=pts[f];a,b,c=raw.transpose(1,0,2)
    mask=idx[f[:,0]]
    mask&=np.min(raw[:,:,1],axis=1)<=5.2
    mask&=np.max(raw[:,:,1],axis=1)>=(-.28 if name=='Spring' else -4.12)
    mask&=(np.cross(b-a,c-a)**2).sum(1)>=.00000324
    p,inv=np.unique(np.rint(raw[mask].reshape(-1,3)*500).astype('<i4'),axis=0,return_inverse=True)
    p=p*.002
    tri=np.unique(np.sort(inv.reshape(-1,3),axis=1),axis=0)
    a,b,c=p[tri].transpose(1,0,2)
    tri=tri[(np.cross(b-a,c-a)**2).sum(1)>=1e-9]
    assert 0<len(p)<65535
    return p,tri
def check(name):
    p,f=shape(name)
    bvh=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    probes=[]
    def probe(tag,a,b,obstruction):
        path=np.array(b)-a;n=np.linalg.norm(path)
        _,_,i,d=bvh.ray_cast(a,path/n,n)
        assert (i is not None)==obstruction,(tag,d)
        probes.append((tag,round(d,3) if d!=None else 'clear'))
    if name=='Spring':
        probe('Source',(.38,1.11,-.8),(.38,1.11,6.2),True)
        probe('Quiet pool',(0,1.,-4.43),(0,1.,.55),False)
        probe('Bank',(.1,.62,.5),(-5,.62,.5),True)
    else:
        probe('Entry',(0,.99,-.31),(0,.99,3.54),False)
        probe('Bedroom',(-1,1.11,3.55),(-6,1.11,3.55),True)
        probe('Kitchen',(-2.39,1.11,3.55),(5.51,1.11,3.55),False)
        probe('Hall',(0,.87,4.2),(1.5,.87,5.69),False)
        probe('Rear opening',(1.5,.87,5.69),(2.68,.87,6.95),False)
        probe('Floor',(.03,1.,.6),(.03,-.5,.6),True)
        probe('Root bridge',(2.68,.87,6.95),(5.8,1.52,10.3),False)
    print(name,len(p),len(f),probes)
    return {'name':name,'points':len(p),'faces':len(f),'rays':probes}
if __name__=='__main__':
    results=[check(name) for name in ('Hideout','Spring')]
    (PROOF/'Sweep'/'sight.json').write_text(json.dumps(results,indent=1),encoding='utf-8')

