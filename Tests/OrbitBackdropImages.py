"""Read paired 800x450 OrbitBackdropReview panels and report edge contrast.
No image is changed. The left and right columns share the camera and clock.
Run with a proof folder name and redirect stdout to a CSV if needed.
"""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from PIL import Image


# The boxes cover the measured notches in the original five plates, in
# panel-local pixels. Each item is independent of the current mesh shape.
BOXES={
    ('play',1): [('waist',500,130,600,220),('side',225,80,305,230)],
    ('play',2): [('waist',230,135,350,245)],
    ('play',3): [('waist',200,111,315,222)],
    ('west',1): [('waist',255,120,330,220)],
    ('west',2): [('waist',35,110,140,215)],
    ('outer',1): [('waist',450,150,535,270)],
    ('outer',2): [('waist',370,170,450,302)],
    ('outer',3): [('waist',270,180,378,320)],
    ('crest',1): [('stem',420,90,500,310),('fork',165,150,215,220)],
    ('crest',2): [('stem',350,82,425,308),('fork',66,136,126,226)],
    ('crest',3): [('stem',270,45,355,318)],
    ('control',3): [('fork',15,132,134,262)],
}


def samples(folder):
    for sheet in ('play','west','outer','crest','control'):
        with Image.open(folder/(sheet+'.png')) as source:
            rgb=np.asarray(source.convert('RGB'),dtype=np.int16)
        if rgb.shape!=(1350,1600,3):
            raise ValueError('Expected a two by three sheet at 800x450')
        for j in range(3):
            row=rgb[450*j:450*(j+1)]
            yield sheet,j+1,row[:,:800],row[:,800:]


def outline(left,right,delta,box):
    # Find the changed contour, then measure the same four-pixel transect
    # in both panels. Luma here is on the output code values, not HDR.
    _,x0,y0,x1,y1=box
    area=np.s_[y0-2:y1+2,x0-2:x1+2]
    mask=delta[area]>=6
    values=[]
    for axis in (0,1):
        step=np.roll(mask,2,axis)!=np.roll(mask,-2,axis)
        for image in (left,right):
            luma=np.einsum('hwk,k->hw',image[area],[.2126,.7152,.0722])
            jump=np.abs(np.roll(luma,2,axis)-np.roll(luma,-2,axis))
            values.append(jump[2:-2,2:-2][step[2:-2,2:-2]])
    old=np.r_[values[0],values[2]]
    new=np.r_[values[1],values[3]]
    if not len(old):
        return (0,'','')
    return len(old),round(float(old.mean()),3),round(float(new.mean()),3)


def audit(folder,strict):
    report=csv.writer(sys.stdout,lineterminator='\n')
    report.writerow(('sheet','row','pixels','any_rgb_change','rgb_change_ge4','ge4_percent',
                     'max_rgb_step','box','transects','mean_edge_before','mean_edge_after'))
    issues=[]
    for sheet,j,left,right in samples(folder):
        delta=np.max(np.abs(left-right),axis=-1)
        total=int((delta>0).sum())
        strong=int((delta>=4).sum())
        fields=[sheet,j,delta.size,total,strong,round(100*strong/delta.size,4),delta.max()]
        boxes=BOXES.get((sheet,j),[])
        if not boxes:
            report.writerow(fields+['',0,'',''])
        if sheet=='control' and j<=2 and total:
            issues.append(f'{sheet}/{j} changed {total} control pixels')
        if strong>.05*delta.size:
            issues.append(f'{sheet}/{j} changed over five percent of the panel')
        for box in boxes:
            n,before,after=outline(left,right,delta,box)
            report.writerow(fields+[box[0],n,before,after])
            if not n or after>=before:
                issues.append(f'{sheet}/{j}/{box[0]} unchanged or sharper')
    if strict and issues:
        raise SystemExit('\n'.join(issues))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('tag',type=str)
    args.add_argument('--strict',action='store_true',help='require both main gaps, adjacent forks and unchanged controls')
    opts=args.parse_args()
    if Path(opts.tag).name!=opts.tag or not opts.tag.startswith('Orbit'):
        args.error('Expected an Orbit proof tag')
    audit(Path(__file__).resolve().parents[1]/'Proof'/opts.tag,opts.strict)
