"""Read-only check of the URP image boards after GobletBuild.Look.

Run with Blender -b -t 2 -P Tests/Goblet/PlateMeter.py -- Home03. Multiple
tags select the rightmost existing board of each name. This uses the sRGB
delivery files, so the HDR clipping test inside Plate.Print remains primary.
"""
from pathlib import Path
import sys, re, json
import bpy
import numpy as np
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
proof=root/'Proof'
assets=root/'Assets'/'Moss'/'Goblet'
spec=(assets/'Editor'/'SiteLook.cs').read_text('utf-8-sig').split('string[]> GroupPlan()')[1].split('};')[0]
regions={group:re.findall(r'"(\w+)"',items) for group,items in re.findall(r'\["(\w+)"\]\s*=\s*new\[\]\{([^}]+)\}',spec)}
library=(assets/'Editor'/'GobletBuild.cs').read_text('utf-8-sig').split('string[] Names =')[1].split('};')[0]
assert sorted(item for members in regions.values() for item in members)==sorted(re.findall(r'"(\w+)"',library))
tags=sys.argv[sys.argv.index('--')+1:]
assert tags and all(re.fullmatch('[A-Za-z0-9_-]+',tag) for tag in tags)
rooms={'Home':'front angle entry canopy kitchen footbridge'.split(),
       'HomeDetail':'reverse books vessels ladder dishes bedroom'.split()}
def read(path):
    im=bpy.data.images.load(str(path))
    # PNGs are 8-bit byte buffers. Read their stored values unchanged
    # then explicitly undo the display curve instead of relying on OCIO
    # conversion of bpy's byte-versus-float pixel accessor.
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    image=np.empty(h*w*4,dtype=np.float32)
    im.pixels.foreach_get(image)
    bpy.data.images.remove(im)
    raw=image.reshape(h,w,4)[::-1,:,:3].copy()
    assert np.all(np.isfinite(raw))
    return np.where(raw<=.04045,raw/12.92,((raw+.055)/1.055)**2.4)
def reading(tile):
    # Units for brightness percentiles are linear RGB. The area estimates
    # include the background and can only be compared across matching views.
    luma=tile[:,:,0]*.2126+tile[:,:,1]*.7152+tile[:,:,2]*.0722
    n=np.percentile(luma,[1,5,25,50,75,95,99])
    return dict(percentiles=[round(float(x),5) for x in n],
                allWhitePct=round(100*float(np.mean(np.all(tile>=.99,axis=-1))),4),
                saturatedPct=round(100*float(np.mean(np.any(tile>=.99,axis=-1))),4),
                blackPct=round(100*float(np.mean(np.all(tile<=.001,axis=-1))),4))
summary={}; missed=[];brightest=('',0.)
for group,members in regions.items():
    home=group=='Hideout'
    for name in (list(rooms) if home else ['Goblet-'+group]):
        path=next((proof/t/(name+'.png') for t in reversed(tags) if (proof/t/(name+'.png')).is_file()),None)
        if not path:
            missed.append(name)
            continue
        raw=read(path)
        cols=2 if home else 3
        width=raw.shape[1]//cols
        height=raw.shape[0]//3
        assert width*cols==raw.shape[1] and height*3==raw.shape[0]
        for j in range(3*cols):
            y,x=divmod(j,cols)
            label=rooms[name][j] if home else members[y]+'-'+str(x+1)
            view=raw[y*height:(y+1)*height,x*width:(x+1)*width]
            row=reading(view)
            summary[label]=dict(path=path.relative_to(root).as_posix(),camera=j+1,**row)
            if row['allWhitePct']>brightest[1]:brightest=(label,row['allWhitePct'])
            if home or row['allWhitePct']>.1:
                print(label,*row['percentiles'][1:6:2],row['allWhitePct'],row['blackPct'])
        del raw
out=dict(tags=tags,missing=missed,count=len(summary),largestWhitePct=brightest,values=summary)
dest=proof/'Goblet'/('exposure_'+tags[-1]+'.json')
dest.write_text(json.dumps(out,indent=2)+'\n','utf-8')
print('Exposure survey',len(summary),'views, peak white area',brightest,'missing',missed)
if not summary:raise ValueError('No matching URP plates')
