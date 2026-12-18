"""Landmark workshop. Unity coordinates in metres, Y up, entrance on -Z.
Every draw operation remains a named editable Blender part. MSH1 combines
the parts at export only, using our existing studio vertex layout.
"""
from pathlib import Path
import sys, os
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
sys.path.insert(0,str(ROOT.parent))
from Geo import *
import Form

SHELL=101;BARK=102;MOSS=103;LEAF=104;FLOWER=105
ICE=106;QUARTZ=107;ROCK=108;POND=109;FALL=110
BRONZE=111;WOOD=112;FABRIC=113;PAPER=114;LIGHT=115
GLASS=116;ENAMEL=117;CANDLE=118;THREAD=119
MAT_NAMES=('Fibre','Wet stem','Moss','Leaves','Petals','Frost','Ore',
           'Stone','Pool','Ribbon water','Copper','Walnut','Textile','Pages',
           'Spores','Blown glass','Glaze','Hearth','Wicker')
UP=Yup;RIGHT=v(1,0,0);BACK=v(0,0,1);FRONT=-BACK
TAU=2*pi

def rot_y(a):
    return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def rot_x(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def rot_z(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def arm(a):return np.array([sin(a),0,cos(a)])
def side(a):return np.array([cos(a),0,-sin(a)])
def hue(a,b,t):return mix(col(a),col(b),range01(np.asarray(t))[...,None])
def sphere_space(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def damp(o,amount):
    o['c']*=np.asarray(amount).reshape(-1,1)
    return o
def space(o):return (o['p']-[0.,1218.,0.])*[.001,-.001,-.001]
def transform(seq,center=(0.,0.,0.),rot=np.eye(3),scale=(1.,1.,1.)):
    for o in seq:
        o['p']=native((space(o)*scale)@rot.T+center)
        if o['n'] is not None:
            o['n']=norm((o['n']*flipYZ/scale)@rot.T)*flipYZ
def set_look(o,c,uv=None):
    o['c']=np.broadcast_to(col(c).reshape(-1,3),o['c'].shape).copy()
    if uv is not None:o['uv']=np.asarray(uv).reshape(-1,2)
    return o
def palette_y(o,a,b,x=0,y=1):
    t=space(o)[:,1]
    return set_look(o,hue(a,b,soft(x,y,t)))
def periodic(d):return np.arctan2(np.sin(d),np.cos(d))
def radial(rng):
    a=rng.uniform(-pi,pi)
    return arm(a)
def curve_uv(t,s):return np.stack(np.broadcast_arrays(t,s),axis=-1)
def colors(c,p):
    return np.broadcast_to(col(c),p.shape).copy()
def spheres(p1,p2,segment):
    return mix(p1,p2,np.linspace(0,1,segment)[:,None])

class Sketch:
    def __init__(self,far,seed=1234):
        self.far=far
        self.rng=np.random.default_rng(seed)
        self.group='01 Crown'
    def n(self,full,low):return low if self.far else full
    def mesh(self,name,p,c,kind,loop=False,closed=False,st=None,n=None,flip=False,weight=0.):
        h,w,_=p.shape
        if st is None:
            j,i=np.mgrid[:h,:w]
            st=curve_uv(i/max(1,w-1+int(loop)),j/max(1,h-1+int(closed)))
        if np.ndim(c) not in (0,1):c=np.broadcast_to(c,p.shape)
        return addmesh(name,p,quads(h,w,loop,closed),c,kind,self.group,st=st,n=n,reverse=flip,weight=weight)
    def pipe(self,name,path,c,kind=BARK,seg=8,k=2,axis=BACK,rough=0.,power=1.,twist=0.,loop=False,paint=None):
        r=spline(path,k,loop)
        spine=r[:,:3]
        tangent=norm(np.roll(spine,-1,axis=0)-np.roll(spine,1,axis=0)) if loop else norm(np.gradient(spine,axis=0))
        u,w=axes(tangent,axis)
        a=np.arange(seg)[None,:]*TAU/seg
        dist=np.r_[0.,np.cumsum(magnitude(np.diff(spine,axis=0)))][:,None]
        t=dist/max(dist[-1,0],1.e-8)
        a=a+twist*t
        size=r[:,3:4].clip(.0001)
        depth=r[:,4:5].clip(.0001) if r.shape[1]>4 else size
        if rough:
            phase=spine[0,0]*3+spine[0,1]*5
            irregular=1.+rough*(np.sin(3*a+t*4.+phase)+.57*np.sin(5*a-3*t)+.34*np.cos(9*a+1.2+t*2.5))
            size=size*irregular;depth=depth*irregular
        p=spine[:,None,:]+(size*signed(np.sin(a),power))[...,None]*u+(depth*signed(np.cos(a),power))[...,None]*w
        if paint is not None:c=paint(p,t,a)
        return self.mesh(name,p,c,kind,loop=True,closed=loop,st=curve_uv(a/TAU,dist))
    def stroke(self,name,points,width,c,kind=BARK,seg=7,k=2,loop=False,axis=BACK):
        path=np.column_stack((points,np.broadcast_to(width,(len(points),))))
        return self.pipe(name,path,c,kind,seg,k,axis,loop=loop)
    def ellipse(self,name,center,rx,ry,width,c,kind=BRONZE,axes=(RIGHT,UP),steps=30,seg=8,span=(0,TAU)):
        full=abs(abs(span[1]-span[0])-TAU)<1.e-4
        t=np.linspace(*span,steps,endpoint=not full)[:,None]
        path=center+axes[0]*np.cos(t)*rx+axes[1]*np.sin(t)*ry
        return self.stroke(name,path,width,c,kind,seg,1,full,norm(np.cross(*axes)))
    def lathe(self,name,org,rows,c,kind=BARK,seg=12,k=1,frame=np.eye(3),power=1.,phase=0.,paint=None,flip=False):
        """Rows are (height, radius[, depth[, shift_x,shift_z]])."""
        r=spline(rows,k)
        a=np.arange(seg)[None,:]*TAU/seg+phase
        t=np.linspace(0.,1.,len(r))[:,None]
        x=r[:,1:2].clip(.0001)*signed(np.sin(a),power)
        z=(r[:,2:3] if r.shape[1]>2 else r[:,1:2]).clip(.0001)*signed(np.cos(a),power)
        if r.shape[1]>3:x+=r[:,3:4];z+=r[:,4:5]
        p=point(x,r[:,0:1],z)@frame.T+org
        if paint is not None:c=paint(p,t,a)
        return self.mesh(name,p,c,kind,loop=True,flip=flip)
    def orb(self,name,org,radii,c,kind=BARK,seg=10,k=7,frame=np.eye(3),power=1.,ruffle=0.,paint=None,weight=0.):
        a=np.arange(seg)[None,:]*TAU/seg
        e=np.linspace(-pi*.5+.007,pi*.5-.007,k)[:,None]
        b=signed(np.cos(e),power)
        p=point(signed(np.sin(a),power)*b,signed(np.sin(e),power),signed(np.cos(a),power)*b)
        if ruffle:
            n=1.+ruffle*(np.sin(3*a+org[0]*2.3+e)+.4*np.cos(a*5+org[2]-2*e)+.22*np.cos(a*9+org[1]*3))*np.cos(e)
            p=p*n[...,None]
        p=(p*radii)@frame.T+org
        if paint is not None:c=paint(p,(e+pi*.5)/pi,a)
        return self.mesh(name,p,c,kind,loop=True,weight=weight)
    def timber(self,name,org,dims,c,kind=WOOD,frame=np.eye(3),bevel=.012,shade=1.,lean=0):
        """Sawn block with plane normals, a chipped bevel and grain along first axis."""
        x,y,z=np.asarray(dims)*.5
        b=min(bevel,min(x,y,z)*.49)
        # Build six faces, twelve bevels and eight corner triangles in a single patch
        size=np.array((x,y,z))
        ps=[];uv=[];ns=[];faces=[];gain=[]
        def strip(pts,normal,k):
            N=unit(normal);start=len(ps)
            if np.dot(np.cross(pts[1]-pts[0],pts[2]-pts[0]),N)<0:pts=pts[::-1]
            ps.extend(pts);ns.extend([N]*len(pts))
            gain.extend([k]*len(pts))
            faces.append((start,start+1,start+2))
            if len(pts)==4:faces.append((start+2,start+3,start))
            for q in pts:
                uv.append((q[0]+q[2]*abs(N[0]),q[2]*abs(N[1])+q[1]))
        I=np.eye(3)
        for i in range(3):
            j=(i+1)%3;l=(i+2)%3
            for a in (1,-1):
                u=a*I[i];center=u*size[i]
                w=I[j]*(size[j]-b);d=I[l]*(size[l]-b)
                strip([center-w-d,center+w-d,center+w+d,center-w+d],u,shade)
                if b:
                    for h in (1,-1):
                        n=h*I[j];p=center+n*(size[j]-b);r=p+(n-u)*b
                        strip([p+d,p-d,r-d,r+d],u+n,1.056*shade)
        if b:
            for x in (1,-1):
                for y in (1,-1):
                    for z in (1,-1):
                        n=np.array((x,y,z))
                        strip([n*(size-b+q*b) for q in I],n,1.074*shade)
        p=np.array(ps)@frame.T+org
        if lean:p[:,0]+=lean*(p[:,1]-org[1])
        return addmesh(name,p,np.array(faces),np.asarray(gain)[:,None]*col(c),kind,self.group,st=np.array(uv),n=np.array(ns)@frame.T)
    def blade(self,name,start,tip,width,tangent,c0,c1,kind=LEAF,bend=(0,0,0),roll=.35,reach=.75,steps=6,cols=5,phase=.0,lift=0.0,weight=.0):
        """Folded leaf with bowed midrib and alternate broad brush strokes."""
        t=np.linspace(0,1,steps)[:,None]
        u=np.linspace(-1,1,cols)[None,:]
        d=norm(np.array(tip)-start)
        n=norm(np.cross(d,tangent))
        if np.linalg.norm(n)<.005:n=norm(np.cross(d,UP if abs(d[1])<.9 else FRONT))
        side=norm(np.cross(n,d))
        x=width*(.012+np.sin(pi*t).clip(0)**reach*(.68+.56*t))
        spine=mix(start,tip,t)+np.sin(t*pi)*bend
        p=spine[:,None,:]+(x*u)[...,None]*side
        g=(x*(abs(u)*roll+.13*u*np.sin(t*7.+phase)+.048*u*u*np.sin(t*13.+2*u+phase)))[...,None]
        p+=g*n
        c=hue(c0,c1,.04+t*.96+.06*u)+((1.-abs(u))*6.+u*3.)[...,None]
        target=norm(n+UP*lift)
        if np.dot(target,n)<0:target=-target
        nr=norm(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        nr=norm(.67*nr-.33*target)
        return self.mesh(name,p,c,kind,st=curve_uv(u,t),n=nr,weight=weight)



