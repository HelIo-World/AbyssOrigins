"""Non-destructive meshing and facial contact tests on actual Blender files."""
import bpy,sys,json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
base=ROOT/'Proof/Caravan'
def positions(o,frame=None):
    xyz=np.empty((len(o.data.vertices),3),'f')
    ob=frame.data if frame is not None else o.data.vertices
    ob.foreach_get("co",xyz.ravel())
    return xyz[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,1218-y0,0]
def test_face(o):
    p=positions(o)
    q=positions(o,o.data.shape_keys.key_blocks["Speak"])
    o.data.calc_loop_triangles()
    ix=np.empty(len(o.data.loop_triangles)*3,np.int32)
    o.data.loop_triangles.foreach_get("vertices",ix)
    f=ix.reshape(-1,3)
    pt=p[f].mean(1)
    band=(abs(pt[:,0])<47.)&(pt[:,1]>17.)&(pt[:,2]>66.)
    tri=f[band]
    def areas(p):
        a,b,c=p[tri].swapaxes(0,1)
        return np.cross((b-a),(c-a))
    signs=areas(p)
    response=[]
    for t in np.linspace(0,1,11):
        u=p+(q-p)*t
        v=areas(u)
        size=np.linalg.norm(v,axis=1)/np.maximum(1.e-12,np.linalg.norm(signs,axis=1))
        flipped=(v*signs).sum(1)<=0
        response.append([round(t,1),round(float(size.min()),4),int(flipped.sum()),round(float(u[:,1].max()-p[:,1].max()),3)])
    return {'shape':o.name,'sampled_mouth_triangles':len(tri),'speak_weight__min_relative_area__inverted_triangles__chin_height_change_mm':response,'lowest_chin_y':round(float(p[:,1].max()),2),'eye_region_max_delta_mm':round(float(np.linalg.norm(q-p,axis=1)[p[:,1]<22].max()),3)}
def skin_quality(o):
    # Check the *entire* head including temple, ramus, throat side and
    # near-horizontal chin facets through the interpolation from rest to A.
    p=positions(o)
    q=positions(o,o.data.shape_keys.key_blocks["Speak"])
    o.data.calc_loop_triangles()
    ix=np.empty(len(o.data.loop_triangles)*3,np.int32)
    o.data.loop_triangles.foreach_get("vertices",ix)
    f=ix.reshape(-1,3)
    def area(xyz):
        a,b,c=xyz[f].swapaxes(0,1)
        return np.cross(b-a,c-a)
    ref=area(p)
    ms=[]
    for t in np.linspace(0.,1.,11):
        u=p+(q-p)*t
        cur=area(u)
        inverted=(cur*ref).sum(-1)<=0.
        bvh=BVHTree.FromPolygons(u.tolist(),f.tolist(),all_triangles=True)
        # Topological neighbours meet on an edge or a vertex by design.
        ab=np.asarray(bvh.overlap(bvh),int).reshape(-1,2)
        ab=ab[ab[:,0]<ab[:,1]]
        a,b=f[ab[:,0]],f[ab[:,1]]
        cuts=ab[~(a[:,:,None]==b[:,None,:]).any((1,2))]
        rec={'weight':round(float(t),1),'inversions':int(inverted.sum()),'intersections':len(cuts),
             'min_area_mm2':round(float(np.linalg.norm(cur,axis=1).min()*.5),9)}
        if len(cuts):
            rec['first']=np.round(u[f[cuts[:2]]],3).tolist()
            rec['bounds']=np.round([u[f[cuts]].min((0,1,2)),u[f[cuts]].max((0,1,2))],3).tolist()
        ms.append(rec)
    print('Whole face',[(x['weight'],x['inversions'],x['intersections'],x['min_area_mm2']) for x in ms])
    if ms[0]['intersections']:print('Overlap',ms[0]['bounds'],ms[0]['first'][:1])
    return ms
def topology(o):
    from collections import Counter
    p=positions(o)
    tab=Counter()
    directed=Counter()
    for poly in o.data.polygons:
        tab.update(poly.edge_keys)
        ids=list(poly.vertices)
        directed.update(zip(ids,ids[1:]+ids[:1]))
    ring={}
    for (i,j),k in tab.items():
        if k==1:
            ring.setdefault(i,set()).add(j)
            ring.setdefault(j,set()).add(i)
    loops=[]
    while ring:
        seen=set()
        q=[next(iter(ring))]
        while q:
            key=q.pop()
            if key not in seen:
                seen.add(key)
                q.extend(ring.pop(key))
        u=p[list(seen)]
        loops.append([len(seen),np.round(u.mean(0),3).tolist(),np.round(np.ptp(u,0),3).tolist()])
    return {'quad_count':len(o.data.polygons),'overbooked_edges':sum(k>2 for k in tab.values()),'inconsistent_winding':sum(k>1 for k in directed.values()),'open_boundaries':loops}
def test_eye(objects,head):
    head.data.calc_loop_triangles()
    cap=BVHTree.FromPolygons(positions(head).tolist(),[tuple(i.vertices) for i in head.data.loop_triangles],all_triangles=True)
    details=[]
    for eye in objects:
        if not eye.name.startswith(('Luminous iris','Upper • brush','Lower eye','Crown glass','Bridge • pad','Temples • pewter','Brow • crescent')): continue
        p=positions(eye)
        q=p if eye.data.shape_keys is None else positions(eye,eye.data.shape_keys.key_blocks["Blink"])
        read=[]
        for t in ([0.,.25,.5,.75,1.] if q is not p else [0.]):
            a=p+(q-p)*t
            gap=[]
            for x,y,z in a:
                b,_,_,d=cap.ray_cast(Vector([x,y,185]),Vector([0,0,-1]),200.)
                if b is not None:gap.append(z-b[2])
            if gap:read.append([t,round(float(min(gap)),3),int(np.sum(np.array(gap)<-.015))])
        details.append([eye.name,read])
    return details
for name in ('Riko','Reg'):
    y0=344 if name=='Riko' else 364
    path=(base/(name+'-draft.blend')) if '--final' not in sys.argv else ROOT/'Art/Caravan'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    head=next(o for o in objects if o.name.startswith('Frontal'))
    report={**test_face(head),'whole_head':skin_quality(head),**topology(head),'clearance__blink_mm_penetrations':test_eye(objects,head)}
    (base/(name+'-qa.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(name,report['open_boundaries'],report['speak_weight__min_relative_area__inverted_triangles__chin_height_change_mm'][-1],report['eye_region_max_delta_mm'])
    print('LID / COLLISION',[(label,min(r[1] for r in signals)) for label,signals in report["clearance__blink_mm_penetrations"] if signals])
