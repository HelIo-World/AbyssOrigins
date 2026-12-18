"""The upper woodland and the foot of the crystal cave.
Geologic forms are drawn by height and fracture angle. Thermal water is
vertex painted and also responds to the game light, time and player."""
from Swale import *
from Cleft import pillar
from Fringe import fernblade
from Sprigs import crozier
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
    s.group='81 Grotto' if cold else '82 Sun shaft'
    if cold:
        rows=[(-.641,1.278,.325,1.068,2.028,.957,.134),
              (.721,.841,.432,.899,1.366,.921,-.156),
              (-1.674,.563,.292,.684,1.131,.771,-.1),
              (1.726,.232,.217,.623,.861,.69,-.3),
              (.127,.238,-.694,1.141,.667,.617,.12)]
        slabs=[]
        for j,(x,y,z,w,h,r,a) in enumerate(rows):
            p=v(x,y,z)
            slabs.append(facies(s,p,[w,h,r],j*1.839+1.71,cold=True,mossy=j%2==1 or j==4,tilt=a))
        for j in range(8):
            a=.319*j+1.847
            p=v(-1.243+.401*j,.0,-.717-.136*sin(j))
            d=arm(a*.7)
            h=1.641+.331*cos(j*3.219)+.327*cos(j*.97)
            q=p+v(.274,.0,.161)*cos(j)
            half=.263+.079*sin(a*8.36)
            spine=[[*p-.471*UP,half*1.37,.398],[*(p+UP*h*.437+d*.219),half,.357],
                   [*(q+UP*h),half*.837,.279],[*(q+UP*(h+.091)),.187,.168]]
            pillar(s,'Fracture',spine,.671*j,'192631','405b68',s.n(7,5),master=j in (0,3),tilt=.32)
        for j in range(s.n(13,5)):
            x=-1.879+(j*1.647)%3.61
            q=v(x,.002,-1.074+.161*sin(3.*j))
            shards(s,q,.393+.297*cos(j*2.51)**2,.084+.035*cos(j*4.19),j*1.1,s.n(5,2))
        if not s.far:
            for j in range(3):
                r=slabs[j]
                # Select the camera-facing part of each band. The loose end
                # hangs clear of the stone rather than cutting into it.
                i=len(r)*2//3
                point_id=np.argmin(r[i,:,2])
                b=r[i,point_id]
                tassel(s,b,FRONT,1.007+.233*cos(1.451*j),j*2.451,True)
            for j in (3,5,8):
                q=v(-.671+j*.233,.0,-1.173)
                shards(s,q,.941,.126,j*2.399,4)
    else:
        rows=[(-.81,.667,.09,1.199,1.155,1.093,.116),
           (.536,1.078,.287,.991,1.354,.984,-.135),
           (1.425,.376,.33,.877,.793,.712,-.061),
           (-.77,.231,-.686,1.021,.689,.613,-.174),
           (.441,.063,-.881,.798,.498,.651,-.24)]
        for j,(x,y,z,w,h,r,a) in enumerate(rows):
            p=v(x,y,z)
            bod=facies(s,p,[w,h,r],1.731*j+.131,mossy=True,tilt=a)
            if j<3 and not s.far:
                q=bod[12,np.argmin(bod[12,:,2])]
                tassel(s,q,FRONT,.584+.277*cos(j),1.76+j*1.9,False)
        # A root winds around the boulders. Secondary veins cross its upper face.
        cord=wood(s,[[-2.2,-.23,-.18,.168],[-1.93,.373,-.549,.209],
                   [-1.236,.711,-.891,.132],[-.44,.836,-.931,.151],
                   [-.037,.564,-.988,.099],[.379,.096,-1.434,.082],
                   [.017,-.172,-1.489,.037]],.571,1)
        for i in range(5):
            a=1.78+i*.832
            q=v(-1.621+.32*i,.33+.176*sin(i),-.941)
            if s.far:continue
            fernblade(s,q,a,.677,.429,.141,.332*i,'294f28','93be56')
        for i in range(5):
            q=v(.17+.162*i,1.39,-.41-.16*sin(3.34*i))
            if not s.far:bracket(s,q,pi+.19*cos(i),.296+.07*cos(i*1.463),.83*i)
    s.group='83 Foot of the stone'
    for i in range(s.n(37,12)):
        a=2.399*i+.612
        radii=v(1.959,.0,1.164) if cold else v(1.83,.0,1.236)
        p=radii*arm(a)+.096*arm(3.143*i)+UP*(.103+.087*sin(4.861*i))
        r=.296+.172*sin(a*3.391+1.861)
        s.stone('Talus',p,(r*1.03,r*.829,r),'162734' if cold else '202a25',
                '546d73' if cold else '698035',ROCK if cold else MOSS,a,s.n(9,6),s.n(6,4),dip=.174)
        if s.far:continue
        for j in range(3):
            q=p+arm(a)*r*.81+side(a)*.141*(j-1)
            q[1]=.023
            r0=.063+.093*cos(j*2.2+i)**2
            s.flake('Scree',q,a+.776*j,r0,r0*.711,r0*.521,'27313a',
                    '465b71' if cold else '84764e',ROCK,a*3+j)
        if i%4==1:
            q=p+arm(a)*r*.163
            q[1]=.051
            spray(s,q,.41,a,reach=.982,tint='4c8988' if cold else '7aa340')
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
    s.mesh('Warm sinter',lip,c,ROCK,loop=True)
    for i in range(s.n(49,21)):
        a=TAU*i/s.n(49,21)+.044
        q=path(a,1.076,.0)
        if abs(q[0])<3.048 and q[2]<.0:continue
        depth=.457+.146*cos(a*7.21)
        height=.228+.327*cos(7.*a+1.721)**2+.152*cos(a)
        width=.522+.197*cos(3*a)
        r=.617+.153*cos(7.*a)
        head=q+arm(a)*depth*.091+UP*.117
        s.flake('Calcite shelf',head,a,width,r,height,'70583b','c6b383',ROCK,a)
        if s.far:continue
        for j in range(2):
            d=a+.261*(j-.33)
            p=path(a+.041*(j-.67),.971,.087)
            k=height*(.34+.317*sin(2.39*i+3.*j))
            P=arm(d)*.073+UP*k
            s.flake('Honeyed tufa',p+P*.19,d,width*.533,r*.53,max(k,.043),
                '705331','deb779',ROCK,a*1.48+.411*j)
    # A few water-polished stones distinguish this source from the bare
    # playfield around it. All are outside the central clear strip.
    for k in (-1.,1.):
        for i in range(s.n(23,9)):
            t=i*2.399
            p=v(k*(2.891+.564*sin(t)),.04,-2.312+.666*cos(i*5.39))
            h=.127+.093*sin(1.66*i)+.132*(abs(p[0])-2.1)
            r=.23+.178*cos(2.91*i)**2
            s.stone('Pebble',p,(r*1.31,h,r),'4f4c37','9c9666',ROCK,
                    seed=1.142*i,k=s.n(9,5),lev=s.n(5,4),dip=.16)

def springhead(s):
    # Water emerges from the dark seam in a sulfidic cap. Give the outlet
    # a closed back, two irregular cheeks and a ledge eroded by the spill.
    # All surrounding contours stay above z=2.20 clear of the wading area.
    o=v(.434,.0,3.673)
    s.stone('Spring fissure',o+v(.071,2.022,.949),(1.496,1.193,.781),
        '253633','3d6140',ROCK,3.17,s.n(18,9),s.n(9,6),.118,.046)
    s.stone('Mineral seal',o+v(.027,3.254,.55),(1.544,.351,.806),
        '243132','7a8352',ROCK,.934,s.n(17,8),s.n(7,5),-.031,-.068)
    s.stone('Mineral lip',o+v(-.064,2.239,-.182),(1.327,.443,.676),
        '3b4632','ac946b',ROCK,.153,s.n(16,8),s.n(7,5),.044,.017)
    for j in (-1.,1.):
        origin=o+v(j*1.104,2.346,-.261+j*.081)
        s.stone('Notched sulphur',origin,(.479,1.01-.247*j,.667),
              '394434','8c8451',ROCK,2.974*j,s.n(14,7),s.n(8,5),.103*j,-.078*j)
        for i in range(s.n(6,3)):
            p=origin+v(.077*j*sin(i*.961),.121*i-.183,-.371-.094*cos(i*1.271))
            a=rot_y(i*.09)@rot_z(j*(.047+.092*sin(i*1.712)))
            s.flake('Honey crust',p,a,.524+.133*sin(i),.291,.094,
                '5a572f','b59160',ROCK,1.371*i+.6*j)
        if s.far:continue
        spray(s,origin+v(j*.21,.692-.194*j,-.44),.582,.311+j,.927,'91ae47')
        chain(s,origin+v(j*.101,.611-.184*j,-.584),1.03-.27*j,.847+j,1.021)
    if s.far:return
    for i in range(13):
        t=i/12.
        p=o+v(-1.346+2.562*t,3.36-.16*t+.121*cos(t*14.31),-.084-.09*sin(7.9*t))
        w=.241+.144*cos(i*2.771)
        s.orb('Shaggy moss',p,(w,w*.717,w*.913),'607d39',MOSS,8,5,ruffle=.173)
        if i%4==0:spray(s,p+.063*UP,.364+.117*cos(i),.716*i,.801,'709e42')
        if i%3!=2:chain(s,p+.061*FRONT,.208+.214*sin(i)**2,1.716*i,.517)
    for i,x in enumerate([-.754,-.638,-.481,-.177,.497,.602,.817]):
        p=o+v(x,3.017+.037*cos(i*4.1),-.118-.092*sin(i))
        s.orb('Tufa drip',p,(.098,.086+.069*sin(i*4.06),.131),'68613f',ROCK,7,5,
            power=.91,ruffle=.187)
    chain(s,o+v(-.884,3.36,-.252),.778,-1.33,.672)
    chain(s,o+v(.761,3.34,-.247),.537,2.811,.623)

def ripplecrest(u,t,seed):
    # Keep the foaming crest in register with its thin overlaid splinters.
    ripple=.039*np.cos(17.*u-7.86*t+seed)+.027*np.sin(44.*u+seed+t*2.)
    return ripple+(.091*u-.08*u*u+.051*np.cos(5.*u+seed))*soft(.713,.0,t)

def font(s,p,width,h,seed):
    # Water issuing from a fissure, pinched at the spring, fanning as it falls.
    u=np.linspace(-1.,1.,s.n(41,12))[None]
    t=np.linspace(.0,1.,s.n(18,9))[:,None]
    w=width*(.39+.63*soft(.0,.344,t)-.211*soft(.52,1.,t))
    ripple=ripplecrest(u,t,seed)
    drop=soft(.22,1.,t)
    y=h*(1.-drop**1.34*1.116)+ripple
    y+=.147*soft(.56,.942,t)*np.cos(14.*u+4.87*t+seed)
    z=.391-1.167*(1.-np.exp(-7.63*t))-.517*t+.129*u*u+.62*ripple
    g=p+point(u*w+.085*t**2+.047*np.cos(8.*u+4.11*t)*t,y,z)
    C=hue('397867','d1eee2',.341+.231*t+.173*np.sin(17.441*u-.457)+.116*np.cos(37.*u+7.57*t)+.146*np.sin(54.16*u-2.61*t+seed))
    s.mesh('Hot spill',g,C,FALL,st=curve_uv(u*width,t*h))
    if s.far:return
    rng=np.random.default_rng(8741)
    for j in range(26):
        ui=-.954+1.796*(j+.411*rng.random())/26.
        ti=rng.uniform(.046,.784)
        to=min(.938,ti+rng.uniform(.162,.667))
        t=np.linspace(ti,to,13)[:,None]
        lane=np.linspace(.0,1.,13)[:,None]
        lift=np.sin(pi*lane)
        sweep=ui+.026*np.sin(9.291*t+seed+j)
        n=np.linspace(-1.,1.,3)[None]
        u=sweep+rng.uniform(.006,.044)*n*(.091+.951*lift)
        w=width*(.39+.63*soft(.0,.344,t)-.211*soft(.52,1.,t))
        ripple=ripplecrest(u,t,seed)
        x=u*w+.085*t**2+.047*np.cos(8.*u+4.11*t)*t
        y=h*(1.-soft(.22,1.,t)**1.34*1.116)+ripple+.009+.119*soft(.3,.0,t)*lift
        y+=.147*soft(.56,.942,t)*np.cos(14.*u+4.87*t+seed)
        z=.391-1.167*(1.-np.exp(-7.63*t))-.517*t+.129*u*u+.62*ripple
        z-=.013+rng.uniform(.016,.093)*lift
        c=hue('549886','daffe9',.31+.438*lift+.187*np.cos(29.13*t+j))
        s.mesh('Leaping white',p+point(x,y,z),c,FALL,st=curve_uv(u*1.737,t*h))
    for j in range(17):
        a=1.718*j
        r=width*(.069+.098*sin(a*1.381)**2)
        q=p+v((.827*sin(a)+.14)*width,.102,-1.393+.083*cos(a))
        s.orb('Foaming brink',q,(r*1.63,r*.497,r),'b2e2d1',FALL,7,4,power=.71,ruffle=.27)
        if j%2==1:
            t=np.linspace(.0,1.,9)
            foam=q+point((t-.22)*r*(1.+cos(a)),.007+r*(.237+.714*sin(a)**2)*np.sin(pi*t),
                         -.238*t-.076*np.sin(4.73*t+1.61*a))
            s.stroke('Hissing surf',foam,.004+r*.097*np.sin(pi*t),
                     'bbe3d2' if j%4==1 else '8bdbc5',FALL,4,1,axis=BACK)
    # Ringlets fade into the triplanar caustics in engine.
    for j in range(6):
        angle=2.399*j
        o=p+v(.281*cos(angle),.114,-1.127+.161*sin(angle))
        s.ellipse('Fine spray',o,.314+.143*sin(j),.213,.008,'d3ebd6',POND,
            (RIGHT,BACK),18,4,span=(angle,angle+3.371))
    for j in range(13):
        a=1.731*j
        b=.161+.317*sin(j*2.61)**2
        q=p+v(.755*sin(a)+.183,.169,-1.382+.096*cos(a))
        path=np.stack((q,q+UP*b*.21+FRONT*.057,q+UP*b*.481+FRONT*.081))
        s.stroke('Venetian spray',path,[.016,.009,.003],'91ded1',FALL,4,1)
        s.orb('Drop',q+UP*b*.576+FRONT*.101,(.013,.024,.013),'b6e3d9',GLASS,6,4)
def grotto(s):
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
        P=facies(s,p,[w,h,r],seed=j*1.617+.68,cold=False,master=False,mossy=True,
               tilt=.19*sin(3.819*j))
        if not s.far and j in (0,1,2,7,9,11,12):
            lateral=1. if x<0 else -1.
            index=np.argmax((P[-3,:,0]-x)*lateral*.81-(P[-3,:,2]-z))
            for k in (-2,0,1):
                q=P[-3,(index+k)%P.shape[1]]
                d=norm(q-p)
                # Seed at the exposed stone instead of at an approximate
                # height. The whole folded blade is visible over the rim.
                a=2.323*lateral-.387*k
                scale=(.431+.179*cos(j+1.761*k))*(1.19 if j<11 else .78)
                spray(s,q-.026*d,scale,a,reach=1.17,tip=.084,tint='91b254',scale=.152)
                if not k and j in (1,2,9):
                    fernblade(s,q-.035*d,a,.716,.592,.141,.391*j,'304828','a6b970')
                if k or j in (0,9,12):
                    chain(s,q-.014*d,scale*(1.06+.512*cos(j*2.564)),a,.694)
                for idx in range(3):
                    pt=q+.097*d+.081*idx*arm(j*1.47)
                    radius=.129+.073*cos(1.43*j+idx)
                    s.orb('Fleecy hood',pt-.128*d,(radius,.651*radius,.91*radius),
                        '648237' if idx%2==0 else '768d3e',MOSS,8,5,ruffle=.219)
    s.group='87 Travertine fan'
    # A scalloped apse of hollow formations. The middle is worn down to a
    # trough where water cuts across a milky blue layer of precipitate.
    for i in range(15):
        x=-2.55+i*.393
        z=4.187-.112*x*x+.217*sin(i*3.812)
        height=2.231+.192*cos(x*7.)+1.691*soft(.879,1.93,abs(x-.49))
        r=.521+.19*cos(i*2.997)
        c=v(x,.0,z)
        shift=.196*sin(i*2.447)
        path=[[*c-.32*UP,r*1.13,r], [*(c+UP*height*.53),r,.71*r],
            [*(c+UP*height*.88+RIGHT*shift),r*.731,.94*r],
            [*(c+UP*height+RIGHT*shift+.23*BACK),r*.691,.817*r]]
        pillar(s,'Scallop',path,1.271*i,'282e28','999167',s.n(10,6),tilt=.09)
        p=c+UP*height+RIGHT*shift+.23*BACK
        s.stone('Incised limestone',p,(r*.847,.143,r*.876),'575332','8d975f',MOSS,i,s.n(9,6),5)
        if not s.far:
            for j in range(4):
                q=c+v(.17*j-.291,1.551,-.416)
                k=.151+.081*cos(j*1.713+i)
                s.flake('Silica rim',q+UP*.171*j,rot_y(.56*i)@rot_x(.217),k*1.171,k,.048,
                   '908461','bdac83',ROCK,i*3.13+j)
    # A shelf meets the water behind the upper curl of the spill.
    s.stone('Water seat',v(.437,1.082,3.742),(1.603,1.251,.868),'304034','88855b',ROCK,2.437,s.n(19,9),7)
    for j in (-1,1):
        p=v(.487+j*1.11,1.773,3.512)
        s.stone('Trough',p,(.473,.941,.627),'646342','918c59',ROCK,1.216+j,s.n(13,8),8)
    s.stone('Bath rim',v(-.416,.654,2.742),(.253,1.281,.476),'272b22','73954b',ROCK,2.39,s.n(13,8),7,.13,.071)
    s.stone('Bath rim',v(1.426,.449,2.556),(.331,1.194,.428),'2d3b25','846e44',ROCK,1.84,s.n(14,8),7,-.25,.19)
    springhead(s)
    font(s,v(.434,.0,3.673),1.071,2.721,1.11)
    # The branches naturally lean in from the screen left. The asymmetric
    # vault frames the bright pool with a single dark arm and a fall of ivy.
    s.group='88 Bent yew'
    wood(s,[[-4.911,-.831,.721,.711],[-4.767,1.911,.461,.74],
            [-4.474,2.875,1.37,.56],[-3.113,3.74,2.157,.493],[-1.496,4.488,3.243,.389],
            [-.126,4.254,3.464,.299],[1.17,4.573,3.811,.171],[2.692,4.081,3.738,.073]],1.341,2)
    wood(s,[[-4.119,3.144,1.391,.427],[-3.381,4.317,.328,.337],[-2.8,4.861,-1.041,.223],
             [-1.849,4.773,-1.26,.131]],1.638,1)
    if s.far:
        crown(s,v(-2.89,4.747,-1.113),1.541,.721,2.133,4.337)
    else:
        # Compact instead of large crowns to keep the distant cliff visible.
        stems=[v(-2.89,4.747,-1.113),v(-3.818,3.668,1.178),v(-1.734,4.441,3.057)]
        for j,p in enumerate(stems):
            for i in range(8):
                a=i*2.399+.83*j
                r=.616+.341*cos(1.173*i)
                if i%2==1:
                    tip=p+arm(a)*(.53+.476*r)
                    spray(s,tip,.446+.33*r,a,reach=.627,tint='84a64f',tip=.137,scale=.267)
                    chain(s,tip,.586+.274*sin(a+.76*j),a+1.19,.612)
                o=s.orb('Mossy pad',p+arm(a)*.53,(r,r*.449,r*.713),'325a28',MOSS,11,6,ruffle=.25)
                palette_y(o,'274124','819f41',p[1]-.381,p[1]+.37)
                spray(s,p+arm(a)*.473,.879,a,reach=.29,tint='638835',tip=-.36)
    for j,(p,h) in enumerate([((-2.791,4.808,-1.066),2.166),((-1.181,4.338,3.228),1.781),
                               ((-.81,4.354,3.336),1.216),((-2.976,3.876,2.217),2.333),
                               ((1.234,4.481,3.841),1.077)]):
        for i in range(s.n(4,1)):
            b=np.asarray(p)+RIGHT*.077*i
            chain(s,b,h*(1.-.173*i),2.399*j+1.417*i,.92)
    veil(s,v(-2.73,4.803,-.697),v(-1.877,4.284,3.057),1.391,.62,.96,True)
    veil(s,v(-1.837,4.259,3.143),v(.949,4.516,3.678),1.041,.73,1.191,True)
    s.group='89 Sulphur shallows'
    # Short travertine terraces mark the thermal vents feeding into the
    # deeper pool. They stop short of the walking strip at the front.
    for sign in (-1,1):
        for i in range(6):
            q=v(sign*(3.216+.467*cos(i*.857+sign)),.154,-1.576+.644*i)
            r=.419+.154*sin(i*2.39+sign)
            for k in range(s.n(3,1)):
                start=q+k*(UP*.083+.067*sign*RIGHT)
                s.stone('Sulphur shelf',start,v(r*.954,.084,r*1.273),
                    '895c35','bcac71',ROCK,i*3.114+k*1.419,s.n(15,7),s.n(6,4))
            if not s.far:
                q+=UP*.211
                for j in range(2):
                    q+=arm(j+.431)*.099
                    s.orb('Saffron water bud',q+.076*UP,(.037,.121,.034),
                          '987647',FLOWER,8,5,power=.839)
                    spray(s,q,.284,i+.51*j,.67,'689a48',.117)
        for j in range(9):
            p=v(sign*(2.713+.317*cos(j*2.397)),.16,2.49+.211*cos(j*3.671))
            h=.77+.23*cos(j*2.91)
            d=arm(j*2.399)
            tip=p+UP*h+d*.383
            s.blade('Alpine leaf',p,tip,.184,side(j*2.399),
                '254626','79943a',bend=.089*d-.164*sign*RIGHT,
                roll=.841,reach=.71,steps=s.n(9,4),cols=s.n(5,3),weight=.43)
    if not s.far:
        for j in range(13):
            p=v(-1.356+.261*j,.0,2.717+.267*cos(j*2.136))
            if abs(p[0]-.412)<.953:continue
            r=.373+.291*cos(j*1.297)**2
            s.stone('Brinkstone',p,(r,r*.571,r*.741),'414834','91825a',ROCK,
               j,11,7,dip=.15)
            spray(s,p+.21*UP,r*.664,j,.791,'72843d')
        for j in range(6):
            q=v(-3.022+.117*j,2.46+.144*cos(j*5.17),2.346+.17*cos(j*2.136))
            tassel(s,q,FRONT,.78+.521*cos(j*2.547),j*.92,False)

    for i in range(s.n(19,7)):
        a=i*2.399
        p=v((1. if sin(a)>0 else -1.)*(2.871+.266*cos(a*3.738)),.069,2.091*sin(a*1.721))
        h=.473+.394*cos(i*3.281)
        crozier(s,p,a,h,.137+.061*sin(i),1.274,'274335','98b258',True)
        if not s.far:
            spray(s,p,.437+.146*sin(i*1.183),a,1.447,'799951',tip=.183)
            if i%3==0:fernblade(s,p,a,1.027,.461,.173,i*1.367)
def deposits(s):
    if s.far:return
    s.group='90 Bubble of light'
    for j in range(36):
        x=1.946+.36*sin(2.939*j)+.486*cos(j*.714)
        z=.792+.412*cos(2.471*j)+.431*sin(1.33*j)
        if x<1.777:continue
        p=v(x,.079+.027*sin(1.117*j)**2,z)
        k=.018+.033*cos(j*2.14)**2
        s.orb('Pearl bubble',p,(k,k*.54,k),'a3dfbe',GLASS,7,4)
        if j%5==0:
            s.ellipse('A bubble breaks',p+.028*UP,k*2.13,k*2.28,.004,
                'dce4ae',POND,(RIGHT,BACK),16,4,span=(.211*j,3.77+.214*j))
    for sign in (-1,1):
        for j in range(11):
            a=j*2.399
            p=v(sign*(2.836+.488*cos(a)),.094,-2.937+.296*sin(a))
            r=.246+.135*sin(j*1.711)
            s.stone('Warm pools',p,(r*1.184,r*.521,r*.921),'705031','cebd8b',
                ROCK,1.291*j,9,6,lean=.29,dip=.14)
        for j in range(3):
            p=v(sign*(2.579+.191*cos(j*4.11)),.118,-1.96+.266*sin(j*2.113))
            h=.493+.314*sin(j*.87)**2
            crozier(s,p,.74*sign,h,.101+.041*sin(j),1.216,'246348','7fa744',True)
def make(s):
    bowls(s)
    deposits(s)
    grotto(s)
