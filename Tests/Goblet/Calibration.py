"""Read-only camera and production asset survey. Never save current artist files."""
from pathlib import Path
import bpy,numpy as np, collections
project=Path(__file__).resolve().parents[2]
for name in ['Traveler','Waterway']:
    bpy.ops.wm.open_mainfile(filepath=str(project/'Art'/(name+'.blend')),load_ui=False,use_scripts=False)
    counts=collections.Counter()
    names=collections.Counter()
    palette=collections.defaultdict(list)
    for m in bpy.data.meshes:
        if not len(m.vertices): continue
        key=m.materials[0].name if len(m.materials) else 'none'
        counts[key]+=len(m.vertices)
        names[m.name.split('.')[0]]+=1
        if m.color_attributes:
            a=m.color_attributes[0]
            rgb=np.empty(len(a.data)*4,np.float32)
            a.data.foreach_get('color_srgb',rgb)
            palette[key].append(rgb.reshape(-1,4)[:,:3])
    print(name,'SIZE',sum(counts.values()),'objects',len(bpy.data.objects))
    print('TYPES',names.most_common(16))
    for k,n in counts.most_common(18):
        if k in palette:
            colors=np.concatenate(palette[k],axis=0)
            swatches=np.quantile(colors,[.08,.5,.92],axis=0)
            print('ACCENT',k,n,','.join(bytes(np.round(np.clip(w,0,1)*255).astype('uint8')).hex() for w in swatches))
    print('GROUPS',[c.name for c in bpy.data.collections][:38])
