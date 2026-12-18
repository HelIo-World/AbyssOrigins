"""Check ownership along the stream and repeated crown rooting.
Uses real Boughs placement data from Sweep.py. The stream test estimates the
range at both page transitions for a player following the main centerline.
"""
from pathlib import Path
import numpy as np
import json,collections
root=Path(__file__).resolve().parents[2]
folder=root/'Proof/Goblet/Sweep'
line=np.fromfile(folder/'line.bin','<f4').reshape(-1,3)
catalog=json.loads((folder.parent/'library.json').read_text('utf-8'))['entries']
def run():
    early=collections.Counter()
    grounded=collections.Counter()
    pressed=collections.Counter()
    shore=collections.Counter()
    gaps=[]
    for row in (folder/'seed.dat').read_text('utf-8-sig').splitlines():
        w=row.split()
        cell=int(w[0]);name=w[2]
        x,y,z,c,s,h,sz,cz,t,g,outer,inner,mid,reach,limit,a,b=map(float,w[3:])
        reach=int(reach)
        k=np.hypot(c,s)
        at=np.array([x,y,z])
        radius=np.hypot(x,z)-mid
        seam=min(outer-radius,inner+radius)
        full=catalog[name]['full']['bounds']
        low=catalog[name]['low']['bounds']
        box=np.stack([np.minimum(full[0],low[0]),np.maximum(full[1],low[1])])
        mat=np.array([[c,a,s],[0,h,0],[sz,b,cz]])
        focus=box.mean(0)@mat.T+at
        half=(.5*(box[1]-box[0])+.1235)@np.abs(mat).T
        if name=='Support':
            assert y+max(low[0][1],full[0][1])*h<=-3024.14
            shore[name]+=1
        else:
            assert seam>0,(name,t,seam)
            if name!='Hideout':
                bottom=y+max(low[0][1],full[0][1])*h
                assert bottom<=g+.02,(name,t,bottom-g)
            grounded[name]+=1
            if seam<.43*k:pressed[name]+=1
        for n in ((cell-reach)*128-1,(cell+1+reach)*128):
            if 0<=n<len(line):
                gap=np.linalg.norm(np.maximum(0,np.abs(focus-line[n])-half))-limit
                gaps.append(gap)
                if gap<5:early[name]+=1
    result={'pageArrivingLate':dict(early),'nearestMargin':round(float(min(gaps)),3),
        'originsOverLand':sum(grounded.values()),'overSea':sum(shore.values()),
        'edgePerches':sum(pressed.values())}
    print(result)
    (folder/'anchors.json').write_text(json.dumps(result,indent=1),encoding='utf-8')
    assert not early
if __name__=='__main__':run()

