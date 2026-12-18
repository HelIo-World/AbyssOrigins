from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/args[0]),load_ui=False,use_scripts=False)
A.root=list(bpy.context.scene.collection.children)[0]
bpy.context.view_layer.update()
gs=bpy.context.evaluated_depsgraph_get()
from collections import Counter
seen=set();cost=Counter()
for ob in A.root.all_objects:
    if ob.type!='MESH' or ob.name.startswith('Outline'):continue
    m=ob.active_material;o=ob.evaluated_get(gs);me=o.data
    me.calc_loop_triangles()
    k=(ob.users_collection[0].name[:2],m.name,ob.get('finish'))
    cost[(k[0],m.name)]+=len(me.loop_triangles)
    if k in seen or int(k[0])>=20:continue
    seen.add(k)
    def vec(v):return np.round(v[:3],3)
    p=me.color_attributes.get('Palette')
    v=vec(p.data[0].color) if p else vec(m.diffuse_color)
    ramps=[vec(n.color_ramp.elements[-1].color) for n in m.node_tree.nodes if n.type=='VALTORGB']
    print('mat',k[0],m.name[:24],k[2],ob.name[:20],'|',me.uv_layers.keys(),'*' if p else '-',v,*ramps)
print('total',sum(cost.values()),cost.most_common(16))
import Play
Play.pose(1.,1.)
# sample rays with the smiling expression
for gg in A.root.children:
    if gg.name.startswith('94'):gg.hide_viewport=True
bpy.context.view_layer.update()
gs=bpy.context.evaluated_depsgraph_get()
obj=next(ob for ob in A.root.all_objects if ob.name.startswith('01   Riko'))
S=obj.matrix_world
for x in [-18,-15,-12,-9,-6,-3,0,3,6,9,12,15,18]:
    direction=(S.to_3x3()@Vector((.936,.352,0))).normalized()
    v=S@Vector((x*.001,-(.105-.0000084*x*x),.815))-direction*.18
    h,p,nn,idx,hit,M=bpy.context.scene.ray_cast(gs,v,direction)
    print(x,hit.name if h else '-',np.round((S.inverted()@p)*1000,2) if False else np.round(np.array(S.inverted()@p)*1000,2))