"""Bake seamless scalar fields for the shaft, in texture order (Z,Y,X).

This is a deterministic set of numerical lookup tables. There are no source
images or camera-facing sky paintings. The frame transforms are in HLSL.
"""
from pathlib import Path
import os, json, hashlib
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
HERE=Path(__file__).resolve().parent
REPORT=HERE.parent.parent/'Proof'/'LayerSky'
def wrap(t):return np.asarray(t,dtype='f')
def fade(v):
    a=np.clip(v,0.,1.)
    return a*a*(3.-2.*a)
def rangeOf(x):
    return (x-x.mean())/(max(.001,x.std()))
def field(rng,shape,width):
    return rangeOf(gaussian_filter(wrap(rng.normal(size=shape)),width,mode='wrap'))
def distort(a,coords):
    return map_coordinates(a,coords,order=1,mode='grid-wrap')
def clouds():
    rng=np.random.default_rng(20957)
    size=(96,64,96)
    z,y,x=np.indices(size,dtype='f')
    def form(s):return field(rng,size,(s,s*.64,s))
    bx=2.22*form(6.93)+.73*form(1.87)
    bz=2.74*form(5.37)+.68*form(2.31)
    by=1.73*form(6.07)+.71*form(1.61)
    p=(z+bz,y+by,x+bx)
    # Large billows and narrow streamers. Fold a low-frequency field before
    # introducing the high end to avoid the look of a single noise octave.
    veil=distort(form(7.46),p)
    filament=distort(form(3.14),p)
    erode=abs(distort(form(1.28),p))
    source=rangeOf(.872*veil+.443*filament+.193*form(1.7)-.164*erode+.062*form(.87))
    density=fade(.498+.27*source)
    # Upward and slightly off-axis irradiance baked in the moving medium.
    exposure=.0
    for d,w in ((1.7,.375),(3.7,.291),(6.1,.192),(10.3,.142)):
        exposure+=w*distort(density,(z-.264*d,y+d,x+.32*d))
    rim=fade(.54+.876*(density-exposure))
    flow=fade(.5+.259*rangeOf(filament+.395*form(2.87)))
    feather=fade(.463+.254*form(1.52))
    return np.stack([density,rim,flow,feather],-1)
def streaks():
    rng=np.random.default_rng(62451)
    size=(512,512)
    y,x=np.indices(size,dtype='f')
    def line(a,b=None):return field(rng,size,(a,a if b is None else b))
    bend=14.2*line(31.)+4.07*line(12.)+.937*line(4.8)+.223*line(1.56)
    curl=12.9*line(47.)+3.56*line(12.)+.578*line(2.9)
    cloud=rangeOf(.813*line(44.1)+.574*line(19.6)+.254*line(8.7)+.181*line(4.1)+.105*line(1.4))
    cloud=distort(cloud,(y+curl,x+bend))
    water=rangeOf(.64*line(36.7,14.9)+.483*line(42.2,4.13)+.189*line(19.7,1.69)+.159*line(8.1,.842))
    water=distort(water,(y+curl*.53,x+3.9*line(38.,18.6)+.673*line(8.7,4.3)))
    # Broken ridges, reminiscent of separate refracting wave crests.
    seed=np.zeros((512,512),dtype=bool)
    seed[rng.integers(0,512,622),rng.integers(0,512,622)]=True
    padded=np.tile(~seed,(3,3))
    dist=distance_transform_edt(padded)[512:1024,512:1024].astype('f')
    ridge=rangeOf(dist+2.82*line(16.)+.787*line(3.14))
    foam=distort(ridge,(y+.531*curl,x+.695*bend))
    # Dragged brush channel, lit boulders and fine downpour.
    dragged=rangeOf(.572*line(4.53,9.61)+.39*line(2.28,7.72)+.189*line(.89,3.76)+.119*line(.5))
    grain=distort(dragged,(y+.413*curl,x+bend*.497))
    return np.stack([fade(.5+.226*cloud),fade(.47+.225*water),
                     fade(.455+.223*foam),fade(.499+.218*grain)],-1)
def main():
    REPORT.mkdir(exist_ok=True,parents=True)
    rows={}
    for name,func in [('Convection',clouds),('Silk',streaks)]:
        a=func()
        assert np.all(np.isfinite(a))
        vals=np.rint(a*255.).astype('u1')
        data=vals.tobytes()
        path=HERE/(name+'.raw')
        path.write_bytes(data)
        w=[]
        for j in range(a.ndim-1):
            seam=abs(np.take(a,0,axis=j)-np.take(a,-1,axis=j)).mean()
            avg=abs(np.diff(a,axis=j)).mean()
            factor=float(seam/max(avg,.000001))
            w.append(round(factor,4))
            assert factor<1.55,(name,j,factor)
        row=dict(shape=vals.shape,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),edgeRatio=w,
            mean=a.reshape(-1,4).mean(0).round(3).tolist())
        print(name,row['bytes'],row['sha256'],row['edgeRatio'])
        rows[name]=row
    (REPORT/'Fields.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
if __name__=='__main__':main()
