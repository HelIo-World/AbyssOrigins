import sys,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base.parent/'Goblet'),str(base.parent)]
sys.dont_write_bytecode=True
from Horizon import *
from RainBanks import extend
from WetSheaths import scale_leaves
from Nursery import read_obj,ENV,PROOF
from mathutils.bvhtree import BVHTree
from Canopy import sha
import json
dest=base/'UpperGrove.blend'
roots=base/'GroveLayout.json'
sign=base/'GroveSignature.json'
def master():
    if dest.exists() and (not sign.exists() or sha(dest)!=json.loads(sign.read_text())['master']):
        raise RuntimeError('UpperGrove.blend has manual editing, choose --publish instead.')
    bpy.context.preferences.filepaths.save_version=0
    Form.groups.clear();Form.mats.clear()
    def emit(draw):
        for j,piece in enumerate(grouped(draw)):
            key=piece['group']
            node=Form.source(piece)
            node['specimen']=key;node['order']=j;node['rest']=(0.,0.,0.)
    for index in range(3):
        for lod in (1,2):
            data.clear()
            key=crown_shape(index,lod)
            emit(data)
            # The instance collections remain at the origin, hidden only
            # as templates. Artists can edit or unhide the source meshes.
            group=Form.groups[key]
            for ob in group.objects:ob.hide_set(True)
    clans,crowns,denied=layout()
    extend(clans,crowns)
    table={}
    for j,c in enumerate(crowns):
        if c.gene not in table:
            group=bpy.data.collections.new('Line %02d'%(1+c.gene))
            bpy.context.scene.collection.children.link(group)
            table[c.gene]=group
        ob=bpy.data.objects.new(('Crest' if c is clans[c.gene].root else 'Bud')+' %03d'%(j+1),None)
        ob.instance_type='COLLECTION'
        ob.instance_collection=Form.groups[species[c.kind]+'Ridge']
        table[c.gene].objects.link(ob)
        ob.location=c.p[[0,2,1]]
        ob.rotation_euler[2]=-c.a
        ob.scale=c.scale[[0,2,1]]
        ob.empty_display_size=.135
        ob['crownIndex']=j;ob['form']=c.kind;ob['ancestry']=c.gene
    print(len(crowns),'canopies',denied,'invalid seeds',flush=True)
    print('forms',[sum(c.kind==k for c in crowns) for k in range(3)],flush=True)
    data.clear();s=Sketch(False)
    sections=[(i*120,(i+1)*120) for i in range(-10,17)]
    for b in clans:b.emit(s,sections)
    scale_leaves(s,clans,crowns,sections)
    print(len(data),'parts',sum(len(triangles(x['f'])) for x in data),'stem surfaces',flush=True)
    emit(data)
    for tag,mat in Form.mats.items():
        mat.name=MAT_NAMES[tag-SHELL]
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.83 if tag!=POND else .284
        attrib=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
        mat.node_tree.links.new(attrib.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.137
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active;view.clip_start=.23;view.clip_end=4800.
            view.shading.color_type='VERTEX';view.shading.light='STUDIO'
            view.shading.show_cavity=True;view.overlay.show_overlays=False
            view.region_3d.view_distance=335.
            view.region_3d.view_location=(0,0,1909.)
            view.region_3d.view_rotation=(.886,.464,0.,0.)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    sign.write_text(json.dumps(dict(master=sha(dest),scripts={p.name:sha(p) for p in base.glob('*.py')}),indent=2))

def publish(verify):
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
    meshes={};units=[]
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            meshes.setdefault(o['specimen'],[]).append(o)
        elif 'crownIndex' in o:units.append(o)
    Form.OUT=PROOF/'Readback' if verify else ENV
    Form.OUT.mkdir(exist_ok=True,parents=True)
    stats=[]
    for name in sorted(meshes):
        data.clear()
        for ob in sorted(meshes[name],key=lambda q:(q['order'],q.name)):
            try:read_obj(ob)
            except Exception as e:raise RuntimeError(name+' '+ob.name) from e
        stats.append(Form.export(name,data))
        if verify:
            assert sha(ENV/(name+'.meshbin'))==sha(Form.OUT/(name+'.meshbin')),name+' contents differ'
    report=[]
    sweep=[]
    for o in sorted(units,key=lambda q:q['crownIndex']):
        p,rot,scr=o.matrix_world.decompose()
        yaw=rot.to_euler()
        assert abs(yaw.x)+abs(yaw.y)<.0001,'A resting pool needs a level surface.'
        kind=int(o['form']);gene=int(o['ancestry'])
        pos=np.asarray(p)[[0,2,1]];scale=np.asarray(scr)[[0,2,1]]
        report.append(dict(kind=kind,family=gene,x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),
                         yaw=-float(yaw.z)*180/pi,sx=float(scale[0]),sy=float(scale[1]),sz=float(scale[2])))
        vessel=bodies[kind]
        depth=-vessel.depth+2.1
        rest=vessel.spine(depth)
        rest[1]=depth
        seam=pos+rot_y(-float(yaw.z))@(rest*vessel.scale*scale)
        sweep.append((kind,seam))
    # Verify actual authored root surfaces enter the stem of each crown.
    # Sample the interior from the central axis to exclude false hits on
    # the overhang, water body or other decorative parts.
    def trunkset():
        pts=[];faces=[]
        for group,objects in meshes.items():
            if not group.startswith('Stems'):continue
            for obj in objects:
                m=obj.data
                baseindex=len(pts)
                pts.extend((obj.matrix_world@v.co) for v in m.vertices)
                faces.extend(tuple(baseindex+j for j in t.vertices) for t in m.polygons)
        return BVHTree.FromPolygons(pts,faces)
    tree=trunkset()
    far=0.
    for j,((kind,q),m) in enumerate(zip(sweep,report)):
        radius=2.26*m['sx']*bodies[kind].scale
        d=tree.find_nearest(q[[0,2,1]].tolist())[3]
        far=max(far,d/radius)
        if d>1.84*radius:raise ValueError('Unsupported crown '+str((j,q,radius,d)))
    info=dict(crowns=report,sections=[x['name'] for x in stats if x['name'].startswith('Stems')],meshes=stats)
    packed=json.dumps(info,separators=(',',':'))
    if verify:assert packed==roots.read_text(), 'Placement differs'
    else:roots.write_text(packed)
    print(('CHECKED' if verify else 'PUBLISHED'),len(units),'crowns,',len(info['sections']),
          'stem blocks, max joint distance/radius %.4f'%far,flush=True)
if '--shape' in sys.argv:master()
if '--shape' in sys.argv or '--publish' in sys.argv:publish(False)
if '--check' in sys.argv:publish(True)
