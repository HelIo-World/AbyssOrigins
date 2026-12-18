"""The lip of the first fifth-layer bastions. Compare Thresholds 007, 008,
060, 061. The long upper span is out of reach, not a collision bridge."""
from Fluke import *

TARN=('201e36','323655','4d6273','7e979e','b8c8ce')
SLUSH=('1a2135','2c3d50','4e6371','718f94','c4d8d9')
CHALKWHITE=('22233b','414e61','6c7e89','98acb7','dfebe9')

def glaze(s,q,t,b,h,seed,d=.83,light=None):
    """Frozen sheet bending away from the frame of a parent ridge.
    The lower edge is feathered, the upper ridges catch soft white light."""
    i0=s.n(11,4)
    k=s.n(8,4)
    f=np.linspace(.0,1.,i0)[:,None]
    g=np.linspace(.0,TAU,k,endpoint=False)[None]
    side=norm(np.cross(b,t))
    thickness=lambda t: (.969-.956*t+.053*np.sin(t*9.134+seed)*(1.-t))
    span=(.091+.922*np.cos(f*pi*.47)**.76)
    u=f*h
    w=np.clip(thickness(f),.041,1.116)*d
    X=signed(np.sin(g),.669)*w
    Z=signed(np.cos(g),.587)*(.331+.137*np.sin(3*g+seed))*w
    Y=u+(.066*np.sin(4*g+seed)+.182*np.sin(2*g+seed))*d*span
    X+=.173*np.sin(u*3.39+seed)*d*span
    X+=.141*np.cos(9.43*g+seed+.16*u)*w
    Z+=.167*np.sin(3.34*g+seed*.712+u)*w
    z0=h*(.139*np.sin(f*pi)+.037*np.cos(8*f+seed)*f)
    P=q+Y[...,None]*t+X[...,None]*b+(Z+z0)[...,None]*side
    C=spine_tone(.237+.418*f+.136*np.sin(g*3+seed)+.16*soft(.819,1.,f),light or SLUSH)
    C=hue(C,'d7e3e0',.346*soft(.651,.879,f+.133*np.sin(2.*g+seed)))
    o=s.mesh('Scarf of frost',P,C,ICE,loop=True,weight=-8.)
    if not s.far:
        for row,ori in ((0,-1),(-1,1)):
            cut=np.array([[j,(j+ori)%k,k] for j in range(k)])
            cap=np.vstack([P[row],P[row].mean(axis=0)+.017*d*ori*t])
            sw=np.vstack([C[row],C[row].mean(axis=0)])
            addmesh('Frost cut',cap,cut,sw,ICE,s.group,weight=-8.)
    if s.far:return
    # Run a bright varix along the loose outer barbs of each flying splinter.
    i=round(.213*k)
    path=P[:,i]
    width=.021*d*(1.-.876*f[:,0])
    s.stroke('Frozen edge',path,width,'becfd1',ICE,4,1)
    if d<.219 or seed%2.11>.917:return
    for j in range(2):
        loc=4+j
        start=P[loc,(i+j*2)%k]-.017*b
        dr=norm(t*(.637+.37*cos(seed+j*1.77)**2)+b*.233*sign_of(seed+2.317*j)+side*.141)
        s.vein('Subcrystal',start,h*(.21+.13*cos(seed+j*1.91)**2)*dr,
            d*.113,light or CHALKWHITE,ICE,j%2==0,seed+j,4,False)
def sign_of(x): return 1. if sin(x)>.0 else -1.

def support(s,root,h,seed,lean=1.,major=True):
    """Tall rime columns like the silhouette in the wide entrance shot.
    The battered spine is straighter than its loosely spiralling fins."""
    rng=np.random.default_rng(round(8341+seed*531))
    turns=.982+.137*sin(seed)
    baseh=h+2.81
    rows=s.n(47,23)
    steps=s.n(28,13)
    t=np.linspace(.0,1.,rows)[:,None]
    a=TAU*np.arange(steps)[None]/steps
    f=(t*baseh-2.81)/h
    pivot=seed+f*TAU*turns
    axis=pivot+a
    p0=root+point(lean*(.917*np.sin(5.817*f+seed)+f*.653),h*f,
                     .543*np.cos(4.286*f+seed)+.347*np.sin(7.183*f+2.81*seed))
    # A narrow contact at the water line, then an irregular fan into the lintel.
    r=(.653+.577*soft(.01,-.141,f)+.128*np.cos(17.43*f+seed)+.621*soft(.421,.979,f)
       +.714*soft(.68,.823,f)+.277*np.sin(f*43.17+seed)**4)
    if not major:r*=.764
    plane=.643+.626*np.cos(3.*a+seed*2.34)+.261*np.cos(7*a+3.77*t)+.203*np.cos(13*a-seed+19*t)
    eddy=(.86+.277*plane+.16*np.sin(3*axis+seed))*r
    taper=.801+.247*np.cos(3*a+seed)
    wave=.274*np.cos(a*5.+seed)+.207*np.cos(3*a+2.174*seed+18.371*t)+.176*np.cos(9.*a+seed)
    U=signed(np.sin(axis),.79)*eddy
    V=signed(np.cos(axis),.623)*eddy*taper
    Y=wave*(1.+soft(.121,.747,f)*.27)
    P=p0+point(U,Y,V)
    n=norm(P-p0)
    palette=(FROZEN if major else TARN)
    lightness=.17+.384*t+.171*np.sin(a*6.113+t)+.156*plane
    C=spine_tone(lightness,palette)
    C=hue(C,'a5b8bf',.52*soft(.67,.854,.439*plane+.481*np.sin(7.*a-seed)))
    C=hue(C,'1f2339',.608*soft(-.373,.31,np.cos(13.*a+seed+3*t))*(1.-soft(.0,.36,f)))
    s.mesh('Water support',P,C,ICE,loop=True,st=curve_uv(a/TAU,f),weight=-8.)
    # Broken S-shaped seams of the frozen vortex. The fins rise on one
    # surface and descend along its opposite face rather than forming a tube.
    for i in range(6 if major else 4):
        f0=i*.113+.183
        u0=.391+.411*i+.067*cos(seed+i*.731)
        gap=.153+.074*sin(2.77*i+seed)**2
        azimuth=1. if i%4!=3 else -1.
        w0=(.739+.379*sin(seed+2.71*i)**2)*azimuth
        rows=[]
        for it,t0 in enumerate([.0,.237,.487,.681,.819,1.]):
            phase=u0+.064*sin(3.871*t0+seed)
            r0=f0+gap*t0*azimuth
            face=at(P,min(.954,max(.012,r0)),phase)
            d=norm(at(n,min(.954,max(.012,r0)),phase))
            bend=norm(np.cross(UP,d))
            q=face+d*.161+(.276-.511*t0)*bend
            q+=d*(1.942*t0-.897)+bend*(.791*t0*t0-.176)
            q+=UP*(baseh*(r0-.954) if r0>.954 else .481*t0*azimuth)
            half=.41*((1.-t0)**.74+.032)*abs(w0)
            rows.append([*q,half*1.081,half*1.327,t0*.453])
        billow(s,'Torn helical fin',rows,SLUSH,seed*1.813+i*.751,True,True)
    for i in range(34):
        phase=seed*.373+.3921*i
        t0=.181+.72*sin(4.167*i+seed)**2
        p=at(P,t0,phase)
        d=norm(at(n,t0,phase))
        w=norm(np.cross(d,UP))
        rate=.911 if i%4!=1 else -.857
        axis=norm(UP*rate+d*(.296+.481*cos(i*2.119+seed)**2)+w*.348)
        q=p-d*.198
        dt=norm(np.cross(axis,d))
        H=(1.127+1.361*abs(cos(i+seed))**2)*(.774+.291*t0)
        scale=.224+.362*cos(i*2.374+seed)**2
        glaze(s,q,axis,dt,H,i*1.771+seed,scale,SLUSH if i%2 else CHALKWHITE)
    if not s.far:
        for i in range(17):
            phase=seed*.367+i*.217
            t0=.132+.584*cos(i*.781+seed)**2
            t1=t0+.137+.081*sin(i*4.311)**2
            f=np.linspace(.0,1.,13)
            t=mix(t0,t1,f)
            a0=phase+.003*np.sin(f*13.81+seed)+.013*f
            line=at(P,t,a0)-.011*at(n,t,a0)
            s.stroke('Clear flute',line,(.147+.863*np.sin(pi*f)**.561)*rng.uniform(.021,.049),
               '95afba' if i%3 else '294154',ICE,4,1)

def lintel(s,centre,width,deep,seed,tilt,angle,major=True):
    """A narrow split-floe crown traverses the gap. Its chipped rim is
    laminated in the direction of the offshore current."""
    rows=s.n(86 if major else 32,43 if major else 14)
    steps=s.n(38 if major else 16,13 if major else 7)
    u=np.linspace(-1.,1.,rows)[:,None]
    a=np.arange(steps)[None]*TAU/steps
    x=width*u
    z0=deep*.161*np.cos(u*6.1+seed)+.357*np.cos(u*10.41+seed)
    y0=tilt*u+.38*np.sin(4.13*u+seed)+.214*np.cos(u*13.091+1.817*seed)
    crimp=np.cos(u*27.661+seed+.491*np.cos(u*9.781))
    spur=.339*np.cos(3.131*a+seed)*np.cos(8.47*u+seed)
    rim=1.-.263*soft(.607,.916,abs(u))-.491*soft(.817,.991,abs(u))
    rim*=.987-.073*np.cos(7.*u+seed)+.121*crimp+.113*np.sin(17*u+seed)**3
    thick=1.+.149*np.cos(6.19*u+seed)+.243*spur+.097*crimp
    # Square foot, windward upper edge and a white saddle.
    v=signed(np.cos(a),.364)
    z=signed(np.sin(a),.624)*deep*rim
    z+=.312*spur*np.cos(a)+.084*np.cos(8.*a+u*36.17)
    upper=soft(-.05,.517,v)
    face=np.sin(u*17.8+seed+np.sin(z*1.67))+.643*np.sin(9.77*a+u*8.762)
    skirt=(.889+.573*np.cos(21*u+seed+np.sin(a*4.711)))**2
    ledge=soft(.816,1.,abs(np.sin(a)))
    under=soft(-.329,-.91,v)
    chip=(.179*np.cos(16*a+u*26.161+seed)+.199*np.cos(6.987*a-u*11.381))*rim
    y=(.781*v+.136*face+.777*ledge*upper+.437*spur
       -.543*under-.693*under*skirt*np.sin(a)**2+.412*chip)*thick
    longitudinal=x+.121*face+.361*ledge*spur
    P=centre+point(longitudinal,y0+y,z+z0)@rot_y(angle).T
    color=spine_tone(.49+.361*v+.073*face+.073*chip,CHALKWHITE)
    color=hue(color,'dfebec',.689*upper*soft(-.07,.391,chip+.177*face))
    color=hue(color,'121f2b',.448*under*soft(.527,.91,face*.461))
    s.mesh('Frozen tidal saddle',P,color,ICE,loop=True,st=curve_uv(a/TAU,u),weight=-8.)
    # Slanted ends: skirt triangle fans are irregular to prevent a hard box cut.
    for idx,ori in ((-1,1),(0,-1)):
        terminal=P[idx].mean(axis=0)+rot_y(angle)@(RIGHT*.741*ori)+UP*.619
        fan=np.vstack((P[idx],terminal))
        C=np.vstack((color[idx],color[idx].mean(axis=0)*1.341))
        face0=np.array([[j,(j+ori)%steps,steps] for j in range(steps)])
        addmesh('Fracture wedge',fan,face0,C,ICE,s.group,weight=-8.)
    for i in range(s.n(77 if major else 21,59 if major else 12)):
        q=seed+i*2.399
        t=.493+.469*cos(q)
        a0=.312 if i%3 else .687
        g=a0+.042*cos(8.137*i+seed)
        p=at(P,t,g)
        e=norm(at(P,t,g)-at(P,t,.0))
        tangent=rot_y(angle)@RIGHT
        f=norm(UP*(-1.)+e*.714+.273*cos(q)*tangent)
        q0=p+.361*UP-.261*e
        level=.964+.361*abs(cos(seed+2.817*i))
        h=.927+2.913*abs(sin(1.869*i+seed*.437))**4
        if i%6==0:h*=1.57
        b=norm(np.cross(f,tangent))
        d=(.217+.371*sin(seed+i*3.781)**2)*level
        glaze(s,q0,f,norm(np.cross(b,f)),h,q,d,SLUSH)
    if s.far:return P
    for i in range(31 if major else 11):
        f=i*.381996
        q=seed+i*2.339
        t=.022+.957*(f%1.)
        z=.166 if i%2==0 else .827
        p=at(P,t,z)
        d=rot_y(angle)@BACK*(1. if i%2==0 else -1.)
        cross=rot_y(angle)@RIGHT
        fwd=norm(d*.631+UP*.85+cross*(.29*sin(q)))
        h=.361+1.071*abs(cos(q*3.212))**2
        glaze(s,p-.162*UP-.227*d,fwd,norm(np.cross(fwd,d)),h,q,.198+.259*abs(sin(4.271*i)),CHALKWHITE)
        t=np.linspace(.0,1.,21)
        u=.018+.872*abs(sin(7.238*i+seed))+.139*t
        v=.187*t+.017*np.sin(t*6.17+seed)+.876
        p=at(P,np.clip(u,.0,1.),v)
        s.stroke('Raised transverse seam',p,(.021+.049*np.sin(pi*t)),'dae3e2',ICE,5,1)
    return P
def infinity(s):
    s.group='01 Crystallised water'
    support(s,v(-4.643,.0,.518),19.551,1.822,.854)
    support(s,v(4.111,.0,-.429),20.433,3.278,-1.214)
    s.group='02 Dark cantilever'
    for i,(a,b) in enumerate([
        ((-4.779,12.768,.862),(-9.647,20.014,-.417)),
        ((-4.384,15.073,1.035),(-1.151,19.841,1.77)),
        ((-4.917,15.871,.741),(-.391,21.046,-1.242)),
        ((3.688,13.564,-.447),(.181,20.321,-2.114)),
        ((3.659,15.149,-.387),(7.711,20.31,1.421)),
        ((3.897,11.824,-.378),(8.337,19.416,-1.837))]):
        q=v(*a)
        f=v(*b)-q
        n=norm(np.cross(f,UP))
        start=q-.117*UP
        nodes=np.array([start,start+.326*f-.973*UP,start+.637*f-.713*UP-.527*n,start+.873*f-.327*n,start+f])
        rows=np.column_stack((nodes,[.841,.654,.627,.846,1.115],[.971,.617,.742,.894,.436],[.2,.11,.069,.224,.37]))
        billow(s,'Load spur',rows,SLUSH,2.111*i+1.714,True,small=i%3!=0)
        for j in range(s.n(6,1)):
            t=.213+.731*cos(2.741*j+i*3.711)**2
            p=joinpoint(rows[:,:3],t)
            d=norm(f+v(.13*j,.447+.517*j,.651*i))
            e=norm(np.cross(d,RIGHT))
            q=p+e*(.471+.113*sin(i*3.11+j))
            glaze(s,q,norm(d+.17*e),norm(np.cross(e,d)),1.433+.78*cos(i+j)**2,4.71*i+j,.417,FOG)
    s.group='03 The white lintel'
    lip=lintel(s,v(.019,20.618,.014),10.331,3.713,1.49,.749,-.087)
    for i in range(s.n(29,21)):
        t=i*.381966
        f=.496+.411*sin(3.971*i+1.46)
        a=.676+.056*cos(2.237*i+.37)
        p=at(lip,f,a)
        h=1.637+1.621*cos(2.713*i+.691)**2
        q=p+.391*UP+.319*BACK
        e=norm(-UP-.263*BACK+.316*RIGHT*cos(t))
        s.vein('Hanging curtain',q,h*e,.351+.267*cos(t*1.541)**2,
               FROZEN,ICE,broken=(i%4==0),seed=t,prongs=5,jewel=False)
    s.group='04 Plume fracture'
    for j,x in enumerate((-4.643,4.111)):
        for i in range(s.n(19,15)):
            seed=i*2.399+j
            p=v(x,.016,.518 if not j else -.429)+arm(seed)*(.561+.401*cos(i+seed))
            w=.263+.211*abs(cos(1.31*i+seed))
            off=arm(seed+1.371)
            h=.916+1.143*abs(sin(7.13*i+seed))
            d=norm(UP+off*1.126)
            glaze(s,p-UP*.681,d,side(seed+1.371),h,seed,w,TARN)
    for o in data:
        if o['kind']==ICE:o['ink']=-8.
