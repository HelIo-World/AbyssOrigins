"""Measure apertures against actual exported mesh instead of guessing from editor thumbnails."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Reach import *
def test():
    a,b=binary()
    limits=json.loads((D/'Vale-sets.json').read_text())
    tree=bvh(a,b)
    floor=bvh(a,b[:limits[0][0]])
    src=(D.parent/'Assets/Moss/Editor/ForestStudy.cs').read_text(encoding='utf8')
    lines=src.splitlines()
    result=[]
    threshold=.115
    for l in lines:
        m=re.search(r'case "([a-zA-Z_]+)": AimAt\(camera,new\(([^)]+)\),new\(([^)]+)\),',l)
        if not m:continue
        key=m[1]
        eye,focus=[Vector([float(x.strip('f')) for x in r.split(',')]) for r in [m[2],m[3]]]
        d=focus-eye
        r=tree.ray_cast(eye,d.normalized(),25.)
        j='Sky' if r[2] is None else next(row[2] for row in limits if r[2]<row[0])
        ground=floor.ray_cast(Vector((eye.x,35.,eye.z)),Vector((0,-1,0)),54.)
        c=eye.y-ground[0][1] if ground[0] is not None else -100.
        near=tree.find_nearest(eye)[3]
        ok=c>.16 and near>threshold
        result.append(dict(name=key,ground=round(c,3),clearance=round(near,3),center=j,distance=round(r[3] or 0,3),ok=ok))
        print('POSE',key,'height %.3f min %.3f focus %s %.3f'%(c,near,j,r[3] or 0),ok)
    assert result
    (D/'Cameras.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    assert all(x['ok'] for x in result)
if __name__=='__main__':test()

