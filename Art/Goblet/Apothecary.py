"""Practical storage. Two distinct levels of book covers, pottery and tools."""
from Calyx import *
from Nest import WOODROW,COPPER,GILT,UMBER
BOOKS=('5c3427','3e5851','4a5133','664136','79502c','695038','663e35','656b3f','49342d','344d49')
POTS=('3b7265','579599','9c6644','3c5554','93554b','8b7250','657746','846062')

def volume(s,p,w,h,d,i,turn=0.,lean=0.,flat=False):
    seq=len(data)
    c=BOOKS[i%len(BOOKS)]
    if s.far:
        s.timber('Spine',(.0,.5*h,0.),(w,h,d),c,PAPER,bevel=0.)
    else:
        s.timber('Pages',(.0,.496*h,.0),(w*.86,h-.012,d*.924),'ccac75',PAPER,bevel=.004)
        for sign in (-1,1):
            s.timber('Cover',(sign*(w*.5-.004),.5*h,.0),(.008,h,d),c,FABRIC,bevel=.002)
        from Vellum import spine
        spine(s,w,h,d,c,i)
        if flat or i%4==1:
            for sign in (-1,1):
                line=v(.191*sign*w,h-.005,.0)
                s.stroke('Signatures',[line-.413*d*BACK,line+.41*d*BACK],.00087,'976d41',PAPER,3,1,axis=RIGHT)
    R=rot_y(turn)@rot_z(lean)
    if flat:
        R=rot_y(turn)@rot_z(.5*pi)
        p=np.asarray(p)+.5*h*RIGHT+.5*w*UP
    transform(data[seq:],p,R)

def bottle(s,p,h,r,i):
    c=POTS[i%len(POTS)]
    q=i%4
    shape=[[(0.,.82),(.08,.97),(.32,1.0),(.48,.91),(.61,.63),(.69,.43),(.8,.4),(.8,.49),(.87,.48),(.871,.22)],
           [(0.,.86),(.043,.99),(.51,1.),(.61,.96),(.67,.8),(.7,.38),(.834,.33),(.854,.46),(.895,.47),(.896,.18)],
           [(0.,.54),(.08,.88),(.36,1.),(.56,.89),(.74,.69),(.78,.56),(.85,.65),(.866,.36)],
           [(0.,.81),(.23,.98),(.63,1.),(.77,.75),(.82,.82),(.847,.53)]][q]
    rows=np.asarray(shape)*[h,r]
    k=s.n(12,6)
    obj=s.lathe('Apothecary vessel',p,rows,c,GLASS if q!=3 else ENAMEL,k)
    palette_y(obj,col(c)*.68,col(c)*1.21,p[1],p[1]+.8*h)
    w=r*(.36 if q<=1 else .61 if q==2 else .744)
    s.lathe('Cork stopper',p+UP*(h*rows[-1,0]/h),[(-.021,w*.85),(.062*h,w),(.108*h,w*.95),(.11*h,.002)],
            '9b6b40',WOOD,k)
    if s.far:return
    if i%3==2:
        s.ellipse('Wound tie',p+UP*h*.755,w*1.08,w*1.08,.005,'c99f58',THREAD,(RIGHT,BACK),12,5)
        return
    a=np.linspace(-1.,1.,7)[None,:]+pi
    y=np.linspace(.261,.477,4)[:,None]*h
    reach=np.interp(y,rows[:,0],rows[:,1])+.005
    xyz=p+point(reach*np.sin(a),y,reach*np.cos(a))
    tint=hue('b98848','e1bc7c',.19+.77*np.cos(a-pi))
    s.mesh('Vessel label',xyz,tint,PAPER)
    q=np.linspace(.015,.985,6)[:,None]
    x=xyz[2,1:-1]
    s.stroke('Ink dab',x+.0015*FRONT,.003,'72512f',PAPER,3,1)

def crock(s,p,h,r,flavor=0):
    """Glazed earthenware. A ridged foot, thick painted shoulder, lid and tie."""
    rows=np.array([(0.,.623),(.082,.635),(.103,.587),(.174,.681),(.493,1.),(.633,.991),
                   (.751,.796),(.782,.628),(.824,.61),(.85,.757),(.893,.741),(.893,.503)])
    tint=['998056','926741','617255','807048','794c3d'][flavor%5]
    obj=s.lathe('Jar',p,rows*[h,r],tint,ENAMEL,s.n(24,8))
    palette_y(obj,col(tint)*.72,col(tint)*1.13,p[1],p[1]+.75*h)
    s.lathe('Earthen lid',p,np.array([(.872,.773),(.891,.691),(.954,.198),(.996,.104),(1.,.004)])*[h,r],
         'a28654',ENAMEL,s.n(23,8))
    if s.far:return
    for n,level in enumerate((.122,.417,.593,.731)):
        a=np.linspace(0.,TAU,36,endpoint=False)
        y=level+.023*np.sin(6*a)*(flavor%2)
        radius=np.interp(y,rows[:,0],rows[:,1])*r
        points=p+point(np.sin(a)*radius,y*h,np.cos(a)*radius)
        s.stroke('Curled band',points,.008 if n!=1 else .013,['543f34','b5935c','704735','5e5342'][n],
            ENAMEL,5,1,True,UP)
    for k in (-1,1):
        s.ellipse('Small handle',p+RIGHT*(k*.813*r)+UP*h*.742,.15*r,.111*h,.014,'85664b',BRONZE,(RIGHT,UP),13,5)
def basket(s,p):
    h=.779;r=.251
    rows=np.array([(0.,.791),(.06,.913),(.351,1.066),(.654,1.069),(.887,.97),(.91,.8),(.997,.065)])
    s.lathe('Lidded basket',p,rows*[h,r],'94754c',THREAD,s.n(26,9))
    if s.far:return
    for i,t in enumerate((.052,.827,.851,.913,.943)):
        a=np.interp(t,rows[:,0],rows[:,1])*r
        s.ellipse('Bound reed',p+UP*h*t,a,a,.012,('9d804f','735936','ad8b4a','765733','c29962')[i],THREAD,(RIGHT,BACK),21,5)
    for side_i in (-1.,1.):
        t=np.linspace(.043,.849,16)
        d=r*np.interp(t,rows[:,0],rows[:,1])+.002
        for j in range(10):
            a=t*side_i*2.38+j*TAU/10
            pts=p+point(d*np.sin(a),h*t,d*np.cos(a))
            s.stroke('Diagonal weave',pts,.008,('6e5630' if side_i==1 else 'c39d5e'),THREAD,4,1)
    s.ellipse('Handle',p+UP*h*.981,.066,.06,.016,'886032',BARK,span=(0.,pi),steps=15,seg=6)
def whistle(s,p,i):
    r=.042
    points=[p+UP*.231,p+v(-.016,0.,-.007),p+v(.043,.003,.014),p+v(.016,.184,.021)]
    s.stroke('Carry strap',points,.008,'392d26',THREAD,5,1)
    c=['563c34','2d302d','5e5284','544f39'][i%4]
    s.timber('Whistle',p-UP*.043,(.052,.117,.068),c,BRONZE,bevel=.009)
    s.timber('Slot',p+v(.029,-.043,.0),(.014,.014,.042),'221d1d',WOOD,bevel=0.)
    s.orb('Rivet',p+v(.029,.0,.0),(.009,.008,.009),'bf9461',BRONZE,6,4)
def bag(s,p):
    s.orb('Canvas pack',p+UP*.273,(.257,.293,.297),'816245',FABRIC,s.n(15,8),s.n(10,5),power=.506)
    s.orb('Storm flap',p+UP*.499-.029*RIGHT,(.259,.128,.291),'72533b',FABRIC,
          s.n(16,8),s.n(10,5),power=.63)
    s.orb('Pocket',p+UP*.205-.238*RIGHT,(.083,.139,.196),'a07a50',FABRIC,s.n(14,7),s.n(8,5),power=.439)
    if s.far:return
    for z in (-.163,.163):
        q=p+BACK*z
        s.timber('Leather strap',q+UP*.349-RIGHT*.258,(.031,.339,.057),'604231',FABRIC)
        s.timber('Clasp',q+UP*.321-RIGHT*.274,(.021,.049,.074),'ad884c',BRONZE,bevel=.007)
    s.ellipse('Loop',p+UP*.594,.082,.101,.018,'5a412d',FABRIC,(BACK,UP),12,5,(0.,pi))
def cases(s):
    # Looking at the entrance from the bed, shelves on the left; basket and
    # memento alcove on the right. A free passage between them is kept clear.
    s.group='21 Mementoes'
    basket(s,v(-.971,.007,.999))
    crock(s,v(-.976,.012,2.049),.684,.186,2)
    crock(s,v(-.937,.014,2.484),.469,.156,4)
    for y in (1.009,1.825):
        s.timber('Reclaimed sill',(-1.149,y,1.476),(.289,.051,.788),WOODROW[4],WOOD,bevel=.017)
    s.timber('Whistle back',(-1.176,1.419,1.448),(.073,.793,.717),'514531',WOOD)
    s.timber('Rail',(-1.049,1.662,1.454),(.074,.047,.762),'996e3a',WOOD)
    if not s.far:
        for i in range(5):whistle(s,v(-1.013,1.439-.069*sin(i*3.491),1.213+.119*i),i)
        s.timber('Trinket box',(-1.096,1.1,1.42),(.201,.141,.324),'884937',WOOD,bevel=.024)
        s.timber('Trinket lid',(-1.096,1.183,1.42),(.215,.037,.341),'97603e',WOOD)
        for z in (1.30,1.54):
            s.timber('Brass edging',(-.994,1.123,z),(.016,.131,.021),'c3a26f',BRONZE,bevel=.004)
    s.group='22 Field notes'
    bag(s,v(.982,.009,.981))
    for y in (.043,.411,.823):
        s.timber('Bookcase',(.986,y,2.181),(.361,.052,.941),WOODROW[2],bevel=.014)
    for z in (1.732,2.635):
        s.timber('Bookstand',(.986,.435,z),(.355,.833,.055),'69452e',bevel=.011)
    for j in range(3):
        for i in range((7,7,3)[j]):
            lean=.024*cos(i*3.145)+(.368 if j==1 and i==6 else .213 if j==2 and i==2 else .0)
            z=(2.546 if j!=2 else 2.079)-.101*i
            if i==6:z-=.126 if j==1 else .053
            if i==2 and j==2:z-=.083
            q=v(.971+.019*sin(i*13.72),[.071,.439,.851][j]+.043*abs(sin(lean)),z)
            h=.256+.046*cos(i*2.17+j)+.037*j
            volume(s,q,.073+.011*sin(i+j*2),h,.20+.029*sin(i*3.),j*9+i,.5*pi+.058*sin(i),lean=lean)
    # A stack on its side, signatures towards the entrance.
    for i in range(3):
        volume(s,v(.83+.011*sin(3.1*i),.853+.061*i,2.398),.058,.303,.228,i*3+1,
                  turn=.067*cos(2.87*i),flat=True)
    if not s.far:
        from Vellum import case
        case(s)
    s.group='23 Explorers alcove'
    s.timber('Hat rack',(1.094,1.89,1.765),(.105,.083,1.628),'6f5436',bevel=.018)
    for i in range(5):
        z=1.166+.311*i
        s.timber('Hook',(1.102,1.879,z),(.329,.044,.044),'7b6740')
        if i in (0,4):
            q=v(.925,1.548,z)
            s.orb('Hide pouch',q,(.114,.171,.131),'896847',FABRIC,14,8,power=.81)
            s.stroke('Pouch loop',[q+UP*.142-.061*BACK,v(.938,1.915,z),q+UP*.142+.061*BACK],
                  .011,'50412e',FABRIC,6,3,axis=RIGHT)
            s.ellipse('Tie',q+UP*.113,.092,.116,.011,'675737',THREAD,(RIGHT,BACK),13,5)
            s.orb('Flap',q+v(-.101,.043,0.),(.026,.083,.095),'976842',FABRIC,11,7,power=.65)
            s.orb('Loop fastener',q+v(-.127,.017,.0),(.012,.017,.018),'b18f4d',BRONZE,7,4)
        else:
            p=v(.947,1.291+.203*sin(i*4.)**2,z)
            s.stroke('Cord',[p+UP*.061,v(.967,1.911,z+.014),p+v(.014,.0,.044)],.009,'584835',THREAD,5,2)
            s.orb('Gourd',p,(.115,.138,.111),'8f6f3d',BARK,s.n(14,7),s.n(8,5),ruffle=.055)
            s.lathe('Gourd neck',p,[(.106,.035),(.177,.027),(.193,.044),(.221,.021)],'614733',WOOD,8)
            if not s.far:
                for j in range(3):
                    d=arm(.732*j)
                    s.ellipse('Netting',p,.113,.143,.005,'5e4735',THREAD,(d,UP),16,4)
    # An old fishing pole rests at the entrance to the rootway.
    p=v(2.638,.058,5.39)
    s.stroke('Fishing pole',[p,p+v(.241,1.222,.037),p+v(.362,2.306,.14)],
         [.036,.026,.012],'93683c',WOOD,7,2)
    crock(s,v(2.948,.0,5.419),.527,.207,1)

def kettle(s,p):
    h=.298
    profile=[(.0,.129),(.031,.176),(.089,.219),(.121,.23),(.174,.223),(.225,.156),(.236,.167),
           (.254,.131),(.272,.041),(.297,.028),(.309,.006)]
    pot=s.lathe('Burnished pot',p,profile,'815c3e',ENAMEL,s.n(28,9))
    palette_y(pot,'413734','a66943',p[1],p[1]+.23)
    s.ellipse('Arched handle',p+.183*UP,.21,.274,.018,'53432e',BRONZE,(RIGHT,UP),s.n(23,10),5,(0.,pi))
    s.pipe('Tea spout',[(*(p+v(.151,.093,.0)),.064),(*(p+v(.272,.184,.0)),.046),(*(p+v(.316,.265,.0)),.037)],
         '80654a',ENAMEL,8,2,axis=FRONT)
def kitchen(s):
    s.group='24 Galley'
    from Hollow import herb
    for k in (-1,1):
        z=3.55+k*1.047
        p=v(2.735 if k==1 else 2.558,.0,z)
        for j in range(3):
            q=p+RIGHT*((j-1)*.689)
            s.orb('Masonry underbench',q+.422*UP,(.386,.465,.351),['7c7858','878562','706749'][j],
                  ROCK,s.n(16,8),s.n(9,6),power=.396,ruffle=.053)
        s.timber('Breadboard top',p+UP*.876,(2.109,.086,.764),'855e41',WOOD,bevel=.034)
        s.timber('Dish shelf',p+UP*1.899+BACK*.155*k,(2.227,.05,.472),WOODROW[2],WOOD,bevel=.022)
        for d in (-.664,.623):
            z0=z+k*.208
            s.stroke('Brackets',[[p[0]+d,1.499,z0+.146*k],[p[0]+d,1.766,z0],[p[0]+d,1.878,z0-.126*k]],.031,
                     '624832',WOOD,6,1,axis=RIGHT)
            s.stroke('Counter post',[[p[0]+d,.812,z0+.145*k],[p[0]+d,1.942,z0+.145*k]],
                     .042,'604833',WOOD,7,1,axis=RIGHT)
        for i in range(5):
            q=p+RIGHT*(i-2)*.374
            bottle(s,q+v(.0,1.927,.131*k),.27+.099*sin(i*3.72),.115+.02*sin(i*2),i+3*k)
            if s.far:continue
            w=q+UP*1.878-BACK*.113*k
            if i%2:
                s.stroke('Spoon handle',[w,w-.326*UP],.016,'a6844f',WOOD,5,1)
                s.orb('Bowl of ladle',w-.362*UP,(.065,.103,.042),'84613f',WOOD,10,6)
                s.orb('Soup stain',w-.361*UP-.023*k*BACK,(.049,.071,.021),'5d412d',WOOD,9,6)
            else:
                from Galley import pan
                pan(s,w,k,i)
    p=v(2.768,.899,4.597)
    s.lathe('Hearth',p,[(-.018,.361),(.047,.369),(.113,.338),(.124,.319),(.155,.262),(.162,.146)],
            '675942',ROCK,s.n(19,9))
    s.ellipse('Smouldering coals',p+.158*UP,.166,.166,.029,'e79443',CANDLE,(RIGHT,BACK),18,6)
    kettle(s,p+.174*UP)
    s.timber('Chopping board',(2.33,.942,2.503),(.623,.039,.427),'bb8f5f',WOOD,rot_y(.059),.014)
    for i in range(3):
        p=v(2.90+i*.211,.923,2.493)
        from Galley import dish
        dish(s,p,i)
    crock(s,v(1.99,.923,4.649),.352,.159,1)
    from Galley import service
    service(s)
    # Hanging herb rack. All low tips are outside the walking envelope.
    s.stroke('Drying rack',[[3.748,2.511,2.68],[3.739,2.476,3.559],[3.672,2.483,4.382]],
          .039,'6e5135',WOOD,s.n(8,5),2)
    if s.far:return
    for i in range(10):
        p=v(3.749+.028*sin(i),2.478,2.808+.171*i)
        herb(s,p,c0='70502f' if i%3==2 else '5e7136',c1='b59043' if i%3==2 else '9c9d4b',
             length=.251+.212*cos(i*1.51)**2,seed=i*2)
    for i in range(8):
        t=i*2.3992
        q=v(2.242+.151*sin(t),.985,2.44+.064*cos(t))
        s.orb('Dried fruit',q,(.041,.042,.039),['b6803f','835436','a26d3d'][i%3],BARK,8,6,ruffle=.08)
