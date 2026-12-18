import sys,bpy
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parents[3]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(r/args[0]),load_ui=False,use_scripts=False)
bpy.context.view_layer.update()
gs=bpy.context.evaluated_depsgraph_get()
seen={}
for ob in bpy.context.scene.objects:
 if ob.type not in ('CURVE','MESH') or ob.name.startswith('Outline'): continue
 oo=ob.evaluated_get(gs)
 a=np.array([tuple(oo.matrix_world @ __import__('mathutils').Vector(p)) for p in oo.bound_box])*[1000,-1000,1000]
 n=ob.name.split('.')[0];c=ob.users_collection[0].name
 if len(args)>1 and not c[:2] in args[1:]:continue
 key=(c,n,ob.active_material.name if ob.active_material else None)
 if not key in seen:seen[key]=[[],0]
 seen[key][0].extend(a);seen[key][1]+=1
for (c,n,m),(pts,t) in sorted(seen.items()):print(c[:2],n,m,t,np.round(np.min(pts,axis=0),1),np.round(np.max(pts,axis=0),1))