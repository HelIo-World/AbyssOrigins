"""Cheek, mouth, integrated lid curves and the child-size half-rim spectacles.
Lid and lip targets are stored as destination positions on the matching knots."""
from Kit import *
from FormStudy import FINE,depth

HALF=30.5
def line(x):
    w=x/HALF
    return 272.65+6.03*np.clip(1.-w*w,0.,1.)-.65*gap(x,0,6.8)+.46*w-.44*gap(abs(w),.85,.104)
def opening(u):
    h=np.sqrt(np.maximum(0.,1.-u*u))
    return 268.-8.55*h**1.17,268.+32.65*h**1.05
def oral_vertices(yu,yd,u):
    x=u*HALF
    t=np.linspace(0.,1.,19)[:,None]
    a=1.-u*u
    p=np.sqrt(np.maximum(.0,a*np.sin(t*pi)))
    y=mix(yu,yd,t)
    z=depth(x,y)-16.78*p+.74-.45*np.abs(u)
    # Sides of the recess turn towards the opening. Preserve a broad warm
    # bounce at the bottom; the teeth and tongue occupy separate front planes.
    c=mix([74,42,44],[164,87,83],t[...,None])*(1.-.167*p[...,None])
    grid('Inside cheek and recessed throat',cross((x,y,z)),c,12,0,LIPS)
    tv=np.linspace(0,1,5)[:,None]
    y=yu+tv*np.minimum(.44*(yd-yu),5.4*np.maximum(.0,a)**.37+1.12*gap(abs(u),.722,.084))
    z=depth(x,y)-.27-1.87*tv
    c=mix([198,187,186],[255,251,240],(.26+.74*tv)[...,None])+np.zeros_like(y)[...,None]
    grid('Upper tooth arc',cross((x,y,z)),c,11,0,LIPS)
    contour('Tooth lower boundary',[(ix,iy,iz+.07,.37*sqrt(max(0.,1-(ix/HALF)**2))+.06) for ix,iy,iz in zip(x,y[-1],z[-1])],'664345',LIPS,k=1,seg=5)
    # The lip overlaps the lower tongue even when viewed from the side.
    j=np.sin(np.linspace(-pi/2,pi/2,37))[None,:]
    v=np.linspace(0.,1.,10)[:,None]
    tx=26.8*j*(.99+.058*np.sin(pi*v))
    ty0=280.66+9.62*(1-np.sqrt(np.maximum(0.,1.-j*j)))+.75*gap(j,0,.194)
    ty=mix(ty0,opening(tx/HALF)[1]+1.04,v)
    tz=depth(tx,ty)-4.7+1.88*np.sin(pi*v)+1.68*(1.-j*j)
    tz=mix(tz,depth(tx,ty)-.56,soft(.4,1.,v))
    c=mix([183,98,94],[238,160,141],(soft(0.,.74,v)*(.71+.29*(1.-j*j)))[...,None])
    grid('Tongue • soft ridge',cross((tx,ty,tz)),c,11,0,LIPS)
    contour('Tongue rim',[(a,b,c+.125,.41) for a,b,c in zip(tx[0],ty[0],tz[0])],'985552',LIPS,k=1,seg=5)

def head():
    seam=268.
    # Keep front stations aligned on either side of the lip corners. The
    # rest of the seam is welded, including the profile and back of skull.
    def sample(y):
        return [np.interp(y,FINE[:,0],FINE[:,i]) for i in (1,2,3,5)]
    u=np.sin(np.linspace(-pi*.5,pi*.5,37))
    w,c,d,p=sample(seam)
    limit=np.arcsin((HALF/w)**(1/p))
    az=np.concatenate([np.arcsin(signed(u*HALF/w,1/p)),np.linspace(limit,2*pi-limit,109)[1:-1]])[None,:]
    rows=np.unique(np.r_[FINE[::2,0],175.,202.,215.,220.,224.,227.,229.,231.,233.,235.,237.5,240.,244.,250.,257.,264.,267.,268.,269.,271.,273.,283.,293.,302.,317.,322.5])
    up,lo=np.split(rows,[np.searchsorted(rows,seam)])
    up=np.r_[up,seam]
    h=len(up)
    base=np.r_[up,lo][:,None]
    shape=base+np.zeros_like(az)
    def construct(yu,yd):
        y=shape.copy()
        y[:h,:len(u)] += (yu-seam)*soft(244.,seam,base[:h])
        y[h:,:len(u)] += (yd-seam)*((322.5-base[h:])/(322.5-seam))
        x,z0,d,p=sample(y)
        wid=np.minimum(HALF,x*.728)
        cut=np.sin(limit)**p
        fr=np.cos(az)>0
        X=x*signed(np.sin(az),p)
        X=np.where(fr,np.sign(np.sin(az))*(wid+(x-wid)*np.maximum(.0,abs(np.sin(az))**p-cut)/(1.-cut)),X)
        X[:,:len(u)]=wid[:,:len(u)]*u
        z=np.where(fr,depth(X,y),z0+d*signed(np.cos(az),p))
        delta=np.zeros_like(y)
        delta[:,:len(u)]=np.minimum(abs(y[:,:len(u)]-yu),abs(y[:,:len(u)]-yd))
        z[:,:len(u)] += (.068*gap(delta[:,:len(u)],0,1.78)+.29*gap(delta[:,:len(u)],4.,3.6))*(1.-abs(u)**1.58)
        # The jaw turns up below the ear. Leave the forward face, lip
        # knots and chin point in place. Let the broader throat meet the
        # curved underside a little further forward.
        under=soft(253.,313.,y)*soft(74.,-18.,z)
        y=y-under*(4.43+6.23*soft(91.,27.,abs(X)))
        return cross((X,y,z))
    top,low=opening(u)
    points=construct(top,low)
    shut=line(HALF*u)
    closed=construct(shut,shut)
    f=quads(*points.shape[:2],True)
    k=points.shape[1];start=(h-1)*k
    f=f[(f[:,0]<start)|(f[:,0]>=start+k)]
    weld=(f>=start+k)&(f<start+k*2)&((f==start+k)|(f>=start+k+len(u)-1))
    f=np.where(weld,f-k,f)
    indices,g=np.unique(f.flatten(),return_inverse=True)
    P=points.reshape(-1,3)[indices]
    X,Y,Z=P.T
    tone=(.948+.052*soft(-26,51,Z))*(1.-.054*gap(X,0,8.7)*gap(Y,236.,3.17)
        -.032*gap(X,0,14.)*gap(Y,290.,4.2)-.031*gap(abs(X),55.,24.)*gap(Y,182.,9.4))
    o=patch('Cheek • integrated lips',P,g.reshape(-1,4),color(SKIN,tone),22,.84,FACE)
    # Shade the closed and open lip from one mid-expression hull. Computing
    # normals only from wide-open geometry casts its silhouette on the chin.
    Xc,Yc,Zc=closed.reshape(-1,3)[indices].T
    lipzone=soft(64.,32.,abs(X))*soft(235.,254.,Y)*soft(313.,300.,Yc)*soft(56,78,Z)
    U=mix(Y,Yc,.82)
    nx=(depth(Xc-4.,U)-depth(Xc+4.,U))*.125
    ny=(depth(Xc,U-4.)-depth(Xc,U+4.))*.125
    local=norm(cross((nx,ny,1.)))
    pure=normalise(dict(o,p=closed.reshape(-1,3)[indices]))
    o['n']=norm(mix(mix(pure,local,lipzone[:,None]),[0.,1.,.063],soft(317.,322.51,Y)[:,None]))
    add_shape(o,2,closed.reshape(-1,3)[indices])
    for i,row in enumerate([points[h-1,:len(u)],points[h,:len(u)]]):
        wave=.239+(.789 if i==0 else .53)*(1.-u*u)**.45
        coord=np.column_stack((row+[0,0,.16],wave))
        obj=wire('Top lip' if i==0 else 'Lower lip',coord,'633c37' if i==0 else '8c5748',group=LIPS,seg=8,k=1)
        center=row.repeat(8,axis=0)
        dest=closed[h-1,:len(u)].repeat(8,axis=0)
        dest[:,2]+=.11 if i==0 else .042
        add_shape(obj,2,dest+(obj['p']-center)*[.98,.9,.84])
    m=len(data)
    oral_vertices(top,low,u)
    for o in data[m:]:
        p=o['p'].copy()
        p[:,1]=line(p[:,0])+.019*(p[:,1]-275.)
        p[:,2]=depth(p[:,0],p[:,1])-1.95
        add_shape(o,2,p)
    line_on('Nose point',[(-1.29,233.71,.17),(-.58,234.51,.98),(.42,234.87,.81),(1.62,234.85,.12)],depth,.62,'8e6351',FACE,k=4)
    line_on('Tip light',[(-1.2,228.9,.12),(-.19,228.64,.68),(.8,228.72,.19)],depth,.57,'fae5c8',FACE,k=2)

def ear(s):
    # Elliptical helix away from the temple. The bowl faces outward as well
    # as forward. Its inner edge tucks into the cranium, with a soft lobe.
    t=np.linspace(0,2*pi,47,endpoint=False)[None,:]
    uv=np.array([(.026,-14.),(.53,-12.8),(.84,-9.),(.976,-4.),(1.,1.),(.944,6.7),
                 (.826,10.1),(.736,9.73),(.663,5.51),(.574,3.7),(.431,1.28),(.221,-.67),(.023,-.52)])
    r,z=spline(uv,2).T
    def atlas(a,v,h):
        q=20.7*a*(1.-.119*v)-7.94*v
        return cross((s*(121.25+.662*q+.7495*h),230.6+26.8*v,13.4-.7495*q+.662*h))
    a=r[:,None]
    yy=a*np.cos(t)
    xx=a*np.sin(t)
    off=1.3*gap(xx,-.5,.38)*gap(yy,.24,.422)
    lobe=gap(xx,-.215,.46)*gap(yy,.696,.295)
    p=atlas(xx,yy*lobe*.046+yy,z[:,None]+off+3.81*lobe*soft(-.2,.14,z[:,None]))
    pale=soft(.49,.914,a)*(1.-.106*soft(-4.,-10.,z[:,None]))+.171*lobe
    c=mix([203.,145.,106.],[243.,215.,184.],pale[...,None])+np.zeros_like(p)
    c+=gap(yy,.214,.44)[...,None]*[1.,2.,4.]
    grid('Outer ear into bowl',p,c,2,.583,FACE,loop=True,flip=s>0)
    def cart(name,points,col,kind,ink):
        a,v,h,r=spline(points,3).T
        return tube(name,np.column_stack((atlas(a,v,h),r)),col,kind,ink,FACE,k=1,seg=9)
    cart('Anthelix',[(.53,.31,4.,.2),(.388,.01,2.8,1.9),(.329,-.27,2.78,2.61),
        (.11,-.49,3.6,2.07),(-.17,-.546,3.8,1.48),(-.412,-.436,5.2,.11)],'ecc1a2',2,.24)
    cart('Ear fold',[(-.36,-.446,5.52,.26),(-.13,-.566,4.58,.82),(.113,-.54,4.2,.89),(.28,-.406,4.11,.47),(.38,-.2,3.2,.11)],'a9765a',12,0.)
    cart('Tragus',[(-.63,-.137,6.,1.72),(-.476,-.07,4.84,2.85),(-.47,.147,4.1,2.39),(-.5,.296,5.,.34)],'e6bc9a',2,.42)
    cart('Lobe fold',[(-.25,-.08,3.942,.25),(-.253,.112,3.84,1.1),(-.322,.235,3.97,.72),(-.47,.31,4.85,.12)],'bc8868',12,0.)
    # The lobe is part of the ear surface. No separate bead at the jaw.
def lower_fold(v):
    return 213.52-1.91*v+3.59*np.sin(np.pi*v)-.51*v**3
def arc(v):
    # The temporal corner is lower and more angular. The bottom lid travels
    # on a shallow arc. A small crease changes the upper lid before each end.
    g=np.maximum(0.,4*v*(1-v))
    line=213.42+2.67*v
    top=line-31.5*g**.513*(.936+.134*v)-.79*np.sin(2*pi*v)
    bottom=line+13.06*g**.504+.61*np.sin(2*pi*v)-.78*soft(.751,.98,v)*g
    return top,bottom
def return_lid(o,c,k,upper=False):
    p=o['p'].copy()
    v=abs(c[:,0])-34.5
    u=np.clip(v/48.,.0,1.)
    h=lower_fold(u)
    dz=depth(c[:,0],h)-c[:,2]
    center=c.copy()
    center[:,1]=h
    center[:,2]+=dz+(1.85 if upper else -.94)
    q=p-c.repeat(k,axis=0)
    to=center.repeat(k,axis=0)+q*np.array([.89,.788,.91])
    return add_shape(o,1,to)
def eye(s):
    # Rounded inner lid and broader temporal outer wedge in the aperture.
    u=.5-.5*np.cos(np.linspace(0,pi,37))[None,:]
    t=np.linspace(0.,1.,21)[:,None]
    top,bot=arc(u)
    Y=mix(top,bot,t)
    X=s*(34.5+48.*u+.64*np.sin(t*pi)*np.sin(pi*u)*(u-.66))
    Z=depth(X,Y)+1.22+5.78*np.maximum(.0,np.sin(t*pi)*np.sin(u*pi))**.91
    c0=56.7*s
    rgb='fbfcf8'
    uv=np.stack(((X-c0)/28.,(Y-205.86)/32.),axis=-1)
    # The editable Blender palette carries the same face design as the
    # runtime analytic shader, including the narrow lower iris crescent.
    q=uv*[1.682,1.548]
    a,b=q[:,:,0],q[:,:,1]
    r=np.hypot(a*(1.-.047*b),b)
    f=soft(-.65,.9,b)
    white=mix([154.,147.,158.],[254.,253.,249.],soft(.045,.255,t+.023*np.sin(u*pi))[...,None])
    edge=mix([25.,31.,28.],[61.,75.,52.],f[...,None])
    core=mix([39.,57.,47.],[162.,207.,122.],f[...,None])+soft(.52,.9,b)[...,None]*[47.,35.,29.]
    iris=mix(edge,core,soft(.95,.874,r)[...,None])
    pool=mix([28.,41.,34.],[65.,107.,74.],soft(-.2,.65,b)[...,None])
    iris=mix(iris,pool,.89*soft(.73,.615,np.hypot(a+.012,(b+.136)*1.04))[...,None])
    iris=mix(iris,[31.,44.,34.],soft(.35,.276,np.hypot(a+.009,b+.065))[...,None])
    rgb=mix(white,iris,soft(1.03,.966,r)[...,None])
    rgb=mix(rgb,[253.,255.,250.],soft(.277,.152,np.hypot(a+.585,(b+.5)*1.15))[...,None])
    rgb=mix(rgb,[221.,229.,220.],soft(.125,.031,np.hypot(a-.046,b+.052))[...,None])
    obj=grid('Eye window',cross((X,Y,Z)),rgb,21,.0,EYES,aux=np.stack(np.broadcast_arrays(u,t),axis=-1),uv=uv,flip=s<0)
    x=s*(34.5+48.*u)
    y=lower_fold(u)
    add_shape(obj,1,cross((x,y,depth(x,y)-.21))+0.*t[...,None])
    for j,ey in enumerate((top,bot)):
        p=cross((x,ey,depth(x,ey)+(1.27 if j else 1.62)))[0]
        f=np.power(np.maximum(0,np.sin(pi*u.ravel())),.49)
        thickness=.106+f*(.391 if j else 1.82)+(.363 if j else 1.37)*soft(.56,.9,u[0])
        thickness*=1-.57*soft(.944,1.,u[0])
        name='Lash arc' if j==0 else 'Lower lid'
        lid=wire(name,np.column_stack((p,thickness)),'382c31' if j==0 else '9d7b6e',group=EYES,k=1,seg=7)
        return_lid(lid,p,7,not j)
        if not j:
            sep=2.65+f*2.75
            h=ey-sep
            fine=cross((x,h,depth(x,h)+.78))[0]
            fold=wire('Lid turnover',np.column_stack((fine,(.088+.39*f)*(.19+.81*soft(.56,.22,u[0])))),'956e57',group=EYES,k=1,seg=5)
            q=fold['p'].copy()
            c=fine.repeat(5,axis=0)
            Q=q[:,1]+(lower_fold(u[0])-ey[0]-.63*sep).repeat(5)
            q[:,2]+=depth(q[:,0],Q)-depth(q[:,0],q[:,1])-2.28
            q[:,1]=Q
            add_shape(fold,1,q)
    # Extra lash weight follows the outer lid itself, never an independent
    # floating line. A single lifted point catches the temple in three-quarter.
    for lo,hi,strength in [(.71,.996,1.21),(.002,.167,.32)]:
        w=np.linspace(0.,1.,18)
        edge=lo+(hi-lo)*w
        y=arc(edge)[0]
        breadth=np.sin(pi*w)**1.13
        a=s*(34.5+48.*edge+np.sign(lo-.25)*1.326*breadth*strength)
        y-=.87*breadth
        p=cross((a,y,depth(a,y)+1.65))
        strand=wire('Lash taper',np.column_stack((p,.057+1.19*strength*breadth)),'392d2d',group=EYES,k=1,seg=6)
        q=strand['p'].copy()
        c=p.repeat(6,axis=0)
        Q=lower_fold(np.clip((abs(c[:,0])-34.5)/48.,0.,1))+(q[:,1]-c[:,1])*.42
        q[:,2]+=depth(q[:,0],Q)-depth(q[:,0],q[:,1])-3.
        q[:,1]=Q
        add_shape(strand,1,q)
    arch=[(30,166.46,.35),(39.,162.42,1.32),(53.52,159.86,1.66),(66.24,159.72,1.16),(81.62,162.89,.13)]
    ob=line_on('Honey brow',onside(arch,s),depth,1.34,'9f793e',EYES,kind=12,k=5)
    q=ob['p'].copy()
    q[:,1]+=1.75
    q[:,2]+=depth(q[:,0],q[:,1])-depth(ob['p'][:,0],ob['p'][:,1])
    add_shape(ob,1,q)
def optical(s):
    # Rimless upper lens. The polished line at the lower edge is structural
    # metal. Both wire and corner fittings use samples on the actual meniscus.
    a=np.linspace(0.,2*pi,64,endpoint=False)[None,:]
    b=np.linspace(.0006,1.,8)[:,None]
    q=signed(np.sin(a),.745)
    v=signed(np.cos(a),.772)
    x=58.42+b*(42.+2.02*v)*q
    y=225.36+b*(22.73*v-1.8*q)
    z=146.7-.00303*(x-20.)**2-1.84*b*b-.068*(y-222.)
    grid('Spectacle lens',cross((s*x,y,z)),'e0f6fc',29,0,GLASS,loop=True,flip=s<0,uv=np.stack(np.broadcast_arrays(q*b,v*b),axis=-1))
    idx=np.arange(-16,17)
    path=cross((s*x[-1,idx],y[-1,idx],z[-1,idx]))
    contour('Lower rim',[(xx,yy,zz,.83+.19*abs(i/16.)) for (xx,yy,zz),i in zip(path,idx)],'746754',GLASS,6,7,k=1)
    contour('Rim glint',[(xx,yy-.28,zz+.64,.261) for (xx,yy,zz) in path],'e5ddd1',GLASS,12,5,k=1)
    x0,y0,z0=path[0]*[s,1.,1.]
    x1,y1,z1=path[-1]*[s,1.,1.]
    yp=230.31
    padZ=depth(16.53,yp)+.82
    contour('Nose pad arm',onside([(x0,y0,z0-.27,1.08),(15.36,226.78,142.48,.97),(15.73,226.39,138.2,.82),
        (16.04,227.67,134.18,.86),(16.51,yp,padZ+1.2,.96)],s),'8e8372',GLASS,6,7,k=3)
    egg('Nose pad',(16.53*s,yp,padZ),(2.38,4.16,2.04),'c8af8c',6,.18,GLASS,tilt=s*.294,yaw=s*-.287,seg=14,steps=8)
    # Tortoiseshell ends go up and behind the ear. A short cylindrical
    # knuckle rather than a ball meets each outer rim.
    arm=[(102.,y1,124.26,1.47),(102.72,y1-.37,116.,1.59),(107.57,221.,99.,1.24),(112.33,216.,68.,1.29),
       (118.,211.76,43.,1.13),(124.14,206.9,25.7,1.12),(128.88,204.4,15.1,1.)]
    contour('Temple arm',onside(arm,s),'7d6c56',GLASS,6,8,k=3)
    contour('Temple return',onside([(118.,211.76,43.,1.62),(124.14,206.3,25.7,1.79),
       (128.88,204.4,15.1,2.11),(130.2,206.81,2.,2.29),(129.46,210.74,-4.2,1.17)],s),'69523f',GLASS,4,8,k=3)
    tube('Hinge socket',onside([(x1-1.3,y1,z1,.82),(x1+.45,y1,z1-.32,1.35),(102.37,y1,124.54,1.45)],s),'8b7c69',6,.13,GLASS,k=3,seg=7)
    for d in [-1,1]:
        yk=y1+d*1.34
        tube('Outer knuckle',[(s*102.35,yk+j,124.65,r) for j,r in [(-1.22,.97),(-.93,1.76),(.88,1.76),(1.2,1.31)]],
            '82786c',6,.24,GLASS,k=1,seg=9)
    bead('Temple screw',(s*102.35,y1-2.5,124.62),(1.25,.68,1.25),'dfc698',GLASS,6,.11,9,5)
    for xx,yy,zz in ((x0,y0,z0),(x1,y1,z1)):
        bead('Glass ferrule',(s*xx,yy,zz),(1.79,2.56,1.4),'80725f',GLASS,6,.36)
        bead('Glass rivet',(s*xx,yy-.29,zz+1.22),.848,'efe6ce',GLASS,6,.07,8,5)
def glasses():
    for s in (-1,1):optical(s)
    bridge=[(-16.5,227.16,144.38,1.23),(-11.44,223.74,145.24,1.22),(-5.2,220.73,146.48,1.2),
         (0,220.13,146.8,1.2),(5.2,220.73,146.48,1.2),(11.44,223.74,145.24,1.22),(16.5,227.16,144.38,1.23)]
    contour('Bridge',bridge,'675b4b',GLASS,6,8,k=3)
    contour('Bridge light',[(x,y-.42,z+.79,.37) for x,y,z,r in bridge],'e9dfc6',GLASS,12,5,k=3)
def throat():
    # Keep the neckline continuous through the V. Its lower rings sit under
    # the tunic, its upper rings bend with the back of the jaw.
    profile=[(251.,35.,-6.,41.),(267.,41.,-4.,62.),(275.,43.,-1.,65.2),
      (283.,44.,5.5,62.),(296.,44.,9.1,57.),(307.,41.,7.2,51.9),
      (316.,36.,3.7,46.93),(326.,35.,.24,42.),(336.,35.,-.37,41.3),(342.,36.,-1.,42.),(353.,41.,2.,45.),
      (365.,51.,4.,50.),(383.,64.,7.,55.),(399.,67.,8.,59.),
      (415.,54.,8.,59.),(435.,34.,8.,47.)]
    def throat_color(base,p,a,t):
        v=p[:,:,1]
        light=.939+.061*soft(310.,379.,v)
        # Quiet warm bounce directly above the collar, not a second band.
        return color(base,light-.015*gap(v,374.,8.)*(.5+.5*np.cos(a*3.)))
    item=loft('Throat',profile,SKIN,2,.34,NECK,k=3,seg=36,paint=throat_color)
    n=normalise(item)
    n[:,1]=mix(n[:,1],.284,soft(331.,301.,item['p'][:,1]))
    item['n']=norm(n)

def make():
    j=len(data)
    head()
    for s in (-1,1):ear(s);eye(s)
    glasses()
    tagged(j,'Head')
    j=len(data)
    throat()
    tagged(j,'Throat')
