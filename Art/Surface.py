"""Building blocks for local material authoring. Deterministic periodic scalar fields.
RGBA are masks in linear space. No lighting, photographs or source renders baked in."""
from pathlib import Path
import math,sys
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
root=Path(__file__).resolve().parents[1]
out=root/'Assets'/'Moss'/'Models'
def saturate(v):return np.clip(v,0.,1.)
def soft(a,b,v):
    q=saturate((v-a)/(b-a))
    return q*q*(3.-2.*q)
def patch(n,seed):
    global rng,X,Y,N,tau
    tau=math.tau;N=n
    rng=np.random.default_rng(seed)
    Y,X=np.mgrid[:n,:n].astype('f')/n
def field(u,v,x=None,y=None,order=3):
    base=rng.normal(0.,1.,(v,u)).astype('f')
    return map_coordinates(base,[(Y if y is None else y)*v,(X if x is None else x)*u],
                            mode='grid-wrap',order=order)
def strokes(count,lo,hi,aspect,angle,spread=.34,skew=.29,shag=.2):
    # Curved double-pointed brush. The change in pressure moves the
    # thickest section towards the trailing end. Periodic at the border.
    result=np.zeros_like(X)
    for i in range(count):
        x,y=rng.integers(0,N,2)
        a=rng.normal(angle,spread)
        h=math.exp(rng.uniform(math.log(lo),math.log(hi)))*N
        w=max(.64,h*aspect*rng.uniform(.5,1.38))
        si=math.sin(a);cs=math.cos(a)
        dx=int(h*abs(si)+w*1.9+1)
        dy=int(h*abs(cs)+w*1.9+1)
        Y1,X1=np.ogrid[-dy:dy+1,-dx:dx+1]
        xx=(X1*cs+Y1*si)/w
        yy=(Y1*cs-X1*si)/h
        xx+=rng.uniform(-skew,skew)*yy*yy
        pressure=(1.-yy**2)*(.87+.26*yy)
        t=np.maximum(0.,np.minimum(1.,(.18+pressure-abs(xx))*min(5.,w*1.4)))
        v=t*float(rng.uniform(.44,1.))*(1.+shag*np.sin(13.*xx+yy))
        ix=((y+Y1)%N,(x+X1)%N)
        result[ix]=np.maximum(result[ix],v)
    return result
def put(name,*channels):
    values=np.stack(channels,axis=2)
    assert values.shape==(N,N,4) and np.isfinite(values).all()
    target=out/(name+'.tint')
    np.rint(saturate(values)*255).astype('u1').tofile(target)
    print('MATERIAL',name,N,np.round(values.mean((0,1)),3),np.round(values.std((0,1)),3))
def wood():
    patch(1024,5919)
    # Asymmetric strips of splitting bark: a thin shaded cleft, a broad
    # exposed plane, and interrupted dry pigment along the raised edge.
    u=X+field(4,3)*.016+field(9,6)*.005+field(17,18)*.0028+field(52,37)*.00088
    v=Y+.021*field(7,5)+.006*field(32,12)
    knots=field(6,5,u,v)
    strand=field(29,6,u,v)
    rings=u*17+.41*field(9,4,u,v)+.106*field(25,8,u,v)+.046*field(80,41,u,v)
    edge=(rings+.5)%1.-.5
    dark=np.exp(-np.abs(edge)*24)*soft(-1.29,.23,field(28,7,u,v))
    sharp=np.exp(-np.abs(edge-.066)*17.)*soft(-.81,.68,strand)
    base=.499+.093*strand+.058*field(86,10,u,v)+.023*field(202,48,u,v)
    base+=.046*knots-.492*dark+.241*sharp-.118*soft(.89,1.55,field(79,19,u,v))
    run=strokes(3700,.004,.061,.081,-.04,.181,1.46)
    # Flake clusters follow larger crack weathering. Regroup into
    # two distinct shade shapes, with a few separate points of colour.
    fleck=strokes(21000,.0017,.014,.356,-.56,.511,.42)
    torn=strokes(5100,.006,.028,.28,-.77,.44,.68)
    broken=field(11,12,u,v)*.16+field(32,42)*.098+field(61,54)*.031
    lichen=.36+.69*fleck+.25*torn+.09*knots+.34*broken
    put('Bast',base,.35+.55*run+.19*sharp+.048*strand,.45+broken+.156*torn+.08*fleck,lichen)
def garment():
    patch(512,7912)
    u=X+.0058*field(6,4)+.0017*field(18,11)
    v=Y+.0031*field(6,9)
    grain=field(42,6,u,v)*.103+field(91,11,u,v)*.077+field(127,49,u,v)*.033
    dry=strokes(2040,.003,.039,.093,.04,.18,.89)
    split=strokes(1250,.003,.059,.068,.0,.084,.71)
    wear=field(13,13)*.091+field(45,46)*.053+field(151,128)*.041
    # Diagonal twill. Thin highlights are allowed to average into mipmaps.
    warp=np.cos(tau*72*u)
    weft=np.sin(tau*79*v)
    rep=np.sin(tau*(24*u+26*v))
    stitch=.241*np.where(rep>0.,warp,weft)+.072*rep+.028*(warp+weft)
    nap=strokes(3400,.005,.059,.086,.077,.192,1.16)
    fine=field(189,21,u,v)
    put('Twine',.48+grain+.3*dry-.326*split,.5+stitch+.44*wear,.337+.62*nap+fine*.057,.5+wear+.37*dry)
if __name__=='__main__':
    out.mkdir(parents=True,exist_ok=True)
    wood();garment()

