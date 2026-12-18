"""Small geometry vocabulary in Unity's metre convention. Rendering is real geometry,
including all walls, boughs and the source of the water. No painted billboards."""
from Form import *
import functools
Yup=np.array([0.,1.,0.])
flipYZ=np.array([1.,-1.,-1.])
def native(p):
    return np.asarray(p)*[1000.,-1000.,-1000.]+[0.,1218.,0.]
def point(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)
def v(x,y,z):
    return np.array((x,y,z),dtype='d')
def signedSq(a):
    return np.sum(a*a,axis=-1)
def magnitude(a):
    return np.sqrt(signedSq(a))
def rad(x,y):
    return np.sqrt(x*x+y*y)
def addmesh(name,p,f,c,kind,group,st=None,aux=None,n=None,reverse=False,weight=0.):
    P=native(p)
    nr=None if n is None else n*flipYZ
    return patch(name,P,f,c,kind,weight,group,uv=st,aux=aux,n=nr,flip=reverse)
def sheet(name,p,c,kind,group,wrap=False,st=None,aux=None,n=None,reverse=False,weight=0.):
    h,w,_=p.shape
    if st is None:
        j,i=np.mgrid[:h,:w]
        st=np.stack([i/max(1,w-1+int(wrap)),j/max(1,h-1)],axis=-1)
    return addmesh(name,p,quads(h,w,wrap),c,kind,group,st,aux,n,reverse,weight)
def tube(name,rows,c,kind,group,seg=15,k=3,guide=(0.,0.,1.),rough=0.,twist=0.,seed=0.,fn=None,shade=None,exponent=1.,periodic=False):
    # A tangent frame parallel transported through all the bends of a bough.
    path=spline(rows,k,periodic)
    spine=path[:,:3]
    d=magnitude(np.diff(spine,axis=0))
    length=np.r_[0,np.cumsum(d)][:,None]
    t=length/max(.00001,length[-1,0])
    r=path[:,3:4].clip(.001)
    h=path[:,4:5].clip(.001) if path.shape[1]>4 else r
    tangent=norm(np.roll(spine,-1,axis=0)-np.roll(spine,1,axis=0)) if periodic else norm(np.gradient(spine,axis=0))
    u,v=axes(tangent,guide)
    a=np.arange(seg)[None,:]*2.*pi/seg
    s=seed*.317
    angle=a+twist*t
    b=a+seed*.17
    fillet=np.sin(3.*b+6.23*t+.4)+.61*np.cos(5.*b-5.17*t)+.34*np.cos(8.*b+4.83*t)
    fillet+=.43*np.sin(b+.41*seed+4.5*t)+.19*np.cos(13.*b-3.4*t+.21*np.cos(a*7.))
    R=1.+rough*fillet
    P=spine[:,None,:]+u*(r*R*signed(np.sin(angle),exponent))[...,None]+v*(h*R*signed(np.cos(angle),exponent))[...,None]
    radial=norm(u*(h*np.sin(angle))[...,None]+v*(r*np.cos(angle))[...,None])
    if fn is not None:P=fn(P,t,a,radial)
    if shade is not None:c=shade(P,t,a,radial,fillet)
    segs=np.broadcast_arrays(a/(2.*pi),length)
    obj=sheet(name,P,c,kind,group,True,st=np.stack(segs,-1))
    return obj
def joinpoint(path,d):
    d=np.clip(d,0.,1.)*(len(path)-1)
    i=np.minimum(np.floor(d).astype(int),len(path)-2)
    return mix(path[i],path[i+1],np.asarray(d-i)[...,None])
def blob(name,pos,radii,c,kind,group,rng,segments=11,layers=7,depth=.1,power=.76,lean=0.,slope=0.,paint=None):
    a=np.arange(segments)[None,:]*pi*2/segments
    h=np.linspace(-pi*.5+.025,pi*.5-.025,layers)[:,None]
    f=rng.random()*2*pi
    w=1.+depth*(.65*np.cos(3*a+f)+.51*np.sin(5*a+1.3*h)+.29*np.sin(8*a-h*2.4)+.48*np.sin(3*h+a))
    phi=f+.31*np.sin(h+f)
    r=np.cos(h)**power*w
    x=radii[0]*r*signed(np.sin(a),power)
    z=radii[2]*r*signed(np.cos(a),power)
    y=radii[1]*(signed(np.sin(h),power)+.042*np.sin(f+4.*a+3.*h))+slope*x
    X=x*np.cos(phi)-z*np.sin(phi)+lean*y
    Z=z*np.cos(phi)+x*np.sin(phi)
    p=point(X,y,Z)+pos
    if paint is not None:c=paint(p,a,h,w)
    return sheet(name,p,c,kind,group,True)
def field(x,z,k=1.,seed=0.):
    # Value noise with a continuous first derivative.
    x=x*k+19.374+seed*2.731;z=z*k+22.01+seed*3.468
    m=np.floor(x);n=np.floor(z)
    def rnd(i,j):
        v=np.sin((m+i)*575.3163+(n+j)*351.003+seed*308.71)*11433.291
        return 2.*(v-np.floor(v)) -1.
    a=x-m;b=z-n
    a=a*a*(3.-2.*a);b=b*b*(3.-2.*b)
    return mix(mix(rnd(0,0),rnd(1,0),a),mix(rnd(0,1),rnd(1,1),a),b)
def palette(A,B,t):
    return mix(col(A),col(B),np.clip(t,0,1)[...,None])
def gaussian(x,z,xc,zc,rx,rz,p=1.):
    return np.exp(-(((x-xc)/rx)**2+((z-zc)/rz)**2)**p)
def range01(v):
    return np.clip(v,0.,1.)
def leaf(name,pts,reaches,c,kind,group,forward,lean=0.):
    pts=np.array(pts);t=norm(np.gradient(pts,axis=0))
    u=norm(np.cross(t,np.asarray(forward)))
    v=norm(np.cross(u,t))
    s=np.array([-1.,-.38,0.,.38,1.])[None,:]
    w=np.asarray(reaches)[:,None]
    P=pts[:,None]+(s*w)[...,None]*u[:,None]+(w*(.15*np.abs(s)+lean*s*s))[...,None]*v[:,None]
    return sheet(name,P,color(c,.86+.14*(1.-np.abs(s))+w*0),kind,group)

