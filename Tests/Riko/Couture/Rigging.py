"""Painted weights, LOD sampling and armature export. Never read an external bind."""
from Kit import *
from mathutils import Vector
import hashlib
bones=[]
index={}
def link(label,parent,at,end):
    index[label]=len(bones)
    bones.append(dict(label=label,parent=-1 if not parent else index[parent],at=world(at),end=world(end)))
def chain():
    index.clear();bones.clear()
    link('Seat',None,(0,754,0),(0,684,-2))
    link('Waist','Seat',(0,684,-2),(0,493,-4))
    link('Ribs','Waist',(0,493,-4),(0,352,-4))
    link('Neck','Ribs',(0,352,-4),(0,316,-2))
    link('Head','Neck',(0,316,-2),(0,120,-4))
    link('Whistle','Ribs',(0,390,82),(0,454,91))
    link('Pouch','Seat',(-84,691,77),(-107,765,113))
    link('Keeper','Seat',(58,690,84),(68,814,107))
    link('Vent','Waist',(0,596,-77),(0,798,-108))
    for s in [-1,1]:
        def both(n,parent,a,b):
            def side(p):return [p[0]*s,p[1],p[2]]
            link(arm_side(s,n),parent if parent in index else arm_side(s,parent),side(a),side(b))
        both('Shoulder','Ribs',(48,364,-2),(101,396,-3)) #9
        both('Upper','Shoulder',(101,396,-3),(157,555,-16))
        both('Forearm','Upper',(157,555,-16),(201,715,15))
        both('Palm','Forearm',(201,715,15),(214,775,25))
        both('Fingers','Palm',(214,775,25),(199,835,32))
        both('Thumb','Palm',(185,735,45),(159,790,54))
        both('Thigh','Seat',(64,761,0),(76,975,9))
        both('Shin','Thigh',(76,975,9),(82,1249,0))
        both('Boot','Shin',(82,1249,0),(82,1320,77))
        both('Toe','Boot',(82,1320,77),(83,1333,137))
        both('Knee','Thigh',(76,975,9),(76,1008,12))
        both('Fold','Waist',(91,598,0),(147,794,4))
        both('Knot','Head',(90,309,-91),(111,401,-139))
        both('Braid','Knot',(111,401,-139),(127,541,-175))
        both('Flick','Braid',(127,541,-175),(126,676,-183))
        both('End','Flick',(126,676,-183),(93,803,-141))
    assert len(index)==41 and index['Head']==4
    return bones
def pack(w):
    ix=np.argsort(-w,axis=1,kind='stable')[:,:4]
    values=np.take_along_axis(w,ix,axis=1)
    values/=values.sum(1,keepdims=True)
    values=np.rint(values*255).astype('i')
    values[:,0]+=255-values.sum(1)
    assert values.min()>=0 and values.max()<=255
    return np.concatenate((ix,values),axis=1).astype('u1')
def weights(o):
    p=o['p']
    w=np.zeros((len(p),len(index)))
    x,y,z=p.T
    s=-1 if x.mean()<0 else 1
    tag=o['bind']
    side=tag.split('.')[0]
    def add(n,q=1.):
        target=n if n in index else arm_side(s,n)
        w[:,index[target]]+=q
    def chain_weights(names,changes):
        v=1.
        for n,a in zip(names,changes):
            add(n,v-a);v=a
        add(names[-1],v)
    def torso():
        chain_weights(['Ribs','Waist','Seat'],[soft(467.,630.,y),soft(620.,715.,y)])
        # A single clavicle blend drives front panel, back yoke, piping
        # and cap. The throat and the whistle cord stay clear of the lift.
        outer=soft(39.,95.,np.abs(x))*(1.-.42*soft(13.,67.,abs(z)))
        amount=.78*outer*soft(475.,379.,y)
        w[:,index['Ribs']]-=amount
        for sign in (-1,1):add(arm_side(sign,'Shoulder'),amount*(sign*x>0))
    if tag in ('Head','Belt','Pouch','Whistle','Keeper'):
        add('Seat' if tag=='Belt' else tag)
    elif tag=='Throat':
        chain_weights(['Ribs','Neck','Head'],[soft(365.,331.,y),soft(332.,295.,y)])
    elif tag=='Torso':
        torso()
    elif tag=='Jacket':
        # Three overlapping cloth controls above the hips. Both sides of
        # the vent ease into one rear bone. No cross-leg averaging.
        torso()
        blend=soft(602.,795.,y)
        motion=w.copy();w[:]=0.
        sideband=soft(-108.,-68.,z)*soft(14.,66.,abs(x))
        add('Vent',1.-sideband)
        for sign in [-1,1]:add(arm_side(sign,'Fold'),sideband*(sign*x>=0))
        w=motion*(1.-blend[:,None])+w*blend[:,None]
    elif side=='Sleeve':
        # Seam progress is a geodesic coordinate, not height. Every
        # thread, including the underarm and piping, has the same blend
        # as the adjacent loops; the cuff follows the upper arm rigidly.
        if 'sew' in o:
            torso()
            t=o['sew']
            axilla=soft(430.,467.,y)*soft(120.,108.,np.abs(x))
            v=soft(.004,.643-.19*axilla,t)
            w[:]*=(1.-v)[:,None]
            add('Upper',v)
        else:add('Upper')
    elif side=='Arm':
        a=(y-555.)+.201*(abs(x)-157.)+.071*(z+16.)
        v=soft(-36.,38.,a)
        add('Upper',1.-v);add('Forearm',v)
    elif side=='Forearm':
        t=soft(699.,731.,y)
        add('Forearm',1.-.54*t);add('Palm',.54*t)
    elif side=='Palm':
        t=soft(688.,736.,y)
        add('Forearm',1.-t);add('Palm',t)
    elif side=='Thumb':
        t=soft(729.,766.,y)
        add('Palm',1.-t);add('Thumb',t)
    elif side=='Fingers':
        t=soft(758.,782.,y)
        add('Palm',1.-t);add('Fingers',t)
    elif side=='Short':
        v=soft(735.,778.,y)*(.44+.56*soft(2.,42.,np.abs(x)))
        add('Seat',1.-v);add('Thigh',v)
    elif side=='Stocking':
        # The helper halfway between upper and lower leg rotations keeps
        # volume around the knee. The visible heel stays on the boot bone.
        v=soft(921.,986.,y);u=soft(965.,1026.,y)
        chain_weights(['Thigh','Knee','Shin'],[v,u])
    elif side=='Boot':
        chain_weights(['Shin','Boot','Toe'],[soft(1153.,1251.,y),.67*soft(77.,122.,z)*soft(1238.,1302.,y)])
    elif side=='Tail':
        chain_weights(['Head','Knot','Braid','Flick','End'],
            [soft(301.,351.,y),soft(368.,461.,y),soft(479.,604.,y),soft(611.,744.,y)])
    elif side in ('Thigh','Shin'):
        add(side)
    else:raise ValueError(tag)
    assert np.allclose(w.sum(1),1.,atol=1e-6) and w.min()>-1.e-6,(o['name'],w.min(),w.sum(1).min())
    return pack(w)
def draft(src):
    chain()
    for o in src:o['packed']=weights(o)
def armature():
    arm=bpy.data.armatures.new('Riko • field rig')
    obj=bpy.data.objects.new('Riko',arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True);obj.show_in_front=False;arm.display_type='OCTAHEDRAL'
    bpy.ops.object.mode_set(mode='EDIT')
    for b in bones:
        item=arm.edit_bones.new(b['label'])
        item.head=Vector(b['at'][[0,2,1]]);item.tail=Vector(b['end'][[0,2,1]])
        if b['parent']>=0:
            item.parent=arm.edit_bones[bones[b['parent']]['label']]
            item.use_connect=(item.head-item.parent.tail).length<.000001
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in bones:
        k=b['label']
        if '.' in k:arm.bones[k].color.palette='THEME04' if k.endswith('.R') else 'THEME03'
    return obj
def bind(o,obj,skeleton):
    packed=o['packed']
    for k in np.unique(packed[:,:4]):
        vals=np.sum((packed[:,:4]==k)*packed[:,4:],axis=1)
        if not np.any(vals):continue
        slot=obj.vertex_groups.new(name=bones[k]['label'])
        for weight in np.unique(vals):
            if weight>0:slot.add(np.flatnonzero(vals==weight).tolist(),float(weight)/255.,'REPLACE')
    mod=obj.modifiers.new('Riko','ARMATURE');mod.object=skeleton
    obj.parent=skeleton
    if 'channel' in o:
        obj.shape_key_add(name='Basis')
        key=obj.shape_key_add(name='Blink' if o['channel']==1 else 'SmileRest')
        key.data.foreach_set('co',np.ascontiguousarray(world(o['shape'])[:,[0,2,1]]).ravel())
        key.value=0. if o['channel']==1 else 1.
    if o['kind']==29:
        m=obj.data.materials[0]
        m.diffuse_color=(.63,.85,.89,.069)
        m.surface_render_method='BLENDED'
        m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.071
    if 'layout' in o:obj['knots']=[int(z) for z in o['layout']]
    obj['region']=o['bind'];obj['key']=o['name']
def signature(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check_master():
    path=HERE/'Riko.blend'
    prior=HERE/'Source.json'
    if path.exists() and (not prior.exists() or json.loads(prior.read_text(encoding='utf8'))['sha256']!=signature(path)):
        raise RuntimeError('Riko.blend contains artist changes. Use --from-master to preserve them.')
    return path
def make_master(src):
    path=check_master()
    draft(src)
    rig=armature()
    for j,o in enumerate(src):
        obj=F.source(o)
        obj['record']=j
        bind(o,obj,rig)
    for ws in bpy.data.screens:
        for area in ws.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.shading.color_type='VERTEX';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.overlay.show_overlays=False;sp.region_3d.view_distance=2.79
                sp.region_3d.view_location=(0,0,.68)
                sp.region_3d.view_rotation=(.707107,.707107,0.,0.)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    info=dict(sha256=signature(path),files={f.name:signature(f) for f in HERE.glob('*.py')})
    (HERE/'Source.json').write_text(json.dumps(info,indent=2),encoding='utf8')

def from_master():
    chain()
    path=HERE/'Riko.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    rig=bpy.data.objects['Riko']
    for b in bones:
        item=rig.data.bones[b['label']]
        b['at']=np.asarray(item.head_local)[[0,2,1]]
        b['end']=np.asarray(item.tail_local)[[0,2,1]]
        assert item.parent==(None if b['parent']<0 else rig.data.bones[bones[b['parent']]['label']])
    F.data.clear()
    def drawing(p):return p[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0.,1350.,0.]
    objects=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda q:q['record'])
    for obj in objects:
        assert any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers),obj.name
        if not np.allclose(np.asarray(obj.matrix_local),np.eye(4),atol=1e-6):
            raise ValueError('Apply transforms on '+obj.name)
        m=obj.data;n=len(m.vertices);nf=len(m.polygons);nl=len(m.loops)
        raw=np.empty((n,3),'f');m.vertices.foreach_get('co',raw.ravel())
        p=drawing(raw)
        order=np.empty(nl,'i');m.loops.foreach_get('vertex_index',order)
        f=order.reshape(nf,-1)[:,::-1].copy()
        assert f.shape[1] in [3,4] and np.unique(f).size==n
        rgb=np.empty((n,4),'f')
        m.color_attributes['Palette'].data.foreach_get('color_srgb',rgb.ravel())
        attr=np.empty((n,3),'f')
        m.attributes['PaintData'].data.foreach_get('vector',attr.ravel())
        rawUV=np.empty((nl,2),'f')
        m.uv_layers['Brush'].data.foreach_get('uv',rawUV.ravel())
        uv=np.zeros((n,2),'f');uv[order]=rawUV
        assert np.allclose(uv[order],rawUV,atol=1.e-6)
        w=np.zeros((n,len(bones)))
        slots={q.index:index[q.name] for q in obj.vertex_groups}
        for v in m.vertices:
            for a in v.groups:w[v.index,slots[a.group]]=a.weight
        assert np.allclose(w.sum(1),1.,atol=1e-4),obj.name
        mnormal=None
        if m.has_custom_normals:
            loops=np.empty((nl,3),'f')
            m.corner_normals.foreach_get('vector',loops.ravel())
            values=np.zeros((n,3),'f');values[order]=loops
            mnormal=norm(values[:,[0,2,1]]*[1.,-1.,-1.])
        o=patch(obj['key'],p,f,rgb[:,:3]*255.,obj['finish'],attr[:,2],obj.users_collection[0].name,uv=uv,n=mnormal,aux=attr[:,:2])
        o['packed']=pack(w);o['bind']=obj['region']
        if 'knots' in obj:
            h,l,loop,closed=obj['knots']
            if h*l==n:o['layout']=(h,l,bool(loop),bool(closed))
        if m.shape_keys:
            found=False
            for flag,key in [(1,'Blink'),(2,'SmileRest')]:
                if key not in m.shape_keys.key_blocks:continue
                raw=np.empty((n,3),'f')
                m.shape_keys.key_blocks[key].data.foreach_get('co',raw.ravel())
                add_shape(o,flag,drawing(raw))
                found=True
            assert found
    return list(F.data)