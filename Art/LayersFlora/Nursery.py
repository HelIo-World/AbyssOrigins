"""Editable garden studies and measured MSH1 output. Run in Blender 4.5."""
import hashlib,sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'Goblet')]
import Form
from Bouquet import *
from mathutils import Vector
ENV=ROOT/'Assets'/'Moss'/'LayersFlora'/'Mesh'
PROOF=ROOT/'Proof'/'LayersFlora'
BLEND=HERE/'Garden.blend'
SIG=HERE/'Garden.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def path():
    if BLEND.exists() and (not SIG.exists() or sha(BLEND)!=json.loads(SIG.read_text(encoding='utf8'))['master']):
        raise RuntimeError("Garden.blend has manual changes. Export with --from-master.")
def originals():
    path()
    for i,(name,make) in enumerate(species):
        for lod in range(3):
            data.clear()
            key=name+str(lod)
            make(lod,'%02d %s'%(i*3+lod+1,key))
            for j,o in enumerate(data):
                ob=Form.source(o)
                ob['specimen']=key;ob['order']=j
                offset=((i-2.5)*.593,lod*.701,0 if name!='Glowcurl' else .247)
                ob['rest']=offset
                ob.location=offset
    for code,mat in Form.mats.items():
        mat.name={PETAL:'Pearl lobe',STIGMA:'White crown',RIND:'Seed husk',LAMINA:'Green leaf',
                  REED:'Reed',CALYX:'Violet',CURL:'Candle moss'}[code]
        b=mat.node_tree.nodes.get('Principled BSDF')
        b.inputs['Roughness'].default_value=.724
        attrib=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
        mat.node_tree.links.new(attrib.outputs['Color'],b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value=.14 if code!=CURL else .72
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type!='VIEW_3D':continue
            s=a.spaces.active;s.clip_start=.001
            s.shading.color_type='VERTEX'
            s.shading.light='STUDIO'
            s.shading.show_cavity=True
            s.overlay.show_overlays=False
            s.region_3d.view_distance=2.73
            s.region_3d.view_location=(0,.61,.167)
            s.region_3d.view_rotation=(.92388,.38268,0.,0.)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=True)
    SIG.write_text(json.dumps(dict(master=sha(BLEND),scripts={f.name:sha(f) for f in HERE.glob('*.py')}),indent=1))
def read_obj(ob):
    ob=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ob.data
    key=ob['specimen']
    # Offsets lay out the herbarium for the artist. Runtime positions keep a
    # common root for all lods, including the hanging curls.
    f=ob.matrix_world
    worldp=np.array([f@v.co for v in m.vertices])-np.array(ob['rest'])
    coords=worldp[:,[0,2,1]]
    src=m.attributes['PaintData'].data
    weights=np.array([a.vector for a in src])
    colors=np.array([z.color_srgb[:3] for z in m.color_attributes['Palette'].data])*255
    uv=np.empty((len(coords),2));n=np.zeros((len(coords),3))
    matrix=f.to_3x3().inverted_safe().transposed()
    idx=np.array([x.vertex_index for x in m.loops])
    uv[idx]=np.array([z.uv for z in m.uv_layers['Brush'].data])
    normal=np.array([matrix@c.vector for c in m.corner_normals])
    np.add.at(n,idx,normal[:,[0,2,1]])
    n=norm(n)
    if np.any(np.sum(n*n,axis=1)<.987):raise ValueError('Loose vertex in '+ob.name)
    faces=np.array([list(poly.vertices)[::-1] for poly in m.polygons],dtype='i')
    if faces.shape[1] not in (3,4):raise ValueError('Use triangles or quads in '+ob.name)
    ids=triangles(faces)
    delta=coords[ids[:,1:]]-coords[ids[:,:1]]
    areas=np.linalg.norm(np.cross(delta[:,0],delta[:,1]),axis=1)
    if np.any(areas<1e-12):raise ValueError('Degenerate triangle in '+ob.name)
    return addmesh(ob.name,coords,faces,colors,ob['finish'],key,st=uv,aux=weights[:,:2],n=n,weight=weights[:,2])
def inspect(save,verify=False):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False)
    meshes={}
    for obj in bpy.context.scene.objects:
        if obj.type=='MESH':meshes.setdefault(obj['specimen'],[]).append(obj)
    Form.OUT=ENV if not verify else PROOF/'Readback'
    Form.OUT.mkdir(exist_ok=True,parents=True)
    stats={}
    for key,objects in sorted(meshes.items()):
        data.clear()
        for source in sorted(objects,key=lambda x:(x['order'],x.name)):
            read_obj(source)
        report=Form.export(key,data)
        if verify:assert sha(Form.OUT/(key+'.meshbin'))==sha(ENV/(key+'.meshbin')),key
        stats[key]=report
    expected={name+str(lod) for name,_ in species for lod in (0,1,2)}
    if set(stats)!=expected:raise ValueError('Missing plant '+str(expected-set(stats)))
    if save:(HERE/'Counts.json').write_text(json.dumps(stats,indent=1))
    if verify:print('READBACK '+str(len(meshes))+' verified')
def render(name,pos,target,width,w,h,show):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU';scene.cycles.samples=5
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.view_settings.view_transform='Standard'
    scene.view_settings.exposure=-.314
    def new(n,obj,p):
        o=bpy.data.objects.new(n,obj);scene.collection.objects.link(o)
        o.location=p;return o
    def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
    if scene.camera is None:
        c=bpy.data.cameras.new('Measure');c.type='ORTHO';c.clip_start=.002
        scene.camera=new('Check',c,pos)
        sun=bpy.data.lights.new('Sky','SUN');sun.energy=2.38;sun.angle=.58
        aim(new('Left',sun,(-3,-2,6)),(0,0,0))
        fill=bpy.data.lights.new('Surface','SUN');fill.energy=1.12;fill.color=(.798,.906,1.)
        aim(new('Back',fill,(2,3,3)),(0,0,0))
        sky=bpy.data.worlds.new('Grey green');scene.world=sky;sky.color=(.208,.291,.249)
    c=scene.camera
    c.location=pos;c.data.ortho_scale=width;aim(c,target)
    for ob in scene.objects:
        if ob.type=='MESH':ob.hide_render=not show(ob['specimen'])
    scene.render.filepath=str(PROOF/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if '--build' in sys.argv:originals()
if '--build' in sys.argv or '--from-master' in sys.argv or '--verify' in sys.argv:
    inspect('--verify' not in sys.argv,'--verify' in sys.argv)
if '--render' in sys.argv:
    if not bpy.context.scene.objects:bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False)
    render('Nursery',(0,-3.27,1.527),(0,0,.19),3.617,1650,379,lambda key:key.endswith('0'))
    render('Petals',(-1.594,-.242,.741),(-1.478,-.013,.269),.185,683,577,lambda k:k=='Ivory0')
    render('Levels',(-.25,-2.7,6.31),(0,.65,.17),3.83,1320,851,lambda k:True)
