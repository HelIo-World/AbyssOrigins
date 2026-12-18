"""A broad lined cloth with a shoulder yoke and two independent hanging braids."""
from Dimensions import *
RUSSET='a45540';WINE='5e2a27';CHESTNUT='985c41'
# Height followed by six stations in XZ from the back seam to the opening.
stations=[
 (425.,[(0,-121),(63,-111),(112,-73),(139,-8),(127,47),(92,96)]),
 (437.,[(0,-125),(65,-114),(119,-78),(144,-8),(134,51),(91,98)]),
 (452.,[(0,-129),(66,-115),(126,-78),(156,-7),(142,56),(88,104)]),
 (476.,[(0,-133),(70,-118),(131,-84),(174,-23),(160,46),(111,84)]),
 (506.,[(0,-137),(76,-125),(139,-92),(181,-38),(181,29),(134,65)]),
 (541.,[(0,-142),(76,-133),(143,-103),(189,-55),(193,7),(161,53)]),
 (578.,[(0,-148),(77,-141),(147,-117),(191,-76),(210,-24),(199,27)]),
 (609.,[(0,-155),(77,-151),(149,-129),(194,-88),(216,-44),(219,1)]),
 (641.,[(0,-162),(77,-157),(150,-139),(195,-111),(222,-72),(224,-32)]),
 (678.,[(0,-173),(75,-168),(146,-151),(194,-127),(218,-103),(223,-81)]),
 (719.,[(0,-184),(76,-180),(147,-166),(192,-143),(218,-118),(221,-94)]),
 (775.,[(0,-194),(75,-191),(149,-178),(192,-153),(222,-125),(229,-85)]),
 (842.,[(0,-207),(76,-206),(150,-194),(201,-164),(227,-119),(238,-60)]),
 (905.,[(0,-213),(75,-219),(146,-204),(205,-168),(238,-118),(249,-51)]),
 (981.,[(0,-218),(76,-225),(150,-211),(211,-175),(244,-125),(260,-49)]),
 (1041.,[(0,-228),(78,-232),(155,-213),(217,-178),(250,-132),(269,-59)]),
 (1091.,[(0,-231),(84,-241),(161,-219),(219,-184),(252,-139),(274,-71)])]
tears=[(-.951,.013,30.),(-.738,.017,44.),(-.569,.024,17.),
       (-.344,.025,36.),(-.113,.034,16.),(.094,.016,43.),
       (.331,.017,11.),(.468,.031,43.),(.644,.026,19.),(.859,.013,31.),(.944,.023,20.)]
def profile():
    knot=np.linspace(-1.,1.,125)
    for u,w,h in tears:
        knot=np.r_[knot,u-w,u-.0022,u+.00096,u+w]
    knot=np.unique(np.round(knot,7))
    arc=abs(knot)
    pts=[]
    for t,key in stations:
        broad=spline(key,17)
        q=parallel(np.interp(arc,np.linspace(.0,1,len(broad)),broad[:,0])*np.sign(knot),t,
                   np.interp(arc,np.linspace(.0,1,len(broad)),broad[:,1]))
        pts.append(q)
    p=spline(np.stack(pts,0).reshape(len(pts),-1),3).reshape(-1,len(knot),3)
    s=knot[None,:];a=arc[None,:]
    extra=(p[-2:-1]+p[-1:])*.5
    p=np.concatenate((p[:-1],extra,p[-1:]))
    y=p[:,:,1].copy();t=clamp((y-425.)/666.)
    # The collar slopes down toward the viewer. The yoke picks up that slope
    # without exposing the top edge of the lining at either shoulder.
    p[:,:,1]+=(.098*p[:,:,2]-3.5*s)*soft(486.,425.,y)
    def ridge(x,width):
        return np.exp(-np.square((s-x)/width))
    roll=.8+1.854*soft(447.,680.,y)
    crease=7.3*ridge(-.52+.162*t,.089)-6.8*ridge(-.716+.159*t,.113)
    crease+=6.2*ridge(.408+.087*t,.091)-9.1*ridge(.58+.098*t,.128)
    crease+=4.2*ridge(-.18+.165*t,.163)-2.8*ridge(.09+.143*t,.13)
    # Broad shoulder valleys running into shallow folds at the hem.
    fold=roll*crease+(.87+.031*crease)*(t**2.69)*10.9*np.sin(13.1*s+t*4.3)
    seam=.87*ridge(.79-.07*t,.056)-.81*ridge(.652-.121*t,.061)
    # Narrow tension under the collar breaks into broad, uneven troughs.
    # Negative Z droops towards a rear camera. Keep extra cloth off the heel.
    under=soft(424.,497.,y)*soft(701.,492.,y)
    pleat=7.9*ridge(-.209-.167*t,.058)-4.92*ridge(-.058-.165*t,.142)
    pleat+=6.5*ridge(.229+.188*t,.053)-7.51*ridge(.321+.189*t,.085)
    mids=soft(466.,790.,y)
    flutes=9.6*ridge(.045-.18*t,.091)-11.7*ridge(-.124-.116*t,.11)
    flutes+=5.7*ridge(-.689+.083*t,.043)-11.6*ridge(.423-.238*t,.141)
    flutes-=7.2*ridge(.59-.102*t,.097)+3.2*ridge(-.379-.087*t,.071)
    fray=2.7*np.sin(37.*s+2.85*t+4.6*np.sin(5.7*s+t))*soft(.854,1.,t)
    # Drag rises from the two attachment points. Break broad vertical
    # folds into lighter diagonal secondary wrinkles as the train opens.
    pull=3.21*ridge(-.28-.342*t,.051)-2.72*ridge(-.187-.39*t,.046)
    pull+=3.18*ridge(.431-.32*t,.054)-2.37*ridge(.482-.33*t,.056)
    train=(.573+5.76*t*t)*soft(610.,817.,y)*soft(.758,.472,a)
    gathers=2.7*ridge(.074-.09*t,.048)-1.7*ridge(.139-.077*t,.044)
    gathers+=2.9*ridge(-.395+.21*t,.038)-1.8*ridge(-.47+.32*t,.059)
    folds=fold+6.4*seam*soft(635.,463.,y)+under*(pleat+pull)+mids*flutes+fray
    folds+=gathers*under+train*(.31*np.cos(33.*s+3.41*t)+.25*np.sin(43.*s-8.11*t))
    p[:,:,2]+=folds*(1.-.786*a**1.76)
    p[:,:,0]-=s*folds*.759
    # The rolled opening clears the higher of the two elbow cap edges
    # during a hard downhill turn. Fade it out before the long train.
    ease=soft(.693,.996,a)*soft(533.,593.,y)*soft(754.,661.,y)
    p[:,:,0]+=s*ease*4.1
    p[:,:,2]-=ease*4.81
    p[:,:,0]+=t**2.46*(3.4+6.43*np.sin(12.*s+2.61*t))
    p[:,:,2]+=t**2.22*4.77*np.sin(s*7.3-t*4.91)
    # An asymmetric hem with a handful of ripped peaks. Adjacent stations
    # meet in one cut instead of detaching separate little triangle scraps.
    shorten=59.*a**4.13+13.6*np.sin(10.84*s)+8.48*np.sin(5.64*s+2.16)-4.74*s
    shorten+=2.25*np.sin(67.8*s+3.1)+2.67*np.sin(37.03*s-.912)+2.28*np.sin(26.*s-1.117)
    for x,span,h in tears:
        notch=clamp(1.-abs(s-x)/span)
        shorten+=h*notch**1.18
        shorten-=4.96*ridge(x+span,.0147)
    p[:,:,1]-=shorten*t**6.46
    return knot,p,folds
def clothe(o,coords):
    s=np.asarray(coords).ravel()
    a=abs(s)
    y=o['p'][:,1]
    side=soft(.234,.891,a)
    # Exactly two adjacent joints per chain. Lining, torn hem, edge piping
    # and broad surfaces share the same support at their joins.
    a0=soft(438.,512.,y);a1=soft(586.,669.,y)
    a2=soft(702.,831.,y);a3=soft(879.,1002.,y)
    c0=soft(443.,587.,y);c1=soft(634.,799.,y)
    w={'Chest':1.-mix(c0,a0,side),'Cape':(c0-c1)*(1.-side),'CapeTrain':c1*(1.-side)}
    for suffix,f in (('.L',side*(s>0)),('.R',side*(s<0))):
        for label,weight in (('Mantle',a0-a1),('Wing',a1-a2),('WingLower',a2-a3),('WingTip',a3)):
            w[label+suffix]=weight*f
    o['weights']=w
    return o
def mantle():
    u,p,valleys=profile()
    t=(p[:,:,1]-425.)/666.
    a=abs(u)
    # Valley tint is driven by the folded pattern rather than baked light.
    fray=soft(.945,1.024,t)
    c=col(RUSSET)*(1.-.041*valleys/10.-.056*t-.039*np.sin(5.*u+t*.7))[...,None]
    c=mix(c,col('bd7651'),(.21*fray)[...,None])
    # Raised wool near the ripped edge, a compressed darker strip at the
    # lining and a subtle warm fold under the collar.
    c*=1.+(.043*np.sin(7.41*u+3.09*t)*np.sin(16.2*u+2.12*t)-.071*soft(.959,.997,a)
              -.042*soft(.12,.014,t)+.019*np.sin(41.*u+1.45*t))[...,None]
    c[-2]+=np.array([3.,1.,.7])
    c[-1]+=np.array([10.,7.,4.])
    # The outer cloth faces backwards at the middle. Grain follows the drape.
    uv=np.stack([u*.47+.5+t*.0,t+2.],-1)
    o=grid('Mantle • folding planes',p,c,35,.731,CAPE,flip=True,uv=uv)
    clothe(o,uv[:,:,0]*0.+u)
    normals=normalise(o).reshape(p.shape)
    # A shallow turning radius at the lower edge catches the light.
    thick=2.54+.431*soft(.91,1.,a)-.411*fray
    q=p-normals*thick[...,None]
    inner=grid('Mantle • wine lining',q,color(WINE,.968+.031*np.cos(u*14.)+.044*t),
             35,.31,CAPE,n=-normals,uv=uv)
    clothe(inner,uv[:,:,0]*0.+u)
    for j in (0,-1):
        edge=np.stack([p[j],q[j]],0)
        seam=grid('Mantle • folded edge',edge,'814332',35,.421,CAPE,flip=(j==0))
        clothe(seam,np.stack([u,u],0))
        # Four stations across the rolled edge. A single joined return per
        # side means the inner and outer folded panels share exact endpoints.
        direction=norm(p[:,j]-p[:,1 if j==0 else -2])
        r=p[:,j];s=q[:,j]
        p1=np.stack([r,r*.68+s*.32+.721*direction,r*.29+s*.71+.63*direction,s],1)
        hem=col('a25742')*np.array([1.173,1.086,.84,.69])[None,:,None]+0.*p1
        v=grid('Mantle • turned opening',p1,hem,35,.446,CAPE,flip=(j==-1))
        clothe(v,np.full(p1.shape[:2],u[j]))
def braid(s):
    suffix='.R' if s<0 else '.L'
    root=mark()
    # Actual thickness and two pale woven borders on each independent strap.
    # X,Z, material width and twist are independent of the shoulder plate.
    a=np.array([(435.,86.,90.,16.,.61),(448.,88.,94.,16.7,.59),(463.,94.,98.,17.1,.535),
       (488.,103.,109.,18.5,.467),(528.,111.,115.,17.5,.329),(584.,118.,120.,16.9,.1),
       (646.,128.,129.,16.2,.157),(712.,138.,142.,16.8,.21),(789.,149.,151.,16.4,.22),
       (859.,158.,155.,16.6,.068),(943.,165.,157.,16.2,-.18),(1002.,167.,158.,16.4,-.27),
       (1038.,169.,160.,16.9,-.31),(1050.,169.4,160.,15.2,-.315),
       (1060.,169.86,159.8,11.,-.319),(1076.,169.64,159.51,.26,-.319)])
    stations=spline(a,3)
    y,x,z,w,rot=[r[:,None] for r in stations.T]
    # Straightened fall below the waist, with only a small irregularity.
    z+=s*3.54*soft(620.,1000.,y)
    x+=s*2.1*soft(790.,1051.,y)
    t=np.array([[.0,2.8,1.], [.823,2.91,1.024],[.871,2.91,1.],[.9,2.91,1.],
          [.927,2.89,1.],[.961,2.73,1.072],[1.,1.82,.94],[1.,-1.71,.801],
          [.958,-2.7,.686],[.838,-2.8,.65],[0.,-2.8,.62]])
    t=np.concatenate((t,t[-2:0:-1]*[-1,1,1]))
    u=t[:,0];c=np.cos(rot);h=np.sin(rot)
    # A slight longitudinal crown keeps the embossed edging stable on a
    # travelling strap. A shallow valley marks the edge inside the gold welt.
    depth=t[:,1]-.315*np.exp(-((abs(u)-.839)/.059)**2)+.45*(1.-abs(u))**2
    p=parallel((x+c*w*u+h*depth)*s,y,z-h*u*w+c*depth)
    clr=col(CHESTNUT)*t[None,:,2:3]+p*0.
    clr[:,abs(abs(u)-.9)<.031,:]=col('deb686')
    clr[:,(abs(abs(u)-.821)<.011)&(t[:,1]>0.),:]=col('784330')
    clr*=1.+(.023*np.sin(y*.052+s*.867)+.018*np.sin(y*.023-u*.132))[...,None]
    grid('Braid • suspended strap '+suffix,p,clr,37,.611,TAPE,True,flip=s<0)
    q=mark()
    radial('Braid • eyelet rim',[(3.2,-1.96),(3.6,2.86),(4.4,3.8),(5.3,3.95),(6.,3.1),(6.6,1.6)],
           'bd8a60',34,.364,TAPE,seg=18)
    radial('Braid • inset',[(.02,3.27),(3.26,3.28),(4.,3.31)],'492b2a',37,.08,TAPE,seg=16)
    radial('Braid • recessed eyelet',[(3.29,3.52),(3.89,4.13),(4.09,4.46),(4.83,3.76)],
           'ce9666',34,.059,TAPE,seg=18)
    place(q,[s*(169.+s*2.11),1038.47,160.+s*3.54+1.03],rotY(-s*.31))
    for o in items(root):
        v=o['p'][:,1]
        sideweights(o,['Chest','Braid'+suffix,'BraidMiddle'+suffix,'BraidTip'+suffix],v,
                     [(434.,492.),(536.,718.),(747.,953.)])
def make():
    mantle();braid(-1);braid(1)
