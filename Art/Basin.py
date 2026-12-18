from Geo import *
LAND='01 Rise and floodplain'
WET='02 Water course'
ROCK='03 Encircling walls'
STONE='04 Markers'
# chainage (Z), thalweg (X), half width and surface elevation
knots=[(-49,-14,2.1,-.19),(-22,-6,1.47,-.08),(-14,-5.7,2.,-.07),
   (-9,-1.,1.76,-.059),(-7.,3.,1.82,-.051),(-4.8,4.54,1.69,-.031),
   (-2.2,3.65,1.28,-.014),(.06,2.76,1.074,.0),(2.2,2.93,1.34,.015),
   (4.67,1.39,1.56,.039),(7.32,-1.97,1.414,.049),(8.63,-2.039,1.27,.062),
   (10.63,-.213,1.91,.073),(12.31,1.386,1.76,.089),(14.29,1.12,1.39,.101),
   (16.95,-3.31,2.48,.121),(19.7,-8.56,2.81,.138),(21.16,-10.37,2.024,.156),
   (22.31,-10.92,1.868,.172),(23.31,-10.79,1.75,.188),(24.52,-10.51,1.4,.22),
   (28.,-9.,1.06,.263),(59.,-.3,1.5,.35)]
arc=spline(knots,26)
def channel(z):
    return tuple(np.interp(z,arc[:,0],arc[:,j]) for j in [1,2,3])
def creeks(x,z):
    c,w,stage=channel(z)
    w=w*(1.+field(x,z,1.14,8)*.035+field(x,z,.54,2)*.059)
    return np.abs(x-c)-w,stage
def height(x,z):
    x=np.asarray(x);z=np.asarray(z)
    d,stage=creeks(x,z)
    shoulder=soft(-.22,.46,d)
    modulation=field(x,z,.46,10)*.052+field(x,z,1.12,19)*.024
    grass=.31+.165*np.sin(.429*x+.26*z+.39*np.cos(.8*x))+.047*np.sin(.45*z-.4*x)
    grass+=.168*field(x,z,.201,2)+modulation+field(x,z,.11,28)*.32
    grass+=.724*gaussian(x,z,-6.83,4.12,3.67,3.6)
    grass+=.89*gaussian(x,z,6.56,6.91,4.4,4.75)
    grass+=1.14*gaussian(x,z,5.63,-3.1,2.2,3.6)+.43*gaussian(x,z,-4.75,-1.9,3.4,2.22)
    grass+=.72*gaussian(x,z,-7.,-5.86,4.4,4.18)+1.32*gaussian(x,z,-12.5,11.8,5.4,3.46)
    grass+=.38*gaussian(x,z,1.35,19.23,4.52,2.65)
    grass+=.142*gaussian(x,z,-.31,.81,2.04,2.43)
    grass+=2.1*soft(7.7,15.5,z+.15*x)*soft(1.92,9.7,x)
    grass+=1.34*soft(9.1,13.3,x+.073*z)*soft(1.2,11.62,z)
    grass+=.77*soft(11.8,19.,z)*soft(2.68,7.93,x)*soft(21.,13.,x)
    # Rim climbs in large, irregular buttresses around the sunlit well.
    rim=rad(x*.069,(z-5.)*.048)+field(x,z,.064,6)*.123
    grass+=(1.8+2.2*field(x,z,.074,1))*soft(.83,1.34,rim)+3.38*soft(1.32,2.41,rim)
    grass+=(1.+2.2*field(x,z,.113,47))*soft(1.4,2.51,rim)
    grass+=.45*soft(16.,23.,z)*field(x,z,.233,40)
    relief=soft(.0,2.45,d)
    h=stage+mix(-.317,.123+.86*modulation,shoulder)+relief*np.maximum(.007,grass)
    h-=.15*soft(.15,-1.55,d)
    h+=.04*field(x,z,2.87,5)*soft(.79,.0,abs(d))
    # Headwater rock dam and the old raised meadow under the willow.
    lip=soft(22.95,25.2,z)
    h+=lip*(6.1-4.84*soft(3.1,12.5,abs(x+10.6)))
    h+=lip*soft(10.,5.,abs(x+10.6))*.55*field(x,z,1.03,45)
    h+=.81*gaussian(x,z,3.1,22.6,4.,5.)
    h+=soft(2.,.0,abs(x+10.5))*soft(23.7,25.,z)*.32
    h+=3.67*soft(9.,22.,-z)*soft(4.,8.,abs(x+5.1))
    h=mix(h,4.20+modulation,gaussian(x,z,13.87,16.9,3.73,4.23,2))
    h=mix(h,1.119+modulation*.62,gaussian(x,z,-6.6,4.9,2.15,2.22,2))
    # Cut the hillside using the nearest point on the stair alignment.
    f=range01((z-7.72)/8.21)
    for _ in range(3):
        px,pz=path(f)
        dx=6.472+1.78*pi*np.cos(pi*f)
        dz=8.217-.7*pi*np.cos(pi*f)
        f=range01(f+((x-px)*dx+(z-pz)*dz)/(dx*dx+dz*dz))
    px,pz=path(f)
    r=rad(x-px,z-pz)
    cut=1.137+3.103*f+.049*np.sin(f*6.)-.16-.063*soft(.35,1.,r)+.35*soft(.797,1.784,r)
    h=mix(h,cut,.995*soft(2.75,.76,r))
    h=mix(h,.492+.006*(x+1.25),soft(1.68,.59,rad(x+1.25,(z+.05)*.97)))
    return h
def landpoint(x,z,off=0):
    return point(x,height(x,z)+off,z)
def normal(x,z,step=.093):
    return norm(point(height(x-step,z)-height(x+step,z),2*step,height(x,z-step)-height(x,z+step)))
def path(t):
    return 7.01+6.472*t+1.78*np.sin(pi*t),7.726+8.217*t-.7*np.sin(pi*t)
def pathdistance(x,z):
    t=range01((z-7.72)/8.21)
    t=range01((z-7.72+.7*np.sin(pi*t))/8.21)
    px,pz=path(t)
    return np.sqrt((x-px)**2*.64+(z-pz)**2)
def bed():
    # Independently control sampling around the stream and stretch the outer rings.
    # Regular grid along the central bank keeps derivatives and LOD smooth.
    X=np.r_[-78.,-61.,-51.,np.linspace(-46.,-18.,44,endpoint=False),
            np.linspace(-18.,-8.,45,endpoint=False),np.linspace(-8.,8.,211,endpoint=False),
            np.linspace(8.,18.,45,endpoint=False),np.linspace(18.,47.,45),54.,65.,82.]
    Z=np.r_[-64.,-53.,-44.,np.linspace(-36.,-7.41,34,endpoint=False),
        np.linspace(-7.41,21.9,361,endpoint=False),np.linspace(21.9,26.,42,endpoint=False),
        np.linspace(26.,51.,34),62.,78.]
    x,z=np.meshgrid(X,Z)
    center=channel(z)[0]
    x+=center*soft(43.,6.,np.abs(x))
    # Irregularities at the scale of tussocks. Leave the boundaries of the banks continuous.
    x+=.013*np.sin(z*42.18+x*33.31)
    z+=.009*np.cos(x*38.48-z*27.5)
    y=height(x,z)
    dist,stage=creeks(x,z)
    p=point(x,y,z)
    n=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    m=.63+.29*field(x,z,.187)+.276*field(x,z,.594,2)+.08*np.sin(.97*x+.64*z+field(x,z,.35,6))
    g=palette('45984e','94d34b',m)
    g=mix(g,col('338461'),(.84*soft(1.64,-.127,dist))[...,None])
    g=mix(g,col('347374'),soft(.02,-.45,dist)[...,None])
    g=mix(g,col('245746'),soft(.928,.291,n[:,:,1])[...,None])
    g=mix(g,col('356944'),(.56*soft(17.,36.,np.abs(x)))[...,None])
    painted=point(x,0,z)[:,:,[0,2]]
    sheet('Carved meadow',p,g,31,LAND,n=n,reverse=True,st=painted,aux=np.stack([dist,y-stage],-1))
def current():
    z=np.linspace(-41.,24.06,544)[:,None]
    c,w,y=channel(z)
    s=np.linspace(-1,1,38)[None,:]
    x=c+s*(w+.41)
    p=point(x,y,z)
    slope=np.gradient(c[:,0],z[:,0])[:,None]
    L=np.r_[0,np.cumsum(np.hypot(np.diff(z[:,0]),np.diff(c[:,0])))][:,None]
    st=point(s*(w+.41),0,L)[:,:,[0,2]]
    water=palette('458f84','8bd1af',.41+.24*np.sin(x*2.25-z*.31))
    sheet('Meander',p,water,41,WET,n=np.broadcast_to(Yup,p.shape),reverse=True,st=st,
          aux=np.stack(np.broadcast_arrays(slope+s*0,w),axis=-1))
def steps():
    rng=np.random.default_rng(2517)
    total=27
    for i in range(total):
        t=i/(total-1)
        x,z=path(t)
        y=mix(1.137,4.24,t)+.049*np.sin(t*6.)
        x2,z2=path(t+.005)
        T=unit([x2-x,0,z2-z])
        R=np.cross(Yup,T)
        h=height(x,z)
        rise=max(.14, float(y-h)+.158)
        half=.807+.144*np.sin(3.1*t)+rng.uniform(-.087,.092)
        tilt=rng.uniform(-.036,.036)
        depth=(rad(x2-x,z2-z)/(.005*total))*.723
        a=np.arange(18)[None,:]*pi/9.
        s=np.array([.819,1.,.977,.923,.805,.014])[:,None]
        d=np.array([-rise,-.096,-.051,-.007,.006,.012])[:,None]
        u=s*signed(np.sin(a),.36)
        v=s*signed(np.cos(a),.43)
        u+=rng.uniform(-.055,.055,(1,18))*s
        v+=rng.uniform(-.095,.095,(1,18))*s
        dx=rng.uniform(-.051,.05)
        coords=(u*half+dx)[...,None]*R+(v*depth)[...,None]*T+point(x,y+d+u*tilt,z)
        pigment=palette('2e6555','8fba55',soft(-.24,.02,d)*(.58+.235*np.cos(a*2.+i*3.)+.15*rng.random()))
        sheet('Stone tread %02d'%(i+1),coords,pigment,34,STONE,True)
def markers():
    # A few small leaning silhouettes cluster around open stretches of ground.
    groups=[(-3.47,-.17,2),(-3.96,3.83,1),(-4.1,2.25,2),(-5.82,6.15,3),
      (.31,3.71,2),(1.59,7.07,3),(1.92,8.62,2),(3.541,5.86,1),
      (4.97,2.27,2),(5.26,.35,2),(4.88,14.1,2),(6.02,10.34,3),
      (6.92,12.1,1),(8.42,15.21,4),(2.23,16.4,2),(2.,18.92,4),
      (-1.06,13.73,2),(-4.85,12.3,2),(-6.94,8.64,2),(-7.,14.9,1),
      (-9.62,13.,3),(-12.,9.7,4),(-13.2,17.5,3),(-14.,19.,3),
      (-6.,-5.57,3),(-3.61,-2.41,2),(-2.32,-5.06,2),(.73,-3.47,1),
      (1.862,-.88,1),(-9.,-7.,4),(-12.,-7.,2),(9.31,-3.73,3),(11.,1.31,2)]
    rng=np.random.default_rng(8819)
    for j,(x0,z0,count) in enumerate(groups):
        for k in range(count):
            x=x0+k*.483+rng.uniform(-.116,.116)
            z=z0+rng.uniform(-.405,.405)
            if creeks(x,z)[0]<.105:continue
            h=height(x,z)
            s=rng.uniform(.52,.88)*(1. if k==0 else rng.uniform(.52,.996))
            a=rng.uniform(-.353,.357)
            b=rng.uniform(-.37,.29)
            radius=rng.uniform(.14,.235)*s
            path=[(x+i*a*s,h+i*s,z+i*b*s,r*radius,d*radius) for i,r,d in [
                (-.36,1.08,.881),(.03,1.,.8),(.63,.942,.749),(.91,.832,.73),
                (1.,.603,.526),(1.033,.18,.261),(1.035,.012,.021)]]
            def pigment(p,t,u,n,w):return palette('286a4e','75ad46',.174+.55*t+.204*n[:,:,1]+.102*w)
            tube('Moss marker %d.%d'%(j,k),path,'518750',33,STONE,seg=11,k=2,rough=.062,twist=rng.uniform(-.34,.3),seed=j+k,shade=pigment,exponent=.67)
def make():
    bed();steps();markers()

