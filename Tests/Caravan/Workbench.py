"""Offscreen solid material check. No window, no saved scene modifications."""
from pathlib import Path
import bpy,sys
from math import radians
ROOT=Path(__file__).resolve().parents[2]
out=ROOT/'Proof/Caravan'
for name in ['Riko','Reg']:
    path=out/(name+'-draft.blend') if '--final' not in sys.argv else ROOT/'Art/Caravan'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=620
    scene.render.resolution_y=590
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.display.render_aa='8'
    shade=scene.display.shading
    shade.light='STUDIO'
    shade.color_type='TEXTURE'
    shade.studio_light=next(a.spaces.active.shading.studio_light for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    print('BLENDER',shade.studio_light)
    shade.show_specular_highlight=False
    shade.background_type='WORLD'
    if not scene.world:scene.world=bpy.data.worlds.new('Studio')
    scene.world.color=(.66,.668,.642)
    for ob in scene.objects:
        if ob.get('finish')==50:ob.hide_render=True
    camera=bpy.data.cameras.new('Check')
    camera.type='ORTHO';camera.ortho_scale=.383
    camera.clip_start=.01
    ob=bpy.data.objects.new('Check',camera)
    scene.collection.objects.link(ob)
    ob.location=(0,-1.2,.883 if name=='Reg' else .903)
    ob.rotation_euler=(radians(90),0,0)
    scene.camera=ob
    scene.render.filepath=str(out/(name+'-blender.png'))
    bpy.ops.render.render(write_still=True)
    print(name, [(i.name,len(i.packed_files)) for i in bpy.data.images if i.source!='VIEWER'])
