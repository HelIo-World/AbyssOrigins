"""The upper woodland and the foot of the crystal cave.
Geologic forms are drawn by height and fracture angle. Thermal water is
vertex painted and also responds to the game light, time and player."""
from Swale import *
from math import atan2
def facies(s,o,radii,seed,cold=False,master=True,mossy=True,worn=.65,tilt=.0):
    # Soft moraine and elongated broken slate use different inclination,
    # cleavage and moss depth. The weathered face is a deformed open seam.
    rx,ry,rz=radii
    rings=s.n(17 if master else 9,7 if master else 5)
    ribs=s.n(31 if master else 13,11 if master else 7)
    u=np.linspace(-1.,1.,rings)[:,None]
    a=np.arange(ribs)[None]*TAU/ribs+seed*.783
    e=pi*.4997*u
    rough=(.059*np.sin(4*a+seed)+.147*np.cos(3.*a-1.156*seed)+.06*np.cos(6*a+3*u+seed)
           +.027*np.sin(11*a+u*3-seed))
    head=signed(np.sin(e),.64 if not cold else .821)
    mantle=np.cos(e)**(.467 if cold else .689)
    shifted=u+.067*np.sin(a*4+seed)*mantle
    step=.119*np.sin(6.189*shifted+seed)**5
    fold=.061*np.cos(16.*shifted+seed)+.033*np.cos(31.*shifted+1.24*seed)
    w=(1.+rough+worn*step+fold*.63)*mantle
    taper=1.-.074*head
    power=.618 if cold else .826
    x=rx*(signed(np.sin(a),power)*w*taper+.126*head*cos(seed))
    z=rz*(signed(np.cos(a),power)*w-.117*head*sin(seed))
    y=ry*(head+mantle*(.093*np.sin(3*a+3.451*seed)+.027*np.sin(8*a+seed)))+tilt*x
    shift=rot_z(-.141-.089*cos(seed))@rot_y(.396*seed) if cold else rot_y(.136*seed)
    P=o+point(x,y,z)@shift.T
    overhang=.46+.448*head+.261*rough+.072*np.cos(5*a+3.*u+seed)
    shade='12212b' if cold else '283631'
    sun='657d89' if cold else '939066'
    C=hue(shade,sun,overhang)
    C=hue(C,'8497a4' if cold else 'b3a877',.382*soft(.989,1.,np.cos(23.*shifted+seed)))
    C=hue(C,'152533' if cold else '231f1a',.512*soft(.054,.129,fold+step*.81))
    if mossy:
        seam=.527+.117*np.cos(2*a+seed)+.107*np.cos(7*a+seed)+.054*np.cos(13.*a+seed*1.547)
        cap=soft(seam-.087,seam+.183,head)
        moss=hue('203c34' if cold else '334925','46866a' if cold else '769e31',overhang+.137*np.sin(9*a))
        C=hue(C,moss,cap)
    s.mesh('Slab' if cold else 'Gneiss',P,C,ROCK,loop=True,st=curve_uv(a/TAU,u))
    if not master or s.far:return P
    for i in range(5 if cold else 3):
        a0=seed*.531+.19*i
        t=np.linspace(0.,1.,19)
        az=a0+.087*np.sin(3.74*t+seed)+.397*t
        h=.316+.079*i+.031*np.cos(11*t+a0)+.017*np.sin(17*t+seed)
        q=at(P,h,az);n=norm(q-o)
        s.stroke('Fold seam',q-.002*n,(.004+.016*np.sin(t*pi)**.77)*min(1.,ry),
           '2f3c44' if cold else '3e4425',ROCK,4,1)
        if cold:
            s.stroke('Salt bloom',q+.007*UP,(.002+.004*np.sin(t*pi)**.74)*min(1.,ry),
               '657a86',ROCK,4,1)
    if mossy:
        for i in range(15 if not cold else 7):
            a=i*.382+seed*.791
            t=.716+.083*cos(4.341*i)
            q=at(P,t,a)
            d=norm(q-o)
            r=min(ry,rx)*(.081+.123*sin(2.821*i+seed)**2)
            tl=rot_y(a*TAU)
            o1=s.orb('Clubmoss cushion',q-.251*r*d,(r*1.2,r*.761,r*.833),
                '3d6d37',MOSS,10,6,frame=tl,power=.847,ruffle=.182)
            palette_y(o1,'24472d' if cold else '36532b','569469' if cold else '91ac3a',q[1]-.51*r,q[1]+.59*r)
            if i%3==0:spray(s,q+.141*r*d,r*1.61,a*TAU,reach=.817,
                  tint='6b9b7a' if cold else '92b744',tip=-.13,scale=.311)
            if i%5==1:chain(s,q,.276+.521*r,a,.43,not cold)
    return P

def shards(s,p,h,r,a,n=5):
    for j in range(n):
        d=arm(a+j*2.399)
        h0=h*(.59+.376*sin(3.835*j+a))
        r0=r*(.811+.236*sin(2.31*j+a))
        q=p+d*r*1.017
        s.vein('Slate splinter',q,UP*h0+d*.451*h0,r0,CHALK,QUARTZ,
            seed=a*j+1.134*j,prongs=5,broken=j%2==0,jewel=False)

def tassel(s,base,normdir,h,seed,cold):
    for j in range(4):
        a=seed+2.419*j
        t=np.linspace(.0,1.,9)
        bias=h*(.706+.217*sin(a))
        q=base+(h*(.22*np.sin(t*pi)+.298*t))[:,None]*normdir
        q+=arm(a)*(.174*h*t)[:,None]+point(.056*t*np.cos(a+7*t),-t*bias,.021*t*np.sin(4.51*t+a))
        s.stroke('Algae',q,(.034-.023*t)*h,'274338' if cold else '526329',BARK,4,1)
        for i in range(1,len(q)-1):
            f=arm(a+2.399*i)
            s.blade('Water leaf',q[i],q[i]+f*.093*h-.16*h*UP,.064*h,norm(np.cross(f,UP)),
               '1b3c36' if cold else '2c471b','588976' if cold else '74a73b',bend=f*.041*h,roll=.491,steps=5,cols=3,weight=.31)
def moraine(s,cold):
    from Headwall import pile
    pile(s,cold)
    if cold:
        for j in range(s.n(8,3)):
            q=v(-1.54+(j*1.647)%3.09,.012,-1.085+.161*sin(3.*j))
            shards(s,q,.48+.371*cos(j*2.51)**2,.081+.031*cos(j*4.19),j*1.1,s.n(4,2))

def shore(x,z):
    return np.sqrt((x/4.51)**2+((z+.104)/3.96)**2)

def path(a,t,y):
    lip=1.+.032*np.sin(a*7+.45)+.028*np.cos(a*3-.542)+.013*np.cos(16*a)
    x=np.sin(a)*4.52*t*lip+.084*t*np.cos(9*a)
    z=np.cos(a)*3.963*t*lip-.104
    return point(x,y,z)

def bowls(s):
    """Fill a circular depression. Keep the front low across the walk-in
    salients. A crescent of calcite can be followed around the northern lip."""
    s.group='85 The hidden well'
    count=s.n(117,43)
    a=np.arange(count)[None,:]*TAU/count
    t=np.linspace(.00093,1.,s.n(29,11))[:,None]
    p=path(a,t,.09+.007*np.cos(t*13+a)*np.sin(pi*t)-.077*soft(.939,1.,t))
    X=p[...,0];Z=p[...,2]
    vent=np.exp(-(((X-.56)/1.52)**2+((Z-.73)/1.627)**2))
    basin=.37+.274*np.cos(21.67*t+4.3*np.sin(4.*a)*t)
    jade=hue('2b7066','80c4a4',.31+.36*t+.24*basin)
    c=hue(jade,'a6e8d3',.31+.314*vent+.091*np.sin(a*13)*t)
    c=hue(c,'dcf4d4',soft(.971,1.,t)*.713)
    s.mesh('Mineral water',p,c,POND,loop=True,st=curve_uv(t,vent),weight=1.277)
    s.orb('Centre',v(.0,.089,-.104),(.009,.001,.009),'85c9b6',POND,6,3,weight=1.277)
    # The sinter lip consists of layered polished travertine. Low stones
    # mark the walk-in side. Green vines overgrow the far end.
    rows=np.array([[.922,-.143],[.965,.034],[.987,.119],[1.00,.167],
          [1.011,.173],[1.043,.161],[1.063,.241],[1.104,.258],
          [1.139,.227],[1.163,.171],[1.197,-.163]])
    if s.far:rows=rows[[0,2,4,6,8,10]]
    rise=rows[:,1,None]
    under=path(a,rows[:,0,None],.0)
    gap=soft(-.441,-.726,np.cos(a))*(1.-soft(2.583,2.91,abs(under[...,0])))
    growth=.218+.231*np.cos(a)+.113*np.sin(4.*a+1.313)+.08*np.sin(7*a*.997)
    raised=rise*(1.+.357*np.sin(6.*a+rise)+.067*np.sin(32.*a+.2))+growth*soft(.046,.246,rise)
    y=mix(raised,np.minimum(.032,rise*.247),gap)
    lip=path(a,rows[:,0,None],y)
    c=hue('865d3d','d1bd8e',.241+.47*np.sin(rise*38)+.178*np.sin(11*a+rise))
    c=hue(c,'d6dcc2',soft(.031,.211,rise)*.47)
    c=hue(c,'706e45',.717*soft(1.061,1.166,rows[:,0,None]))
    s.mesh('Warm sinter',lip,c,ROCK,loop=True,weight=-4.9,st=curve_uv(a/TAU,rise))
    from Travertine import rim
    rim(s,path)

def grotto(s):
    from Headwall import outcrop
    s.group='86 Shaded rock arc'
    rocks=[(-4.189,.91,-.673,1.197,1.33,1.537),(-4.412,1.711,1.279,1.183,2.236,1.317),
        (-3.641,.761,3.019,1.641,1.441,1.351),(-2.734,1.447,3.741,1.541,1.821,1.438),
        (-1.437,.819,3.827,1.282,1.311,1.342),(.054,.916,4.311,1.581,1.419,1.138),
        (1.458,.998,4.219,1.148,1.533,1.183),(2.676,1.771,3.761,1.283,2.156,1.217),
        (3.481,1.046,2.549,1.411,1.682,1.466),(4.467,.676,1.263,1.161,1.376,1.61),
        (4.26,.327,-.968,1.039,.946,1.363),(-3.681,.327,-2.633,1.149,.861,1.053),
        (3.991,.281,-2.578,1.101,.641,.928)]
    for j,(x,y,z,w,h,r) in enumerate(rocks):
        p=v(x,y,z)
        P=outcrop(s,p,[w,h,r],seed=j*1.617+.68,small=True,
               tilt=.19*sin(3.819*j))
        if j in (0,1,2,3,7,8,9,11,12):
            # Locate the inward-facing shoulder on the exported stone.
            # Keep the frond tips and roots clear of adjacent boulders.
            from Climber import fountain,overhang
            from Osmunda import pinna
            vec=v(-x,.0,-z-.713)
            axis=atan2(vec[0],vec[2])
            row=P[-3 if not s.far else -2]
            index=np.argmax((row-p)@vec)
            base=row[index]
            d=norm(base-p)
            seed=.98+j*3.41
            reach=.672+.229*cos(seed)
            site=base-d*.011
            fountain(s,site,axis,seed,reach*1.026,8)
            if j in (1,3,7,9,11,12):
                pinna(s,site,axis+.362*sin(j),reach*1.13,.293+.09*cos(j*2.389),.147,8,seed,.47+.29*sin(seed))
            if j in (0,1,3,7,8,9):
                overhang(s,P,index,seed,.311+.139*sin(seed)**2)
            if j in (1,7,8,11,12):
                other=P[-3 if s.far else -5,(index+3)%P.shape[1]]
                fountain(s,other-d*.014,axis-.576,seed*2.13,.769,7)
    s.group='87 Travertine fan'
    import Travertine
    Travertine.wall(s)
    Travertine.spill(s)
    # The branches naturally lean in from the screen left. The asymmetric
    # vault frames the bright pool with a single dark arm and a fall of ivy.
    s.group='88 Bent yew'
    wood(s,[[-4.911,-.831,.721,.711],[-4.767,1.911,.461,.74],
            [-4.474,2.875,1.37,.56],[-3.113,3.74,2.157,.493],[-1.496,4.488,3.243,.389],
            [-.126,4.254,3.464,.299],[1.17,4.573,3.811,.171],[2.692,4.081,3.738,.073]],1.341,2)
    wood(s,[[-4.119,3.144,1.391,.427],[-3.381,4.317,.328,.337],[-2.8,4.861,-1.041,.223],
             [-1.849,4.773,-1.26,.131]],1.638,1)
    Travertine.canopy(s)

def make(s):
    bowls(s)
    grotto(s)
