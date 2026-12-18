"""Inspect actual head cross-sections, face depth and support distances.
Run headless. The previous review is only a benchmark for the sculpted changes.
"""
from pathlib import Path
import bpy,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
F=Path(__file__).resolve().parents[2]
art=F/'Art/Caravan'
out=F/'Proof/Caravan'
def points(ob):
    q=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',q.ravel())
    return (q@np.array(ob.matrix_world)[:3,:3].T+np.array(ob.matrix_world)[:3,3])[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,yEye,0]
def pick(title):
    return [o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(title)]
def surface(ob):
    return BVHTree.FromPolygons(points(ob).tolist(),[tuple(f.vertices) for f in ob.data.polygons])
def clearance(obs,trees):
    def nearest(p):
        return min(float(tree.find_nearest(Vector(p))[3]) for tree in trees)
    return round(min(nearest(x) for ob in obs for x in points(ob)),3)
def cut(o,axis,value):
    p=points(o)
    e=np.empty(len(o.data.edges)*2,'i')
    o.data.edges.foreach_get('vertices',e)
    a,b=p[e.reshape(-1,2)].swapaxes(0,1)
    ok=(a[:,axis]<value)!=(b[:,axis]<value)
    low=a[ok]
    d=b[ok]-low
    return low+d*((value-low[:,axis])/d[:,axis])[:,None]
def stats(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    skin=pick('Frontal')[0]
    jaw=cut(skin,0,.003)
    front=jaw[(jaw[:,1]>10)&(jaw[:,1]<37)]
    tip=front[front[:,2].argmax()]
    chin=jaw[jaw[:,1].argmax()]
    lip=points(pick('Lip • upper')[0])
    lpoint=lip[lip[:,2].argmax()]
    metrics={}
    def breadth(y):
        frame=cut(skin,1,y)
        return [round(float(np.ptp(frame[:,0])),2),round(float(np.ptp((frame[:,0]+frame[:,2])*.70710678)),2),round(float(frame[:,2].max()),2)]
    metrics['breadth_oblique_depth']={i:breadth(i) for i in range(0,86,5)}
    metrics['chin_height_and_depth']=np.round(chin[1:],2).tolist()
    metrics['nose_apex']=np.round(tip[1:],2).tolist()
    metrics['lip_apex']=np.round(lpoint[1:],2).tolist()
    metrics['lip_behind_nose']=round(float(tip[2]-lpoint[2]),2)
    metrics['width_60']=breadth(60)[0]
    metrics['width_70']=breadth(70)[0]
    metrics['width_80']=breadth(80)[0]
    metrics['corner_width']=breadth(np.median(lip[:,1]))[0]
    metrics['eye_span_height']=np.round(np.ptp(points(pick('Luminous iris')[0]),axis=0)[:2],2).tolist()
    jawline=jaw[(jaw[:,1]>35)&(jaw[:,2]>-16)&(jaw[:,2]<=tip[2])]
    metrics['profile_y_at_depth']={z:round(float(jawline[np.argmin(abs(jawline[:,2]-z)),1]),2) for z in range(85,-1,-5)}
    if pick('Bridge • pad'):
        metrics['pad_clearance']=clearance(pick('Bridge • pad'),[surface(skin)])
        metrics['temple_to_ear']=clearance(pick('Temples • pewter'),[surface(a) for a in pick('Helix')])
        metrics['lens_to_eye_or_lid']=clearance(pick('Crown glass'),[surface(a) for a in pick(('Luminous iris','Lower eye','Upper • brush'))])
        metrics['rim_to_skin']=clearance(pick('Half rim'),[surface(skin)])
    if '--projection' in sys.argv:
        rows=[]
        angles=np.deg2rad([0.,22.5,45.,65.,90.,-65.,-45.,-22.5])
        for h in [-112,-85,-60,-40,-21,-10,0,12,20,27,34,40,46,51,57,62,68,73,78,82,85,87,89,91]:
            line=cut(skin,1,h)
            if not len(line): continue
            rr=np.max(line[:,0:1]*np.cos(angles)+line[:,2:3]*np.sin(angles),0)
            rows.append([h,*np.round(rr,1)])
        metrics['reach']=np.array(rows).tolist()
    return metrics
for name in ['Riko','Reg']:
    yEye=854 if name=='Reg' else 874
    result={}
    a=F/'Baselines/Caravan01-Heads/Caravan'/(name+'.blend')
    b=art/(name+'.blend') if '--final' in sys.argv else out/(name+'-draft.blend')
    for tag,file in [('start',a),('new',b)]:
        if not file.exists():continue
        r=stats(file)
        result[tag]=r
        print(name,tag,{k:v for k,v in r.items() if k in ('width_60','width_70','temple_to_ear','lip_behind_nose')},flush=True)
    (out/(name+'-sections.json')).write_text(json.dumps(result,indent=1),encoding='utf8')
