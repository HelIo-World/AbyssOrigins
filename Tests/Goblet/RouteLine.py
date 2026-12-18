"""Check centerline body clearance against actual exported meshes. Blender -b."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from Library import ASSET,PROOF,header
from mathutils.bvhtree import BVHTree
import numpy as np
import json
from collections import Counter,defaultdict

def audit():
    folder=PROOF/'Sweep'
    route=np.fromfile(folder/'line.bin',dtype='<f4').reshape(-1,3).astype(float)
    rows=defaultdict(list)
    for row in (folder/'seed.dat').read_text('utf-8-sig').splitlines():
        values=row.split()
        rows[values[2]].append(tuple(map(float,values[3:])))
    start=0
    report={}
    for name,series in rows.items():
        if name in ('Shallow','Support'): continue # Dedicated water tests, five's distant seascape.
        for suffix in ('','Far'):
            tag=name+suffix
            v,f=header(ASSET/'Mesh'/(tag+'.meshbin'))
            points=v['position'].astype(float)
            terrain=v['paint'][:,2].astype(int)
            lo=points.min(0);hi=points.max(0)
            tree=None
            collisions=[]
            narrow={}
            checked=0
            target=.251
            for x,y,z,c,s,h,sz,cz,t,g,*metadata in series:
                k=np.sqrt(c*c+s*s)
                if abs(y-g)>1 and name!='Hideout': continue
                if (lo[1]*h+y)>g+3: continue
                offset=int(round(t*4))
                span=int((max(abs(lo[0]),abs(hi[0]),abs(lo[2]),abs(hi[2]))*k+2)*8)
                begin,end=max(0,offset-span),min(len(route),offset+span)
                center=route[begin:end]-np.array([x,y,z])
                if not len(center): continue
                a,b=metadata[-2:]
                matrix=np.array([[c,a,s],[0,h,0],[sz,b,cz]])
                basis=np.linalg.inv(matrix).T
                local=center@basis
                top=local+basis[1]*1.85
                reach=target*(1+np.hypot(a,b)/h)/min(k,h)
                keep=np.all((np.maximum(local,top)>=lo-reach)&(np.minimum(local,top)<=hi+reach),axis=1)
                if not keep.any(): continue
                if tree is None:tree=BVHTree.FromPolygons(points.tolist(),f.tolist(),all_triangles=True)
                closest=1.;index=None
                for i in np.flatnonzero(keep):
                    for elevation in np.linspace(.25,1.6,12):
                        checked+=1
                        p=local[i]+basis[1]*elevation
                        q,_,face,d=tree.find_nearest(p,reach)
                        if face is None: continue
                        d=np.linalg.norm((p-np.asarray(q))@matrix.T)
                        if d<target and d<closest:
                            closest=d
                            index=(float((begin+i)/4),int(terrain[f[face,0]]),round(float(elevation),3))
                if index is not None:
                    collisions.append((round(float(t),3),round(float(closest),4),*index))
            report[tag]={'tested':checked,'overlap':collisions}
            if collisions:print('HIT',tag,len(collisions),collisions[:5])
            start+=checked
            del tree
    bad=sum(len(a['overlap']) for a in report.values())
    print('LANES',start,'axis probes',bad,'contacts on both tiers.')
    (folder/'lanes.json').write_text(json.dumps(report,indent=1),encoding='utf-8')
    if '--strict' in sys.argv and bad:raise ValueError('Check gallery centerline.')
if __name__=='__main__':audit()
