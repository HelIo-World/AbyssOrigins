"""Measure projected silhouette and mean colour change at LOD switches.
All measurements read images produced by Readback.py, never a game image.
These are diagnostics rather than a substitute for looking at each level."""
from pathlib import Path
import sys,json,re
from html.parser import HTMLParser
import numpy as np
import bpy
root=Path(__file__).resolve().parents[2]
proof=root/'Proof'/'Goblet'
def read(p):
    bpy.data.images.load(str(p))
    im=bpy.data.images[p.name]
    w,h=im.size
    f=np.empty(h*w*4,dtype='f')
    im.pixels.foreach_get(f)
    rgb=f.reshape(h,w,4)[:,:,:3]
    bpy.data.images.remove(im)
    c=np.median(np.vstack([rgb[:3,:3].reshape(-1,3),rgb[:3,-3:].reshape(-1,3)]),axis=0)
    gain=255.
    # Inputs are linear. Convert to display colour for the simple threshold.
    v=lambda x:np.maximum(.0,1.055*np.maximum(x,1e-6)**(1./2.4)-.055)
    image=v(rgb)
    dc=np.linalg.norm(v(c)-image,axis=2)*gain
    occ=np.clip((dc-8.)/24.,.0,1.)
    # Downsample to a common projected size.
    part_x=(np.arange(w)*126/w).astype(int)
    part_y=(np.arange(h)*106/h).astype(int)
    bins=part_y[:,None]*126+part_x
    def area(s):
        flat=bins.ravel()
        return (np.bincount(flat,weights=s.ravel(),minlength=126*106)/np.bincount(flat,minlength=126*106)).reshape(106,126)
    mask=area(occ)
    color=np.stack([area(occ*channel) for channel in image.transpose(2,0,1)],axis=2)
    return mask,color
def summary(name):
    m,c=read(proof/('lod0_'+name+'_0.png'))
    n,d=read(proof/('lod1_'+name+'_0.png'))
    iou=np.minimum(m,n).sum()/np.maximum(m,n).sum()
    ratio=n.sum()/max(1.,m.sum())
    mse=np.mean(np.abs(c-d),axis=2).sum()/np.maximum(m,n).sum()
    return dict(overlap=round(iou,4),areaRatio=round(ratio,4),meanChannelDelta=round(mse*255.,3))
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.n=0
    def handle_starttag(self,tag,attrs):
        if tag not in ('a','img'):return
        s=dict(attrs).get('href' if tag=='a' else 'src','')
        if not s or s[0]=='#':return
        if '://' in s:return
        assert (proof/s).is_file(),s
        self.n+=1
info=json.loads((proof/'library.json').read_text())
stats={id:summary(id) for id in info['entries']}
(proof/'projected.json').write_text(json.dumps(stats,indent=2)+'\n','utf-8')
parser=Links()
parser.feed((proof/'index.html').read_text('utf-8'))
print('Verified',len(stats),'comparisons and',parser.n,'local links')
for key in sorted(stats,key=lambda k:stats[k]['overlap']):print(key,stats[key])

