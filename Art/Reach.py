"""Measure possible key angles through the actual, open canopy."""
from pathlib import Path
import sys,struct
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Geo import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import Basin as land

def binary(file='Vale'):
    with (OUT/(file+'.meshbin')).open('rb') as stream:
        fmt,v,t,s=struct.unpack('<4sIII',stream.read(16))
        a=np.fromfile(stream,dtype=vertex,count=v)
        b=np.fromfile(stream,dtype='<i4',count=t*3).reshape(-1,3)
    return a,b
def bvh(a,b):
    return BVHTree.FromPolygons(a['position'].tolist(),b.tolist(),all_triangles=True)
def probe():
    a,b=binary()
    tree=bvh(a,b)
    x,z=np.meshgrid(np.linspace(-12.7,13.8,47),np.linspace(-4.91,20.903,41))
    c=land.landpoint(x,z,.096)
    p=c.reshape(-1,3)
    loc=[Vector(q) for q in p]
    eye=Vector([-1.25,1.321,-.05])
    cast=tree.ray_cast
    meadow=gaussian(x,z,-.77,5.4,9.66,10.17)
    face=gaussian(x,z,-1.13,.1,1.63,1.71)
    arch=gaussian(x,z,4.3,11.6,4.,3.5)
    rise=gaussian(x,z,-6.1,12.5,5.4,5.7)
    foot=gaussian(x,z,4.6,-1.,4.,6.1)
    # Areas of sun are most welcome in the centre of the glade.
    def result(val,c):return (val*c).sum()/max(.001,c.sum())
    records=[]
    for pitch in [37,42,46,50,53,56,59,62,65,68,72,75,78,81]:
        for yaw in range(-172,179,8):
            ph=radians(yaw);el=radians(pitch)
            d=Vector([sin(ph)*cos(el),sin(el),cos(ph)*cos(el)])
            h=float(cast(eye,d,85.)[0] is None)
            f=np.fromiter((cast(pt,d,85.)[0] is None for pt in loc),int,len(p)).reshape(x.shape)
            m,r,b,g,j=[result(f,a) for a in [meadow,face,rise,arch,foot]]
            score=1.16*m+1.12*b+.46*r+.33*h+.192*g-.15*j+.23*abs(d[0])+.088*(d[0]<0.)-.07*abs(56-pitch)/15.
            records.append((score,pitch,yaw,np.array(d),m,r,b,g,j,h,f))
    records.sort(key=lambda r:-r[0])
    seen=[]
    for k,r in enumerate(records):
        if min([999]+[abs(r[1]-a)+abs(r[2]-b) for a,b in seen])<=14:continue
        seen.append(r[1:3])
        print('SUN',k,round(r[0],2),r[1],r[2],r[3].round(4),np.array(r[4:-1]).round(3),flush=True)
        if len(seen)>=8:break
    from collections import Counter
    ledger=json.loads((D/'Vale-sets.json').read_text())
    limits=np.array([r[0] for r in ledger])
    for pitch,yaw in [(68,52),(72,44),(59,-140),(65,-41)]:
        ph=radians(yaw);el=radians(pitch)
        d=Vector([sin(ph)*cos(el),sin(el),cos(ph)*cos(el)])
        hits=Counter()
        for pt in loc:
            if pt.y>3.1:continue
            loc0,n,idx,depth=cast(pt,d,85.)
            obj='Sun' if idx is None else ledger[np.searchsorted(limits,idx,'right')][-1]
            hits.update([obj])
        print('Coverage',pitch,yaw,hits.most_common(8))
    print('Elevation seam',flush=True)
    t=np.linspace(0,1,14);X,Z=land.path(t)
    print(np.stack([X,Z,land.height(X,Z),1.137+3.103*t],-1).round(3))
    (D/'reach.txt').write_text(''.join('\n'.join(''.join('#' if x else ' ' for x in z) for z in a[-1][::-1])+'\n\n' for a in records[:4]))
if __name__=='__main__':probe()

