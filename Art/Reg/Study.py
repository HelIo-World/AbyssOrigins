"""Read-only comparison against the shared current-production assets only."""
from pathlib import Path
import bpy, numpy as np, json
HERE=Path(__file__).resolve().parent
proof=HERE.parents[1]/'Proof'/'Reg'
catalog={}
for file in (HERE.parent/'Traveler.blend', HERE.parent/'Waterway.blend', HERE/'Reg.blend'):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    shelves={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        name=o.users_collection[0].name
        m=o.data;V=len(m.vertices)
        row=shelves.setdefault(name,dict(meshes=0,points=0,polygons=0,ink=[],palette=[],shape=0,swatches=set()))
        row['meshes']+=1;row['points']+=V;row['polygons']+=len(m.polygons)
        if m.shape_keys:row['shape']+=1
        if o.get('finish') is not None:row['swatches'].add(o['finish'])
        if 'PaintData' in m.attributes:
            a=m.attributes['PaintData'].data
            d=np.empty((len(a),3),'f');a.foreach_get('vector',d.ravel());row['ink'].append(float(np.mean(d[:,2])))
        if 'Palette' in m.color_attributes:
            p=m.color_attributes['Palette'].data
            c=np.empty((len(p),4),'f');p.foreach_get('color_srgb',c.ravel());row['palette'].append(np.median(c[:,:3],axis=0)*255.)
    for key,row in shelves.items():
        row['swatches']=sorted(row['swatches'])
        if row['ink']:row['ink']=round(float(np.median(row['ink'])),3)
        if row['palette']:row['palette']=np.median(row['palette'],axis=0).round().astype(int).tolist()
    catalog[file.stem]=shelves
    print(file.name,len(shelves),'collections')
    for name,row in list(shelves.items())[:17]:
        print(name,row['meshes'],row['ink'],row['palette'],row['swatches'])
(proof/'material-audit.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False),encoding='utf8')
