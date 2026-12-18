"""Blender 4.5 -b -t 3 -P Art/LayerSky/SkyBench.py -- Acid --capture 0 1
Build the three local formations. Fail before writing if an artist has updated
a saved source after the most recent scripted generation.
"""
from pathlib import Path
import argparse,sys,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Concretions import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def close_caps(parts):
    # Angular seals close sheet ends without shrinking any original contours.
    # Fluids with an outlet at the top remain open at that end.
    crowns=('Weathered fragment','Jointed pinnacle','Blue quartz seam','Cleavage crystal',
            'A tuft of sourgrass','Tilted lip','Supply throat','Fracture face',
            'Curved fault','Hanging condensate','Crown of foam','Gathered limestone',
            'Amber vent bed','Upper lahar')
    for o in list(parts):
        water=o['kind'] in (POOL,SPRING)
        if not water and o['name'] not in crowns:continue
        f=o['f'];w=abs(f[1,0]-f[0,0])
        if w!=1:continue
        width=int(max(f[0])-1)
        if width<3 or len(o['p'])%width:continue
        at=slice(0,width) if water else slice(-width,None)
        rim=o['p'][at]
        q=np.arange(width)
        f0=np.stack([q,(q+1)%width,q*0+width],1)
        xyz=np.vstack([rim,rim.mean(axis=0)])
        def end(key):
            x=o[key][at]
            return np.vstack([x,x.mean(axis=0)])
        p=world(xyz)
        a=magnitude(np.cross(p[f0[:,1]]-p[f0[:,0]],p[f0[:,2]]-p[f0[:,0]]))
        if np.min(a)<1.e-10:continue
        patch('Crown cut',xyz,f0,end('c'),o['kind'],o['ink'],o['group'],uv=end('uv'),aux=end('aux'))
def verify(parts):
    counts=0
    for o in parts:
        p=space(o);f=triangles(o['f']);n=normalise(o)
        if not np.isfinite(np.column_stack((p,n,o['c'],o['uv'],o['aux']))).all():raise ValueError(o['name'])
        assert np.all(magnitude(n)>.984),o['name']
        assert np.all(magnitude(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]))>1e-10),o['name']
        counts+=len(f)
    return counts
def figures(parts,count):
    selection=[o for o in parts if o['kind'] not in WATER]
    if not count or not selection:return
    p=np.vstack([o['p'] for o in selection])
    n=np.vstack([normalise(o) for o in selection])
    starts=np.cumsum([0]+[len(o['p']) for o in selection])
    f=np.vstack([triangles(o['f'])+k for k,o in zip(starts,selection)])
    occ=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    ao=Bake.diffuse(f,Bake.measure(p,n,occ,count,488,2600,7.81),2)
    for i,o in enumerate(selection):
        o['aux']=np.clip(ao[starts[i]:starts[i+1]],0,1)
def cleavage(parts):
    # Keep bent shelves soft and introduce a crisp secondary reflection only
    # where weathered slate, crystals or oblique plates meet.
    for o in parts:
        w={SLATE:.327,MARL:.333,CRUST:.111,OXIDE:.38,QUARTZ:.716}.get(o['kind'],0.)
        if w<=0. or o['f'].shape[1]!=4:continue
        if o['name'] in ('Cresset bowl','Exhalation throat','Warm brim'):continue
        if o.get('cleave'):w=.703
        p=o['p'];f=o['f'];n=normalise(o)
        normal=norm(np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]]))
        normals=norm(n[f]*(1.-w)+normal[:,None]*w)
        o['cut']=normals

def perCorner(parts):
    for o in parts:
        if 'cut' not in o:continue
        f=o['f'];normals=o['cut']
        for k in ('p','c','uv','aux'):o[k]=o[k][f.ravel()]
        o['f']=np.arange(f.size,dtype='i').reshape(f.shape)
        o['n']=normals.reshape(-1,3)
def save(name,parts):
    for o in parts:
        ob=source(o)
        if 'cut' in o:
            v=o['cut'][:,::-1].reshape(-1,3)*[1.,-1.,-1.]
            ob.data.normals_split_custom_set(v[:,[0,2,1]].tolist())
    for k,mat in Form.mats.items():
        mat.name=TITLES[k-SLATE]
        node=mat.node_tree.nodes.get('Principled BSDF')
        pigment=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
        if k in WATER+(LIME,QUARTZ):
            mat.node_tree.links.new(pigment.outputs['Color'],node.inputs['Emission Color'])
            node.inputs['Emission Strength'].default_value=.51 if k==CHUTE else .213
            node.inputs['Roughness'].default_value=.38
        elif k in (SLATE,MARL,CRUST,OXIDE):
            n=mat.node_tree.nodes;l=mat.node_tree.links
            coords=n.new('ShaderNodeTexCoord')
            veil=n.new('ShaderNodeTexNoise')
            veil.inputs['Scale'].default_value=.931
            veil.inputs['Detail'].default_value=4.15
            l.new(coords.outputs['Object'],veil.inputs['Vector'])
            brush=n.new('ShaderNodeMixRGB')
            brush.blend_type='MULTIPLY';brush.inputs[0].default_value=.821
            hue=n.new('ShaderNodeValToRGB')
            hue.color_ramp.elements[0].position=.242;hue.color_ramp.elements[0].color=(.39,.43,.43,1)
            hue.color_ramp.elements[1].position=.647;hue.color_ramp.elements[1].color=(1.197,1.163,1.112,1)
            brush.location=(-294,327);hue.location=(-621,-392)
            l.new(veil.outputs['Fac'],hue.inputs[0]);l.new(hue.outputs[0],brush.inputs[2])
            l.new(pigment.outputs[0],brush.inputs[1]);l.new(brush.outputs[0],node.inputs['Base Color'])
            bump=n.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value=.215
            bump.inputs['Distance'].default_value=.137
            l.new(veil.outputs['Fac'],bump.inputs['Height'])
            l.new(bump.outputs['Normal'],node.inputs['Normal'])
            coords.location=(-910,-81);veil.location=(-679,-71);bump.location=(-384,-63)
    points=np.vstack([space(o) for o in parts])
    centre=.5*(points.min(0)+points.max(0))
    for window in bpy.data.screens:
        for region in window.areas:
            if region.type=='VIEW_3D':
                a=region.spaces.active
                a.shading.color_type='VERTEX'
                a.shading.show_cavity=True;a.shading.cavity_type='WORLD'
                a.overlay.show_overlays=False
                a.region_3d.view_location=centre[[0,2,1]]
                a.region_3d.view_distance=max(np.ptp(points,axis=0))*1.31
                a.region_3d.view_rotation=(.772,.621,.094,.112)
    bpy.ops.wm.save_as_mainfile(filepath=str(HOME/(name+'.blend')),compress=True)
def Y(p):return Vector((p[0],p[2],p[1]))
def toward(obj,pt):obj.rotation_euler=(Y(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def capture(name,indices,options):
    if not indices:return
    module=importlib.import_module(name)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.cycles.samples=options.samples;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=1
    scene.world=bpy.data.worlds.new('Subterranean skylight')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.271,.431,.494,1.)
    for p,energy,color_ in [((-13,21,-12),2.43,(1.,.893,.722)),((14,9,11),1.47,(.54,.867,.996))]:
        lamp=bpy.data.lights.new('Opening','SUN');lamp.energy=energy;lamp.color=color_;lamp.angle=.286
        obj=bpy.data.objects.new('Key',lamp);scene.collection.objects.link(obj);obj.location=Y(p)
        toward(obj,(0,0,0))
    eye=bpy.data.cameras.new('View')
    camera=bpy.data.objects.new('Camera',eye);scene.collection.objects.link(camera);scene.camera=camera
    for idx in indices:
        pos,aim,fov,ratio=module.ANGLES[idx]
        camera.location=Y(pos);toward(camera,aim)
        eye.lens=18./tan(radians(fov)*.5)
        scene.render.resolution_x=round(options.res*min(ratio,1.))
        scene.render.resolution_y=round(options.res/max(ratio,1.))
        scene.render.filepath=str(PROOF/(name+'-'+options.passname+'-'+str(idx)+'.png'))
        bpy.ops.render.render(write_still=True)
def study(name,options):
    module=importlib.import_module(name)
    track=HOME/(name+'.json');master=HOME/(name+'.blend')
    if master.exists() and (not track.is_file() or sha(master)!=json.loads(track.read_text('utf-8'))['master']):
        raise RuntimeError(str(master)+' differs from its generation record; preserve artist edits')
    prior=json.loads(track.read_text('utf-8')) if options.far_only else {}
    if options.far_only and (not master.exists() or options.capture):
        raise RuntimeError('Far-only is a verification and reduction pass. No photos or new masters.')
    record={}
    for low in (False,True) if options.far_only else (True,False):
        freeze=options.far_only and not low
        reset()
        module.make(low)
        close_caps(data)
        count=verify(data)
        if not freeze:figures(data,max(options.ao//2,1) if low else options.ao)
        cleavage(data)
        if not low and not freeze:save(name,data)
        perCorner(data)
        slot=name+('Far' if low else '')
        stage=HOME/'cache'
        stage.mkdir(parents=True,exist_ok=True)
        Form.OUT=stage
        record[slot]=export(slot,data)
        temp=stage/(slot+'.meshbin')
        output=ART/temp.name
        if freeze:
            if sha(output)!=prior[slot]['sha']:raise RuntimeError('Live close mesh was edited')
            # Verify every position, split normal, colour, paint control and
            # index. The last four bytes of each vertex hold geometric AO.
            n=record[slot]['vertices']
            old=output.read_bytes();new=temp.read_bytes()
            at=16+40*n
            def vertex_block(b):
                return np.frombuffer(b,'u1',n*40,16).reshape(n,40)[:,:36]
            if old[:16]!=new[:16] or old[at:]!=new[at:] or not np.array_equal(vertex_block(old),vertex_block(new)):
                raise RuntimeError('Close mesh would change. Refusing a distance-only update.')
            record[slot]=prior[slot]
            temp.unlink()
            continue
        record[slot]['sha']=sha(temp)
        if not output.exists() or sha(temp)!=sha(output):temp.replace(output)
    if hasattr(module,'NOZZLES'):
        record['nozzles']=[dict(x=x,y=y,z=z,width=w,depth=d,phase=phase) for x,y,z,w,d,phase in module.NOZZLES]
    record['master']=sha(master)
    record['producers']={p.name:sha(p) for p in [HOME/(name+'.py'),HOME/'Concretions.py',Path(__file__)]}
    track.write_text(json.dumps(record,indent=2),encoding='utf8')
    capture(name,options.capture,options)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='+',choices=('Acid','Nimbus','Fumarole'))
    parser.add_argument('--res',type=int,default=741)
    parser.add_argument('--samples',type=int,default=3)
    parser.add_argument('--ao',type=int,default=8)
    parser.add_argument('--far-only',action='store_true')
    parser.add_argument('--capture',type=int,nargs='*',default=[])
    parser.add_argument('--passname',type=str,default='study')
    options=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    ART.mkdir(exist_ok=True,parents=True)
    for model in options.names:study(model,options)
if __name__=='__main__':main()
