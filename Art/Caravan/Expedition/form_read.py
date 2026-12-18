from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/args[0]),load_ui=False,use_scripts=False)
seen=set()
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    g=ob.users_collection[0].name[:2]
    if int(g) not in (4,6,7,9,10):continue
    n=ob.name.split('.')[0]
    if n in seen and not g=='06':continue
    p=positions(ob);a=ob.data.color_attributes['Palette']
    co=np.empty((len(a.data),4),'f')
    a.data.foreach_get('color_srgb',co.ravel())
    t=p[np.argmin(p[:,2])]
    mat=ob.active_material
    m=' '.join(node.image.name for node in mat.node_tree.nodes if node.type=='TEX_IMAGE')
    print(g,str(ob.get('index')),n,'#',len(p),np.array(np.mean(co[:,:3],0)*255,int),'tip',t.round().astype(int),m)
    seen.add(n)
