import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Session as st
from Session import np,Vector,bpy,geo,mark
from mathutils.bvhtree import BVHTree
for who,H in (('Riko',1350.),('Reg',1360.)):
    st.who=who;st.H=H
    bpy.ops.wm.open_mainfile(filepath=str(st.root/'Art'/who/(who+'.blend')),load_ui=False,use_scripts=False)
    ob=st.objects()
    g=ob[0];m=g.data
    def bvh(mesh):
        return BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons])
    print(who)
    tree=bvh(m)
    def elevation(x,y):
        hit=tree.ray_cast(geo(x,y,350),Vector((0,1,0)))[0]
        return round(-hit.y*1000,1) if hit else None
    def span(y):
        spans=[tree.ray_cast(geo(275,y,z),Vector((-1,0,0)))[0] for z in range(-95,125,4)]
        return max([round(q.x*1000,1) for q in spans if q]+[0])
    for k in ([152,171,184,203,222,228,234,243,252,263,272,284,298,308,315,321] if who=='Riko' else [180,198,228,251,270,278,282,290,303,315,327,335,343,352,359]):
        print(k,span(k),[elevation(x,k) for x in [0,10,30,55,83,102]])
    for j in ([309,311,313,315,317,319,321,323,338,347] if who=='Riko' else [40,42,44,46,48,50]):
        obj=ob[j];print(j,mark(min(obj.data.vertices,key=lambda x:x.co.z).co))
    print('Custom?',g.data.has_custom_normals,[(k,ob[k].active_shape_key_index) for k in range(16) if ob[k].data.shape_keys])
