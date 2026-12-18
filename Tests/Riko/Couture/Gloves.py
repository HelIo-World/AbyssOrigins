"""Sleeve, bared elbow, fingered gloves, gauntlet straps in rest placement."""
from Kit import *
from Coat import trace,stitch,snap,tailored,CANVAS,LINEN,STRAP
FAWN='85552f'
LEATHER='65442d'
RETURN='aa8e61'
COVER='8c4d31'
LACE='6f4c2c'
GLOVE_BROWN='6a4930'
PALM='a99662'
END='422b23'

def skin(s):
    j=len(data)
    # The upper arm and turnback use the same axis. The deltoid tapers into
    # a softly flattened inside elbow then swells over the thumb extensors.
    arm=[(126.,430.,-4.,.41,.35),(129.,451.,-5.,18.,21.),
         (133.,467.,-6.3,28.2,30.7),(138.7,489.,-8.6,30.8,31.6),
         (145.,510.,-11.2,30.,30.8),(151.,532.,-14.,28.,28.8),
         (157.,554.,-15.8,27.37,28.18),(161.1,568.,-15.1,27.68,29.13),
         (165.,583.,-13.4,28.59,29.58),(171.,604.,-9.,29.56,29.6),
         (178.,629.,-4.,27.78,27.6),(184.,653.,1.,24.74,24.8),
         (193.,685.,9.,21.92,22.43),(201.,718.,15.,21.36,21.92)]
    x,y,z,w,d=spline(arm,3).T
    a=np.arange(24)[None,:]*2.*pi/24
    q=np.sin(a);u=np.cos(a)
    h=y[:,None]
    ext=gap(h,555.,19.)*soft(-.21,-1.,u)
    fold=gap(h,549.+5.*q,6.8)*soft(.32,.96,u)
    tendon=gap(h,586.,28.)*gap(q,.628,.435)
    r=.958*w[:,None]*q
    p=cross((s*(x[:,None]+r+1.14*tendon),h-.263*r,z[:,None]+d[:,None]*u-1.81*ext-1.36*fold))
    assert np.all(np.diff(p[:,:,1],axis=0)>0)
    rim=soft(522.,499.,h)*(.73+.27*u)
    hue=mix(col(SKIN),col('cb9274'),(.31*rim+.115*ext+.19*fold+.14*soft(577.,603.,h+5.*u))[...,None])
    o=grid('Elbow skin',p,hue,2,.612,ARM,loop=True,flip=s<0)
    n=normalise(o).reshape(*p.shape)
    n[2:-2]=.59*n[2:-2]+.144*(n[1:-3]+n[3:-1])+.061*(n[:-4]+n[4:])
    o['n']=norm(n.reshape(-1,3))
    tagged(j,arm_side(s,'Arm'))

def sleeve(s):
    from Coat import armscye,CAP_SEGMENTS,cut
    j=len(data)
    a=np.arange(CAP_SEGMENTS)[None,:]*2.*pi/CAP_SEGMENTS
    v=np.sin(a);u=np.cos(a)
    A=np.maximum(v,0.);B=np.maximum(-v,0.)
    seam=armscye(s)
    # The front and back cross-sections progress differently on the top,
    # underarm and side rails. This is a four-way gusset pulling diagonally
    # from the curved front armhole toward the rolled linen cuff.
    # x/y of cross-seam, crest, pit, central z, front and rear widths.
    rails=[
      (92.,411.,85.,359.1,107.92,463.,-4.9,50.9,56.81),
      (100.,412.,105.,368.2,110.83,462.8,-4.11,51.03,55.),
      (107.,415.,124.,380.,111.13,463.2,-4.,49.95,52.),
      (116.,421.,140.,398.,110.4,466.1,-4.26,47.34,49.15),
      (123.,431.,151.,420.,107.29,473.1,-4.75,45.51,47.56),
      (129.,445.,161.,438.,104.93,479.78,-5.22,43.6,45.46),
      (134.,466.,172.,454.,102.08,486.5,-6.72,43.75,44.32),
      (139.,489.,177.,477.,100.31,501.,-8.66,42.22,43.51)]
    xx,yy,cap,caph,pit,pith,z0,dp,dn=[x[:,None] for x in spline(rails,4).T]
    progress=np.linspace(0.,1.,len(xx))[:,None]
    # Interpolate through the drawn extrema with zero derivative at the
    # crest, while preserving an open armhole through the tight inner curve.
    x=xx+(cap-xx)*A**1.32+(pit-xx)*B**1.15
    y=yy+(caph-yy)*A+(pith-yy)*B
    z=z0+np.where(u>=0,dp,dn)*u
    # Fan folds ending in the rolled fabric. Their roots stay on the back
    # side of the pocket and the crest remains smooth above the stripe.
    b=gap(progress,.673+.15*v-.035*u,.064)*soft(.95,-.26,v)
    d=gap(progress,.584+.169*v-.03*u,.113)*soft(.91,-.31,v)
    e=gap(progress,.471-.143*u,.087)*soft(.51,-.59,v)
    turn=gap(progress,.804+.08*np.cos(2*a+.41),.064)
    f=(-2.77*b+2.16*d-3.01*e-1.62*turn+.744*np.sin(5.*a-progress*3.91)*soft(.24,.73,progress))
    x+=v*f
    z+=u*f
    y+=.44*d-.6*turn
    p=cross((s*x,y,z))
    # The very first row is shared exactly by the two jacket panels. Ease
    # it onto the rails over the first third of the cap to avoid a crease.
    p+=(seam-p[0])*(1.-soft(.0,.335,progress))[...,None]
    p[0]=seam
    shade=.987-.072*b+.031*d-.081*e-.06*turn-.117*soft(-.3,-.97,v)-.065*gap(progress,.03,.066)
    shade+=.024*np.sin(a*4.+progress*2.2)
    main=grid('Sleeve • upper',p,color(CANVAS,shade),14,.53,SLEEVES,loop=True,flip=s<0)
    main['sew']=np.broadcast_to(progress,p.shape[:2]).flatten()
    n=normalise(main).reshape(p.shape)
    # Back-facing dark stripe and two light bound edges continue the
    # shoulder yoke. Both edges lie on the sculpted sleeve, never in air.
    strip=np.arange(8,14)
    band=p[:,strip]+n[:,strip]*1.07
    stripe=grid('Shoulder stripe',band,color('825e38',shade[:,strip]),14,.19,SLEEVES,flip=s<0)
    stripe['sew']=np.broadcast_to(progress,band.shape[:2]).flatten()
    for ix in (0,-1):
        for width,depth,c in [(1.71,.12,'624123'),(1.17,1.02,'d5b47e')]:
            tubing=trace('Sleeve shoulder piping',band[:,ix]+n[:,strip[ix]]*depth,width,c,SLEEVES,14)
            tubing['sew']=np.repeat(progress[:,0],6)
    # Warm turned seam below the shoulder and at the elbow compression.
    # Drive their weights explicitly from the same longitudinal chart.
    for row,ids,c,d in [
        (1,np.arange(37,-1,-1),'74522f',.676),
        (2,np.arange(3,18),'dbb774',.673),
        (17,np.arange(-5,5),'956c3f',.41)]:
        piping=trace('Fine • inset sleeve seam',p[row,ids]+n[row,ids]*.41,.117+d*np.sin(np.linspace(0.,pi,len(ids))),c,SLEEVES)
        piping['sew']=np.full(len(piping['p']),progress[row,0])
    # Short waxed yoke over the top joins the back insert to the standing
    # collar. A raised light thread follows the outermost edge.
    u1=np.linspace(.0,1.,10)[:,None]
    az=np.linspace(-1.,1.,8)[None,:]
    rail=cut(344.+12.*u1,s*(pi/2+(.311-.085*u1)*az),1.12)
    rail[:,:,1]-=.673
    rail[-1]=(1.-np.abs(az[0]*.125))[:,None]*band[0,np.r_[0,1,1,2,2,3,4,5]]+np.abs(az[0]*.125)[:,None]*rail[-1]
    bridge=grid('Shoulder yoke bridge',rail,'84603b',14,.214,SLEEVES,flip=s<0)
    bridge['sew']=np.zeros(len(bridge['p']))
    # A true hollow linen turnback, slightly twisted by forearm rotation.
    # The final hidden ring narrows below the skin radius. Both surfaces
    # use the same arm direction and cuff centre.
    a=np.arange(36)[None,:]*2.*pi/36
    t,r,d=spline([(-22.,36.,38.),(-25.,39.3,42.),(-24.,43.1,44.8),(-20.,44.,46.3),
          (4.,45.,46.63),(12.,46.,47.6),(16.,45.3,46.84),(19.,41.,42.73),
          (18.,34.,35.67),(15.,29.,31.),(12.,25.,27.)],2).T
    th=.276
    rr=r[:,None]*np.sin(a)
    tt=t[:,None]+1.52*np.cos(a)+1.84*np.sin(a*2.)+1.11*np.sin(4.*a-.47*s)+2.64*gap(np.cos(a),.83,.13)
    groove=.87*np.sin(a*5.-.8)-.512*np.cos(a*3.-.27)
    rr+=groove*np.sin(a)
    sleeve=cross((s*(138.7+sin(th)*tt+cos(th)*rr),489.+cos(th)*tt-sin(th)*rr,-8.6+(d[:,None]+groove)*np.cos(a)))
    bright=.955+.058*np.cos(a)-.264*soft(14.,19.,np.arange(len(sleeve))[:,None])
    tone=color('d9bd83',bright+.035*gap(tt,-18.,7.)-.066*gap(tt,19.,6.31))
    grid('Rounded cuff with return',sleeve,tone,14,.69,SLEEVES,loop=True,flip=s<0)
    for idx,c,radius in [(4,'ead3a2',.87),(12,'a48051',.918),(16,'6c4d31',.777)]:
        ring('Sleeve piping',np.column_stack((sleeve[idx],np.full(sleeve.shape[1],radius))),c,SLEEVES,4,seg=6)
    stitch('Sleeve pick',np.vstack((sleeve[5],sleeve[5,0])), '997643',SLEEVES,27,r=.487)
    tagged(j,arm_side(s,'Sleeve'))

def guard(s):
    j=len(data)
    def placed(a,t,r,d):
        # Longitudinal axis follows the forearm. Angle zero is in front.
        axis=unit([.253,.956,.199])
        u=unit(np.cross(axis,[0.,0.,1.]))
        v=unit(np.cross(u,axis))
        p=pos([182.4,649.,.8])+t[...,None]*axis+(r*np.sin(a))[...,None]*u+(d*np.cos(a))[...,None]*v
        return p*[s,1.,1.]
    def roll(name,profile,c,kind=4,n=28,k=2,ink=.62,fold=False):
        a=np.linspace(0.,2*pi,n,endpoint=False)[None,:]
        t,r,d=spline(profile,k).T
        x=t[:,None]+np.zeros_like(a)
        if fold:x+=2.21*np.sin(a-.5)
        p=placed(a,x,r[:,None],d[:,None])
        if fold:
            g=soft(.07,.41,np.linspace(0.,1.,len(t))[:,None])
            c=mix(col('62452d'),col(c),g[...,None])+np.zeros_like(a)[...,None]
        if fold:c*=1.-.118*gap(x,-22.,4.5)[...,None]
        elif name=='Long gauntlet':
            c=color(c,.914+.081*np.cos(a)-.098*gap(x,-21.,7.)-.089*gap(x,42.,10.))
        grid(name,p,c,kind,ink,CUFF,loop=True,flip=s<0)
        return p
    roll('Long gauntlet', [(-45.,35.,35.),(-35.,41.,42.),(-4.,38.,39.),(26.,35.,36.),(39.,31.,31.),(63.,29.,31.),(72.,27.,29.)],LEATHER)
    p=roll('Suede wrist roll',[(-22.,29.,29.),(-44.,31.,33.),(-52.,34.,37.),
        (-54.,41.,43.),(-51.,45.,46.),(-46.,45.,46.),(-28.,44.,45.),(-22.,42.,43.),(-20.,38.,40.)],
        RETURN,14,32,fold=True)
    for i,c in [(6,'ccad70'),(13,'705131')]:
        ring('Cuff lip',np.column_stack((p[i],np.full(32,1.36))),c,CUFF,4,seg=6)
    b=roll('Leather wrist cinch',[(39.,31.,32.),(42.,34.,34.),(47.,34.,34.),(59.,33.,34.),(62.,31.,30.),(63.,28.,29.)],'493325')
    ring('Strap edge',np.column_stack((b[3],np.full(28,.91))),'8b6742',CUFF,4,seg=6)
    # Two chestnut saddles set into warm borders under the folded cuff.
    def pad(name,mid,span,arc,kind=4):
        for inset,c in ((0,'bf9c63'),(1,COVER)):
            a=np.linspace(-1.,1.,13)[None,:]
            v=np.linspace(-1.,1.,9)[:,None]
            y=mid+v*(span-3.03*inset)*(1-.178*a**4)
            u=1.08+a*(arc-.088*inset)*(1.-.09*v**4)
            r=40.84-y*.109+inset*1.57
            p=placed(u,y,r,r+1.15)
            c=color(c,.93+.07*(1.-v**2)*(1.-a**2))
            grid(name,p,c,kind,.38,CUFF,flip=s<0)
            if inset:
                for edge in (0,-1):
                    trace('Pressed bracer edge',p[:,edge],.836,'724129',CUFF)
                    trace('Bracer lap',p[edge],.869,'60361e',CUFF)
                stitch('Bracer upper edge',p[1]+[.38*s,-.24,.49],'bf865b',CUFF,9,r=.468)
            if not inset:
                q=placed(u,y,r-4.3,r-3.3)
                for x,z in [(p[0],q[0]),(p[-1],q[-1]),(p[:,0],q[:,0]),(p[:,-1],q[:,-1])]:
                    grid('Leather pad cut',np.stack((x,z)),END,4,.2,CUFF)
    pad('Gauntlet contrast guard',2.24,24.66,.781)
    # A second crescent overlaps the narrower wrist section.
    a=np.linspace(-1.,1.,13)[None,:]
    w=np.linspace(0.,1.,6)[:,None]
    for inset in (0,1):
        u=1.11+a*(.74-.092*inset)*(1.-.106*(w*2.-1.)**4)
        y=26.+w*16.+(1.-w*2.)*2.36*inset+2.18*a*a
        r=41.-y*.118+inset*1.19
        p=placed(u,y,r,r+.95)
        grid('Gauntlet lower saddle',p,'b78f56' if not inset else '824429',4,.41,CUFF,flip=s<0)
        if inset: trace('Turned saddle edge',p[-1],.873,'55301c',CUFF)
        else:
            q=placed(u,y,r-5.1,r-4.33)
            for p0,p1 in [(p[0],q[0]),(p[-1],q[-1]),(p[:,0],q[:,0]),(p[:,-1],q[:,-1])]:
                grid('Saddle turned edge',np.stack((p0,p1)),END,4,.19,CUFF)
    q=placed(np.linspace(.29,1.889,23),np.full(23,51.57),34.33,34.39)
    trace('Wrist cinch fold',q,.732,'37221a',CUFF)
    for angle in (.31,1.816):
        b=placed(np.array(angle),np.array(4.),42.55,42.72)
        bead('Gauntlet rivet',b,3.43,'bd955b',CUFF,6,.46)
    buckle=placed(np.array(1.49),np.array(52.),34.4,34.5)
    bead('Wrist buckle',buckle,(3.76,8.08,9.76),'92703f',CUFF,6,.51,14,8)
    bead('Strap axle',buckle+[2.9*s,.0,0.],(2.04,4.87,5.24),'6a4728',CUFF,6,.157,12,6)
    trace('Fine • cinch incise',buckle+np.array([(s*4.68,-3.1,.8),(s*4.96,-.4,.0),(s*4.79,3.,-.6)]),
          [.26,.71,.27],'3a281e',CUFF)
    tagged(j,arm_side(s,'Forearm'))

def glove(s):
    # Local u points to the thumb, local z towards glove back. Tilted neutral
    # position shows the side gusset and part of the back, never the full palm.
    j=len(data)
    palm=[(-22.,26.,1.,23.),(-6.,32.,4.,26.),(8.,36.,6.,27.),(22.,42.,7.5,28.),
          (47.,45.,9.,24.),(59.,43.,7.,21.),(66.,39.,5.,15.),(70.,24.,3.,9.),(71.,1.,1.,1.)]
    loft('Rolled palm',palm,GLOVE_BROWN,4,.647,GLOVE,seg=25,k=2,div=.791)
    def plate(name,scale,z,c):
        v=np.linspace(-1.,1.,11)[:,None]
        u=np.linspace(-1.,1.,15)[None,:]
        y=28.+v*26.5*scale*(1.-.198*np.abs(u)**3)
        x=(-1.57+u*36.1*scale*(1.-.106*abs(v)**2))
        z=z-8.64*u**2-2.9*v**2
        p=cross((x,y,z))
        c=color(c,.879+.15*(1.-v**2)*(1.-u*u))
        tailored(name,p,p-[0,0,4.1],c,GLOVE,4,.37,END)
        if scale<1.:
            for j0 in (0,-1):
                trace('Knuckle fold',p[:,j0],.872,'72442e',GLOVE)
                stitch('Knuckle pick',p[1 if j0==0 else -2]+[0.,0.,.61],'c48051',GLOVE,9,r=.52)
    plate('Knuckle shield rim',1.,37.4,'bf9a62')
    plate('Knuckle shield',.891,39.3,'89533d')
    for x in (-23.1,23.1):
        snap('Glove popper',np.array([x,32.82,34.6]),'c6a461',GLOVE,3.41)
    # A fitted suede appliqué follows the whole thumb saddle. Shape the
    # lower edge around the flex line and leave the separate fingers clear.
    a=np.arange(26)[None,:]*(2.*pi/26.)
    r=np.linspace(.012,1.,8)[:,None]
    u=r*signed(np.cos(a),.873)
    v=r*signed(np.sin(a),.849)
    x=-4.7+30.73*u+3.04*v
    y=26.+29.8*v-2.66*u-4.48*gap(u,.452,.236)*soft(.56,1.,v)
    z=-21.71+7.62*u*u+3.31*v**2+5.98*v
    c=color('95905b',1.-.142*gap(r,1.,.127)-.057*gap(v,.57+.19*u,.076))
    p=cross((x,y,z))
    grid('Leather palm inset',p,c,4,.214,GLOVE,loop=True)
    ring('Palm turned edge',np.column_stack((p[-1],np.full(26,1.027))),'493a24',GLOVE,4,seg=6)
    deep=p[-1]+[0.,0.,5.41]
    grid('Palm return',np.stack((p[-1],deep)),'72552e',4,.28,GLOVE,loop=True)
    stitch('Palm pick',p[-2]-[0.,0.,.53],'c9af78',GLOVE,21,r=.44)
    arc=[(-24.86,36.7,-15.48,.23),(-13.7,38.3,-18.65,.69),(-3.7,41.7,-18.28,.78),(13.52,42.3,-15.22,.13)]
    contour('Fine • palm flex',arc,'5b4c2d',GLOVE,4,5,k=3)
    path=[(-34.,-3.,0.,.56),(-40.,12.,1.,1.),(-44.,36.,1.,1.15),(-42.,53.,.04,.68),(-37.,62.,1.,.23)]
    contour('Palm side seam',path,'a6744b',GLOVE,4,6,k=4)
    tagged(j,arm_side(s,'Palm'))
    # Four individually curled fingers and an opposed thumb with a distinct
    # saddle. The end of each finger rolls over the pad, never a flat plug.
    k=len(data)
    for i,(x,w,h,offset,bend) in enumerate([
            (31.,11.1,115.,2.8,26.),(10.7,11.8,126.6,.53,26.2),(-10.62,11.1,122.,-2.71,28.),
            (-30.6,10.2,108.,-5.11,26.3)]):
        stretch=h-57.
        t=[(x*.92,41.,7.,w*.75,11.),(x,56.,6.7,w*1.05,14.68),(x+offset*.54,65.,4.,w,13.43),
           (x+offset*.76,58.+stretch*.45,.17,w*.935,12.6),(x+offset,58.+stretch*.71,-bend*.34,w*.921,11.51),
           (x+offset*.89,h-6.,-bend*.72,w*.868,10.2),(x+offset*.81,h-2.,-bend*.96,w*.627,6.2),
           (x+offset*.78,h-1.7,-bend*1.12,w*.48,4.68),(x+offset*.67,h-3.1,-bend*1.23,.2,.34)]
        o=tube('Gloved finger %d'%i,t,LEATHER,4,.62,FINGER,k=2,seg=13,power=.798)
        p=o['p'].reshape(-1,13,3)
        idx=np.arange(-3,4)
        trace('Fine • finger fold',p[6,idx]+[.28,0,.43],.396*np.sin(np.linspace(.1,pi-.12,len(idx)))+.15,'3d291b',FINGER)
        trace('Fine • finger seam',p[4:13,3]+[.21,0,0],.54,'9a6845',FINGER)
        idx=np.arange(4,10)
        for row in (6,9):
            trace('Fine • glove pinch',p[row,idx]-[.0,0.,.3],.52*np.sin(np.linspace(.11,pi-.12,len(idx)))+.091,'352016',FINGER)
        trace('Fine • moving knuckle',p[10,np.arange(-2,3)]+[.09,0,.41],[.14,.63,.75,.58,.08],'80513b',FINGER)
    tagged(k,arm_side(s,'Fingers'))
    k=len(data)
    thumb=[(20.,10.,-6.,13.,15.),(34.,17.,-9.,17.,18.1),(44.,28.,-14.,16.,17.),
           (51.,42.,-18.,14.6,15.1),(54.,57.,-22.,13.5,14.6),(51.,66.,-27.,12.8,13.6),
           (47.,73.,-31.,10.1,10.3),(42.,77.,-33.,6.6,6.2),(37.,78.,-35.,.16,.1)]
    o=tube('Opposed thumb',thumb,GLOVE_BROWN,4,.678,FINGER,k=3,seg=14,power=.89)
    p=o['p'].reshape(-1,14,3)
    trace('Fine • thumb seam',p[7:21,3]+[.48,0.,0.],.749,'9f7249',FINGER)
    tagged(k,arm_side(s,'Thumb'))
    angle=.254 if s<0 else .333
    for o in data[j:]:
        x,y,z=o['p'].T
        o['p']=cross((s*(201.85+z*cos(angle)-x*sin(angle)+.124*y),715.+y,
                      10.+z*sin(angle)+x*cos(angle)+.182*y))
        if s>0:o['f']=o['f'][:,::-1].copy()
def make():
    for s in (-1,1):
        skin(s);sleeve(s);guard(s);glove(s)