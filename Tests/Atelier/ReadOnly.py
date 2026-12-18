"""Describe existing Blender objects in front/side millimetres. No mesh builds or saves."""
from pathlib import Path
import bpy,numpy as np
here=Path(__file__).resolve().parents[2]
for who,H in [('Riko',1350),('Reg',1360)]:
    path=here/'Art'/who/(who+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    lines=[]
    meshes=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o['record' if who=='Riko' else 'serial'])
    for j,o in enumerate(meshes):
        a=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',a.ravel())
        coords=a[:,[0,2,1]]*[1000,-1000,-1000]+[0,H,0]
        lo=coords.min(axis=0);hi=coords.max(axis=0)
        key=o.data.shape_keys
        stations=o.get('knots',o.get('stations',[]))
        lines.append('%03d|%s|%s|%s|%d|%s|%s|%s'%(j,o.name,o.users_collection[0].name,list(stations)[:2],len(a),' '.join(str(round(x,1)) for x in [*lo,*hi]),' '.join(key.key_blocks.keys()) if key else '-',o['finish']))
    (here/'Proof/Atelier'/(who+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(who,len(meshes))