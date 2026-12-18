"""Read the actual contact areas in the current Blender head. All distances mm."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
import numpy as np
F=Path(__file__).resolve().parents[2]
out=F/'Proof/Caravan'
def geo(o):
    v=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    f=np.empty(len(o.data.loops),'i')
    o.data.loops.foreach_get('vertex_index',f)
    return v[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,1218,0],f.reshape(-1,4)
def contact(points,faces):
    return BVHTree.FromPolygons(points.tolist(),faces.tolist(),epsilon=0.)
def read(name):
    path=(out/(name+'-draft.blend')) if '--final' not in sys.argv else F/'Art/Caravan'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    objs=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o['index'])
    return objs
def diagnose(name):
    obs=read(name)
    b=[geo(o) for o in obs]
    t=[contact(*o) for o in b]
    def trip(*args):return (' '.join(map(str,args)))
    def G(i):return obs[i].users_collection[0].name[:2]
    def K(i):return int(obs[i]['finish'])
    def isname(i,names):return obs[i].name.startswith(tuple(names.split('/')))
    def pin(a,b):
        if G(a)>G(b):a,b=b,a
        if G(b) in ('06','07','08') and isname(a,'Brow/Upper •/Luminous/Lower eye'):return 'Fringe'
        if G(a) in ('06','07','08') and G(b)=='09' and isname(b,'Forged/Pith • bound lip/Pith • six'):return 'Hair on shell'
        if G(a)=='04' and isname(b,'Forged/Pith • bound lip'):return 'Ear'
        if isname(a,'Pinna/Helix') and G(b)=='11':return 'Over ear'
        if G(b)=='11' and K(b)==50 and (G(a) in ('01','02','06')):return 'Lens'
        if G(b)=='11' and isname(b,'Temples') and G(a)=='06':return 'Temple'
        if G(a)=='01' and G(b)=='11':return 'Fit'
        if G(a)=='01' and G(b)=='09' and isname(b,'Pith/Forge'):return 'Cranium'
        if isname(a,'Orb') and G(b)=='09' or isname(b,'Orb') and G(a)=='09':return 'Socket'
    clashes=[];counters={}
    for i,j in combinations(range(len(b)),2):
        lbl=pin(i,j)
        if not lbl:continue
        hit=t[i].overlap(t[j])
        if not hit:continue
        coord=b[i][0][b[i][1][np.unique([a for a,_ in hit])]].mean(1)
        def mm(A):return np.rint(A-[0,364 if name=='Reg' else 344,0]).astype(int).tolist()
        item=[lbl,obs[i].name,obs[j].name,len(hit),mm(coord.min(0)),mm(coord.max(0))]
        clashes.append(item)
        counters[lbl]=counters.get(lbl,0)+1
    print(name,len(obs),counters,flush=True)
    (out/(name+'-fit.json')).write_text(json.dumps(clashes,indent=1,ensure_ascii=False),encoding='utf8')
    for x in clashes[:15]:print(x)
for a in ['Riko','Reg']:diagnose(a)
