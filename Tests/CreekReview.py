"""Rebuild offline telemetry and check room consistency from the actual release.
Run after CheckCreek, CreekTest.Both and Plate.CreekReel. No editing of renders.
"""
from pathlib import Path
import csv
import json
import struct
import hashlib
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'Proof'
OUT=PROOF/'PlayCreek'
def rows(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def png(name):
    return cv2.imdecode(np.fromfile(OUT/(name+'.png'),np.uint8),cv2.IMREAD_COLOR)
def pic(name):
    a,b=[png(name+'-'+key) for key in ('field','returned')]
    assert a.shape==b.shape==(1080,1920,3)
    gap=cv2.absdiff(a,b).max(2)
    peak,count=int(gap.max()),int((gap>0).sum())
    assert (gap>8).sum()<=80 and (gap>2).sum()<=250 and peak<=40,(name,count,peak)
    return dict(different_pixels=count,max_channel_delta=peak,above_two=int((gap>2).sum()))
def contours():
    # World-space outline of the same signed-distance samples the controller uses.
    data=(ROOT/'Assets/Resources/Trail.bytes').read_bytes()
    tag,nv,nf,nn,_,w,h,x,z,s=struct.unpack_from('<4s6i3f',data)
    assert tag==b'TRL1' and len(data)==40+12*(nv+nf)+32*nn+w*h*2
    g=np.frombuffer(data,'<i2',offset=len(data)-w*h*2).reshape(h,w)[::-1]
    paths=[]
    for level in [0,250,500,800]:
        rings=cv2.findContours((g>=level).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]
        d=[]
        for ring in rings:
            if cv2.contourArea(ring)<80:continue
            xy=cv2.approxPolyDP(ring,1.4,True)[:,0,:]
            d.append('M'+' '.join(f'{(u/s+x+6)*40:.1f},{(6.5-z-(h-1-v)/s)*40:.1f}' for u,v in xy)+'Z')
        paths.append(''.join(d))
    return paths
def video():
    # Compare decoded pictures at known motion instants with independent
    # player readbacks. Video frames have the pose of every second 60 Hz step.
    movie=OUT/'Dawn-Creek.mp4'
    cap=cv2.VideoCapture(str(movie))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS)==30
    n=0
    nearby={'stride':[],'greeting':[]}
    target={'stride':90,'greeting':215}
    refs={name:png(name+'-field') for name in nearby}
    worst=0
    last=None
    while True:
        ok,p=cap.read()
        if not ok:break
        assert p.shape==(1080,1920,3)
        # Compare full colour for the two anchors. Use a sparse green-channel
        # sample to look for large luma changes throughout the clip.
        for key in nearby:
            if abs(n-target[key])<=2:
                delta=cv2.absdiff(p,refs[key])
                nearby[key].append((round(float(delta.mean()),4),n))
        reduced=p[::12,::12,1].astype(np.int16)
        mean=float(reduced.mean())
        if last is not None:worst=max(worst,float(np.abs(reduced-last).mean()))
        assert 12<mean<235,(n,mean)
        last=reduced
        n+=1
    cap.release()
    assert n==600,n
    return dict(frames=n,fps=30,size=movie.stat().st_size,max_adjacent_green_MAE=round(worst,3),
        closest_player_samples={k:min(v) for k,v in nearby.items()})
def main():
    table=rows(OUT/'Frames.csv')
    editor=rows(PROOF/'CreekChecked'/'walk.csv')
    assert len(table)==2400 and len(editor)==1200
    measured=[]
    # Two runs, each with its leading (unmeasured) interval removed.
    for j in (0,1200):
        t=table[j+1:j+1200]
        ms=np.array([float(r['ms']) for r in t])
        measured.append(dict(hz=round(1000/np.mean(ms),2),median=round(float(np.median(ms)),3),
            p95=round(float(np.sort(ms)[int(.95*len(ms))]),3),p99=round(float(np.sort(ms)[int(.99*len(ms))]),3),
            max=round(float(ms.max()),3),frames_over_20=int((ms>20).sum()),gc0=int(t[-1]['gc'])-int(t[0]['gc'])))
    path=[]
    for n,r in enumerate(table[:1200]):
        sample=editor[n]
        assert int(r['step'])==int(sample['frame'])==n
        assert all(r[k]==table[n+1200][k] for k in ['x','y','z','yaw','speed','blush','margin'])
        assert all(abs(float(r[k])-float(sample[k]))<.001 for k in ['x','y','z','yaw','blush'])
        if not n%2:continue
        x,z,speed,yaw=[float(r[k]) for k in ['x','z','speed','yaw']]
        yawCam=np.degrees(np.arctan2(x-float(sample['eyeX']),z-float(sample['eyeZ'])))
        path.append([round((x+6)*40,2),round((6.5-z)*40,2),round(yaw,1),round(speed,3),round(yawCam,1)])
    meta=dict(measured=measured,room_pixels={key:pic(key) for key in ('stride','greeting')},
        video=video(),binary_sha256=hashlib.sha256((ROOT/'Preview/Dawn_Data/data.unity3d').read_bytes()).hexdigest())
    print(json.dumps(meta,indent=2))
    (OUT/'Review.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    compact=json.dumps(dict(path=path,rings=contours(),measured=measured),separators=(',',':'),allow_nan=False)
    (OUT/'Trace.js').write_text('window.creekTrace='+compact+';\n',encoding='utf8')
if __name__=='__main__':main()
