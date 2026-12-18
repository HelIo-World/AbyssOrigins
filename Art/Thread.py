"""Local river flow from a 2-D stream function, advected along the surveyed banks.
Normalize flux by channel width. The gradient is perpendicular to local flow.
Encode x,z velocity, column depth and signed bank distance, in linear space."""
from pathlib import Path
import json,numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
src=Path(__file__).parent
archive=np.load(src/'cache/Stream.npz')
step=float(archive['cell'])
h=archive['d'];lat=archive['lateral'];width=archive['width']
def smooth(a,b,x):
    f=np.clip((x-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)
def dist(wall):return distance_transform_edt(~wall)*step
wet=(h>.002)&(abs(lat)<width+.31)
d=dist(~wet)-dist(wet)
left=dist((~wet)&(lat<0))
right=dist((~wet)&(lat>=0))
phi=left/np.maximum(.01,left+right)
phi=np.where(wet,phi,np.where(lat>0,1.,0.))
along=(1.+lat/width)*.5
for j in range(8):
    phi=np.where(wet,.94*gaussian_filter(phi,.913)+.06*along,phi)
dz,dx=np.gradient(gaussian_filter(phi,1.24),step)
speed=smooth(-.036,.427,h)*.53+.43
speed*=.53+.47*smooth(.0,.227,d)
rate=np.maximum(.19,np.sqrt(dx*dx+dz*dz))
dx=-dx/rate*speed
dz=dz/rate*speed
# x,z travel downstream and flow into the new view, in metres per second.
packed=np.stack([.5+dz*.489,.5+dx*.489,h/.72+.121,.416+d*.794],axis=2)
target=src.parent/'Assets/Moss/Models/Current.tint'
np.rint(np.clip(packed,0.,1.)*255).astype('u1').tofile(target)
report=dict(survey=str(archive['key']),pixels=len(d),spacing=step,extent=[-18,-11,18,25],samples=int(wet.sum()),wetSquareMeters=round(float(wet.sum()*step**2),2),meanSpeed=float(np.mean(np.sqrt(dx[wet]**2+dz[wet]**2))))
(src/'Stream.json').write_text(json.dumps(report,indent=2))
print('ORIGIN stream',report)
