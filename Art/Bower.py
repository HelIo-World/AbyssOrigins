"""Slender secondary connections between established trunks, away from the main
sight-lines. These are real mesh curves. The last growth is instanced on them."""
from Geo import *
from Giant import KNOTS,BOUGHS
from Observance import OVER

def support(name,h):
    a=spline(KNOTS[name] if isinstance(name,str) else BOUGHS[name],10)
    # Use a point on the core, not the outside of a guessed radius.
    return a[np.argmin(abs(a[:,1]-h)),:3]
def strands():
    rng=np.random.default_rng(773)
    spans=[
        ('witness',13.27,'arch',11.3,3.57,2),
        ('witness',10.69,0,10.8,2.56,1),
        ('witness',9.78,'near',10.71,4.08,2),
        ('arch',6.83,1,10.373,2.01,2),
        ('arch',9.46,4,11.,2.114,1),
        ('spring',10.41,'witness',12.55,4.01,2),
        ('near',10.882,'hinge',8.001,4.139,1),
        ('apse',10.597,4,11.27,2.714,2),
        ('east',14.48,4,11.11,3.44,2),
        ('nave',12.12,5,10.51,5.443,3),
        ('arch',9.588,'nave',7.498,3.621,2),
        ('arch',16.818,'spring',16.81,4.129,1),
        ('spring',12.691,3,11.61,5.36,2),
        ('arch',11.76,3,10.811,4.795,1),
        ('apse',8.331,'nave',9.819,3.726,2),
        ('hinge',9.294,'east',9.72,3.71,2)]
    for a,h,b,k,sag,n in spans:
        left,right=support(a,h),support(b,k)
        side=norm(np.cross(right-left,Yup))
        for i in range(n):
            t=np.linspace(0,1,27)
            s=4*t*(1.-t)
            z=rng.uniform(-.9,.91)*s+.12*np.sin(t*7.71+rng.uniform(0,10))*s
            w=-s*(sag+rng.uniform(-.381,.411))+.051*s*np.sin(21.*t)
            p=mix(left,right,t[:,None])+w[:,None]*Yup+side*z[:,None]
            r=rng.uniform(.019,.053)*(.713+.152*np.cos(38.*t)+.51*(1.-s))
            tube('Catenary',np.c_[p,r],'254938',36,OVER,seg=7,k=1,rough=.127,seed=i*3.271)
            for j in range(rng.integers(6,14)):
                l=rng.integers(4,len(p)-3)
                q=p[l];length=rng.uniform(.261,1.841)
                if q[1]-length < (7.45 if q[0]>9.2 and q[2]>10. else 3.1):continue
                u=np.linspace(0.,1.,8)
                path=q-u[:,None]*length*Yup+side*(np.sin(u*7.7+j*.89)*.09*u)[:,None]
                path+=np.outer((.087*np.cos(11.*u+j*.971)+rng.uniform(-.29,.19))*u,v(.61,0.,.732))
                w1=.013*(1.+rng.random())*(1.002-u**.756)
                tube('Filament',np.c_[path,w1],palette('174238','3e6e36',rng.random()),36,OVER,seg=4,k=1)
def springbank():
    # A thick lip of rooted moss cut by the current right at the fall.
    rng=np.random.default_rng(127)
    for side in (-1,1):
        for i in range(6):
            x=-10.701+side*(1.342+1.104*i)
            y=6.391+.23*cos(x*.982)
            q=v(x,y,22.86)
            o=np.array([[.168,.04,.337,.231],[-.11,.149,-.369,.291],[-.117,.281,-1.07,.282],
                [.143,.101,-1.583,.231],[.217,-.334,-1.862,.136],[.237,-.84,-1.93,.084],[.18,-1.476,-1.856,.009]])
            o[:,0]*=side
            o[:,1]*=rng.uniform(.67,1.58)
            o[:,:3]+=q
            tube('Rill edge',o,'39703c',32,OVER,seg=11,k=3,rough=.11,seed=i+.983)
def make():
    strands();springbank()

