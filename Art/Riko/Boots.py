"""Layered field boots and fitted stockings, including articulated forefoot."""
from Kit import *
from Coat import trace,stitch,tailored,snap

HIDE='45372c'
HEM='ae8156'
ELM='b49163'
HEEL='573a31'
TOE='383b31'
COVER='66654f'
LINING='e4c896'
TURN='c4b184'
FRONT='a8a8b2'
SHADE='625d7a'

SOCKROWS=np.array([(842.,50,5,53,70,.97),(854.,52,6,55,71,.984),(864.,52.5,6,54.5,71,.984),
 (896.,49.,7,52.5,73,.96),(928.,44.5,8.,48.,74,.919),(955.,41.,8.,45.,75.,.9),
 (973.,39.6,9.,44.,76.,.918),(989.,39.5,8.4,43.,76.5,.922),(1007.,42.,4.,44.,77.,.953),
 (1031.,44.,-.2,46.5,78.,.967),(1056.,43.,-2.5,45.4,78.8,.979),(1091.,39.6,-5.,43.,79.,.969),
 (1138.,35.2,-5.,39.,79.,.959),(1198.,30.4,-2.,34.,81.,.961),(1249.,29.,0,30.1,82.,.986)])
SR=spline(SOCKROWS,4)
def fitsock(y,a,s,dr=0.):
    rx,z,rz,m,e=[np.interp(y,SR[:,0],SR[:,i]) for i in range(1,6)]
    knee=gap(y,974.,14.)
    return cross((s*(m+(rx+dr)*signed(np.sin(a),e)),y,
        z+(rz+dr)*signed(np.cos(a),e)+1.24*knee*np.cos(3.*a)))
def stocking(s):
    k=len(data)
    # Continue a fairly dense central ring for the forward bend.
    y=SR[:,0,None]
    a=np.linspace(0.,2.*pi,34,endpoint=False)[None,:]
    p=fitsock(y,a,s)
    c=color(SHADE,.94+.064*np.cos(a)+.037*gap(y,948.,65.))
    grid('Ribbed tights',p,c,14,.62,SOCK,loop=True,flip=s<0)
    v=np.linspace(0.,1.,19)[None,:]
    t=-.729+.121*np.sin(y*.015)+v*(1.49+.136*gap(y,943.,113.))
    p=fitsock(y,t,s,1.46)
    c=mix([149,150,175],[177,180,196],soft(.34,.91,np.cos(t-.14))[...,None])
    grid('Pale inset',p,c,14,.39,SOCK,flip=s<0)
    for i in (0,-1):
        trace('Stocking seam',p[:,i]+[0,0,.23],.679 if i==0 else .97,'534e69',SOCK)
        trace('Fine • raised welt',p[:,1 if i==0 else -2],.38,'c2bfd3',SOCK)
    # Shallow darker insert curving around the kneecap. Slim return at back.
    u=np.linspace(0.,1.,9)[:,None]
    t=np.linspace(-.72,.89,16)[None,:]
    y=971.+(u-.5)*29.2+3.45*np.cos(t*4.)+2.12*t+9.72*u*gap(t,.051,.44)
    p=fitsock(y,t,s,1.91)
    c=mix([138,142,159],[147,153,171],soft(.45,.161,abs(u-.44))[...,None])+np.zeros_like(t)[...,None]
    grid('Stretched kneecap',p,c,14,.0,SOCK,flip=s<0)
    for offset in [0,14]:
        t=np.linspace(2.28,4.125,15)
        y=967.+offset+3.97*np.cos(3.*t)
        p=fitsock(y,t,s,1.05)
        trace('Fold behind knee',p,.23+1.01*np.sin(np.linspace(0,pi,len(t))),'4b435f',SOCK)
    tagged(k,arm_side(s,'Stocking'))

def breeches(s):
    # The Delver uniform has two independent fastenings, one at the hem of
    # the shorts and one at the top of the stockings. The air between them
    # must stay leg width through a full stride.
    k=len(data)
    rows=[(693.,39,-2.,55,52*s,.76),(716.,52,1.,62,53*s,.724),
          (742.,61,2.,74,58*s,.754),(760.,62.8,3.,74,61*s,.76),
          (772.,62.,4.,69.,63*s,.786),(777.,61.5,5.,67,64*s,.796),
          (781.,59.,5.,65,65*s,.812),(782.,52.,4.,56,65*s,.831)]
    def curve(p,a,t):
        p[:,:,1]+=soft(.49,.99,t)*(3.64*np.sin(a)*s-.81*np.cos(a))
        return p
    o=loft('Playsuit short',rows,'432f23',4,.625,SHORT,seg=32,k=3,fn=curve)
    hem=o['p'].reshape(-1,32,3)[-8]
    ring('Shorts hem',np.column_stack((hem,np.full(32,1.32))),'2f2019',SHORT,4)
    tagged(k,arm_side(s,'Short'))
    k=len(data)
    loft('Above stocking',[(737.,45,1.,56,61*s,.88),(760.,55.,3.,60.,64*s,.85),
        (784.,55.,4.,60.,65*s,.886),(812.,53.2,5.,58,68*s,.919),
        (842.,49.,5.,54.,70*s,.933),(855.,43.,5.,47.,71*s,.949)],
        SKIN,2,.491,SHORT,seg=28,k=3)
    h,r,d=spline([(793.,49.,52.),(792.,56.,60.),(795.,58.2,62.2),(801.,58.9,62.9),
        (819.,57.1,61.6),(822.,56.,60.),(824.,53.,58.),(824.,49.,52.)],2).T
    a=np.arange(48)[None,:]*2.*pi/48
    edge=soft(.24,.92,np.cos(a))
    y=h[:,None]+1.75*np.sin(a)-edge*(3.3+9.47*soft(798.,822.,h[:,None]))*gap(np.sin(a),0.,.604)
    p=cross((s*(67.5+r[:,None]*signed(np.sin(a),.826)),y,5.+d[:,None]*signed(np.cos(a),.826)))
    c=mix(col('663723'),col('8a5a3a'),soft(822.,812.,h[:,None,None]))+np.zeros_like(p)
    grid('Twin rivet suspension',p,c,4,.587,DEC,loop=True,flip=s<0)
    for i in (3,-3):
        snap('Thigh band stud',p[7,i],'453530',DEC,4.52)
    ring('Suspension rolled edge',np.column_stack((p[-5],np.full(48,1.08))),'57341e',DEC,4)
    # Inverted notch reveals the pale front panel of the stockings.
    h,r,d=spline([(837.,48.,52.),(836.,54.,60.),(838.,57.,63.),(844.,58.,63.6),
         (870.,60.,64.3),(878.,59.5,63.),(880.,55.,60.),(879.,49.,55.)],2).T
    a=np.arange(56)[None,:]*2.*pi/56
    fx=1.37*np.sin(a*2)-20.4*gap(np.sin(a),.0,.181)*soft(.24,.98,np.cos(a))
    y=h[:,None]+1.17+2.53*np.sin(a)+fx*soft(843.,875.,h)[:,None]
    p=cross((s*(71.3+r[:,None]*signed(np.sin(a),.856)),y,6.+d[:,None]*signed(np.cos(a),.856)))
    grid('Bridge cut garter',p,'885f40',4,.635,DEC,loop=True,flip=s<0)
    for j,c in [(3,'71401f'),(-5,'5b381e'),(-4,'b38450')]:
        ring('Piped garter edge',np.column_stack((p[j],np.full(56,.97))),c,DEC,4,seg=6)
    # Shallow pressed border following the inverted notch.
    ring('Garter throat',np.column_stack((p[6]*[1.002,1.,1.009],np.full(56,.84))),'a97642',DEC,4,seg=5)
    idx=np.arange(-13,14)
    curb=mix(p[6,idx],p[-5,idx],.596)
    curb[:,2]+=.83
    trace('Oxide edge',curb,.77,'573824',DEC)
    stitch('Garter welt',curb+[0.,2.27,.28],'b58d5b',DEC,17,r=.47)
    tagged(k,arm_side(s,'Thigh'))

# Ankle stacked on a wide, low toe box. The last rings are flat on the floor.
UPPER=np.array([(1135,51,-4.,51,80,.82),(1159,55,-6.,59,80,.795),(1182,53,-5.,58,80,.789),
 (1204,50,-6.,57,81,.78),(1224,53,-4.,60,82,.817),(1236,56,1.,66,82,.838),
 (1248,59,14.,82,82,.827),(1256,62,21.,89,82,.821),(1265,65,32.,100,82,.773),
 (1275,67,36.,104,82,.732),(1291,69,37.,106,82,.714),(1307,68.5,37.,105,82,.731),
 (1316,67.,37.,104,82,.74)])
U=spline(UPPER,3)
def leather(y,t,s,off=0.):
    rx,z,rz,x,p=[np.interp(y,U[:,0],U[:,k]) for k in range(1,6)]
    return cross((s*(x+(rx+off)*signed(np.sin(t),p)),y,z+(rz+off)*signed(np.cos(t),p)))
def foot(s):
    k=len(data)
    def break_line(p,a,v):
        y=p[:,:,1]
        curve=np.sin(a)
        fold=(1.2*gap(y,1193.+curve*10.,8.)-1.72*gap(y,1208.+curve*12.,9.)+1.08*gap(y,1222.+curve*9.,9.))
        p[:,:,0]+=s*curve*fold
        p[:,:,2]+=np.cos(a)*fold*.62
        return p
    rows=UPPER.copy();rows[:,4]*=s
    loft('Oiled leather boot',rows,HIDE,4,.7,BOOT,seg=40,k=3,fn=break_line)
    # The standing sheet has an olive clamp wrapping the toe and an arch
    # of dark rubber showing under it.
    a=np.linspace(-1.44,1.44,35)[None,:]
    t=np.linspace(0.,1.,14)[:,None]
    y=1253.+47.*t+(1.-t)*19.4*np.sin(a)**2
    p=leather(y,a,s,1.98)
    grid('Rubber toe bumper',p,color('292620',.879+.141*np.sin(pi*t)*(1.-.38*np.sin(a)**2)),4,.32,BOOT,flip=s<0)
    a=np.linspace(-1.34,1.34,39)[None,:]
    y=1253.1+40.85*t+(1.-t)*17.82*np.sin(a)**2-17.62*t*gap(a,0.,.473)
    off=3.72+.89*gap(t,.286,.207)+.43*gap(t,.81,.106)
    p=leather(y,a,s,off)
    c=mix(col(TOE),col(COVER),soft(.989,.17,t)[...,None])
    c=c*(.841+.157*np.cos(a*.94)+.095*gap(a,.33,.29)*gap(t,.4,.19))[...,None]
    grid('Reinforced toe',p,c,4,.49,BOOT,flip=s<0)
    grid('Lower cap return',np.stack((p[-1],leather(y[-1],a[0],s,1.34))),'2b251f',4,.17,BOOT,flip=s<0)
    for k0 in (0,-1):
        q=leather(y[:,k0],a[0,k0],s,.13)
        grid('Lateral cap return',np.stack((p[:,k0],q)),'3c3021',4,.43,BOOT)
        trace('Side cap edge',p[:,k0],1.23,'33251e',BOOT)
    trace('Toe cap fold',p[0],1.21,'2c221e',BOOT)
    trace('Toe cap pressed brow',p[2],.72,'88805d',BOOT)
    trace('Toe edge',p[-1],1.04,'352c22',BOOT)
    stitch('Toe box',p[3]+[0,0,.74],'a48d64',BOOT,18,r=.48)
    for end in (-1.,1.):
        a=end*np.linspace(.373,1.565,22)
        y=1248.-6.8*np.cos(a*2.13)
        p=leather(y,a,s,1.68)
        trace('Instep fold',p,.22+.84*np.sin(np.linspace(.0,pi,len(a))),'2b241d',BOOT)
        heel=leather(y+3.14,a,s,1.61)
        trace('Instep light',heel,.14+.79*np.sin(np.linspace(.0,pi,len(a))),'715541',BOOT)
    a=np.linspace(-.736,.736,17)[None,:]
    t=np.linspace(0.,1.,18)[:,None]
    y=1155.+95.*t+8.1*np.sin(a)**2
    p=leather(y,a,s,3.48-2.84*soft(.85,1.,t))
    grid('Tongue guard',p,'3f3128',4,.53,BOOT,flip=s<0)
    for side in [0,-1]:
        trace('Tongue seam',p[:,side],1.39,'201e1a',BOOT)
    a=np.linspace(-.594,.594,15)[None,:]
    t=np.linspace(0.,1.,11)[:,None]
    y=1179.+43.14*t+5.5*np.sin(a*1.75)**2
    p=leather(y,a,s,6.8)
    tailored('Lace tab',p,leather(y,a,s,3.1),'955941',BOOT,4,.51,'513225',flip=s<0)
    trace('Lace tab lip',p[-1],.96,'513328',BOOT)
    stitch('Lace tab hem',p[1]+[0.,0.,.77],'c3845a',BOOT,9)
    trace('Front lace tab piping',p[0],.99,'623923',BOOT)
    for cl in (-1,1):
        a=cl*np.linspace(-.298,.298,11)
        h=np.linspace(1193.,1214.,11)
        p=leather(h,a,s,9.5+cl*1.32*(1.-.41*np.cos(a)))
        trace('Laced cross',p,1.93,'e1be80',BOOT,4,seg=7)
        for i in (0,-1):
            q=p[i]
            t=np.linspace(0,2.*pi,11,endpoint=False)
            path=q+cross((3.32*np.sin(t),3.12*np.cos(t),-1.31*s*np.sign(a[i])*np.sin(t)-.67))
            ring('Lace eyelet',np.column_stack((path,np.full(11,.875))),'b58b53',BOOT,6,5)
            bead('Lace seat',q-[0.,0.,1.1],(3.12,3.17,1.36),'392722',BOOT,4,.24,10,6)
    # Shallow pressure lines from the instep continue on the outside.
    for sign in (-1,1):
        a=sign*np.linspace(.784,2.036,13)
        y=1209.+np.sin(a)*12.+4.2*np.sin(a*2.35)
        path=leather(y,a,s,-.66)
        trace('Fine • vamp fold',path,.11+.81*np.sin(np.linspace(.0,pi,len(a))),'30251f',BOOT)
    # A raised heel counter, the inside edge is hidden by the cuff.
    a=np.linspace(1.71,2*pi-1.71,23)[None,:]
    t=np.linspace(0.,1.,13)[:,None]
    y=1236.+69.*t-19.*(1.-t)*np.cos(a*2.)
    p=leather(y,a,s,2.26)
    grid('Heel counter',p,'504233',4,.5,BOOT,flip=s<0)
    trace('Turned heel seam',p[0],1.44,'30211b',BOOT)
    stitch('Heel return',p[2]-[0.,0.,.53],'856946',BOOT,19,r=.498)
    trace('Counter seam',p[:,11]-[0.,0.,.22],1.26,'3d281e',BOOT)
    stitch('Centre seam',p[:,11]+[2.18,0.,-.49],'8f6e53',BOOT,7,r=.47)
    arch=[(1289.,66.,36.,105,82*s,.801),(1293.,71.9,36.,110.9,82*s,.735),
           (1298.,72.1,36.,111.3,82*s,.721),(1309.,71.9,36.,111.,82*s,.704),(1314.,68.,36.,106.9,82*s,.737)]
    def dye(base,p,a,t):
        return color(base,.876+.151*gap(t,.41,.175)+.069*np.cos(a))
    loft('Reddish foxing',arch,'975947',4,.6,BOOT,seg=40,k=2,paint=dye)
    sole=[(1308.,69.,36.,107.,82*s,.737),(1311.,72.2,36.,111.,82*s,.737),
         (1317.,72.5,36.,111.,82*s,.753),(1329.5,72.,36.,111.,82*s,.739),
         (1338.7,69.,36.,109.,82*s,.752),(1341.2,65.,36.,103.,82*s,.739),
         (1341.3,54.,36.,88.,82*s,.711),(1341.2,1.,36.,2.,82*s,.729)]
    def pressure(p,a,v):
        p[:,:,1]-=(10.*soft(102.,149.,p[:,:,2])+5.*soft(-59.,-74.,p[:,:,2]))*soft(1310.,1341.,p[:,:,1])
        return p
    soleobj=loft('Gum sole',sole,'372c27',4,.813,BOOT,seg=40,k=2,fn=pressure)
    r=soleobj['p'].reshape(-1,40,3)
    ring('Stitched welt',np.column_stack((r[4],np.full(40,1.61))),'594039',BOOT,4)
    ring('Recessed welt',np.column_stack((r[6],np.full(40,.97))),'261d1b',BOOT,4)
    # Tangible contact patches for ground queries and toe roll.
    for z,span,d in ((-42.,56.,15.),(-13.,61.,10.),(32.,64.,12.),(61.,65.,12.),(90.,61.,11.),(111.,49.,6.)):
        q=82.*s+s*2.4*soft(43.,121.,z)
        def sag(p,a,v):
            p[:,:,1]-=soft(102.,128.,p[:,:,2])*4.3
            return p
        loft('Footprint tread',[(1334.,span-2,z,d-.7,q,.53),(1339.,span,z,d,q,.53),(1348.4,span,z,d,q,.5),
            (1350.,span-1.2,z,d-1,q,.5),(1350.,span-4,z,d-2,q,.51),(1350.,.16,z,.12,q,.53)],
            '2a2421',4,.45,BOOT,seg=16,k=1,fn=sag)
    # Ease the toe box into the heel, leaving the boot roll pivot fixed.
    for o in data[k:]:o['p'][:,0]=82.*s+(o['p'][:,0]-82.*s)*.927
    tagged(k,arm_side(s,'Boot'))

def turnback(s):
    k=len(data)
    rows=[(1148.,45,0,49),(1119.,50,0,55),(1108.,53,0,60),(1103.,58,0,63),
            (1107.,63,0,66),(1119.,67,0,70),(1142.,68,0,72),(1158.,65,0,68),
            (1166.,58,0,61),(1167.,50,0,56)]
    h,x,c,z=spline(rows,2).T
    a=np.linspace(0.,2.*pi,38,endpoint=False)[None,:]
    y=h[:,None]+5.7*np.sin(a)+1.22*np.cos(2*a-.31)-17.38*gap(np.sin(a),0,.49)*soft(.33,.84,np.cos(a))*soft(1118.,1162.,h[:,None])
    ripple=1.62*np.sin(3.*a)+.94*np.cos(5.*a)
    p=cross((s*(79.+(x[:,None]+ripple)*signed(np.sin(a),.91)),y,-3.+(z[:,None]+ripple)*signed(np.cos(a),.91)))
    c=mix(col('876945'),col(TURN),soft(.04,.28,np.linspace(0.,1.,len(h))[:,None,None]))
    c=c*(1.+.022*ripple[...,None])
    grid('Suede foldover',p,c,14,.72,BOOT,loop=True,flip=s<0)
    ring('Rolled suede lining',np.column_stack((p[6],np.full(len(a[0]),1.22))),'dfc795',BOOT,14)
    ring('Suede underside',np.column_stack((p[-3],np.full(len(a[0]),1.53))),'856549',BOOT,4)
    tab=p[-4,6:13]+[s*.35,0.,.3]
    trace('Fine • burnished edge',tab,[.11,.28,.38,.68,.76,.51,.15],'e0bf84',BOOT)
    for o in data[k:]:o['p'][:,0]=79.*s+(o['p'][:,0]-79.*s)*.916
    tagged(k,arm_side(s,'Shin'))
def make():
    j=len(data)
    loft('Seat',[(674.,91.,-2.,68.),(706.,115.,-2.,87.),(737.,116.,0.,87.),(754.,111.,3.,82.),(772.,73.,0.,62.),(781.,17.,0.,24.),(784.,.1,0.,.1)],'443127',4,.49,SHORT,k=2,seg=36)
    tagged(j,'Belt')
    for s in (-1,1):
        stocking(s);breeches(s);foot(s);turnback(s)
