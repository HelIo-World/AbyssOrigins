"""Export the shoulder, bank and trail families from one editable contact sheet.
Use --shape --check on a script revision. Use --publish --check on an edited blend."""
import sys,hashlib,json,struct
from pathlib import Path
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(here),str(here.parent),str(here.parent/'Goblet')]
from Frostwork import *
from Canopy import grouped, BVHTree, sha, read_obj, ENV, PROOF, Bake
from mathutils import Vector
import bpy
dest=here/'ColdBank.blend'
manifest=here/'ColdBank.json'
def occlusion(lod,slot):
    p=np.vstack([space(o) for o in data])*100
    n=np.vstack([normalise(o)*flipYZ for o in data])
    offsets=np.cumsum([0]+[len(o['p']) for o in data])
    t=np.vstack([triangles(o['f'])+k for k,o in zip(offsets,data)])
    tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    dist=[22,34,6][slot]
    sample=Bake.measure(p,n,tree,4 if lod else 9,.194*dist,dist,.00127*dist)
    field=Bake.diffuse(t,sample,2)
    for i,o in enumerate(data):o['aux']=field[offsets[i]:offsets[i+1]].clip(0.,1.)
def master():
    if dest.exists() and (not manifest.exists() or sha(dest)!=json.loads(manifest.read_text())['master']):
        raise RuntimeError('ColdBank.blend has manual changes. Use --publish --check.')
    for k,role in enumerate(roles):
        for lod in range(2):
            data.clear()
            s=Sketch(bool(lod),512+k)
            (shoulder,ridge,scatter)[k//3](s,k%3)
            occlusion(lod,k//3)
            origin=((k%3-1)*2.012,1.44*(k//3-1),.028 if k//3==2 else .068)
            for j,item in enumerate(grouped(data)):
                item['group']=('Fine ' if not lod else 'Distant ')+item['group']
                obj=Form.source(item)
                obj['specimen']=role+str(lod);obj['order']=j
                obj['rest']=origin;obj.location=origin
                if lod:obj.hide_set(True);obj.hide_render=True
    for tag,m in Form.mats.items():
        m.name=swatches[tag-ICEVEIN]
        b=m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Roughness'].default_value=.18 if tag==ICEVEIN else .69
        c=next(n for n in m.node_tree.nodes if n.type=='VERTEX_COLOR')
        m.node_tree.links.new(c.outputs['Color'],b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value=.38 if tag==OCHRE else .072
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active;view.clip_start=.002
            view.shading.color_type='VERTEX';view.shading.light='STUDIO'
            view.shading.show_cavity=True;view.overlay.show_overlays=False
            view.region_3d.view_distance=5.31
            view.region_3d.view_location=(0,.13,-.11)
            view.region_3d.view_rotation=(.075,.031,.498,.862)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    manifest.write_text(json.dumps(dict(master=sha(dest),draw=sha(here/'Frostwork.py'),source=sha(Path(__file__))),indent=1))
def publish(check):
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
    Form.OUT=PROOF/'Readback' if check else ENV
    Form.OUT.mkdir(exist_ok=True,parents=True)
    report={}
    for role in roles:
        bounds=[]
        for lod in range(2):
            data.clear()
            key=role+str(lod)
            objects=[q for q in bpy.context.scene.objects if q.type=='MESH' and q['specimen']==key]
            for item in sorted(objects,key=lambda q:(q['order'],q.name)):
                try:read_obj(item)
                except Exception as e:raise RuntimeError(role+' / '+item.name) from e
            report[key]=Form.export(key,data)
            if check:assert sha(ENV/(key+'.meshbin'))==sha(Form.OUT/(key+'.meshbin'))
            p=np.vstack([space(o) for o in data])
            assert np.isfinite(p).all()
            count=sum(len(triangles(o['f'])) for o in data)
            print(key,count,'range',p.min(0).round(3),p.max(0).round(3),flush=True)
            bounds.append((p.min(0),p.max(0)))
        lo=np.min([x[0] for x in bounds],axis=0);hi=np.max([x[1] for x in bounds],axis=0)
        report[role]=[float(v) for v in (*lo,*hi)]
    if not check:(here/'ColdBank.counts.json').write_text(json.dumps(report,indent=1))
    return report
if '--shape' in sys.argv:master()
if '--shape' in sys.argv or '--publish' in sys.argv:publish(False)
if '--check' in sys.argv:publish(True)
