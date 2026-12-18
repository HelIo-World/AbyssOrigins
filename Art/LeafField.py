"""Parametric venation and petal ribs in a single linear, mipmapped UV field.
R undercut, G ridge, B wax variation, A radial rays of a white corolla."""
from pathlib import Path
from scipy.ndimage import gaussian_filter
import numpy as np
N=512
r=np.random.default_rng(215)
x,y=np.meshgrid((np.arange(N)+.5)*2./N-1.,(np.arange(N)+.5)/N)
s=np.abs(x)
def smooth(b):
    q=np.clip(b,0.,1.)
    return (3.-2.*q)*q*q
def band(dx,w):return np.exp(-np.square(dx/w))
def matte(period):
    a=gaussian_filter(r.normal(size=(N,N)),period,mode='wrap')
    return a/max(a.std(),.0001)
w=1.-smooth(y)
grain=matte((2,1))
wax=.492+matte(33)*.108+matte((9,5))*.051+grain*.027+.008*matte(.75)
ridge=band(x,.012+.03*w)
cut=.58*band(s-(.027+.016*w),.043)+.131*band(s-.71,.29)
petal=band(x,.028)*.39
for side in (-1,1):
    t=x*side
    skew=.0026*grain*np.sin(t*10.)
    for j in range(9):
        origin=.06+j*.091+r.uniform(-.013,.013)
        slope=r.uniform(.095,.153)*(1.18-origin*.61)
        stem=origin+slope*t**2+slope*.44*t
        g=(t>0)*(.915-.32*smooth(t))*(1.-smooth((t-.83)*6.))
        dy=y-stem+skew
        cut+=g*band(dy-.013,.014)*.41
        ridge+=g*band(dy,.0062)*.587
        for q in [.265,.59]:
            h=np.clip((t-q)/.32,0.,1.)
            yy=dy-.073*(h*.59+.47*h**2)
            ridge+=g*4*h*(1-h)*band(yy,.0032)*.266
    for j in range(6):
        a0=(j+.51)/6
        x0=a0*(.44+.53*smooth(y*1.5))+.023*np.sin(6.*y+2.3*j)+.017*np.sin(3.4*y+j)
        line=band(t-x0,.022+r.uniform(-.005,.011))
        flares=band(t-x0+.033,.024)
        petal+=line*.42-flares*.226
cut+=np.maximum(0.,matte(6)-1.4)*.11
arrays=np.stack([cut,ridge,wax,.415+petal+.037*grain],axis=-1)
out=Path(__file__).parent.parent/'Assets/Moss/Models/Thallus.tint'
np.rint(np.clip(arrays,0.,1.)*255).astype('u1').tofile(out)
print('ORIGIN Leaf field',N)
