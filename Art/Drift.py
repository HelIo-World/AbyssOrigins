"""Windward flower runs amongst cool patches of short grass. Positions are
unchanged on surviving seeds so the GPU's three levels stay perfectly aligned."""
from Geo import *
import Basin
def ecology(batch):
    q=batch.copy()
    x,z=q[:,0].astype('d'),q[:,2].astype('d')
    bank,stage=Basin.creeks(x,z)
    humidity=soft(1.67,.24,bank)
    patch=field(x,z,.469,7)
    clusters=field(x,z,1.73,44)
    fine=field(x,z,3.45,71)
    glade=gaussian(x,z,-1.3,-.18,3.1,2.56)
    memorial=np.maximum(gaussian(x,z,-6.66,4.91,2.52,1.36),gaussian(x,z,-6.64,4.743,1.84,1.31,3))
    grassGap=gaussian(x,z,.68,1.59,1.49,2.563)+.586*gaussian(x,z,-3.65,2.93,1.72,1.723)
    streak=.52*patch+.32*clusters+.19*fine+.161*np.cos(z*2.31+.94*x+field(x,z,1.3,5)*2.8)
    intensity=streak+.084*glade-.65*grassGap+.71*memorial-.12*humidity
    bloom=soft(-.39,.352,intensity)
    p=.202+.798*soft(-.465,.126,intensity)
    # An open skirt in the deep stream bed would float over missing stems in LOD2.
    wet=q[:,1]<stage-.023
    keep=(np.random.default_rng(103).random(len(q))<p)&~wet
    near=soft(.398,.853,rad(x+1.25,z+.05))
    q[:,3]*=(.766+.296*bloom+.122*fine)*(.86+.146*near)
    q[:,3]*=1.+.14*memorial
    tint=field(x,z,.267,113)*.043
    q[:,8:11]*=np.stack([.996+tint,.998-.5*np.abs(tint),.982-tint],-1)
    # Coherent lean within a patch rather than independent random yaw jitter.
    q[:,4:7]=norm(q[:,4:7]+point(.083*patch,.0,.087*clusters-.031*patch))
    print('ORIGIN bloom ground',len(q),int(keep.sum()),'submerged',int(wet.sum()),'mean',float(q[keep,3].mean()))
    return q[keep]
def shore(batch):
    q=batch.copy()
    x,z=q[:,0],q[:,2]
    d,h=Basin.creeks(x,z)
    moist=soft(1.04,0.,d)
    q[:,3]*=.91+.247*moist+.163*field(x,z,.827,1)
    q[:,8:11]*=np.stack([.971-.18*moist,.932+.091*moist,.938+.369*moist],axis=1)
    return q[q[:,1]>h-.048]
