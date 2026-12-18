"""Check player-space frustum envelopes after ground vegetation bends.

Uses the original dispatch radius, without the optional tile margin. Cases
with loose global bounds are tightened per seed, then restricted to the
actual interpolation domain of TrailGround.CanStand. No rendering required.
"""
import struct
import numpy as np
from OrbitPlants import plants,MODELS
from HerbLoadReport import dump,ROOT

OUT=ROOT/'Proof/HerbLoadSurvey'


def reach(points):
    b=(ROOT/'Assets/Resources/Trail.bytes').read_bytes()
    m,v,t,n,l,w,h,x,z,s=struct.unpack_from('<7i3f',b)
    assert m==0x314c5254
    d=np.frombuffer(b,dtype='<i2',count=w*h,offset=40+12*(v+t)+32*n).reshape(h,w)
    jj,ii=np.nonzero(d>=0)
    xz=np.column_stack((x+ii/s,z+jj/s))
    # Each point in the interpolated field that can be occupied is within
    # one cell diagonal of at least one non-negative corner.
    return np.array([np.sqrt(np.sum((xz-q)**2,axis=1).min())-np.sqrt(2)/s for q in points[:,[0,2]]])

def pressed_extent(data,p,coarse,bounded=False):
    # Max over foot directions by aligning the horizontal push with xz.
    # For a fixed positive height, the norm is convex in press. For fixed
    # press, it is convex on each half of the wind interval split at y=0.
    # A zero crossing is bounded by the unpressed endpoint norms.
    result=np.zeros(len(data),'d')
    direction=np.array([.974,-.092,.511],'d')
    factor=np.clip(p[:,1]*7,0,1)
    scale=np.maximum(p[:,1],0)*factor
    indices=np.flatnonzero(coarse<.005)
    for off in range(0,len(indices),128):
        ii=indices[off:off+128]
        seeds=data[ii].astype('d')
        up=seeds[:,4:7]
        ax=np.where((np.abs(up[:,2])<.85)[:,None],[0.,0.,1.],[1.,0.,0.])
        u=np.cross(up,ax)
        u/=np.linalg.norm(u,axis=1,keepdims=True)
        v=np.cross(u,up)
        cs,sn=np.cos(seeds[:,7,None]),np.sin(seeds[:,7,None])
        basis=np.stack((u*cs-v*sn,up,v*cs+u*sn),axis=1)
        local=p@basis
        worst=np.zeros(len(ii))
        press=1.
        if bounded:
            near=reach(seeds)
            t=np.clip((np.maximum(0,near)**2-.045)/(.303-.045),0,1)
            press=(1-t*t*(3-2*t))[:,None]
        for breeze in (-.167,.167):
            force=breeze*seeds[:,11,None]*scale
            q=local+force[:,:,None]*direction
            horizontal=np.hypot(q[:,:,0],q[:,:,2])
            lift=np.maximum(q[:,:,1],0)*factor*press
            worst=np.maximum(worst,np.hypot(horizontal,q[:,:,1]).max(axis=1))
            worst=np.maximum(worst,np.hypot(horizontal+.672*lift,q[:,:,1]-.723*lift).max(axis=1))
        result[ii]=worst*seeds[:,3]
    return result,indices

def radii(data,bed,titles,moving,radius):
    # Under the authored basis every rotation has operator norm at most
    # max(1,|up|). The sum of absolute wind coefficients is 0.167. This bound
    # covers all phases and all leaves, including partially blended levels.
    result=[]
    for i,name in enumerate(titles):
        take=bed==i
        axis=max(1.,float(np.linalg.norm(data[take,4:7].astype('d'),axis=1).max()))
        strength=0. if moving[take].all() else float(np.max(np.abs(data[take,11])))
        for j in range(3):
            b=(MODELS/(name+str(j)+'.meshbin')).read_bytes()
            count=int.from_bytes(b[4:8],'little')
            p=np.frombuffer(b,np.uint8,count*40,16).reshape(count,40)[:,:12].copy().view('<f4').astype('d')
            wind=.167*strength*np.linalg.norm([.974,-.092,.511])
            limit=np.max(axis*np.linalg.norm(p,axis=1)+wind*np.maximum(p[:,1],0)*np.clip(p[:,1]*7,0,1))
            parts=np.frombuffer(b,np.uint8,count*40,16).reshape(count,40)[:,32:34].copy().view('<f2')
            bends=bool((parts<=55).any())
            if bends:
                # Upper bound for any push direction and any press from 0 to 1.
                limit*=np.linalg.norm([[1,.672],[0,1-.723]],ord=2)
            seeds=data[take];r=radius[take].astype('d')
            gap=r-limit*seeds[:,3].astype('d')
            exact=restricted=0
            if bends and np.any(gap<.005):
                d,ii=pressed_extent(seeds,p,gap)
                gap[ii]=r[ii]-d[ii]
                exact=len(ii)
                if np.any(gap<.005):
                    d,ii=pressed_extent(seeds,p,gap,True)
                    gap[ii]=r[ii]-d[ii]
                    restricted=len(ii)
            result.append(dict(bed=name,lod=j,vertices=count,instances=len(gap),
                bends=int(bends),exact=exact,domain_check=restricted,
                lower_bound_m=round(float(gap.min()),7),violations=int((gap<=.001).sum())))
    OUT.mkdir(exist_ok=True,parents=True)
    dump(OUT,'foot-radius',result)
    print('Checked',sum(r['instances'] for r in result),
          'seed / LOD combinations. Refined',sum(r['exact'] for r in result),
          'per seed. Domain checks',sum(r['domain_check'] for r in result),
          'minimum conservative bound',min(r['lower_bound_m'] for r in result))
    if any(q['violations'] for q in result):raise RuntimeError('Review conservative seed envelope')


def run():
    shader=(MODELS.parent/'HerbLoadGrow.hlsl').read_text('utf-8-sig')
    for expr in ('kind<=55','smoothstep(.045,.303','press*.672','press*.723',
                 'float3(.974,-.092,.511)','saturate(h*7.'):
        if expr not in shader:raise ValueError('Update deformation proof for '+expr)
    data,bed,titles,moving,_,radius,*_=plants()
    radii(data,bed,titles,moving,radius)


if __name__=='__main__':
    run()
