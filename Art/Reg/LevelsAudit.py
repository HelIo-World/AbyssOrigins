"""List triangle allocations by region in all three sampled meshes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Act import *
def report_lods():
    prepare()
    comparisons=[]
    lods=[list(data),reduce_lod(data,0),reduce_lod(data,1)]
    region={}
    for same in zip(*lods):
        o=same[0];name=o['name']
        count=np.array([len(triangles(k['f'])) for k in same])
        region.setdefault(o['group'],np.zeros(3,'i'))[:]+=count
        comparisons.append(dict(name=name,n=count.tolist(),layouts=[k.get('layout') for k in same]))
    for n in sorted(region):print(n,*region[n])
    print('total',*np.sum(list(region.values()),axis=0))
    print('highest far',[(v['name'],v['n'][-1]) for v in sorted(comparisons,key=lambda k:-k['n'][-1])[:10]])
    spit(PROOF/'levels.json',dict(areas=region,by_part=comparisons))
if __name__=='__main__':report_lods()
