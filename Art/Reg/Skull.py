"""One head with a connected jaw, split lips, full oral lining and lid corneas."""
from Bench import *
# height, temples, front plane, rear plane, superellipse exponent
sections=spline([(38, .15, -23,-23.25,1.),
 (40,28,6,-48,.95),(53,70,49,-88,.92),(80,110,86,-124,.905),
 (119,137,119,-146,.89),(164,151,137,-157,.89),(211,156.,145.3,-162,.884),
 (235,154.7,146.8,-160,.887),(263,151.,144.6,-152,.893),
 (284,150.7,147.9,-140,.892),(302,151.2,152.2,-121,.879),(316,148.2,153.1,-103,.874),
 (331,141.2,151.2,-83,.884),(345,129.5,150.15,-61,.906),(359,112.9,148.76,-34,.936),
 (371,94.12,145.7,-4.,.96),(382,71.2,141.3,28.,.982),(390,48.6,135.3,55.,.988),
 (395,28.95,126.2,73.5,.98),(397,15.32,117.2,89.,.985),(397.8,.5,104.,103.,1.)],5)
# Reparameterize the very top and bottom by their actual section heights.
sections=sections[np.r_[True,np.diff(sections[:,0])>0]]
def spot(x,y,xc,yc,dx,dy):
    return np.exp(-np.square((x-xc)/dx)-np.square((y-yc)/dy))
def depth(x,y):
    w,front,rear,ex=interp(sections,y)
    depth=(front+rear)*.5+(front-rear)*.5*clamp(1.-np.abs(x/w)**(2./ex))**(ex*.5)
    wall=soft(.98,.79,abs(x)/w)
    xx=abs(x)
    # Plane changes are carried by the surface. The optical brow leads to a
    # shallow bridge, one softened nose wing, and a separate short muzzle.
    h=spot(xx,y,0.,310.87,11.53,10.06)*6.21+spot(xx,y,0.,299.,13.6,21.5)*4.16
    h+=spot(xx,y,7.22,314.72,6.94,4.86)*1.61-spot(xx,y,0.,319.78,10.2,4.82)*1.53
    h+=spot(xx,y,80.5,309.9,44.,26.)*8.31+spot(xx,y,112.,318.,28.,25.)*2.64
    h-=spot(xx,y,79.,265.,42.4,33.56)*5.21+spot(xx,y,120.,247.,24.,32.)*1.43
    # The lower eyelid nestles into the cheek. A narrow recession lets the
    # sclera turn away from the light rather than wrapping onto the cheek.
    h-=spot(xx,y,80.,293.4,39.86,18.7)*3.48
    h+=spot(xx,y,85.,266.,39.86,24.5)*4.11+spot(xx,y,117.,272.,19.,30.)*2.595
    h+=spot(xx,y,9.,260.,25.,32.)*1.28
    h+=spot(xx,y,79.,226.4,44.,20.)*3.9+spot(xx,y,86.,302.,24.,7.3)*.754
    h+=spot(xx,y,0.,348.75,42.,15.3)*3.35+spot(xx,y,0.,358.23,23.5,7.1)*1.94
    h-=spot(xx,y,21.68,362.,8.,7.)*1.035+spot(xx,y,0.,331.,4.42,11.)*.476
    h+=spot(xx,y,0.,367.53,17.4,4.38)*1.427-spot(xx,y,0.,373.2,22.2,5.35)*.725
    h+=spot(xx,y,0.,382.,31.,9.75)*2.12-spot(xx,y,44.,376.,19.,11.86)*1.71
    return depth+wall*h
def drape(x,y,relief=0.):return parallel(x,y,depth(x,y)+relief)
seam=362.
lipWidth=27.55
spread=11.74
def lips(t,u):
    # Same corners for every row of the oral insert. At rest the seam is dark,
    # the tongue and teeth remain genuinely behind the two lips.
    spine=seam-7.24*t+(1.-np.square(u))*(3.03+2.76*t)+u*(.32-.96*t)
    s=clamp(1.-np.square(u))**.649
    return u*(lipWidth+spread*t),spine-s*(.829+12.86*t),spine+s*(.783+16.52*t)
def skin(t):
    # Keep X stations to the left and right of the mouth wound. Collapse
    # the last few loops smoothly toward the actual chin point.
    height=np.unique(np.r_[sections[:,0],228.,242.,286.5,304.,310.87,314.83,318.3,321.,336,353,357,360,seam,365,368,371,374.,377,381,392.]) 
    n=(height<=seam).sum()
    y0=np.r_[height[:n],height[n-1:]][:,None]
    u=np.sin(np.linspace(-pi*.5,pi*.5,29))
    x,up,low=lips(t,u)
    ma=lipWidth+spread*t
    radii,_,_,exponents=interp(sections,y0)
    arc=np.arcsin(min(.925,lipWidth/np.interp(seam,sections[:,0],sections[:,1]))**(1/.86))
    outer=np.linspace(arc,2*pi-arc,101)[1:-1]
    theta=np.r_[np.arcsin(signed(u,.97))*arc/(pi*.5),outer][None,:]
    width,_,_,ep=interp(sections,y0)
    X=width*signed(np.sin(theta),ep)
    Y=y0+np.zeros_like(X)
    Y[:n,:len(u)]+=soft(328,seam,y0[:n])*(up-seam)
    Y[n:,:len(u)]+=(1.-(y0[n:]-seam)/(sections[-1,0]-seam))*(low-seam)
    # The wing follows both corners to a quiet stop inside the muzzle.
    # Width at the oral border stays identical to the liner and the ink.
    side=np.logical_and(np.cos(theta[0])>.0,np.arange(len(theta[0]))>=len(u))
    wing=1.-soft(lipWidth,61.,abs(X[:,side]))
    shift=np.where(X[:,side]<0.,up[0],up[-1])-seam
    Y[:n,side]+=soft(328.,seam,y0[:n])*wing[:n]*shift[:n]
    Y[n:,side]+=(1.-(y0[n:]-seam)/(sections[-1,0]-seam))*wing[n:]*shift[n:]
    rx,front,rear,powX=interp(sections,Y)
    # Tie width to the physical row to avoid folding triangles as the high
    # corners slide outward. All lip vertices keep the exact oral width.
    minw=(lipWidth+spread*t*soft(31.92,16.76,abs(Y-seam)))*clamp(rx/49.)
    X[:,:len(u)]=u*minw[:,:len(u)]
    frontside=(np.cos(theta)>.0).ravel()
    wing=frontside.copy();wing[:len(u)]=False
    f0=sin(arc)**powX
    a=clamp((abs(np.sin(theta))**powX-f0)/(1.-f0))
    # Move only the few rings around the commissures. A global change of
    # longitude here would slide the skin under a stationary cheek plate.
    still=lipWidth*clamp(rx/49.)
    resting=still+(rx-still)*a
    transfer=(minw-still)*(1.-soft(lipWidth,64.,resting))
    XO=np.sign(np.sin(theta))*(resting+transfer)
    X[:,wing]=XO[:,wing]
    Z=(front+rear)*.5+(front-rear)*.5*signed(np.cos(theta),powX)
    Z[:,frontside]=depth(X[:,frontside],Y[:,frontside])
    # Lip roll has a shallow physical crest. Nothing under the chin moves.
    rim=soft(13.,1.,abs(y0-seam))*soft(ma+8,ma-1,abs(X))*soft(95,125,Z)
    Z+=rim*.804
    h,w=X.shape
    split=(n-1)*w
    faces=quads(h,w,True)
    faces=faces[(faces[:,0]<split)|(faces[:,0]>=split+w)]
    weld=(faces>=split+w)&(faces<split+2*w)&((faces>=split+w+len(u)-1)|(faces==split+w))
    faces=np.where(weld,faces-w,faces)
    indices,unroll=np.unique(faces.ravel(),return_inverse=True)
    return parallel(X,Y,Z).reshape(-1,3)[indices],unroll.reshape(-1,4),u
def cheeks():
    # A curved rectangular oxide marking follows each cheek toward the chin.
    # Control the two lower corners independently of the frontal panel width.
    v,u=np.mgrid[0:1:15j,0:1:11j]
    y=320.75-13.25*u+(41.35-1.65*u)*v-.63*np.sin(pi*u)
    w=interp(sections,362.1-14.90*u)[0]
    x=mix(86.7+24.75*u,(.938+.013*u)*w,v)+2.4*np.sin(pi*v)
    c=stops('ad6960','9f5d58',u*.42+v*.32)
    outline=parallel(x,y,0.)
    shape=np.concatenate((outline[0],outline[1:,-1],outline[-1,-2::-1],outline[-2:0:-1,0]))
    grid('Cheek plate • L',drape(x,y,.93),c,32,0.,HEAD)
    frame=drape(shape[:,0],shape[:,1],1.13)
    stroke('Oxide rim • L',frame,'73443d',HEAD,.69,k=1,closed=True,kind=12)
def cranium():
    base,quad,u=skin(0.);smile,other,_=skin(1.)
    assert np.array_equal(quad,other)
    X,Y,Z=base.T
    tint=1.-.028*soft(290,210,Y)*soft(78,115,Z)+.018*spot(abs(X),Y,87.,318.,39.,31.)
    o=patch('Cranium • open lip rings',base,quad,color(SKIN,tint),32,.858,HEAD)
    normals=normalise(o)
    # Average high-valence poles and keep natural crests at the mouth.
    down=soft(393.,397.46,Y)
    up=soft(45.,38.,Y)
    o['n']=norm(mix(mix(normals,[0,1.,.056],down[:,None]),[0,-1.,0.],up[:,None]))
    strip(o,smile=smile)
    j=mark();cheeks();pair(j)
    # A pin-sized drawn cue and genuine nose slope, no freestanding ornament.
    p=drape(np.array([.62,.0,-.34]),np.array([310.47,312.41,314.55]),.46)
    stroke('Bridge • cue',np.c_[p,[.29,.92,.37]],'76533e',HEAD,k=3)
    griddot('Bridge • light',(-1.81,310.3,depth(-1.81,310.3)+.445),(.62,.44,.241),'f5ddb7',HEAD)
    oral(u)
def mouthSheet(t,u,mode):
    x,upper,lower=lips(t,u)
    a=abs(u)
    front=depth(x,upper)
    # The cavity remains dark beyond a shallow pair of lip returns.
    if mode==0:
        P=[]
        for w,d in [(0.,.84),(.05,-1.73),(.24,-6.25),(.65,-7.7),(.927,-2.),(1.,.84)]:
            y=upper+(lower-upper)*w
            P.append(drape(x,y,d))
        return np.array(P)
    if mode==1:
        # Narrow upper dental arch, recessed at the corners.
        arc=.047+.052*np.power(a,2.)
        w=arc+(.206+.087*np.exp(-((a-.664)/.117)**2))*soft(.968,.567,a)
        p=np.linspace(0,1,5)[:,None]
        y=upper+(lower-upper)*mix(arc,w,p)
        return drape(x,y,-1.13-.64*p-2.54*a*a-4.29*(1.-t))
    if mode==2:
        low=.92-.016*a
        high=low-(.477-.034*u)*soft(.973,.168,a)
        p=np.linspace(0,1,9)[:,None]
        y=upper+(lower-upper)*mix(high,low,p)
        return drape(x,y,-1.89+1.1*np.sin(pi*p)-1.48*a-4.7*(1.-t))
def oral(u):
    for mode,(name,c) in enumerate((('Lip return and oral lining','562735'),('Upper tooth arch','f5e5d1'),('Tongue','e18d80'))):
        closed=mouthSheet(0.,u,mode);opened=mouthSheet(1.,u,mode)
        y,x=np.mgrid[:len(closed),:len(u)]
        f=y/(len(closed)-1.)
        gain=1.-.14*np.square(u)[None,:]-.034*np.square(1.-f)
        if mode==0:gain*=.85+.34*f
        if mode==2:gain*=.947+.13*np.sin(f*pi)
        strip(grid(name,closed,color(c,gain),12,0.,LIP),smile=opened)
    # Keep the top line continuous, let the lower rim become fine at full opening.
    for h in (0,1):
        allp=[]
        for t in (0.,1.):
            x,a,b=lips(t,u)
            p=drape(x,b if h else a,.927)
            width=(.786 if not h else .436)*(.147+.853*clamp(1.-abs(u)**4))
            arc=stroke('Cupid line' if h==0 else 'Lip light',np.column_stack([p,width]),
                       '5c3934' if h==0 else '93624c',LIP,k=1)
            allp.append(arc['p'])
        data.pop();strip(data[-1],smile=allp[1])
def irisColor(q,st):
    # Blender's fallback vertex paint. The actual Unity pass evaluates the
    # rings per pixel and keeps iris size fixed through blinks and gaze changes.
    x,y=.891*q[...,0],.957*q[...,1]+.072
    r=np.hypot(x*(1.+.021*y),y)
    sclera=stops('a196a3','faf7ef',soft(.036,.276,st[...,1]-.037*np.sin(st[...,0]*pi)))
    rim=stops('312225','4f3a28',soft(-.25,.94,y))
    sun=stops('533b23','edcc5c',soft(-.54,.51,y))
    ring=stops('694c29','fbf1a9',soft(-.69,.72,y))
    detail=mix(sun,ring,(soft(.57,.652,np.hypot(x*1.02,(y+.12)*.95))*soft(-.54,.31,y))[...,None])
    deep=soft(.613,.499,np.hypot((x+.014)*1.07,(y+.186)*.952))
    detail=mix(detail,stops('3e2b22','a78831',soft(-.39,.5,y)),(deep*.515)[...,None])
    iris=mix(detail,rim,soft(.85,.90,r)[...,None])
    pupil=np.hypot((x+.005)*(1.+.443*y)*4.41,(y+.094)*1.682)
    iris=mix(iris,col('2d1c1c'),soft(1.08,.91,pupil)[...,None])
    iris=mix(iris,col('54301a'),(soft(.854,.672,pupil)*soft(-.21,.42,y))[...,None])
    tint=mix(iris,sclera,soft(.964,1.04,r)[...,None])
    return mix(tint,col('fffffe'),soft(.28,.172,np.hypot((x-.715)*.975,(y+.264)*1.30))[...,None])
def eyelid(x,y,closed=False):
    # A cornea is convex in profile even when the recessed socket isn't.
    # Both corner loops share one depth and fade into a short canthal fold.
    xx=abs(x)-81.;yy=y-269.
    surface=depth(x,y)
    shell=140.73-.411*xx-.00852*xx**2+.104*yy-.00471*yy**2
    shell-=spot(abs(x),y,119.,270.,21.96,32.)*4.727+spot(abs(x),y,46.,260.,16.,20.)*3.27
    gap=.86+.47*np.logaddexp(0.,(shell-surface-.86)/.47)
    if closed:gap=1.27+1.68*spot(abs(x),y,83.,282.,31.,29.)
    return parallel(x,y,surface+gap)
def sweepLid(now,after,thickness,name,paint,relief=0.):
    # Similar parallel-transport frames for the open and closed ciliary curves.
    arcs=[]
    for p in (now,after):
        x,y=p.T
        P=eyelid(x,y,p is after);P[:,2]+=relief*np.minimum(1.,.274*thickness)
        size=np.column_stack([P,thickness,np.maximum(.121,thickness*.65)])
        # Round both ends into the skin so the terminal eyelid samples also
        # sit inside the lash at oblique angles through the blink.
        capA=P[0]+(.31+.19*thickness[0])*unit(P[0]-P[1])
        capB=P[-1]+(.31+.19*thickness[-1])*unit(P[-1]-P[-2])
        size=np.vstack((np.r_[capA,.023,.019],size,np.r_[capB,.027,.019]))
        o=sweep(name,size,paint,12,0.,EYE,k=1,seg=9)
        arcs.append(o['p'])
    data.pop();strip(data[-1],shut=arcs[1])
def eye(s):
    begin=mark()
    # Inner corner to temple. The lid makes a tighter turn above the nose
    # and wraps around the outer plane of the zygoma.
    top=spline([(50.1,264.6),(53.66,253.56),(61.,245.95),(73.8,241.32),(88.,241.75),
                (101.66,247.36),(113.6,258.4),(118.,275.9),(114.5,291.35)],6)
    base=spline([(50.1,264.6),(51.84,278.34),(55.98,289.84),(62.74,297.47),(73.,300.89),
                 (87.,301.84),(100.,299.78),(109.61,297.39),(114.5,291.35)],6)
    t=np.linspace(0.,1.,len(top));dy=np.linspace(.0,1.,35)[:,None]
    brow=spline([(48.,223.,.17),(53.1,219.6,.86),(58.7,218.,.947),(62.4,218.,.33)],3)
    pin=drape(s*brow[:,0],brow[:,1],1.)
    row=np.column_stack([pin,brow[:,2]])
    stroke('Lid crease',row,'775942',EYE,k=1)
    # Grey enamel-like brows have their own volume and fade behind the fringe.
    c=mark()
    arc=stroke('Brow contour',[[s*xi,yi,depth(xi,yi)+1.41,ri] for xi,yi,ri in
                    [(40.,206.,1.83),(46.,202.,6.28),(57.,198.5,7.45),(69.,198.5,6.71),(78.,199.2,3.5),(80.,199.,.3)]],
                    '675a54',EYE,k=4,seg=13)
    # Flatten the brow against the actual curvature, no floating dark base.
    def adjust(o,off,scale):
        x,y,z=o['p'].T
        o['p'][:,2]=depth(x,y)+off+(z-depth(x,y)-1.41)*scale
    before=arc['p'].copy()
    adjust(arc,1.033,.137)
    fill=before.copy()
    fill[:,1]=199.7+(before[:,1]-199.7)*.828
    fill[:,0]=s*59+(before[:,0]-s*59)*.968
    ink=patch('Short pewter brow',fill,arc['f'],'a29a99',7,0.,EYE)
    adjust(ink,1.97,.113)
    # Every column of sclera runs from upper rim to lower rim.
    x=mix(top[:,0],base[:,0],dy)*s;y=mix(top[:,1],base[:,1],dy)
    u=(x-79.91*s)/19.96;v=(y-270.57)/26.35
    q=np.stack([u,v],-1);st=np.stack([t+0.*dy,dy+0.*t],-1)
    a=eyelid(x,y)
    closeX=(50.11+64.4*t)*s
    closeY=277.87+7.67*np.sin(pi*t)-1.64*t
    dest=eyelid(closeX+dy*0.,closeY+dy*.063,True)
    # The eyelid geometry eclipses the narrow residual strip even at 4K.
    strip(grid('Eye aperture',a,irisColor(q,st),31,0.,EYE,uv=q,aux=st,flip=s<0),shut=dest)
    w=2.458*(np.sin(pi*clamp(t))**.52)+.272+.53*soft(.38,.77,t)
    # A tapered, skin-coloured return above the dark lash. It folds inward
    # as the eyes shut and connects the domed eye smoothly into the brow.
    def flange(row,opened,upper):
        u=np.array([0.,.128,.27,.483,.742,1.])[:,None]
        if opened:
            dx,dy=(row-[83.,271.]).T
            dx*=.297-.058*np.cos(t*pi)
            dy*=.285 if upper else .291
        else:
            dx=2.*t-1.
            dy=(-1. if upper else 1.)*2.35*np.sin(pi*t)
        x=(row[:,0]+u*dx)*s
        y=row[:,1]+u*dy
        rim=eyelid(row[:,0],row[:,1],not opened)[...,2]
        rim-=depth(row[:,0],row[:,1])
        # Rounded cross-section. In front views the skin-coloured upper fold
        # stays in the lash's shadow. The lower fold tapers into the cheek.
        r=rim*(1.-soft(.079,1.,u))+(.552 if upper else .339)*np.sin(u*pi*1.31)
        r-=.66*u**3.47
        return drape(x,y,r)
    closed=np.column_stack([abs(closeX),closeY])
    for name,row,upper,c in (('Tarsal return',top,True,'bc936c'),('Lower lid fold',base,False,'ccaa84')):
        clr=stops(c,SKIN,soft(.036,.654,np.linspace(0.,1.,6)[:,None])+t[None,:]*.0)
        strip(grid(name,flange(row,True,upper),clr,32,0.,EYE,flip=(s>0)==upper),shut=flange(closed,False,upper))
    closed=np.column_stack([closeX,closeY])
    sweepLid(top*[s,1],closed,w,'Chestnut upper lash','452d2a',.73)
    sweepLid(base*[s,1],closed,.362+.211*t,'Lower water line','926553',.185)
    for o in items(begin):
        def offset(p):
            x,y,z=p.T
            x1=x-1.68*s
            return parallel(x1,y,z+depth(x1,y)-depth(x,y))
        if 'shut' in o:
            o['shut']=offset(o['p']+o['shut'])-offset(o['p'])
        o['p']=offset(o['p'])
        if o['name'] in ('Lower lid fold','Tarsal return'):
            # The shell joins the cheek tangentially. Match the skin normal
            # on the outer edge rather than leaving a cut-out rim.
            x,y=o['p'][:,:2].T
            grad=norm(parallel(depth(x-.12,y)-depth(x+.12,y),depth(x,y-.12)-depth(x,y+.12),.24))
            fade=np.repeat(np.array([.23,.298,.567,.832,.97,1.]),len(t))[:,None]
            o['n']=norm(mix(normalise(o),grad,fade))
def ear():
    # A folded helix turns to a short, back-tilted point. Offset surfaces are
    # distinct in depth, including the shallow concha and the notch at its root.
    points=spline([(-19.,-12.),(-9.15,-21.08),(5.,-24.6),(21.2,-23.78),(35.,-22.11),
                   (41.9,-19.8),(38.6,-8.16),(30.68,4.31),(19.21,14.86),(4.,21.37),
                   (-8.,20.7),(-18.4,13.81),(-22.,5.32)],4,True)
    # start center at front, roll outwards and return to skull
    profile=np.array([(.008,4.8),(.26,5.45),(.431,6.93),(.543,8.13),(.615,11.),
                      (.697,14.37),(.771,15.81),(.864,15.52),(.963,12.31),
                      (1.,8.1),(.957,3.81),(.848,.24),(.654,-3.24),(.3,-8.),(.01,-11.)])
    uv=profile[:,0:1,None]*points[None,:,:]
    u,v=uv[...,0],uv[...,1]
    d=profile[:,1:]+.027*u-.058*v+2.46*spot(u,v,6.,8.,12.,7.)
    n=mark()
    tint=1.-.197*soft(.704,.37,profile[:,0:1])-.043*soft(0.,-12.,v)-.045*soft(.3,.5,v*.032)
    tint+=.041*spot(u,v,18.,12.,14.,8.)
    grid('Helix return',parallel(u,v,d),color(SKIN,tint),32,.625,HEAD,True,flip=True)
    arc=spline([(-7.,-5.,7.96,.31),(-2.1,-9.,10.,2.19),(7.28,-11.42,11.42,2.29),
                (17.3,-12.,12.1,2.01),(26.25,-10.,14.47,.33)],4)
    sweep('Concha',arc,'cfaa7a',32,.07,HEAD,k=1,seg=9)
    stroke('Helix fold',arc+[.0,1.331,.123,-.012],'9b7857',HEAD,k=1,seg=6,kind=32)
    sweep('Tragus',[[0.32,12.,9.7,.45],[6.8,9.4,10.51,2.51],[10.,6.,10.51,.4]],'cfab81',32,.12,HEAD,k=4,seg=9)
    place(n,[152.35,294.8,12.2],rotY(.813)@rotZ(-.178))
def make():
    start=mark();cranium();eye(1);eye(-1)
    n=mark();ear();pair(n)
    at(start,'Head')
