"""Conservative sector culling replay along the actual fourth-layer road.
Quarry.ps1 supplies the same templates and unrolled path as the runtime.
No editor, render target or frame-rate assumptions.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import json
from pathlib import Path
import struct
import sys
import numpy as np
import FaultSurvey as fs
OUT=fs.OUT
fs.load()
wall=np.array([fs.layout(i) for i in range(fs.A*fs.B)])
centre,extent,normal=wall[:,0],wall[:,1],wall[:,2]
low=[]
with (OUT/'Lower.bin').open('rb') as src:
    for j in range(24):
        n,m=struct.unpack('<2i',src.read(8))
        p=np.fromfile(src,dtype='<f4',count=n*15).reshape(n,15)[:,:3]
        src.seek(m*12,1)
        hi=p.max(0);lo=p.min(0)
        low.append(((lo+hi)/2,(hi-lo)/2+1,m))
lower,slabs,price=map(np.array,zip(*low))
centres=np.vstack((lower,centre))
extents=np.vstack((slabs,extent))
shell=len(fs.library[0][1])
quota=np.array([[len(fs.library[fs.first(*divmod(i,fs.A))+k][1]) for k in range(3)]+[shell]
            for i in range(fs.A*fs.B)])

def profile(style,skip):
    s,r,y,l,h=fs.strip[::skip].T
    turn=s*(2*np.pi/1024)
    lateral=np.cos(.00231*s)*np.minimum(l,h)*.416
    if style==0:
        az=turn+np.pi*.5+.134*np.sin(s*.031)
        lift=-.187+.073*np.sin(s*.11)
        angle,aspect=61,16/9
    elif style==1:
        az=turn+np.pi+.39*np.sin(s*.023)
        lift=-1.241*np.sin(.0279*s)
        angle,aspect=68,16/9
    else:
        az=turn+np.sin(s*.0349)*2.644
        lift=1.492*np.cos(s*.0136)
        angle,aspect=79,21/9
    axis=np.column_stack((np.cos(az),s*0.,np.sin(az)))
    left=axis[:,::-1]*[-1,1,1]
    camera=np.column_stack(((r+lateral)*np.cos(turn),y+1.65,(r+lateral)*np.sin(turn)))-axis*2.3
    phi=lift[:,None]
    forward=axis*np.cos(phi)+[0,1,0]*np.sin(phi)
    up=[0,1,0]*np.cos(phi)-axis*np.sin(phi)
    vf=np.tan(np.deg2rad(angle*.5));hf=vf*aspect
    planes=np.stack((forward,-forward,forward*vf+up,forward*vf-up,forward*hf+left,forward*hf-left),axis=2)
    prices=[];root=[];requests=[];draw=[]
    forced=np.zeros(3,int);nearest=np.full(3,np.inf);changes=0
    for start in range(0,len(s),96):
        eye=camera[start:start+96]
        mat=planes[start:start+96]
        offset=centres[None,:,:]-eye[:,None,:]
        lim=offset@mat+extents@np.abs(mat)
        lim[:,:,0]-=.04;lim[:,:,1]+=520.
        active=(lim>=0).all(axis=2)
        near=np.sum(np.maximum(0,np.abs(offset[:,12:24])-slabs[12:])**2,axis=2)
        active[:,12:24]&=near<251**2
        z=offset[:,24:]
        along=np.maximum(0,np.abs(normal[:,0]*z[:,:,2]-normal[:,2]*z[:,:,0])-70)
        vertical=np.maximum(0,np.abs(z[:,:,1])-64)
        bank=np.maximum(0,np.abs((normal*z).sum(2))-18)
        dist=np.sqrt(along*along+vertical*vertical+bank*bank)
        for clip,d in zip(active,dist):
            k=np.nonzero(clip[24:])[0]
            slots=k[np.argsort(d[k],kind='stable')]
            used=batch=0
            for j in np.nonzero(clip[:24])[0]:
                if j>=12 and used+price[j]>min(56000,fs.BUDGET-len(k)*shell):continue
                batch+=1;used+=int(price[j])
            root.append(used);draw.append(len(slots)+batch)
            lod=np.searchsorted([132.,255.,345.],d[slots],side='right')
            ideal=quota[slots,lod]
            count=used+int(ideal.sum());requests.append(count)
            if count>fs.BUDGET:
                changes+=1
                for i,j in enumerate(slots):
                    choice=lod[i]
                    room=fs.BUDGET-used-(len(slots)-i-1)*shell
                    while choice<3 and quota[j,choice]>room:choice+=1
                    if choice>lod[i]:
                        forced[lod[i]]+=1
                        nearest[lod[i]]=min(nearest[lod[i]],d[j])
                    used+=int(quota[j,choice])
                count=used
            prices.append(count)
    assert max(prices)<=fs.BUDGET and not forced[0]
    return dict(viewCount=len(s),visibleMax=max(draw),median=int(np.median(prices)),
        triangles95=int(np.percentile(prices,95)),peak=max(prices),peakWish=max(requests),
        rootPeak=max(root),framesOverWish=changes,peakAt=float(s[np.argmax(prices)]),
        reducedGroups=forced.tolist(),
        nearestReduction=[float(v) if np.isfinite(v) else None for v in nearest])

if __name__=='__main__':
    result={}
    for i,name in enumerate(('path','shaft','wide')):
        score=profile(i,2 if '--all' in sys.argv else 12)
        print(name,score,flush=True);result[name]=score
    (OUT/'Walk.json').write_text(json.dumps(result,indent=2),'utf8')
