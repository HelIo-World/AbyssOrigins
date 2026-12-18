"""Drawing space in mm, +x to screen right, +y down, +z towards camera.
Local surfaces use the project's loft/wire and vertex-palette export convention."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
APP=ROOT/'Assets/Moss/Riko'
PROOF=ROOT/'Proof/Riko'
sys.path.insert(0,str(HERE.parent))
import Form as F
from Form import *
F.OUT=APP
def world(p):return ((np.asarray(p)-[0.,1350.,0.])*[.001,-.001,-.001]).astype('f')
F.world=world
HAIR='eddf80'
LEMON='f7eb91'
GOLD='cfae61'
WARM='dab784'
DARK='4f3931'
SKIN='f4d9bd'
FACE='01 Head'
EYES='02 Eyes'
LIPS='03 Expression'
GLASS='04 Glasses'
FRINGE='05 Bangs'
CROWN='06 Helmet'
LAMP='07 Lamp'
TAIL='08 Hair'
NECK='09 Throat'
TOP='10 Cloth'
COAT='11 Jacket'
TRIM='12 Jacket stitching'
SLEEVES='13 Sleeve'
CUFF='14 Bracelet'
ARM='15 Arm'
GLOVE='16 Glove'
FINGER='17 Fingers'
BADGE='18 Whistle'
BELT='19 Belt'
PACK='20 Satchel'
SHORT='21 Shorts'
SOCK='22 Stocking'
BOOT='23 Boots'
DEC='24 Fasteners'

def tagged(after, bind, **params):
    for obj in data[after:]:
        obj.setdefault('bind',bind)
        obj.update(params)
def add_shape(o,tag,xyz):
    assert tag in (1,2)
    xyz=np.array(xyz,'d').reshape(-1,3)
    assert np.isfinite(xyz).all() and len(xyz)==len(o['p'])
    o.update(shape=xyz,channel=tag)
    return o

def circle(x,y,z,rx,ry,depth,radius=1,steps=36,a0=0,a1=2*pi):
    return [(x+rx*sin(t),y+ry*cos(t),z+depth*cos(t),radius) for t in np.linspace(a0,a1,steps,endpoint=abs(a1-a0-2*pi)>.001)]
def ring(name,path,c,group,kind=12,seg=6,k=1,**kw):
    return wire(name,path,c,group=group,closed=True,kind=kind,seg=seg,k=k,**kw)
def bead(name,point,d,c,group,kind=10,ink=.5,seg=12,steps=7,**kw):
    v=(d,d,d) if isinstance(d,(int,float)) else d
    return egg(name,point,v,c,kind,ink,group,seg=seg,steps=steps,**kw)
def gap(t,center,scale):return np.exp(-((t-center)/scale)**2)
def cross(p):return np.stack(np.broadcast_arrays(*p),axis=-1)
def loft_depth(rows,x,y):
    # Uses the same interpolated exponents as the horizontal drawing rings.
    r,z,d=[np.interp(y,rows[:,0],rows[:,k]) for k in (1,2,3)]
    cx=np.interp(y,rows[:,0],rows[:,4]) if rows.shape[1]>4 else 0.
    power=np.interp(y,rows[:,0],rows[:,5]) if rows.shape[1]>5 else 1.
    ratio=abs(x-cx)/np.maximum(.01,r)
    return z+d*np.maximum(.00001,1.-ratio**(2./power))**(.5*power)
def transform(obj,fn):
    obj['p']=fn(obj['p'].copy())
    return obj
def contour(name,nodepath,c,g,kind=12,seg=6,k=2):
    return wire(name,nodepath,c,group=g,seg=seg,k=k,kind=kind)

def strap(name,path,c,g,kind=4,k=3,seg=12,ink=.68,bevel=.53,guide=(0,0,1),**kw):
    return sweep(name,path,c,kind,ink,g,k=k,seg=seg,power=bevel,guide=guide,**kw)
def line_on(name,path,fn,dz,c,g,r=.6,kind=12,k=3,seg=6):
    p=spline([list(row) if len(row)>2 else [*row,r] for row in path],k)
    x,y,w=p.T
    return wire(name,np.column_stack((x,y,fn(x,y)+dz,w)),c,group=g,k=1,seg=seg,kind=kind)
def tube(name,path,c,kind,ink,g,k=3,seg=24,fn=None,paint=None,power=1.):
    return sweep(name,path,c,kind,ink,g,k=k,seg=seg,power=power,fn=fn,paint=paint)

def onside(pts,s):
    return [tuple([s*p[0],*p[1:]]) for p in pts]

# Right-hand jewellery and glove are on -X in the front view.
def arm_side(s,code):return code+('.R' if s<0 else '.L')
def pos(n):return np.asarray(n,dtype='d')
