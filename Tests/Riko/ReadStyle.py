"""Read the live project's DCC colour and line ranges without copying geometry."""
from pathlib import Path
import bpy,json,numpy as np
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[2]
report={}
for tag in ('Traveler','Waterway','Riko/Riko'):
    src=ROOT/'Art'/(tag+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    summary={}
    obs=defaultdict(list)
    for o in meshes:
        collection=o.users_collection[0].name if o.users_collection else '(unassigned)'
        obs[collection].append(o)
    for key,objs in sorted(obs.items()):
        row=dict(count=len(objs),samples=[o.name for o in objs[:2]],
            attrs=[a.name for a in objs[0].data.attributes],keys=list(objs[0].keys()))
        vals=[]
        inks=[]
        subtypes=Counter()
        faces=0
        for o in objs:
            m=o.data
            faces+=len(m.loop_triangles)
            if 'finish' in o:subtypes[o['finish']]+=1
            step=max(1,len(m.vertices)//23)
            if len(m.color_attributes):
                c=m.color_attributes[0];q=np.empty(len(c.data)*4,'f');c.data.foreach_get('color_srgb',q)
                vals.extend(q.reshape(-1,4)[::step,:3])
            if 'PaintData' in m.attributes:
                a=m.attributes['PaintData'];q=np.empty(len(a.data)*3,'f');a.data.foreach_get('vector',q)
                inks.extend(q[2::step*3])
        row['faces']=faces
        if vals:row['swatch']=np.rint(255*np.quantile(vals,[.12,.5,.88],axis=0)).astype('i').tolist()
        if inks:row['ink']=np.quantile(inks,[.12,.5,.88]).round(3).tolist()
        if subtypes:row['kind']=subtypes.most_common(3)
        summary[key]=row
    report[tag]=summary
    print(tag,'groups',len(summary),'samples',list(summary)[:14],flush=True)
(ROOT/'Proof'/'Riko'/'MaterialReadback.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')