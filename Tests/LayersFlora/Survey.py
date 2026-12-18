"""Geometric acceptance of the actual two mother meshes.
Read-only; run in Blender background from project root after art changes."""
from pathlib import Path
import sys, json
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(__file__).resolve().parents[2]
src=root/'Art'/'LayersFlora'
report=[]
failures=[]
def check(ok,reason):
    if not ok:failures.append(reason)
def trees(objs):
    pts=[];faces=[]
    for o in objs:
        m=o.data
        k=len(pts)
        pts.extend(o.matrix_world@v.co for v in m.vertices)
        m.calc_loop_triangles()
        faces.extend(tuple(k+j for j in t.vertices) for t in m.loop_triangles)
    if not faces:return None
    return BVHTree.FromPolygons(pts,faces,all_triangles=True)
def individual(ob):
    m=bmesh.new();m.from_mesh(ob.data)
    m.transform(ob.matrix_world)
    result=[]
    for seed in m.verts:
        if seed.tag:continue
        seed.tag=True;cells=[seed];faces=set()
        for v in cells:
            faces.update(v.link_faces)
            for e in v.link_edges:
                dest=e.other_vert(v)
                if dest.tag:continue
                dest.tag=True;cells.append(dest)
        mapping={v:i for i,v in enumerate(cells)}
        hull=BVHTree.FromPolygons([v.co.copy() for v in cells],[[mapping[v] for v in f.verts] for f in faces])
        result.append(hull)
    m.free()
    return result
def match(group,prefix):return [o for o in group if o.name.startswith(prefix)]
for role in ('Cluster','Thorns','Cradle'):
    bpy.ops.wm.open_mainfile(filepath=str(src/(role+'.blend')),load_ui=False)
    for lod in range(2):
        mark=role+str(lod)
        allparts=[o for o in bpy.context.scene.objects if o.type=='MESH' and o['specimen']==mark]
        trunks=trees(match(allparts,'Reeded bole')+match(allparts,'Winding runner'))
        cap=trees([o for o in match(allparts,'Ribbed underbelly') if 'New shoots' in o.users_collection[0].name])
        samples=missing=0
        for art in match(allparts,'Crown lake'):
            group=art.users_collection[0].objects
            basin=trees(match(group,'Lichen crown')+match(group,'Crown stem plug')+match(group,'Ribbed underbelly'))
            m=art.data;m.calc_loop_triangles()
            for tri in m.loop_triangles:
                for point in [Vector(tri.center)]+[m.vertices[j].co for j in tri.vertices]:
                    p=art.matrix_world@point
                    samples+=1
                    if basin.ray_cast(p+Vector((0,0,.001)),Vector((0,0,-1)),12.)[0] is None:missing+=1
        check(samples>0 and missing==0,mark+' uncovered lake points: '+str(missing))
        shoots=[]
        for art in match(allparts,'Branching shoot'):
            for child in individual(art):
                anchor=len(child.overlap(trunks))
                tip=len(child.overlap(cap))
                check(anchor>0 and tip>0,mark+' branch contact '+str((anchor,tip)))
                shoots.append([anchor,tip])
        if role=='Cluster':check(len(shoots)==4,mark+' unexpected shoot count')
        record=dict(asset=mark,lakeProbes=samples,uncovered=missing,shootIntersections=shoots)
        print(record,flush=True);report.append(record)
out=root/'Proof'/'LayersFlora'/'Survey.json'
out.write_text(json.dumps(dict(readings=report,failures=failures),indent=2))
if failures:raise ValueError(failures)
print('Survey passed.')
