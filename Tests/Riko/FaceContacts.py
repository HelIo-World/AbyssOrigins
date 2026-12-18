"""Geometry-only optical checks on each of the actual authored levels.
Unity and Blender need not run on the same machine."""
from pathlib import Path
import sys,json
from collections import Counter
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Art'/'Riko'))
from Kit import *
import Rigging,Publish
from mathutils.bvhtree import BVHTree

source=Rigging.from_master()
visors=[o for o in source if o['kind']==29]
rest=[o for o in source if o['kind']!=29]
def union(group):
    label=[];pos=[];faces=[];n=0
    for o in group:
        q=o['p'];t=triangles(o['f'])
        label.extend([o['name']]*len(t))
        pos.extend(q.tolist());faces.extend((t+n).tolist());n+=len(q)
    return BVHTree.FromPolygons(pos,faces,all_triangles=True),label,pos,faces

def test(objects):
    rows=[]
    def g(bucket):return [o for o in objects if o['group']==bucket]
    metal=[o for o in g(GLASS) if o['kind']!=29]
    front=[o for o in metal if not o['name'].startswith('Temple')]
    temples=[o for o in metal if o['name'].startswith('Temple')]
    cheek=[o for o in g(FACE) if o['name'].startswith('Cheek ')]
    def check(tag,a,b):
        u,i,v,vf=union(a)
        w,j,p,pf=union(b)
        hits=u.overlap(w)
        pairs=Counter((i[ii],j[jj]) for ii,jj in hits)
        gap=min(w.find_nearest(q)[-1] for q in v)
        row=dict(tag=tag,gap=round(gap,3),pairs=[(a,b,k) for (a,b),k in pairs.items()])
        rows.append(row)
        print(tag,round(gap,3),row['pairs'][:6])
    check('Eyewear/skin',visors,cheek+g(EYES))
    check('Eyewear/hair',visors,g(FRINGE))
    check('Front frame/hair',front,g(FRINGE))
    check('Frame/scalp',metal,g(FACE))
    check('Temple/hair',temples,g(FRINGE))
    check('Fringe/eyes',g(EYES),g(FRINGE))
    check('Lens/hardware',visors,metal)
    return rows

record={label:test((Publish.lower(rest,j) if j else rest)+visors)
        for j,label in enumerate(['near','middle','ridge'])}
(PROOF/'Optical.json').write_text(json.dumps(record,indent=1,ensure_ascii=False),encoding='utf-8')

for level,rows in record.items():
    pairs={item['tag']:{(a,b) for a,b,_ in item['pairs']} for item in rows}
    # Contacts with overlaid hair and the end of the temple are expected.
    # The exposed front, corneas and lashes must stay separated; the lens
    # must remain secured by the hinge, bridge, lower wire and ferrules.
    for tag in ('Eyewear/skin','Eyewear/hair','Front frame/hair','Fringe/eyes'):
        assert not pairs[tag],(level,tag,pairs[tag])
    assert all(('Spectacle lens',name) in pairs['Lens/hardware'] for name in (
                'Lower rim','Glass ferrule','Bridge','Hinge socket')),level
    assert ('Nose pad','Cheek • integrated lips') in pairs['Frame/scalp'],level
    assert ('Temple return','Outer ear into bowl') in pairs['Frame/scalp'],level
print('Both lenses, all three levels verified')
