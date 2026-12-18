"""Probe the ground-adjacent sections of environmental instances."""
from pathlib import Path
import numpy as np,struct,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).parents[2]
ASSETS=ROOT/'Assets'/'Moss'/'Goblet'/'Mesh'
V=np.dtype([('point','<f4',3),('n','<f4',3),('rgba','u1',4),('paint','<f2',4),('ao','<f2',2)])

def survey(name,far):
    file=ASSETS/(name+('Far' if far else '')+'.meshbin')
    with file.open('rb') as stream:
        magic,n,m,stride=struct.unpack('<4sIII',stream.read(16))
        assert magic==b'MSH1' and stride==40
        raw=np.fromfile(stream,V,count=n)
        P=raw['point']
        f=np.fromfile(stream,'<i4').reshape(-1,3)
    out={}
    if name in ('Vault','Spring'):
        limit=3.40 if name=='Vault' else 1.85
        extent=1.45 if name=='Vault' else 1.40
        span=(-5.5,5.5) if name=='Vault' else (-5.,1.65)
        mask=(P[f,1].max(axis=1)>.14)&(P[f,1].min(axis=1)<limit+.19)
        tree=BVHTree.FromPolygons(P.tolist(),f[mask].tolist(),all_triangles=True)
        badTypes={}
        selected=np.where(mask)[0]
        boxes=0;bad=0;minradius=.64;first=None
        for x in np.linspace(-extent,extent,25):
            for z in np.linspace(*span,109):
                for y in np.linspace(.249,limit-.25,17):
                    q=Vector((x,y,z));boxes+=1
                    hit,n0,idx,dist=tree.find_nearest(q,.64)
                    if hit is None:continue
                    minradius=min(minradius,dist)
                    if dist<.25:
                        bad+=1
                        surface=int(raw["paint"][f[selected[idx],0],2])
                        badTypes[surface]=badTypes.get(surface,0)+1
                        if first is None:first=[round(float(x),3),round(float(y),3),round(float(z),3)]
        out=dict(distanceCappedAt64cm=round(minradius,3),bySurface=badTypes,bad=bad,boxes=boxes,first=first)
    key=(P[f,1].max(axis=1)>.09)&(P[f,1].min(axis=1)<1.88)
    pts=P[f[key].flatten()]
    lengths=np.linalg.norm(pts[:,[0,2]],axis=1)
    out['footprint']=np.round([*pts[:,[0,2]].min(axis=0),*pts[:,[0,2]].max(axis=0),np.max(lengths)],3).astype(float).round(3).tolist()
    print(file.name,out,flush=True)
    return out
args=sys.argv[sys.argv.index('--')+1:]
names=[q for q in args if not q.startswith('-')] or ['Elder','Vault','Coil','Spore','Slate','Lichen','Spring']
results={name+('Far' if far else ''):survey(name,far) for name in names for far in [False,True]}
(ROOT/'Proof'/'Goblet'/'sills.json').write_text(json.dumps(results,indent=2)+'\n','utf-8')
if '--strict' in args:assert not any(r.get('bad',0) for r in results.values())
