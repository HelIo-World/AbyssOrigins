"""Compound leaves in metres. Geometry follows a living stem at both LODs.
Keep the same attachment sites and palette. Each spray is a Blender part."""
from Calyx import *

def sprays(s,name,leaves,coarse=False,wind=.26):
    # tip, tangent and midrib bow vary per leaf. On the small mesh the
    # longest two edges and both shoulders survive the simplification.
    if not leaves:return
    start,end,width,side0,bend,c0,c1=list(zip(*leaves))
    start=np.asarray(start)[:,None,:]
    end=np.asarray(end)[:,None,:]
    bend=np.asarray(bend)[:,None,:]
    direction=norm(end-start)
    n=norm(np.cross(direction,np.asarray(side0)[:,None,:]))
    n=np.where(n[:,:,1:2]<0,-n,n)
    tangent=norm(np.cross(n,direction))
    if coarse:
        t=np.array([.0,.51,1,.44])[None,:]
        k=np.array([.0,-1,.0,1])[None,:]
        faces=[(0,1,3),(1,2,3)]
    else:
        t=np.array([.0,.31,.64,.85,1.,.73,.41,.235,.471,.786])[None,:]
        k=np.array([.0,-.877,-1,-.512,.0,.761,1,.633,.0,.0])[None,:]
        faces=[(0,1,8),(1,2,8),(2,9,8),(2,3,9),(3,4,9),
               (4,5,9),(5,6,9),(6,8,9),(6,7,8),(7,0,8)]
    T=t[...,None];K=k[...,None]
    W=np.asarray(width)[:,None,None]*(1.045 if coarse else 1.)
    shape=mix(start,end,T)+bend*np.sin(pi*T)
    x=K+.093*np.sin(6.*T)
    fold=(.237*K*K+.11*K*np.cos(T*7.1)) if not coarse else .028*K*K
    p=shape+W*(x*tangent+n*fold)
    ns=norm(n+(.33*T-.17)*direction-.39*K*tangent+.307*UP)
    colour=mix(np.array(c0)[:,None,:],np.array(c1)[:,None,:],.068+.903*T)
    colour+=.076*colour*K+np.array([9,12,4])*(1.-np.abs(K))*(1.-np.abs(2*T-1.))
    uv=curve_uv(np.broadcast_to(k,p.shape[:-1]),np.broadcast_to(t,p.shape[:-1]))
    tris=np.asarray(faces)[None,:,:]+np.arange(len(leaves))[:,None,None]*k.size
    addmesh(name,p,tris.reshape(-1,3),colour,LEAF,s.group,n=ns,st=uv,weight=wind)

def pinnae(s,pts,thickness,stem,side0,seed,basal,upper,small=False):
    # The paired blades below have opened. At the head they clasp the
    # outside of the curl, successively smaller, like fern scales.
    young=len(pts)-stem
    frond=[]
    N=13 if small else 19
    def sample(a,x):
        i=min(len(pts)-2,max(0,int(x)))
        return mix(a[i],a[i+1],x-i)
    for j in range(N):
        main=j<(5 if small else 7)
        at=(.253+.084*j if not small else .286+.096*j) if main else 1.+(.046 if small else .041)*(j-(5 if small else 7))
        for sign in (-1.,1.):
            k=at+.012*sign+.012*sin(1.913*j+.92*seed+sign*.531)
            idx=k*stem if k<1 else stem+(k-1)*(young-1)
            p=sample(pts,idx)
            t=norm(sample(pts,idx+.38)-sample(pts,idx-.38))
            X=-norm(np.cross(side0,t))
            R=thickness[0]*.77+.23*thickness[stem] if main else sample(thickness,idx)
            v=seed+.743*sign+2.237*j
            radial=norm(side0*(.91*sign)+X*(.41+.68*cos(v) if main else .38+.31*sin(v)))
            if main:
                span=(4.45+.79*sin(v)+.94*cos(j*1.41))*R
                drift=span*(radial+t*(.69+.27*cos(v)))
                tangent=norm(X-.41*t+.21*sign*side0)
                b=span*(.238*t+.061*X-.126*radial)
                base=p+radial*.636*R
                width=span*(.214+.021*cos(seed+j))
                light=.49+.314*k+.124*cos(v)
            else:
                span=R*(2.56+.37*sin(v))*(1.-.43*soft(1.,1.49,k))
                base=p+.88*radial*R
                drift=span*(.37*radial+1.07*t+.018*X)
                tangent=norm(X-.7*sign*side0-.29*t)
                b=span*(.137*radial+.065*X)
                width=span*.217
                light=.76+.187*cos(v)
            shade=hue(basal,upper,.11+.13*sin(v))
            sun=hue(basal,upper,light)
            sun=mix(sun,col('c9da75'),(.071 if main else .189)+.055*cos(v))
            frond.append((base,base+drift,width,tangent,b,shade,sun))
    sprays(s,'Opening leaf pairs',frond,s.far,.213)
