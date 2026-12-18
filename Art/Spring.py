from Geo import *
from Basin import height,channel,creeks,landpoint,STONE,ROCK,WET
POOL=np.array([-10.7,.155,20.75])
def ledge():
    rng=np.random.default_rng(1888)
    for i in range(17):
        x=-19.1+i*1.065
        crown=6.37+.42*cos(x*.99)+.18*rng.random() - .63*gaussian(x,0,-10.6,0,1.9,1.)
        z=23.118+.317*sin(.87*x)
        shift=(1.-soft(.5,2.1,abs(x+10.704)))
        z+=.74*shift
        w=rng.uniform(.868,1.46)
        vec=[]
        for h,r,d in [(-1.,1.54,1.6),(.23,1.41,1.32),(2.67,1.19,.91),(4.21,1.26,.857),
                (crown-.42,1.43,1.25),(crown-.071,1.316,1.378),(crown,1.14,1.262),(crown+.021,.08,.046)]:
            vec.append((x+.108*sin(h*.94+x),h,z+.244*cos(h),r*w,d))
        def moss(p,t,a,n,w):
            m=.243+.11*w+.218*np.sin(4*a+i)+.34*t+.16*n[:,:,1]
            return palette('1c4441','529040',m)
        tube('Lip %02d'%i,vec,'27654c',32,ROCK,seg=18,k=3,rough=.079,seed=14.+i,shade=moss,exponent=.687)
    for i in range(2):
        s=(-1)**i
        for k in range(10):
            x=-10.56+s*rng.uniform(1.12,3.52)
            z=rng.uniform(19.85,22.59)
            r=rng.uniform(.12,.88)
            blob('Spring rock',(x,height(x,z)-.025,z),(r,r*.72,r*1.16),'316c52',34,ROCK,rng,depth=.25)
    for i in range(172):
        z=rng.uniform(-7.6,20.774)
        cen,width,l=channel(z)
        x=cen+(-1)**i*(width+rng.uniform(-.363,.1))
        size=rng.uniform(.056,.213)*rng.uniform(.4,1.)
        h=max(l-.18,height(x,z))
        blob('Creek pebble',(x,h-.041,z),(1.27*size,.668*size,size),
             palette('385f56','5a935c',rng.uniform(0.,1.)),34,ROCK,rng,segments=8,layers=5,depth=.133)
def fall():
    path=[(-10.672,6.083,24.04,1.128),(-10.693,6.11,22.52,1.163),(-10.691,6.096,21.94,1.216),
         (-10.71,6.028,21.706,1.14),(-10.719,5.886,21.522,1.115),(-10.73,5.606,21.388,1.08),
         (-10.759,5.16,21.211,.946),(-10.796,4.385,21.095,.879),(-10.771,3.047,20.948,.851),
         (-10.728,1.831,20.809,.934),(-10.7,.802,20.705,1.12),(-10.684,.08,20.599,1.217),(-10.58,-.37,20.547,1.264)]
    for j,(side,w,d,kind) in enumerate([(0.,1.,0.,42),(.772,.21,-.15,43),(-.934,.321,-.05,43),
        (1.15,.066,.14,43),(-.526,.102,-.17,43),(-1.317,.071,.075,43)]):
        c=spline(path,4)
        s=np.linspace(-1,1,43 if j==0 else 12)[None,:]
        t=np.linspace(0.,1.,len(c))[:,None]
        q=s*w+side
        x=c[:,0:1]+q*c[:,3:4]+.054*np.sin(41.*q+6.*t)
        y=c[:,1:2]+.043*np.sin(q*4.+t*7.19)
        z=c[:,2:3]+.191*q*q+.046*np.sin(14.733*q-3.*t)+d+1.6*d*t
        P=point(x,y,z)
        sheet('Falling ribbon %d'%j,P,palette('48a990','e3fcf1',.56+.42*t+0*s),kind,WET,
            aux=np.stack(np.broadcast_arrays(q,s*0+t),-1))
def spray():
    # Arcs at the plunge pool and the rising veil of spray are separate.
    for i in range(3):
        a=np.arange(46)[None,:]*(2*pi/46.)
        t=np.linspace(0,1,13)[:,None]
        r=(.217+1.89*t)*(1.+.133*np.sin(a*4+i)+.069*np.cos(a*7.))
        x=POOL[0]+r*np.sin(a)
        z=POOL[2]+.885*r*np.cos(a)
        y=POOL[1]+.018+i*.026+.34*soft(.79,.14,t)*(.873+.074*np.sin(17*a+i))
        p=point(x,y,z)
        sheet('White water',p,'e3f9eb',44,WET,True,aux=np.stack(np.broadcast_arrays(a,t),axis=-1))

