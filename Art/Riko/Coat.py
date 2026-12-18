"""Explorer kit. All y values in millimetres measured from the folding handle."""
from Kit import *
CANVAS='ae8955'
CHEST='b9945d'
STRAP='eee5d3'
EDGING='d4b577'
LINING='847048'
CREW='382c26'
SEW='745431'
CREASE='9a6f40'
PIPING='624933'
LEAF='605b37'
LAPEL='9e7749'
LINEN='d6bb83'
# y, radius, offset, front depth, opening angle. Upper corners start under
# the neck roll, the lower segments flare around the raised stocking cuffs.
TABLE=np.array([
 (333.,45.,-7.,52.,.47),(341.,61.,-6.,59.,.509),(352.,85.,-5.,65.,.508),(367.,110.,-4.,74.,.417),
 (392.,116.,-3.,81.,.34),(434.,111.,-2.,84.,.307),(472.,109.,-3.,83.,.302),
 (513.,107.,-4.,82.,.334),(561.,106.,-5.,81.,.476),(599.,108.,-6.,81.,.573),
 (641.,118.,-6.,88.,.649),(700.,134.,-5.,101.,.721),(747.,146.,-5.,110.,.774),
 (789.,155.,-3.,116.,.819),(801.,157.,-3.,116.,.827),(805.,157.5,-3.,115.,.828)])
FITTING=spline(TABLE,5)

def chart(y):
    return tuple(np.interp(y,FITTING[:,0],FITTING[:,j]) for j in (1,2,3,4))
def cut(y,t,offset=0.):
    x,c,d,a=chart(y)
    # Two broad drape folds and gathering under the armpits. The back is one
    # continuous panel with its own centre pleat, rather than two rectangles.
    valley=(2.85*np.cos(7.*t+.0041*y)+1.34*np.cos(11.*t-.003*y))*soft(421.,785.,y)
    waist=-3.19*gap(np.abs(np.sin(t)),1.,.18)*gap(y,558.+26.*np.cos(t),23.)
    upper=-(1.22*np.sin(16.*t)+1.15*np.sin(7.*t))*gap(y,379.,34.)
    # The centred back pleat opens towards the split at the lower hem.
    back=np.abs(np.sin(t))
    gather=(-1.42*gap(back,.0,.109)+.75*gap(back,.19,.089))*soft(-.31,-.89,np.cos(t))*soft(492.,764.,y)
    # Bias wrinkles fan out from the armholes. They taper towards the
    # central seam instead of laying a uniform stripe over the whole back.
    shoulder=soft(-.28,-.81,np.cos(t))
    pleat=(gap(back,.109,.054)*.81-gap(back,0.,.069)*.93)
    panel=(.8+1.84*soft(491.,710.,y))*pleat*shoulder*soft(437.,523.,y)
    reach=(gap(y,468.+117.*back,17.5)-.87*gap(y,482.+117.*back,18.25))*gap(back,.68,.287)
    V=(gap(y,561.+52.*np.cos(t),18.)-.87*gap(y,574.+49.*np.cos(t),17.6))*gap(back,.926,.228)
    tail=gap(y,739.+27.*np.sin(t*3.),45.)*.94*np.cos(6.*t-.015*y)
    pressure=-2.29*gap(y,428.+8.*np.sin(t*4.),22.)*gap(np.cos(t),.54,.15)
    z=offset+valley+waist+upper+gather+panel+3.57*reach*shoulder+2.86*V+tail+pressure
    return cross(((x+z)*np.sin(t),y,c+(d+z)*np.cos(t)))

def hem_angle(y,u):
    st=chart(y)[3]
    return st+(pi-st)*u
def edge(y,depth=0.):
    return cut(y,chart(y)[3],depth)
def cloth_z(x,y):
    w=chart(y)[0]
    t=np.arcsin(np.clip(x/w,-.9999,.9999))
    for _ in range(2):
        q=cut(y,t)
        err=x-q[...,0]
        t+=np.clip(err/(np.maximum(7.,w*np.cos(t))),-.116,.116)
    return cut(y,t)[...,2]

def panel(name,x,y,z,c,g,kind=14,ink=.65,mirror=False):
    return grid(name,cross((x,y,z)),c,kind,ink,g,flip=mirror)
def tailored(name,p,q,c,g,kind=14,ink=.57,back='6e5034',flip=False,walls=True):
    # p and q are offset pairs with equal edges. Binding is evaluated at the
    # same knots on both sides so the turned opening cannot separate.
    mesh=grid(name,p,c,kind,ink,g,flip=flip)
    if q is not None:
        grid(name+' • lining',q,back,4,.18,g,flip=not flip)
        if walls:
            for a,b in ((p[:,0],q[:,0]),(q[:,-1],p[:,-1]),(q[0],p[0]),(p[-1],q[-1])):
                grid(name+' • cut',np.stack((a,b)),back,4,.367,g,flip=flip)
    return mesh
def trace(name,p,w,c,g,kind=4,seg=6):
    n=len(p)
    size=np.broadcast_to(w,(n,))
    return wire(name,np.column_stack((p,size)),c,group=g,k=1,seg=seg,kind=kind)
def stitch(name,p,c,g,steps=25,skip=.442,r=.54):
    t=np.arange(len(p),dtype='d')
    samples=np.linspace(0,len(p)-1,steps+1)[:-1]
    for start in samples:
        u=start+(len(p)-1)/steps*np.array([.07,.5-skip*.5+.07,1.02-skip])
        pp=np.stack([np.interp(u,t,q) for q in p.T],axis=-1)
        trace('Fine • '+name,pp,[r*.58,r,r*.62],c,g,4,5)
def snap(name,p,c,g,d=4.,kind=6):
    bead(name+' • seat',p+[0,0,.59],(d+1,d+1,1.4),'5f4b34',g,4,.367,14,6)
    bead(name+' • cap',p+[0.,0.,1.43],(d,d,1.84),c,g,kind,.35,14,7)
    bead(name+' • glint',p+[-.21*d,-.42*d,2.94],(.31*d,.18*d,.4),'efe2c5',g,11,.0,9,5)

UNDER=[
 (347.,41.,1.,43.,0.,.91),(359.,80.,-1.,52.,0.,.91),(392.,98.,-1.,69.,0.,.93),
 (437.,96.,-2.,73.,0.,.885),(475.,92.,-2.,70.,0.,.847),(522.,91.,-2.,68.,0.,.835),
 (566.,90.,-3.,67.,0.,.821),(604.,92.,-3.,68.,0.,.833),(641.,96.,-3.,71.,0.,.838),
 (687.,103.,-2.,77.,0.,.87),(717.,112.,-2.,81.,0.,.87),(744.,113.,-2.,82.,0.,.89)]
UF=spline(UNDER,4)
def under(x,y):
    return loft_depth(UF,x,y)
def tunic():
    k=len(data)
    def dip(p,a,t):
        p[:,:,1]+=45.*gap(t,.0,.184)*soft(.12,1.,np.cos(a))
        return p
    # The two inner plackets meet below the throat. A separate throat patch
    # carries the pendant cord behind both lapels.
    loft('Charcoal undershirt',UNDER,CREW,4,.57,TOP,k=4,seg=44,fn=dip)
    # Lighter centre panel, framed by the charcoal side panels of the underall.
    a=np.linspace(498.,712.,25)[:,None]
    x=np.linspace(-1.,1.,15)[None,:]*np.interp(a,[498.,547.,613.,689.,712.],[42.,45.,46.,53.,55.])
    p=cross((x,a,under(x,a)+1.43))
    grid('Underall • central insert',p,'554532',4,.17,TOP)
    for col in (0,-1):trace('Lapped centre seam',p[:,col],.877,'241c16',TOP,4)
    yy,ww=spline([(378,33.),(383,46.),(406,58.),(473,54.),(504,37.),(523,.29)],3).T
    u=np.linspace(-1.,1.,17)
    x=ww[:,None]*u
    y=yy[:,None]+18.*gap(yy[:,None],378.,36.)*(1-u*u)
    z=under(x,y)+2.64
    obj=panel('Suede bib',x,y,z,'80542d',TOP,4,.31)
    py,pw=spline([(399.,1.),(409.,15.),(427.,31.),(439.,34.),(455.,28.),(475.,12.),(481.,1.)],3).T
    xx=pw[:,None]*u
    sy=py[:,None]
    q=cross((xx,sy,under(xx,sy)+7.46-1.86*u*u))
    tailored('Whistle leather backing',q,q-[0.,0.,6.1],'32201b',TOP,4,.45,'644527')
    for s in (-1,1):
        i=0 if s<0 else -1
        trace('Shield bevel',q[:,i]+[0.,0.,.6],2.29,'b07e48',TOP)
        stitch('Shield stitch',q[:,1 if s<0 else -2]+[0.,0.,.9],'664726',TOP,8)
        snap('Chest harness rivet',np.array([s*27.,399.,69.8]),'cfb77b',TOP,3.5)
        trace('Bib fold',cross((x[:,i],y[:,i],z[:,i]+.44)),.84,'47331f',TOP)
        arm=[(7.,506.,.27),(19.,513.,.97),(34.,530.,1.1),(43.,551.,.283)]
        line_on('Underlap',onside(arm,s),under,3.52,'69513a',TOP,kind=4,k=4)
        arm=[(36.,615.,.14),(44.,624.,.81),(64.,626.,.2)]
        line_on('Tunic pleat',onside(arm,s),under,2.27,'35271d',TOP,kind=4,k=5)
    tagged(k,'Torso')

def body():
    k=len(data)
    u=np.r_[.0,.005,.011,.017,.023,.0249,.028,.031,.034,np.linspace(.0375,.9625,75),.966,.969,.972,.9751,.977,.983,.989,.995,1.][None,:]
    y=spline(TABLE,3)[:,0,None]
    # Slight rear rise and narrow split. A low arc replaces the straight band.
    h=np.abs(u-.5)*2
    y=y+soft(620.,806.,y)*(1.9*np.sin(9*u)+5.3*np.cos((h-.267)*4.51)-10.*gap(u,.5,.012))
    t=hem_angle(y,2.*u)
    q=cut(y,t,-3.39)
    p=cut(y,t)
    underarm=gap(y,547.+26.*np.cos(t),47.)*gap(np.abs(np.sin(t)),1.,.18)
    back=soft(-.29,-.851,np.cos(t))*soft(486.,698.,y)
    pleat=gap(np.sin(t),.0,.086)*back
    ct=.975+.029*np.cos(6.*t)+.018*np.cos(13.*t)-.068*underarm-.101*pleat
    # Warm canvas threads become visible on convex folds. The same panel
    # under the yoke is darker toward the seam rather than at random.
    ct+=.026*soft(649.,780.,y)*np.sin(9.*t+.004*y)-.09*back*gap(y,466.,11.)
    ct-=.097*gap(abs(np.sin(t)),.717,.179)*gap(y,526.,24.)*soft(.31,.79,np.cos(t))
    panel_color=color(CANVAS,ct)
    shoulder=soft(416.,397.,y)*soft(.03,-.32,np.cos(t))
    c=mix(panel_color,col('896e48'),shoulder[...,None])
    tailored('Safari coat',p,q,c,COAT,14,.736,'755433')
    # The edge of the box pleat bends down from the yoke and relaxes where
    # the coat widens. Its turned side has a warm wear edge and a dark return.
    j=np.linspace(.0,1.,31)[:,None]
    t=np.linspace(-1.,1.,7)[None,:]
    py=458.+317.3*j+8.4*(.4-j)*t**2
    az=pi+t*(.058+.091*j)-.008*np.sin(7.*j)
    fac=soft(.93,.36,t)*soft(-1.,-.42,t)
    pp=cut(py,az,1.89+.61*fac)
    lining=cut(py,az,-.28)
    hue=color('ad8655',.95+.075*fac-.076*gap(j,.0,.107))
    tailored('Turned pleat',pp,lining,hue,COAT,14,.18,'725332')
    trace('Back pleat shade',pp[:,0],.76,'775332',TRIM)
    trace('Back pleat edge',pp[:,-1],.85,'d2ad6f',TRIM)
    stitch('Pleat pick',pp[1:-1,1]-[0,0,.42],'d4b075',TRIM,26,r=.483)
    for i in (0,-1):
        trace('Front rolled facing',p[:,i]+[0,0,.37],1.36,'805d37',TRIM)
    # Lower contrast bands and turned edge.
    for name,start,stop,base in [('Border',-32.,-3.,'cbb684'),('Moss braid',-19.,-10.,LEAF),('Narrow top braid',-33.,-30.,PIPING)]:
        a=np.linspace(start,stop,4)[:,None]+y[-1:,:]
        if name=='Moss braid':
            # Both front tips turn up before the brass fastener, as in detail 005.
            a-=8.1*soft(.027,.023,np.minimum(u,1.-u))
        t=hem_angle(a,2.*u)
        rolled=cut(a,t,2.96 if name=='Moss braid' else 2.13)
        grid(name,rolled,base,14,.24,TRIM)
        if name=='Moss braid':
            trace('Ivory pick',rolled[1]+[0,.6,.12],.48,'b9ae72',TRIM)
        if name=='Border':
            trace('Turned hem',rolled[-1],1.64,'d5b479',TRIM)
    for s in (-1,1):
        # A low dark snap and a folded channel on either side of the opening.
        a=chart(np.array([797.]))[-1][0]+.069
        p=cut(795.,a*s,4.29)
        bead('Jacket • end stud',p,(4.33,5.03,4.25),'483524',TRIM,4,.56,12,7)
        y=np.linspace(371.,759.,59)
        w=.147+.132*gap(y,512.,94.)-.019*gap(y,381.,34.)
        t=s*(chart(y)[3]+w)
        trace('Vertical pocket seam',cut(y,t,1.7),1.22,'71512b',TRIM)
        trace('Vertical lap seam',cut(y,t+s*.063,1.56),.72,'73522d',TRIM)
        y=np.linspace(457.,756.,34)
        t=s*(chart(y)[3]+.059)
        trace('Front binding',cut(y,t,1.63),1.36,'dec186',TRIM)
    # Back yoke, top stitch line, side-panel seams.
    yoke=np.linspace(0.,1.,41)[None,:]
    t=pi*.51+pi*.98*yoke
    h=(1.-np.abs(yoke-.5)*2)
    y=np.linspace(0.,1.,16)[:,None]*(120.+5.4*h)-5.11*h+342.
    p=cut(y,t,1.51)
    grid('Shoulder yoke',p,'a07f57',14,.33,COAT)
    top=1.-soft(356.,417.,y)
    band=cut(y[:10],t,2.96)
    grid('Dark back facing',band,color('8a6e49',.965+.035*top[:10]),14,.24,COAT)
    trace('Upper shoulder seam',band[-1],1.06,'735134',TRIM)
    trace('Yoke fold',p[-1],1.25,'66472a',TRIM)
    trace('Yoke fold crown',p[-1]-[0,1.4,.59],.58,'c7a16a',TRIM)
    # True rolled returns on the short storm yoke above the back pleat.
    grid('Yoke turn',np.stack([p[-1],cut(y[-1]+2.6,t[0],1.42),cut(y[-1]+2.23,t[0],-.17)]),'735433',14,.33,COAT)
    yedge=np.linspace(-1.,1.,13)
    loc=cut(461.8+.23*yedge,pi+.142*yedge,2.86)
    trace('Seam lock',loc,.746,'50381e',TRIM)
    stitch('Yoke seam',p[-2]-[0,0,.62],'e0bb7d',TRIM,32)
    for s in (-1,1):
        y=np.linspace(396.,773.,43)
        a=s*(1.748+.08*np.sin(y*.014)+.064*soft(402.,491.,y))
        q=cut(y,a,1.42)
        trace('Side panel seam',q,1.06,'876038',TRIM)
        for j in [0,1]:
            y=np.linspace(592.+21*j,714.+28*j,17)
            a=s*(1.21+.13*j+.116*np.cos(.017*y+1.2*j))
            q=cut(y,a,.96)
            trace('Bias crease',q,.078+.95*np.sin(np.linspace(.0,pi,len(y))),'976f44',TRIM)
    tagged(k,'Jacket')

def collar():
    k=len(data)
    az=np.linspace(.533,2*pi-.533,55)[None,:]
    r=np.array([(334.,50.,57.),(327.,53.,59.),(326.,58.,63.),(331.,61.,65.4),(357.,75.,70.),(382.,80.,76.)])
    y,x,d=spline(r,2).T
    y=y[:,None]+25.*soft(.28,1.,np.cos(az))
    p=cross((x[:,None]*np.sin(az),y,-6+d[:,None]*np.cos(az)))
    c=mix(col('79603e'),col('907249'),soft(326.,382.,y)[...,None])
    grid('Standing collar',p,c,14,.63,COAT)
    trace('Collar top piping',p[4],1.17,'ecd2a1',TRIM)
    trace('Collar turnover',p[8],1.36,'604527',TRIM)
    stitch('Collar return',p[7],'c29c68',TRIM,34,r=.54)
    for s in (-1,1):
        # The turned out upper corner and the triangular point projecting
        # over the jacket are a single bent panel with a thick return.
        rail=spline([
          (21,351,57,39,334,36),(25,355,62,55,342,43),
          (30,369,74,69,364,57),(29,390,80,78,385,66),
          (27,412,85,85,404,63),(26,425,86,77,407,67),
          (26,444,83,66,410,73),(29,466,83,44,440,81),
          (33,475,82,37,460,81)],3)
        a=np.linspace(0.,1.,10)[None,:,None]
        p=mix(rail[:,None,:3],rail[:,None,3:],a)
        p[:,:,2]+=np.sin(pi*a[:,:,0])*(5.61+1.4*np.sin(p[:,:,1]*.06))
        p[:,:,0]*=s
        q=p-[0,0,5.42]
        u0=np.linspace(0.,1.,len(p))[:,None]
        c=color(LAPEL,.925+.075*np.sin(pi*a[:,:,0])-.088*gap(u0,.9,.149))
        tailored('Turned lapel',p,q,c,COAT,14,.61,PIPING,flip=s<0)
        trace('Lapelled corner',p[12:19,6]+[0.,0.,.93],[.21,.45,.66,.86,.69,.46,.12],'744f2d',TRIM)
        trace('Woven collar insert',p[1:22,1]+[0.,0.,.41],.627,'c6a06a',TRIM)
        stitch('Turned collar',p[1:20,2]+[0.,0.,.85],'7e5431',TRIM,13,r=.462)
        trace('Lapel fold',p[:,0]+[0,0,.68],1.31,'67442b',TRIM)
        trace('Collar cream edge',p[:16,-1]+[0,0,.34],2.01,'f0d9a9',TRIM,14)
        trace('Collar corner',p[12:,-1]+[0,0,.67],1.07,PIPING,TRIM)
        stitch('Lapel pick',p[:16,-2]+[0,0,.9],'825d39',TRIM,9)
        # Rounded facing strips separate from the pocket below each shoulder.
        base=spline([(33.,472.,.5),(33.6,476.,9.7),(35.,484.,11.8),(42.3,505.,11.6),
           (54.,551.6,11.2),(71.42,590.,10.71),(94.86,625.,10.55),
           (97.7,632.,10.17),(99.,638.,6.35),(99.7,640.,.75)],3)
        tangent=norm(np.gradient(base[:,:2],axis=0))
        v=np.linspace(-1.,1.,7)[None,:]
        x=base[:,0:1]+tangent[:,1:2]*v*base[:,2:3]
        y=base[:,1:2]-tangent[:,0:1]*v*base[:,2:3]
        # Child-size plackets follow the outer curve without digging in at the
        # folded end. The buckle detail stands proud of each patch.
        z=cloth_z(x,y)+7.42+1.83*(1.-v*v)
        p=cross((s*x,y,z))
        tailored('Canvas facing',p,p-[0,0,5.86],STRAP,TRIM,4,.53,'715443',flip=s<0)
        for f in (0,-1):trace('Facing fold',p[:,f],.83,'87684d',TRIM)
        stitch('Facing stitch',p[:,1]+[0,0,.4],'ab9071',TRIM,14)
        for f in (5,-8):snap('Facing fastener',p[f,3],'aa9b80',TRIM,4.17)
        # Box pocket plumped around a pleat. The cap is projected separately
        # so the lower lip can overlap and cast a narrow interior shadow.
        y,mid,r=spline([(437,71,15),(443,72,22.1),(448,73,23.4),(473,74,22.2),
             (509,75.,22.9),(518,75.,21.),(523,74.,16.),(524.,74.,10.)],3).T
        v=np.linspace(-1.,1.,13)[None,:]
        x=mid[:,None]+v*r[:,None]
        y=y[:,None]+2.04*v-.65*v**2
        z=cloth_z(x,y)+2.7+6.2*(1.-v**6)*(1.-.485*gap(v,0,.32))
        p=cross((s*x,y,z))
        shape=.94+.065*gap(v,.41,.26)+.066*gap(v,-.57,.3)-.067*gap(v,0.,.23)
        c=color(CHEST,shape-.172*gap(y,466.+3.4*(1-v*v),8.75)-.091*soft(511.,524.,y))
        tailored('Bellows pocket',p,p-[0,0,5.87],c,COAT,14,.54,'785732',flip=s<0)
        trace('Folded pocket gusset',p[4:-2,3]+[0.,0.,.47],.741,'d4a96a',TRIM)
        trace('Pocket low brow',p[-3,1:-1]+[0,0,.85],.78,'d2ab72',TRIM)
        stitch('Pocket lining',p[-2,1:-1]+[0,0,.73],'6c4825',TRIM,7,r=.475)
        for i in (0,-1):trace('Pocket box seam',p[:,i],.88,'735333',TRIM)
        trace('Pocket low',p[-1],1.01,'725033',TRIM)
        trace('Pocket pleat',p[1:-2,6],.89,'84643f',TRIM)
        stitch('Pocket pick',p[2:-2,-2]+[0,0,.57],'e3bd83',TRIM,11)
        y,mid,r=spline([(438.,74.,21.7),(445.,74.,24.1),(455.,74.,24.2),(460.,74.,23.),(466.,74.,21.)],2).T
        x=mid[:,None]+v*r[:,None]
        y=y[:,None]+5.84*soft(438.,463.,y[:,None])*(1-v*v)+1.02*v
        z=cloth_z(x,y)+12.49+3.34*(1-v**4)
        p=cross((s*x,y,z))
        tailored('Rolled flap',p,p-[0,0,9.86],'bc925b',COAT,14,.5,'775232',flip=s<0)
        trace('Pocket flap edge',p[-1],.97,PIPING,TRIM)
        stitch('Buttonhole stitch',p[-2]+[0,0,.54],'e4c78d',TRIM,8)
        trace('Pocket flap press',p[1:-1,2],.72,PIPING,TRIM)
        trace('Pocket flap press',p[1:-1,-3],.72,PIPING,TRIM)
        trace('Pocket flap bevel',p[-3,2:-2],.89,PIPING,TRIM)
    tagged(k,'Torso')

def whistle():
    k=len(data)
    # Twin cords drape around the nape, behind the collar and V.
    for s in (-1,1):
        cord=[(14.,321.,-34.,2.13),(32.,338.,-15.,2.02),(34.,350.,36.,2.1),
              (29.,362.,62.,2.03),(19.,381.,77.,2.06),(9.,393.,92.,2.16)]
        contour('Whistle cord',onside(cord,s),'534537',BADGE,4,8,4)
        contour('Along the cord',onside([(a-.24,b-.57,c+.98,.591) for a,b,c,r in cord],s),'b2a181',BADGE,4,5,4)
    tagged(k,'Torso')
    k=len(data)
    # Rectangular enamel whistle with a flattened mouthpiece, dark window,
    # ridge around the lower chamber, and segmented strap eyes.
    for s in (-1,1):
        loop=[(s*8.+5.15*sin(t),395.+7.24*cos(t),94.,1.8) for t in np.linspace(0.,2*pi,17,endpoint=False)]
        ring('Pendant loop',loop,'756251',BADGE,6,seg=7)
    loft('Red whistle',[(393.,9.,93.,5.),(397.,17.,94.,8.),(401.,20.8,94.,10.6),
        (408.,21.,94.,11.5),(445.,22.8,93.,12.7),(453.,19.,92.,11.9),(459.,10.,91.,8.4),(460.,1.,91.,1.)],
        'ae392e',13,.72,BADGE,seg=24,k=3,div=.47)
    # cap
    loft('Whistle bevel',[(395.,12.,94.,7.),(397.,21.,94.,12.4),(401.,22.5,94.,13.4),
        (417.,22.,94.,13.9),(421.,20.4,94.,13.8),(422.,16.9,93.,11.)],
        'd24d3d',13,.64,BADGE,seg=20,k=2,div=.44)
    egg('Fipple inset',(0,421.,107.57),(15.6,5.8,1.33),'732923',4,.43,BADGE,seg=16,steps=8,power=.41)
    egg('Fipple window',(0,421.4,108.52),(13.6,4.25,1.31),'361c1b',12,.16,BADGE,seg=18,steps=8,power=.36)
    trace('Cap return',pos([(-14,405,107.8),(-11,403.8,108.1), (3,403.8,108.5),(13,404.4,108.1)]),[.43,.98,.83,.2],'f48c70',BADGE,4)
    trace('Chamber base',pos([(-18,445,104.48),(-12,448,105.9),(0,449.8,106.1),(12,448,105.8),(18,445,104.6)]),[.54,1.,1.2,1.,.54],'702e24',BADGE)
    # The side plate of the whistle is a circular slotted cap on the
    # original detail sheet. Keep the hole of the front fipple separate.
    for s in (-1,1):
        t=np.linspace(0.,2.*pi,23,endpoint=False)
        a=np.array([18.3,21.8,22.66,23.42,23.61,23.52])[:,None]
        rad=np.array([11.21,12.1,11.98,11.23,8.14,1.22])[:,None]
        p=cross((s*a,422.+rad*np.sin(t),94.11+rad*np.cos(t)))
        grid('Whistle end cap',p,'a13221',13,.34,BADGE,loop=True,flip=s<0)
        ring('Red enamel return',np.column_stack((p[3],np.full(len(t),.94))),'de6b51',BADGE,13,5)
        trace('Whistle slot',np.array([[s*23.44,415.7,88.5],[s*23.82,422.,94.3],[s*23.7,428.23,99.73]]),1.16,'75271d',BADGE)
    tagged(k,'Whistle')

def make():
    tunic();body();collar();whistle()
