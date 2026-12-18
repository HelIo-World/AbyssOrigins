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
    arm=[(132.,432.,-3.,.23,.31),(134.,448.,-4.,17.,19.),(141.,472.,-7.,26.,29.),(148.,493.,-9.,28.,30.),
         (155.,515.,-11.8,26.7,27.9),(161.,535.,-14.3,25.9,26.8),(166.,555.,-15.8,25.6,26.4),
         (171.1,574.,-14.2,25.47,26.1),(176.,594.,-11.,26.,26.46),(181.,614.,-7.,25.8,26.1),
         (187.,645.,-1.,24.,24.),(196.,680.,8.,21.,21.),(204.,718.,15.,20.,20.)]
    # Parallel support loops keep the inside of the bend from folding over
    # itself. A changing tangent on the former short cut reversed two loops.
    x,y,z,w,d=spline(arm,3).T
    a=np.arange(24)[None,:]*2.*pi/24
    r=.961*w[:,None]*np.sin(a)
    p=cross((s*(x[:,None]+r),y[:,None]-.284*r,z[:,None]+d[:,None]*np.cos(a)))
    assert np.all(np.diff(p[:,:,1],axis=0)>0)
    o=grid('Elbow skin',p,SKIN,2,.61,ARM,loop=True,flip=s<0)
    n=normalise(o).reshape(*p.shape)
    n[2:-2]=.53*n[2:-2]+.17*(n[1:-3]+n[3:-1])+.065*(n[:-4]+n[4:])
    o['n']=norm(n.reshape(-1,3))
    tagged(j,arm_side(s,'Arm'))

def sleeve(s):
    j=len(data)
    path=[(81.,372.,0.,14.,20.),(93.,370.,0.,25.,34.),(108.,376.,1.,31.4,43.),
      (118.,392.,0.,39.,50.),(126.,410.,0.,41.,50.),
      (134.,434.,-1.,40.,49.),(140.,458.,-4.,41.,48.),(146.,479.,-7.,43.,47.),
      (151.,495.,-8.,41.,45.),(152.,499.,-9.,36.,41.)]
    def soften(p,a,t):
        influence=soft(.387,.671,t)*(.73+.28*np.sin(5.*a+2.*t))
        fold=gap(t,.664+.062*np.sin(a),.059)+.49*gap(t,.497-.12*np.sin(a),.041)
        p[:,:,0]+=s*influence*(.98*np.sin(4.*a+1.5*t)-2.38*fold*np.sin(a))
        p[:,:,2]+=influence*(1.2*np.cos(3*a)-3.25*fold*np.cos(a))
        return p
    def shade(base,p,a,t):
        valley=gap(t,.661+.062*np.sin(a),.049)+.61*gap(t,.497-.12*np.sin(a),.043)
        under=soft(.47,.92,-s*np.sin(a))
        return color(base,.989-.082*under-.096*valley+.02*np.cos(3.*a+1.4*t))
    o=tube('Sleeve • upper',onside(path,s),CANVAS,14,.625,SLEEVES,k=4,seg=28,fn=soften,paint=shade)
    # Compensate the tubular end tangent at the shoulder. Keep the shoulder
    # high point round when the forearm swings, not a flat cap.
    p=o['p'].reshape(-1,28,3)
    # The dark yoke narrows down the outside of each loose sleeve. A warm
    # rolled seam and a separate fine pick line follow both cut edges.
    strip=np.arange(5,10)*s
    sides=p[5:27,strip]
    n=normalise(o).reshape(-1,28,3)[5:27,strip]
    sides=sides+1.12*n
    grid('Shoulder stripe',sides,'846341',14,.21,SLEEVES,flip=s<0)
    for jx in (0,-1):
        trace('Sleeve shoulder seam',sides[:,jx]+n[:,jx]*.15,.82,'765435',SLEEVES)
        trace('Sleeve side piping',sides[:,jx]+n[:,jx]*.91,.59,'c9ab77',SLEEVES)
    stitch('Fine shoulder pick',sides[1:-2,-2]+n[1:-2,-2]*.37,'9d7b50',SLEEVES,11,r=.435)
    for side in (0,1):
        id=25 if not side else 29
        idx=np.arange(-5,7)
        q=p[id,idx]+[.21*s,0,.35]
        trace('Fine • underarm fold',q,.12+.73*np.sin(np.linspace(0.,pi,len(q))),'906b42',SLEEVES,4,5)
    # A cylindrical return with fixed axis so both edges are even.
    a=np.linspace(0.,2.*pi,32,endpoint=False)[None,:]
    t,r,d=spline([(-27.,38.,43.),(-29.,41.,48.),(-26.,46.,51.3),(-21.,47.,52.1),
        (11.,47.5,51.35),(17.,48.3,51.67),(21.,46.5,49.),(22.,43.,46.),(18.,36.,40.),(16.,28.,32.),(10.,26.,30.)],2).T
    th=.295
    rr=r[:,None]*np.sin(a)
    tt=t[:,None]+1.86*np.cos(a)+2.13*np.sin(a*2.)+.84*np.sin(4.*a-.47*s)
    p=cross((s*(148.+sin(th)*tt+cos(th)*rr),488.+cos(th)*tt-sin(th)*rr,-7.+d[:,None]*np.cos(a)))
    brightness=.948+.056*np.cos(a)-.18*soft(14.,19.,np.arange(len(p))[:,None])
    tone=color(LINEN,brightness+.044*gap(tt,-18.,7.)-.147*gap(tt,19.,6.31))
    grid('Rounded cuff with return',p,tone,14,.71,SLEEVES,loop=True,flip=s<0)
    for idx,c,radius in [(4,'ead5a2',.95),(12,'977349',1.19),(16,'664828',.84)]:
        ring('Sleeve piping',np.column_stack((p[idx],np.full(len(p[idx]),radius))),c,SLEEVES,4,seg=6)
    stitch('Sleeve pick',p[9]+[s*.35,0,.31],'a68050',SLEEVES,24)
    # Sleeve caps stay joined to the coat. Lower cuff follows the more
    # slender arm and sits higher than the upper lip of the gauntlet.
    for item in data[j:]:
        v=item['p']
        u=soft(61.,173.,abs(v[:,0]))
        v[:,0]-=s*u*(9.63+7.94*soft(391.,501.,v[:,1]))
        v[:,2]*=1.-.081*u
    tagged(j,arm_side(s,'Sleeve'))

def guard(s):
    j=len(data)
    def placed(a,t,r,d):
        # Longitudinal axis follows the forearm. Angle zero is in front.
        axis=unit([.251,.952,.211])
        u=unit(np.cross(axis,[0.,0.,1.]))
        v=unit(np.cross(u,axis))
        p=pos([189.,649.,2.])+t[...,None]*axis+(r*np.sin(a))[...,None]*u+(d*np.cos(a))[...,None]*v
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
        o['p']=cross((s*(207.+z*cos(angle)-x*sin(angle)+.124*y),715.+y,
                      10.+z*sin(angle)+x*cos(angle)+.182*y))
        if s>0:o['f']=o['f'][:,::-1].copy()
def make():
    for s in (-1,1):
        skin(s);sleeve(s);guard(s);glove(s)
