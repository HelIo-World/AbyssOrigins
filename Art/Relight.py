"""Second diffuse transfer. Accumulate outgoing radiance of receiving triangles
from a directional first transfer, gather again, storing compact L0 for runtime.
Uses exactly the shipping mesh. First direct sky rays are deliberately excluded.
"""
from pathlib import Path
import sys,time,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Skylight as s
import numpy as np
D=s.D
OUT=s.OUT
rays=80
def sample(coeff,x,n):
    # Trilinear SH evaluation with a bias along the geometric receiving normal.
    pos=(x+.292*n-s.start)*np.array(s.size)/(s.end-s.start)-.5
    u=np.clip(pos,0.,np.array(s.size)-1.001)
    q=np.floor(u).astype('i4')
    f=(u-q).astype('f')
    result=np.zeros_like(x,dtype='f')
    for a in range(8):
        b=np.array([a&1,(a>>1)&1,(a>>2)&1])
        X,Y,Z=(q+b).T
        weight=np.prod(np.where(b,f,1.-f),axis=1)
        adj=coeff[Z,Y,X,:3]
        e=adj[:,:,0]+np.sum(n[:,None,:]*adj[:,:,1:],axis=2)
        result+=np.maximum(e,0.)*weight[:,None]
    return result
def mix_filter(v):
    return s.filter_field(v)
def bake():
    a,b=s.binary()
    model=hashlib.sha256((OUT/'Vale.meshbin').read_bytes()).hexdigest()
    assert json.loads((D/'Skylight.json').read_text())['model']==model
    tree=s.bvh(a,b)
    solar=np.fromfile(OUT/'Blocker.bytes',dtype='<f2').reshape((s.N,s.N)).astype('f')
    sources,beam=s.luminaries(a,b,solar)
    g=s.grid()
    pts=[s.Vector(p) for p in g]
    trace=tree.ray_cast
    count=len(g); limit=21.
    hits=np.empty((rays,count),dtype='<i4')
    first=np.zeros((count,4,4),'f')
    leaf=np.zeros(count,'f')
    near=np.zeros(count,'f')
    start=time.perf_counter()
    for j in range(rays):
        y=1.-2.*(j+.5)/rays
        q=j*2.39996323+.174
        u=np.sqrt(1.-y*y)
        d=np.array([np.cos(q)*u,y,np.sin(q)*u])
        dv=s.Vector(d)
        def shoot():
            for p in pts:
                _,_,idx,t=trace(p,dv,limit)
                if idx is None:yield(-1,limit)
                else:yield(idx,t)
        hit=np.fromiter(shoot(),dtype=[('i','i4'),('t','f4')],count=count)
        index=hit['i'];dist=hit['t']
        hits[j]=index
        moment=np.r_[1.,d*2.].astype('f')
        sky=.18+.82*s.soft(18.,4.,dist)
        incoming=sources[index]*sky[:,None]
        first[:,:3]+=incoming[:,:,None]*moment
        first[:,3,3]+=s.soft(0.,1.04,dist)
        # Coarse ambient interception and group shadowing of the canopy.
        near+=np.exp2(-1.18*dist)
        leaf+=s.soft(0.,.8,y)*s.soft(12.,.75,dist)
        if j%10==9:print('ORIGIN transfer',j+1,'/',rays,'elapsed',round(time.perf_counter()-start,1),flush=True)
    first=mix_filter(first/rays)
    v=s.chroma(a).astype('f')
    transfer=sample(first,a['position'],a['normal'])
    second=np.maximum(transfer*v,0.)
    second*=np.clip(a['data'][:,1].astype('f')[:,None],.02,1.)**.46
    outgoing=np.vstack([second[b].mean(1),np.zeros((1,3),'f')])
    field=np.zeros((count,4,4),'f')
    for idx in hits:
        field[:,:3,0]+=outgoing[idx]
    field[:,3,3]=near
    field[:,3,0]=leaf
    scattered=mix_filter(field/rays)
    color=scattered[...,:3,0]
    occlusion=np.clip(1.-scattered[...,3,3]*1.17-scattered[...,3,0]*.97,0.,1.)
    values=np.percentile(color,[0,5,50,95,99,99.97,100],axis=(0,1,2))
    print('ORIGIN transfer percentiles',np.round(values,6))
    print('ORIGIN hemisphere',np.round(np.percentile(occlusion,[.05,25,50,95,100]),3))
    assert np.isfinite(scattered).all() and values[3,1]>.000001
    rgb=np.clip(np.sqrt(color/.125),0.,1.)
    packed=np.concatenate([rgb,occlusion[...,None]],axis=-1)
    np.rint(packed*255.).astype('u1').tofile(OUT/'Rebound.bytes')
    report=dict(model=model,grid=list(s.size),probes=count,rays=rays,casts=rays*count,seconds=round(time.perf_counter()-start,1),
        base='Surface exitance only from direct sunlight and approximate sky. Omitted direct sky in first probe gather.',
        secondary='SH L1 first transfer evaluated over the geometric hemisphere, triangle gather into indirect L0 RGB',
        encoding='RGB square root over 0.125, alpha hemispherical clearance, linear UNorm8',percentiles=values.tolist())
    (D/'Rebound.json').write_text(json.dumps(report,indent=2))
    print('ORIGIN OK',report['casts'],report['seconds'])
if __name__=='__main__':bake()
