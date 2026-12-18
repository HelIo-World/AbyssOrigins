from Cut import *
import sys,os
def lightroom():
    scene=bpy.context.scene
    for o in list(scene.objects):
        if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
    def lamp(name,pos,energy,color,angle):
        light=bpy.data.lights.new(name,'SUN')
        light.energy=energy;light.angle=math.radians(angle);light.color=color
        ob=bpy.data.objects.new(name,light);scene.collection.objects.link(ob);ob.location=pos
        ob.rotation_euler=(Vector((0,0,.694))-ob.location).to_track_quat('-Z','Y').to_euler()
        ob.hide_set(True)
    lamp('North window',(-.47,-1.16,1.59),2.31,(1.,.933,.866),24)
    lamp('Softbox',(.81,-1.01,.88),.635,(.89,.931,1.),54)
    lamp('Silhouette',(.84,.76,1.30),2.7,(.979,.93,.779),16)
    if not scene.world:scene.world=bpy.data.worlds.new('Pebble')
    scene.world.use_nodes=True;t=scene.world.node_tree;t.nodes.clear()
    view=t.nodes.new('ShaderNodeLightPath')
    mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.412,.378,.368,1);mix.inputs[2].default_value=(*rgb('d4cdc4'),1)
    t.links.new(view.outputs['Is Camera Ray'],mix.inputs[0])
    env=t.nodes.new('ShaderNodeBackground');t.links.new(mix.outputs[0],env.inputs[0])
    t.links.new(env.outputs[0],t.nodes.new('ShaderNodeOutputWorld').inputs[0])
    camera=bpy.data.cameras.new('Study  /  orthographic');cobj=bpy.data.objects.new('Camera',camera)
    scene.collection.objects.link(cobj);scene.camera=cobj
    cobj.hide_set(True)
    camera.type='ORTHO';camera.clip_start=.01;camera.clip_end=8
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU';scene.cycles.transparent_max_bounces=36;scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1
    scene.cycles.use_denoising=True
    scene.cycles.samples=8;scene.cycles.use_adaptive_sampling=True
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0.
    scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
    
    return cobj
def inks(objs):

    shades={}
    def make(n):
        if n in shades:return shades[n]
        m=bpy.data.materials.new('Silhouette  /  '+n);shades[n]=m
        m.use_nodes=True;t=m.node_tree;t.nodes.clear()
        g=t.nodes.new('ShaderNodeNewGeometry');g.location=(-530,220)
        em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*rgb(n),1);em.location=(-350,-110)
        tx=t.nodes.new('ShaderNodeBsdfTransparent');tx.location=(-350,42)
        comb=t.nodes.new('ShaderNodeMixShader');out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(239,50)
        t.links.new(g.outputs['Backfacing'],comb.inputs[0])
        t.links.new(tx.outputs[0],comb.inputs[1]);t.links.new(em.outputs[0],comb.inputs[2])
        t.links.new(comb.outputs[0],out.inputs['Surface'])
        m.diffuse_color=(*rgb(n),1);m.use_backface_culling=True
        return m

    group=bpy.data.collections.new('94 • Ink')
    A.root.children.link(group)
    for o in objs:
        if o.type!='MESH':continue
        width=o.get('line',0)
        if width<=.005:continue
        m=o.active_material
        tone=o.get('outline') or dict(skin='a54e32',linen='593e31',iron='191620',brass='493224',enamel='281f28',hair='9e642d').get(m.get('surface',''),'422a25')
        shell=o.copy();shell.name='Outline  /  '+o.name
        shell.material_slots[0].link='OBJECT';shell.material_slots[0].material=make(tone)
        mod=shell.modifiers.new('Tapered ink','DISPLACE')
        mod.strength=width*.001;mod.mid_level=0.;mod.direction='NORMAL'
        shell.visible_shadow=False;shell.visible_diffuse=False;shell.visible_glossy=False
        group.objects.link(shell);shell.hide_set(True)
def apply_head():
    bpy.ops.wm.open_mainfile(filepath=str(root/'Proof/RikoStudy/Riko-Study.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    A.root=list(sc.collection.children)[0]
    A.root.name='Riko    /    Expedition'
    sc.name='Field journal  /  Riko'
    # Only replace two extended locks and the projecting wisp, keep the eyes,
    # brows and authored facial control points untouched.
    for o in list(A.root.all_objects):
        if o.name.startswith(('Outline','Light / fine','Temple / filament','Fine • out flick','Throat')):
            bpy.data.objects.remove(o,do_unlink=True)
    for o in list(A.root.all_objects):
        if o.type not in ('MESH','CURVE'):continue
        n=o.name
        g=int(o.users_collection[0].name[:2])
        o['layer']='hair' if n.startswith('Silk • long fall') else 'head'
        if o.type!='MESH':continue
        width={1:.508,4:.39,5:.45,6:.365,7:.32,8:.335,9:.45,10:.31}.get(g,0)
        if n.startswith(('Pith • seam','Panel','Strap • punch','Hinge','Keeper','Anchor • brass','Parting • crown')):width=0
        o['line']=width;o['outline']='a35034' if g<=5 else '9e642d' if g<=8 else '5a2e22'
        if 'Woven' in n:o['outline']='723527'
        if g==6 and n.startswith(('Fringe','Parting / root','Temple / split','Face / short','Part / flyaway','Curtain / silk')):
            p=positions(o);x,y,z=p.T
            side=np.sign(x.mean());a=smooth(956,891,z)
            if n.startswith('Fringe'):
                b=smooth(943,912,z)
                x-=side*(smooth(56,91,abs(x))*30 + 5)*b
                z-=b*(11+smooth(59,92,abs(x))*10);y+=4*b
            if n.startswith('Parting / root'):
                x-=side*(8*a);z-=a*10;y+=a*2
            if n.startswith('Temple / split'):
                x-=side*10*a;z-=13*a
            if n.startswith('Curtain / silk'):
                x-=side*5*a;z-=a*4
            if n.startswith('Face / short'):
                x+=side*3*a;z+=a*10
            if n.startswith('Part / flyaway'):
                x-=side*a*(9 if side==-1 else 6);z-=a*(-1 if side==-1 else 2)
            o.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel());o.data.update()
        if o['layer']=='hair':
            # Flow beside the coat rather than covering the front of the shoulders.
            for data in ([o.data.vertices]+[k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [o.data.vertices]):
                p=np.empty((len(data),3),'f');data.foreach_get('co',p.ravel())
                w=smooth(.793,.594,p[:,2]);p[:,0]*=1-.108*w
                p[:,1]-=w*.020
                p[:,2]+=.022*smooth(.68,.43,p[:,2])
                data.foreach_set('co',p.ravel())
            o.data.update()
    return sc

def angle(camera,az,h,scale,width,height,elev=0,roll=0,focus=(0,0)):
    scene=bpy.context.scene
    target=Vector((focus[0],-focus[1],h))
    a=radians(az);b=radians(elev)
    camera.location=target+2.7*Vector((-sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.rotation_euler.rotate_axis('Z',radians(roll))
    camera.data.ortho_scale=scale*max(1,width/height)
    scene.render.resolution_x=width;scene.render.resolution_y=height

def plate(camera,tag,angles,h=.526,span=1.133,w=385,height=781,samples=5,grey=False):
    scene=bpy.context.scene
    n=len(angles)
    angle(camera,0,h,span,n*w,height)
    scene.cycles.samples=samples
    spawned=[]
    for i,yaw in enumerate(angles):
        inst=bpy.data.objects.new('Frame',None);scene.collection.objects.link(inst)
        inst.instance_type='COLLECTION';inst.instance_collection=A.root
        inst.rotation_euler[2]=math.radians(yaw);inst.location.x=span*w/height*(i-(n-1)*.5)
        spawned.append(inst)
    scene.collection.children.unlink(A.root)
    if grey:
        clay=mat('Clay','d4cfc8',.08,0,.06)
        scene.view_layers[0].material_override=clay
        for c in A.root.children:
            if c.name.startswith(('94','11','12')):c.hide_render=True
    save_frame(tag)
    if grey:
        scene.view_layers[0].material_override=None
        for c in A.root.children:
            if c.name.startswith(('94','11','12')):c.hide_render=False
    scene.collection.children.link(A.root)
    for ob in spawned:bpy.data.objects.remove(ob,do_unlink=True)
def save_frame(name):
    bpy.context.scene.render.filepath=str(proof/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def hero(cam):
    angle(cam,-23,.528,1.132,892,1520,4.5,-1)
    bpy.context.scene.cycles.samples=16
def save_source(cam,name):
    scene=bpy.context.scene
    hero(cam)
    scene['model']=name
    scene['asset_version']='Expedition 01'
    scene['units']='metres'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    for t in list(bpy.data.texts):bpy.data.texts.remove(t)
    t=bpy.data.texts.new('工作说明 • Expedition')
    t.write(name+' | F12 为当前机位的角色渲染。主体分层网格，94 为渲染轮廓，默认隐藏于工作视口。衣物及装备使用 Palette 顶点色，可单独调整控制网格。详见同目录下的制作说明。')
    for ob in bpy.context.selected_objects:ob.select_set(False)
    scene.display.shading.color_type='VERTEX'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.light='STUDIO'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='VERTEX';sp.shading.show_specular_highlight=False
            sp.clip_start=.001;sp.overlay.show_overlays=False
            sp.region_3d.view_distance=1.905;sp.region_3d.view_location=(0,0,.532)
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
    scene.render.filepath='//'+name+'-full.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(proof/(name+'.blend')),compress=True)
def inspect_palm(cam,label):
    from Gauntlet import frame
    f,w,d,v=frame(1)
    local=lambda p:np.array(p)*[1.,-1.,1.]
    pivot=cold(f(0,0,32.))
    basis=Matrix([np.cross(local(d),local(v)),-local(d),-local(v)])
    scene=bpy.context.scene
    subset=bpy.data.collections.new('Hand detail')
    for ob in A.root.all_objects:
        if ob.get('layer') in ('forearm1','hand1'):subset.objects.link(ob)
    angle(cam,0,0,.154,1512,587)
    scene.cycles.samples=9
    scene.collection.children.unlink(A.root)
    work=[]
    for i,q in enumerate([0,67,180]):
        a=bpy.data.objects.new('Palm check',None);scene.collection.objects.link(a)
        a.instance_type='COLLECTION';a.instance_collection=subset
        a.matrix_world=Matrix.Translation(Vector(((i-1)*.132,0.,0.)))@Matrix.Rotation(radians(q),4,'Z')@basis.to_4x4()@Matrix.Translation(-Vector(pivot))
        work.append(a)
    save_frame(label+'Inside')
    for o in work:bpy.data.objects.remove(o,do_unlink=True)
    scene.collection.children.link(A.root)
    bpy.data.collections.remove(subset)
def run():
    opts=sys.argv[sys.argv.index('--')+1:]
    name=opts[0];args=opts[1:];label=name
    if 'label' in args:label=args[args.index('label')+1]
    if name=='Riko':
        scene=apply_head()
        import Field
        Field.make(args)
        import Play
        Play.make()
    else:
        import Goblin
        scene=Goblin.make(args)
    cam=lightroom()
    if 'bind' in args:
        import Armature
        Armature.make(name)
    inks(list(A.root.all_objects))
    bpy.context.view_layer.update()
    if 'save' in args:save_source(cam,name)
    if 'palm' in args:inspect_palm(cam,label)
    if 'quick' in args:plate(cam,label+'Fit',[0,-35,90,-150],w=376,height=825,samples=5)
    if 'body' in args:plate(cam,label+'Body',[0,-33,90,-135,180],.543,.51,481,594,6)
    if 'face' in args:plate(cam,label+'Face',[0,35,-90],.90,.352,568,562,8)
    if 'clay' in args:plate(cam,label+'Clay',[0,36,90,-150],w=344,height=746,samples=5,grey=True)
    if 'feet' in args:plate(cam,label+'Boots',[0,36,-74,-157],.218,.463,422,598,6)
    if 'hero' in args:hero(cam);save_frame(label+'Hero')
    if 'six' in args:
        plate(cam,label+'A',[0,-36,90],w=598,height=1210,samples=12)
        plate(cam,label+'B',[-90,143,180],w=598,height=1210,samples=12)
    if 'emote' in args:
        import Play
        for suffix,eye,mouth in [('Mid',.52,.42),('Smile',1,1)]:
            Play.pose(eye,mouth)
            plate(cam,label+suffix,[0,-30,70],.854,.198,504,413,6)
        Play.pose(0,0)
    if 'detail' in args:
        plate(cam,label+'Head',[0,29,-70],.90,.36,725,750,13)
        plate(cam,label+'Tools',[-8,40,-55],.547,.45,735,690,12)
        plate(cam,label+'Wear',[-18,69,-152],.225,.47,563,800,11)
