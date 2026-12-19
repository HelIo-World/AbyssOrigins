"""Build or inspect a single independently editable landmark. Run from Blender -b."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from Calyx import *
import hashlib, argparse
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DEST=PROJECT/'Assets'/'Moss'/'Goblet'/'Mesh'
PROOF=PROJECT/'Proof'/'Goblet'
Form.OUT=DEST
Form.D=ROOT

def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    Form.groups.clear(); Form.mats.clear(); data.clear()
def actor(name,low):
    data.clear()
    if name in ('Mistwing','Cinderwing'):
        import Pollinators
        Pollinators.make(name,low)
    elif name in ('Dewbell','Emberpod','Saltstar','Nightspray'):
        import Underbloom
        Underbloom.make(name,low)
    elif name in ('Basin','Fan','Bud','Shallow'):
        import GiantCups
        GiantCups.plant(name,low)
    elif name in ('Elder','Vault','Slate','Lichen','Coil','Spore','Spring'):
        import Swale
        Swale.make(name,low)
    elif name in ('Wave','Fossil','Support'):
        import Fluke
        Fluke.scene(name,low)
    elif name=='Hideout':
        import Nest
        Nest.make(low)
    elif name in ('Crystal','Spiral','Crooked','Chute','Tide'):
        import Strata
        Strata.landmark(name,low)
    else:
        import Sprigs
        Sprigs.scatter(name,low)
    return list(data)
def check(parts):
    bad=0;nn=0;sz=0
    for o in parts:
        p=space(o); f=triangles(o['f']);n=normalise(o)
        if not np.isfinite(np.concatenate((p,n,o['c'],o['uv'],o['aux']),axis=1)).all():raise ValueError(o['name']+' NaN')
        if np.any(np.abs(o['uv'])>60000):raise ValueError(o['name']+' texture extent')
        if np.min(magnitude(n))<.78:raise ValueError(o['name']+' normal')
        s=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
        a=magnitude(s)
        k=int(np.count_nonzero(a<1.e-14))
        if k>0:print('SMALL',o['name'],k)
        bad+=k;sz+=len(f);nn+=len(p)
    if bad>0:raise ValueError(f'{bad}/{sz} zero area triangles')
    print('CHECK',len(parts),nn,'points',sz,'triangles')
    return nn,sz

def contacts(parts,dist,steps=8):
    if steps<1:return
    import Bake
    sel=[o for o in parts if o['kind'] not in (FALL,POND,LIGHT,CANDLE)]
    # Bake.measure uses a 0.3 mm contact offset internally. Convert the
    # entire query together, otherwise the two ramps invert for small props.
    p=np.vstack([space(o) for o in sel])*1000.
    n=np.vstack([normalise(o)*flipYZ for o in sel])
    start=np.cumsum([0]+[len(o['p']) for o in sel])
    f=np.vstack([triangles(o['f'])+k for k,o in zip(start,sel)])
    # A little geometric contact only. The large scale appearance responds to the zone light.
    tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    levels=Bake.diffuse(f,Bake.measure(p,n,tree,steps,dist*250.,dist*1000.,max(.8,dist*2.1)),2)
    if np.any(levels[:,0]+1e-6<levels[:,1]):
        raise ValueError('Distance visibility must fall monotonically')
    for i,o in enumerate(sel):
        o['aux']=np.clip(levels[start[i]:start[i+1]],0.,1.)
    print('AO',len(p),steps,round(dist,2),flush=True)

def store(name,parts,save):
    for o in parts:
        ob=source(o)
        if o['kind']==FABRIC and o['ink']==-3.:
            ob.shape_key_add(name='Doorway open')
            drape=ob.shape_key_add(name='Curtain rest')
            arr=space(o)[:,[0,2,1]]
            arr[:,0]+=o['uv'][:,0]
            drape.data.foreach_set('co',arr.astype('f').ravel())
    for k,mat in Form.mats.items():
        mat.name=MAT_NAMES[k-SHELL]
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value={WOOD:.61,ICE:.31,QUARTZ:.44,POND:.32,FALL:.41,ENAMEL:.36,BRONZE:.45,GLASS:.32}.get(k,.84)
        attr=next(n for n in tree.nodes if n.type=='VERTEX_COLOR')
        if k in (LIGHT,CANDLE,FALL,POND,ICE,FLOWER,LEAF,GLASS):
            tree.links.new(attr.outputs['Color'],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value={LIGHT:.75,CANDLE:2.1,FALL:.24,POND:.15,ICE:.11,FLOWER:.064,LEAF:.055,GLASS:.075}[k]
        if k==BRONZE:bs.inputs['Metallic'].default_value=.33
        if k==ICE and name=='Support':bs.inputs['Roughness'].default_value=.677
        if k in (MOSS,ROCK) or (k==ICE and name=='Support') or (k==BARK and name in ('Elder','Vault','Spring','Lichen')):
            # Preview for the engine's local-space gouache breakup. Source
            # swatches remain independent from these procedural bristles.
            noise=tree.nodes.new('ShaderNodeTexNoise')
            world=tree.nodes.new('ShaderNodeTexCoord')
            if k==BARK or k==ICE:
                stretch=tree.nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY'
                stretch.inputs[1].default_value=(1.11,.871,.38)
                tree.links.new(world.outputs['Object'],stretch.inputs[0])
                tree.links.new(stretch.outputs[0],noise.inputs['Vector'])
            else:tree.links.new(world.outputs['Object'],noise.inputs['Vector'])
            noise.inputs['Scale'].default_value={ICE:4.361,BARK:5.28,MOSS:11.,ROCK:2.56}[k]
            noise.inputs['Detail'].default_value=4.
            noise.inputs['Roughness'].default_value=.76
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].position=.272
            ramp.color_ramp.elements[0].color=(.307,.382,.309,1.)
            ramp.color_ramp.elements[1].position=.739
            ramp.color_ramp.elements[1].color=(1.863,1.617,1.364,1.)
            if k==ICE:
                ramp.color_ramp.elements[0].color=(.319,.433,.553,1.)
                ramp.color_ramp.elements[1].color=(1.711,1.717,1.727,1.)
            mixNode=tree.nodes.new('ShaderNodeMixRGB')
            mixNode.blend_type='MULTIPLY';mixNode.inputs[0].default_value=1.
            tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
            tree.links.new(attr.outputs['Color'],mixNode.inputs[1])
            tree.links.new(ramp.outputs['Color'],mixNode.inputs[2])
            tree.links.new(mixNode.outputs[0],bs.inputs['Base Color'])
            bump=tree.nodes.new('ShaderNodeBump')
            tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            bump.inputs['Strength'].default_value=.61 if k==MOSS else .476
            bump.inputs['Distance'].default_value=.072 if k==MOSS else .146
            tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
        if k==FALL:
            bump=tree.nodes.new('ShaderNodeBump')
            noise=tree.nodes.new('ShaderNodeTexNoise')
            chain=tree.nodes.new('ShaderNodeVectorMath');chain.operation='MULTIPLY'
            chain.inputs[1].default_value=(1.5,2.,.11)
            world=tree.nodes.new('ShaderNodeTexCoord')
            tree.links.new(world.outputs['Object'],chain.inputs[0])
            tree.links.new(chain.outputs[0],noise.inputs[0])
            tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            bump.inputs['Strength'].default_value=.34
            tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if not save:return
    pts=np.concatenate([space(o) for o in parts]);low=pts.min(0);high=pts.max(0)
    for ws in bpy.data.screens:
        for area in ws.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active
            view.shading.light='STUDIO';view.shading.color_type='VERTEX'
            view.shading.show_cavity=True;view.shading.cavity_type='WORLD'
            view.overlay.show_overlays=False
            view.region_3d.view_distance=max(high-low)*1.7
            view.region_3d.view_location=((low+high)*.5)[[0,2,1]]
            view.region_3d.view_rotation=(.802,.532,.142,.211)
            view.clip_end=600.
    scene=bpy.context.scene
    scene['Source']='Art/Goblet/Workshop.py'
    scene['Units']='metre'
    scene['Landmark']=name
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(name+'.blend')),compress=True)
    
def xyz(p):return Vector((p[0],p[2],p[1]))
def point_at(o,target):o.rotation_euler=(xyz(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,kind,position,power,colour,size,target=None):
    light=bpy.data.lights.new(name,kind);light.color=colour;light.energy=power
    if kind=='SUN':light.angle=size
    if kind=='AREA':light.shape='DISK';light.size=size
    if kind=='POINT':light.shadow_soft_size=size
    ob=bpy.data.objects.new(name,light)
    bpy.context.scene.collection.objects.link(ob)
    ob.location=xyz(position)
    if target is not None:point_at(ob,target)
    return ob

# Camera, focus, horizontal FOV (degrees).
VIEWS={
 'Wave':[((5.238,6.522,-29.81),(-.511,6.977,.116),54),((-6.33,1.42,-10.1),(-2.15,5.13,1.18),69),((17.,7.96,-17.),(1.,6.,.6),66),((8.,15.,18.),(.67,7.,1.),71)],
 'Fossil':[((6.62,5.618,-24.),(.0,4.728,-.311),51),((-5.438,1.42,-8.34),(-2.641,3.148,-1.),64),((8.,4.11,-12.),(2.859,5.228,.7),63),((-2.,12.13,13.),(-.08,4.,1.),68)],
 'Support':[((8.473,6.38,-34.91),(.0,10.819,.0),58),((3.911,2.34,-8.5),(.784,8.335,.0),73),((-16.,9.,-14.),(.373,14.69,.0),67),((17.38,28.427,16.132),(.046,19.396,.316),62)],
 'Elder':[((7.781,8.162,-28.3),(.13,9.04,0),55),((-3.33,1.4,-7.3),(-.4,3.,0),69),((8.1,4.18,8.),(.31,5.28,0.),74)],
 'Vault':[((1.53,3.437,-20.22),(.0,5.38,.0),59),((-1.322,1.3,-6.2),(.911,4.73,.1),74),((7.02,2.657,16.),(.5,4.79,.0),63)],
 'Coil':[((1.81,1.81,-4.91),(.0,1.489,.0),53),((-2.64,2.33,-1.96),(.0,1.922,.0),65)],
 'Spore':[((.71,1.57,-3.91),(.0,1.072,.0),54),((-1.71,.49,2.27),(.0,1.267,.0),72)],
 'Slate':[((3.21,1.87,-6.43),(.0,1.572,.0),56),((-2.31,1.39,-4.773),(.04,1.029,.0),66)],
 'Lichen':[((2.935,2.027,-6.05),(.0,1.167,.0),54),((-2.428,1.29,-3.777),(.19,1.138,.2),68)],
 'Spring':[((.1,3.717,-11.81),(.0,1.693,.0),61),((.389,1.34,-3.924),(.0,1.344,2.819),77),((-4.71,10.234,-6.817),(.0,.24,.03),65)],

 'Basin':[((17,10,-27),(0,-4.,0),51),((22,-5,-27),(0,-8,0),48),((9,2,-11),(0,-.1,1),66),((19,-12,47),(0,-18,0),54),((3.812,1.251,-8.581),(7.19,.591,-7.27),67)],
 'Shallow':[((18,16,23),(0,-2.2,0),50),((.5,1.5,-9),(-3,.14,2),68)],
 'Fan':[((14,4,-13),(0,-2.4,0),53),((14,-7,22),(0,-9,0),58)],
 'Bud':[((4.,2.8,-7),(0,-1,0),56),((9,-5.,12),(0,-5.,0),52)],
 'Hideout':[((-.92,.88,-21.6),(1.87,2.02,3.71),41),((.05,1.31,.526),(.26,1.38,6.89),79),((.082,1.32,4.71),(.057,1.31,.51),78),((-.351,1.131,3.607),(-3.58,1.271,3.619),94),((.788,1.403,3.532),(4.75,1.054,3.59),96),((19.,5.11,-9.78),(1.67,2.01,3.63),51),((-11.,10.,18.),(.5,1.9,4.04),61),((.43,1.31,4.92),(-.173,1.12,7.67),87),((-.01,-2.846,-12.7),(.63,1.66,3.6),59)],
 'Crooked':[((16,10,-29),(0,10.5,0),56),((-12,1.,9),(0,5,0),56),((-6,2.3,-16),(0,8,0),67)],
 'Chute':[((11,6,-24),(0,7.6,0),54),((.3,1.7,-7.5),(0,4,0),58)],
 'Spiral':[((10.,7,-29),(0,9.7,0),51),((5.7,1.,-3.4),(0,4.,0),59)],
 'Crystal':[((4.5,4.2,-8.5),(0,2.52,0),55),((-.7,1.37,-3.66),(.17,1.55,-.5),68)],
 'Tide':[((9,3.7,-17),(0,4.2,0),53),((-5,1.25,-6),(0,3.5,0),56)],
 'Fortitude':[((.75,.5,-1.34),(0,.23,0),54),((.07,.535,-.46),(.07,.32,-.08),59)],
 'Marker':[((.622,.616,-1.78),(.0,.548,.0),52),((-.28,1.418,-.524),(.0,.88,.01),58)],
 'Resting':[((.88,1.238,-4.04),(.0,1.08,.0),53),((2.97,1.515,-2.72),(.0,.817,.01),59)],
 'Fern':[((1.75,1.32,-2.27),(0,.62,0),54),((.06,1.2,-1.),(-.09,.79,-.08),59)],
 'Glow':[((.99,.66,-1.22),(0,.35,0),54),((-.39,.28,-.68),(0,.29,0),58)]
}
def capture(name,arg):
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=arg.samples;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=1;scene.cycles.sample_clamp_indirect=5.
    scene.render.resolution_x=arg.res;scene.render.resolution_y=round(arg.res*.84)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Khronos PBR Neutral'
    w=bpy.data.worlds.new('Soft sky');w.use_nodes=True
    bg=w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.39,.68,.72,1.)
    bg.inputs['Strength'].default_value=.66
    scene.world=w
    lamp('Day','SUN',(-12,20,-10),2.1,(1.,.917,.754),.28,(0,0,0))
    lamp('Rim','SUN',(4,3,5),1.31,(.52,.83,1.),.32,(0,0,0))
    if name=='Hideout':
        lamp('Atrium','POINT',(.07,2.65,3.77),152,(.896,1.,.862),1.27)
        lamp('Light on the reed','POINT',(-2.695,.294,3.015),9.1,(.417,.941,.678),.342)
        lamp('Window','AREA',(-.53,2.21,7.14),55,(1.,.872,.54),2.14,(.67,.17,4.36))
        lamp('Kitchen','POINT',(2.99,1.87,3.47),38,(1.,.78,.463),.52)
        lamp('Entrance','AREA',(.05,1.81,-1.491),39,(.631,.891,1.),1.95,(.04,.7,3.41))
    if name in ('Glow','Crystal'):
        bg.inputs['Strength'].default_value=.32
        scene.objects['Day'].data.energy=.81
    cam=bpy.data.objects.new('Survey',bpy.data.cameras.new('Survey'));scene.collection.objects.link(cam);scene.camera=cam
    cam.data.clip_start=.015
    cam.data.clip_end=600
    V=VIEWS.get(name,VIEWS['Fern'])
    indices=range(len(V)) if arg.view=='all' else map(int,arg.view.split(','))
    for idx in indices:
        a,b,fov=V[idx]
        for obj in bpy.context.scene.objects:
            if obj.type=='MESH' and obj.data.shape_keys:
                obj.data.shape_keys.key_blocks['Curtain rest'].value=0. if a[2]>-.71 else 1.
        cam.location=xyz(a);point_at(cam,b);cam.data.angle=radians(fov)
        scene.render.filepath=str(PROOF/(arg.tag+name+'_'+str(idx)+'.png'))
        bpy.ops.render.render(write_still=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('names',nargs='+')
    p.add_argument('--view',default='')
    p.add_argument('--tag',default='')
    p.add_argument('--res',type=int,default=780)
    p.add_argument('--samples',type=int,default=5)
    p.add_argument('--ao',type=int,default=8)
    p.add_argument('--final',action='store_true')
    p.add_argument('--refresh-low',action='store_true')
    p.add_argument('--far',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for name in args.names:
        t=time.time();setup()
        path=ROOT/(name+'.blend')
        stamp=ROOT/(name+'.json')
        if args.refresh_low and (args.final or not path.exists() or not (DEST/(name+'.meshbin')).exists()):
            raise ValueError('Refreshing distant level requires an existing master and near mesh')
        if (args.final or args.refresh_low) and path.exists():
            if not stamp.exists() or json.loads(stamp.read_text('utf-8'))['sha256']!=hash_file(path):
                raise RuntimeError('Master edited since last build, preserve changes to '+str(path))
        full=actor(name,False);counts=check(full)
        low=actor(name,True);check(low)
        if args.final or args.refresh_low:
            dist={'Wave':1.317,'Fossil':.892,'Support':1.13,'Hideout':.29,'Basin':1.75,'Shallow':1.35,'Bud':.5,'Fan':1.,'Chute':.94,
                'Elder':1.04,'Vault':.87,'Spring':.56,'Slate':.475,'Lichen':.437,'Spore':.33,
                'Coil':.29,'Crooked':1.27,'Tide':1.,'Crystal':.53,'Spiral':.73}.get(name,.21)
            if args.final:
                contacts(full,dist,args.ao)
                meta=dict(full=export(name,full),contacts=dict(units='mm',radiusM=dist,steps=args.ao))
            else:
                meta=json.loads(stamp.read_text('utf-8'))
                src=meta['full']
                xyz=np.vstack([space(e) for e in full])
                if (counts!=(src['vertices'],src['triangles']) or len(full)!=src['pieces']
                        or not np.allclose(xyz.min(axis=0),src['low'],atol=1.e-5)
                        or not np.allclose(xyz.max(axis=0),src['high'],atol=1.e-5)):
                    raise RuntimeError('Geometry changed. Review the master first')
            contacts(low,dist,max(3,args.ao//2))
            meta['low']=export(name+'Far',low)
        if args.view or args.final:
            store(name,full if args.final or not args.far else low,args.final)
        if args.final or args.refresh_low:
            meta['sha256']=hash_file(path)
            stamp.write_text(json.dumps(meta,indent=2)+'\n','utf8')
        if args.view:
            if args.final and args.far:raise ValueError('Use --far with drafts only')
            capture(name,args)
        print('LANDMARK',name,'done',round(time.time()-t,2),flush=True)
if __name__=="__main__":main()
