"""Blender 4.5 background. Use -- --form Piercer Bear for grey workbench views.
Use -- --bake ... after the silhouette pass. --export uses an edited master.
"""
import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Carve import *
args=sys.argv[sys.argv.index('--')+1:]
grey='--form' in args
art='--bake' in args
def photo(cam,focus,span,view,p):
    from mathutils import Vector
    q=Vector((focus[0],-focus[2],focus[1]))
    a,b,c=view
    offset=Vector((a,-c,b)).normalized()*span*2
    cam.location=q+offset
    cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=span
    scene=bpy.context.scene
    scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=580
    scene.render.resolution_y=482
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    scene.render.filepath=str(p)
    scene.display.render_aa='8'
    sh=scene.display.shading
    sh.light='STUDIO'
    sh.color_type='SINGLE'
    sh.single_color=(.57,.57,.57)
    sh.show_cavity=True
    sh.cavity_type='BOTH'
    sh.curvature_ridge_factor=.52
    sh.curvature_valley_factor=.86
    scene.world.color=(.176,.211,.234)
    bpy.ops.render.render(write_still=True)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build(name,method,center,span):
    out=HOME/(name+'.blend')
    meta=HOME/(name+'.json')
    dest=HOME/'Cast'
    dest.mkdir(exist_ok=True)
    if '--export' in args:
        bpy.ops.wm.open_mainfile(filepath=str(out))
        root=[bpy.data.collections[name+' / '+suffix] for suffix in ['Near','Distant']]
    else:
        if out.exists() and art and (not meta.exists() or sha(out)!=json.loads(meta.read_text())['sha256']):
            raise RuntimeError('Newer hand edits found: '+out.name+'. Use --export.')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.world=bpy.data.worlds.new('Stone grey')
        root=[]
        for lod in range(1 if grey else 2):
            obj=Carve(name+' / '+('Distant' if lod else 'Near'),lod)
            method(obj)
            obj.finish()
            obj.root.hide_render=obj.root.hide_viewport=bool(lod)
            root.append(obj.root)
        if grey:
            d=BASE/'Proof/Wildlife/Clay';d.mkdir(parents=True,exist_ok=True)
            cam=bpy.data.objects.new('Compass',bpy.data.cameras.new('Compass'))
            bpy.context.scene.collection.objects.link(cam)
            for i,view in enumerate([(0,.119,1),(.75,.22,.94),(1,.13,0),(-.63,.35,-1)]):
                photo(cam,center,span,view,d/(name+str(i)+'.png'))
            return
        if not art:raise RuntimeError('use --bake, --form or --export')
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.overlay.show_overlays=False
                sp.shading.color_type='VERTEX'
                sp.region_3d.view_distance=span*1.28
                sp.region_3d.view_location=(center[0],-center[2],center[1])
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    with (dest/(name+'.wild')).open('wb') as f:
        f.write(b'RIM1')
        detail=[export(g,f) for g in root]
    meta.write_text(json.dumps(dict(sha256=sha(out),lod=detail,center=center,span=span),indent=2))
    print('FAUNA',name,detail)
for name in [x for x in args if not x.startswith('--')]:
    if name in ('Piercer','Bear'):
        import Copse
        build(name,*Copse.forms[name])
    elif name in ('Hammer','Ribbon','Mimic'):
        import Air
        build(name,*Air.forms[name])
    elif name in ('Demon','Hama'):
        import Brine
        build(name,*Brine.forms[name])
    else:raise KeyError(name)
