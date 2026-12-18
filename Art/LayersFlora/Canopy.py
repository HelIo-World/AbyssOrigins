"""Create and measure the three independent landmark masters, or publish edits.
Blender --background --factory-startup -t 3 --python-exit-code 1 --python
Art/LayersFlora/Canopy.py -- --shape --check Cluster Thorns Cradle"""
import sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base.parent),str(base.parent/'Goblet')]
from Bramble import *
from Nursery import read_obj,ENV,PROOF
from mathutils.bvhtree import BVHTree
import Bake
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def occlude(level,role):
    # Units converted to centimetres because the shared bake helper expects
    # its shortest useful ray length to be greater than 0.3 units.
    subjects=[o for o in data if o['kind'] not in (BEACON,POUR,BATH,MANTLE,ARMS,WAKE,MOTE,RUFFLE)]
    p=np.vstack([space(o) for o in subjects])*100
    n=np.vstack([normalise(o)*flipYZ for o in subjects])
    spans=np.cumsum([0]+[len(o['p']) for o in subjects])
    t=np.vstack([triangles(o['f'])+k for k,o in zip(spans,subjects)])
    tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    reach=dict(Cluster=421,Thorns=192,Cradle=51,Windbird=11,Leafwing=1.63)[role]
    m=Bake.measure(p,n,tree,4 if level else 8,.144*reach,reach,.00173*reach)
    field=Bake.diffuse(t,m,2)
    for i,o in enumerate(subjects):o['aux']=field[spans[i]:spans[i+1]].clip(0.,1.)
def grouped(items):
    by={}
    for piece in items:
        key=(piece['group'],piece['kind'],piece['name'],piece['f'].shape[1],piece['n'] is None)
        by.setdefault(key,[]).append(piece)
    for k,group in by.items():
        if len(group)==1:
            yield group[0];continue
        first=dict(group[0])
        offsets=np.cumsum([0]+[len(q['p']) for q in group])
        for slot in ['p','aux','c','uv','n']:
            if first[slot] is not None:first[slot]=np.vstack([q[slot] for q in group])
        first['f']=np.vstack([q['f']+o for q,o in zip(group,offsets)])
        first['ink']=np.concatenate([np.broadcast_to(q['ink'],(len(q['p']),)) for q in group])
        yield first
def master(role):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    Form.groups.clear();Form.mats.clear()
    dest=base/(role+'.blend')
    manifest=base/(role+'.json')
    if dest.exists() and (not manifest.exists() or sha(dest)!=json.loads(manifest.read_text())['master']):
        raise RuntimeError('Found manual changes to '+role+'.blend. Publish using --publish, not --shape.')
    for lod in range(2):
        data.clear()
        s=Sketch(bool(lod),221)
        if role=='Cluster':gallery(s)
        elif role=='Thorns':stretch(s)
        elif role=='Cradle':
            import Silver
            Silver.brood(s)
        else:
            import Flights
            (Flights.windbird if role=='Windbird' else Flights.moth)(s)
        print(role,lod,len(data),'parts',sum(len(triangles(x['f'])) for x in data),'tris',flush=True)
        occlude(lod,role)
        for j,item in enumerate(grouped(data)):
            item['group']=('Fine ' if not lod else 'Distant ')+item['group']
            obj=Form.source(item)
            obj['specimen']=role+str(lod);obj['order']=j
            obj['rest']=(0,0,0)
            if lod:obj.hide_set(True);obj.hide_render=True
    for tag,mat in Form.mats.items():
        mat.name=materials[tag-Xylem]
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.63 if tag not in (BATH,POUR,MANTLE,CLUTCH) else .284
        attrib=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
        mat.node_tree.links.new(attrib.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.062 if tag not in (BEACON,MOTE) else 1.42
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active;view.clip_start=.007
            view.shading.color_type='VERTEX';view.shading.light='STUDIO'
            view.shading.show_cavity=True;view.overlay.show_overlays=False
            view.region_3d.view_distance={'Cradle':16.,'Cluster':52.,'Thorns':25.,'Windbird':2.63,'Leafwing':.326}[role]
            view.region_3d.view_location=(0,{'Cradle':8.,'Cluster':22.,'Thorns':12.,'Windbird':0.,'Leafwing':0.}[role],0)
            view.region_3d.view_rotation=(.808,.589,0.,0.)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    manifest.write_text(json.dumps(dict(master=sha(dest),scripts={p.name:sha(p) for p in base.glob('*.py')}),indent=1))
def publish(role,check):
    bpy.ops.wm.open_mainfile(filepath=str(base/(role+'.blend')),load_ui=False)
    Form.OUT=PROOF/'Readback' if check else ENV
    Form.OUT.mkdir(exist_ok=True,parents=True)
    report=[]
    for lod in range(2):
        data.clear()
        key=role+str(lod)
        objects=[q for q in bpy.context.scene.objects if q.type=='MESH' and q['specimen']==key]
        for item in sorted(objects,key=lambda q:(q['order'],q.name)):
            try:read_obj(item)
            except Exception as e:raise RuntimeError(role+' / '+item.name) from e
        report.append(Form.export(key,data))
        if check:assert sha(ENV/(key+'.meshbin'))==sha(Form.OUT/(key+'.meshbin'))
    if check:print('VERIFIED '+role,flush=True)
    else:(base/(role+'.counts.json')).write_text(json.dumps(report,indent=1))
if __name__=='__main__':
    for role in ('Cluster','Thorns','Cradle','Windbird','Leafwing'):
        if role not in sys.argv:continue
        if '--shape' in sys.argv:master(role)
        if '--shape' in sys.argv or '--publish' in sys.argv:publish(role,False)
        if '--check' in sys.argv:publish(role,True)
