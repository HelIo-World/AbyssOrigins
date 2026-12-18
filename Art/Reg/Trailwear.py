"""Folded culottes, pigment panels, clasps, ankle shells and soles."""
from Dimensions import *
from Tin import barrel
# Centre, thigh and knee stations. At t=924 the two front and rear seams
# meet under the seat. At t>924 each leg closes its own inner ring.
fullness=spline([(706.,103.,79.,0.,0.),(727.,121.,96.,0.,0.),(754.,132.,108.,-1.,0.),
    (794.,151.,120.,-2.,0.),(835.,171.,132.,-3.,0.),(871.,185.,143.,-3.,0.),
    (904.,192.,148.,-1.,0.),(924.,192.,144.,1.2,0.),(943.,188.,135.,2.1,5.7),
    (962.,182.,122.,2.,10.1),(987.,171.,101.,2.,16.6),(1001.,165.,88.,1.3,22.),
    (1018.,152.,73.,1.,28.),(1037.,144.,60.,1.,34.),(1042.,132.,48.,0.,44.)],4)
def clothAt(s,u,t):
    # u=0 at centre front, 1 is the side seam and 2 centre back.
    u,t=np.broadcast_arrays(np.asarray(u),np.asarray(t))
    w,d,front,inner=interp(fullness,t)
    join=soft(766.,924.,t)**1.32
    # Draw the crease only in the two medial zones. The outer quarters keep
    # a continuous inflated curve as the seat bifurcates.
    theta=u*pi*.5
    a,b=rounded(theta,.916)
    side=abs(a)
    turned=clamp(.5-.5*np.cos(theta*2))**.846
    x=mix(w*side,np.maximum(.0,inner)+(w-np.maximum(0.,inner))*turned,join)
    z0=abs(b)
    split=abs(np.sin(theta*2))**.766
    z=mix(z0,split,join**1.87)*np.sign(b)
    # Keep span between the knees even as the hem draws in.
    waisted=soft(813.,720.,t)
    y=t+waisted*(14.7*b+5.61*np.maximum(0.,b)**6.1)
    u0=np.minimum(u,2.-u)
    lap=np.exp(-((u0-.28)/.264)**2.)*soft(.0,.11,u0)
    wave=np.exp(-((t-859.+43.*u0+2.*s)/6.7)**2)
    wave2=np.exp(-((t-871.+41.*u0+2.*s)/8.9)**2)
    # Fabric bunches around the centre seam; let the folds die toward the
    # side panels so the outermost silhouette stays taut.
    fan=np.exp(-((u0-.152)/.191)**2.)*soft(.0,.065,u0)
    upper=np.exp(-((t-811.+37.*u0)/6.16)**2)
    ridge=np.exp(-((t-820.+32.*u0)/8.92)**2)
    billow=np.exp(-((t-896.+27.*u0)/7.86)**2)
    crease=lap*(wave*6.43-wave2*3.39)+fan*(upper*4.81-ridge*1.97+billow*4.33)
    crease*=.28+.72*soft(1.34,.352,u)
    ankle=np.exp(-((t-976.-12.*np.cos(theta*4.))/12.3)**2)
    gather=soft(928.,999.,t)*(2.79*np.cos(8.*theta+t*.0081)+2.11*np.sin(13.*theta+t*.037))
    body=soft(726.,809.,t)*soft(984.,904.,t)
    bias=body*(1.11*np.sin(4.*theta-t*.041)+1.96*np.cos(6.*theta-.024*t))
    ripple=(bias+gather-crease-ankle*4.87)*soft(.0,.11,u0)
    z=d*z+front+ripple*z
    x+=ripple*np.minimum(1.,x*.016)
    # Turn the gathered hems into true matched cuff circles. A fixed centre
    # prevents the shell and the fabric from exchanging places on the back.
    g=soft(851. if s<0 else 899.,969. if s<0 else 997.,t)
    g*=np.maximum(soft(.0,.22,u0),soft(924.,972.,t))
    drape=soft(977.,1034.,t)
    rx=mix(72.7 if s<0 else 67.2,50.,drape)
    rz=mix(83.5 if s<0 else 76.,48.,drape)
    x=mix(x,95.-rx*np.cos(theta*2.),g)
    z=mix(z,2.2+rz*np.sin(theta*2.),g)
    y+=31.5*np.exp(-np.square(x/48.)-np.square((t-924.)/62.))
    return parallel(s*x,y,z)
def patchAt(s,u,t,h=0.):
    p=clothAt(s,u,t)
    if not np.any(h):return p
    du=clothAt(s,np.asarray(u)+.0006,t)-p
    dv=clothAt(s,u,np.asarray(t)+.04)-p
    return p+s*norm(np.cross(du,dv))*np.asarray(h)[...,None]
def skin(o,s):
    y=o['p'][:,1];x=abs(o['p'][:,0])
    # Weld both halves to the basin through the crotch. Progressively fold
    # the draping volume into the two thigh frames below the join.
    go=soft(721.,963.,y)
    border=soft(2.,96.,x)
    m=mix(go*(.11+.89*border)*soft(.17,24.,x),np.ones_like(x),soft(948.,990.,y))*soft(.14,3.,x)
    key='.R' if s<0 else '.L'
    o['weights']={'Basin':1.-m,'Hip'+key:m}
    o['keep']=True
    return o
def panels(s):
    t=np.unique(np.r_[np.linspace(706.,803.,10),np.linspace(805.,900.,19),np.linspace(903.,924.,4),
                     np.linspace(928.,1009.,16),1018.,1028.,1037.,1042.])[:,None]
    zero=.0*t;one=1.+zero
    # Separate textile panels, matching edge positions and armature weights.
    center=.124+soft(760.,901.,t)*.025-.103*soft(902.,976.,t)
    if s<0:
        p=.545+.074*soft(737.,860.,t)+.024*np.sin(t*.019)
        cols=[zero,center,p,one,one+.623,one+1.]
        dyes=['859685','a694ab','505447','59604d','889580']
        seg=[9,28,22,18,15]
    else:
        q=soft(766.,838.,t)**.586
        edge=.512+.015*np.sin(t*.03)
        left=edge-(.018+.272*q+.051*soft(853.,946.,t))
        right=edge+.026+.213*q+.064*soft(853.,946.,t)
        cols=[zero,center,left,right,one,one+.623,one+1.]
        dyes=['859685','879a82','b5c8bd','83927a','738271','889580']
        seg=[9,16,34,15,21,12]
    tile=[]
    for j,(a,b,shade,n) in enumerate(zip(cols[:-1],cols[1:],dyes,seg)):
        u=mix(a,b,np.linspace(0.,1.,n)[None,:]);p=clothAt(s,u,t)
        c=color(shade,1.-.105*soft(939.,1027.,t)-.058*soft(773.,723.,t)+.017*np.sin(8.*u+.007*t))
        tension=soft(.735,.187,u)*(.137*np.exp(-((t-810.+31.*u)/6.14)**2.)+
             .119*np.exp(-((t-859.+43.*u+2.*s)/6.47)**2.)+.069*np.exp(-((t-897.+27.*u)/6.8)**2.))
        c*=1.-tension[...,None]
        o=grid('Culottes • %d inset %d'%(s,j),p,c,35,.765,PANT,flip=s<0)
        tile.append(skin(o,s))
    # Smooth normals across the dye boundaries without softening their colour.
    for o in tile:o['n']=normalise(o)
    for a,b in zip(tile[:-1],tile[1:]):
        an=a['n'].reshape(*a['layout'][:2],3)[:,-1]
        bn=b['n'].reshape(*b['layout'][:2],3)[:,0]
        an[:]=norm(an+bn);bn[:]=an
    for i,st in enumerate(cols[1:-1]):
        side=np.clip(st.ravel(),.003,1.999)
        edge=patchAt(s,side,t[:,0],.39)
        widths=.525+.294*soft(732.,815.,t[:,0])+.064*soft(940.,1012.,t[:,0])
        if i==0:
            widths*=1.36
            turn=patchAt(s,side*.87,t[:,0],.762)
            skin(stroke('Culottes • turn',np.c_[turn,widths*.618],'a4b29d',PANT,1.,1,kind=35),s)
        skin(stroke('Culottes • %d welting %d'%(s,i),np.c_[edge,widths],
            '53574f' if i==0 else '606956' if s>0 else '655561',PANT,1.,1,kind=35),s)
def dyeStrip(name,points,dye='503c60',samples=6):
    arc=spline(points,samples)
    u,t,h=arc.T
    du,dy=np.gradient(u)*244.,np.gradient(t)
    # A flat ribbon on the original cloth, parameterized by local tangent.
    a=norm(np.stack([dy,-du],-1))*h[:,None]
    w=np.linspace(-1.,1.,6)[None,:]
    x=u[:,None]+a[:,0:1]*w/244.
    y=t[:,None]+a[:,1:2]*w
    p=patchAt(1,x,y,1.16)
    c=color(dye,1.-.086*abs(w)+.0*y)
    o=grid(name,p,c,35,.0,PANT)
    o['n']=norm(np.cross(clothAt(1,x+.001,y)-clothAt(1,x,y),clothAt(1,x,y+.045)-clothAt(1,x,y))).reshape(-1,3)
    return skin(o,1)
def emblem():
    # Ink ends above the three-dimensional stirrup. The two fasteners never
    # borrow a line from the solid violet silhouette.
    dyeStrip('Aubergine • lozenge',[(.529,782.,.05),(.531,795.,7.7),(.534,814.,19.1),
               (.536,821.,20.2),(.536,836.,12.),(.537,852.,5.2)])
    dyeStrip('Aubergine • wrist',[(.536,838.,6.4),(.531,848.,6.77),(.491,868.,6.55),
               (.484,879.,6.62),(.503,887.,7.1),(.529,895.,7.2),(.515,902.,7.7)])
    dyeStrip('Aubergine • curl',[(.535,846.,6.45),(.551,855.,6.13),(.599,864.,6.33),
              (.617,872.,6.47),(.612,878.,5.64),(.589,880.,4.99),(.561,876.,.07)])
    dyeStrip('Aubergine • branch',[(.246,967.,4.6),(.253,951.,5.77),(.262,940.,6.31),(.317,928.,6.37),
              (.445,911.,6.54),(.509,898.,8.46),(.544,899.,7.36),(.607,914.,6.59),
              (.705,936.,6.21),(.737,945.,5.93),(.753,968.,4.34)])
    for i,t in enumerate([834.,886.,936.]):
        u=.927
        # Seat the button along the local tangent of each fold. A fixed
        # azimuth cuts a crescent out of the lowest catch on the bent cuff.
        where=patchAt(1,u,t,1.29)
        lateral=unit(clothAt(1,u+.001,t)-clothAt(1,u-.001,t))
        vertical=unit(clothAt(1,u,t+.34)-clothAt(1,u,t-.34))
        normal=unit(np.cross(lateral,vertical))
        basis=np.column_stack([lateral,np.cross(normal,lateral),normal])
        n=mark()
        radial('Olive • side fitting',[(.12,2.),(6.,1.71),(8.2,.81),(8.7,-.16),(8.26,-1.77)],
                '826753',37,.623,PANT,seg=16)
        radial('Olive • bronze seat',[(6.3,1.2),(7.8,1.34),(8.79,.65),(9.03,-1.26)],
               '624d42',34,.148,PANT,seg=16)
        place(n,where,basis)
        for o in items(n):skin(o,1)
def capy(s,a):
    points=soft(-.78,.1,np.cos(a))*np.maximum(0.,np.cos(3.*a+.03))**1.87
    stars=abs((a+.183)%(2.*pi/9)-pi/9)*9/pi
    return 998.8-18.8*points+2.1*np.sin(2.*a)+7.9*np.cos(a+.3)+5.4*stars
def hems(s):
    n=mark();side='.L' if s>0 else '.R'
    slots=125
    u=np.arange(slots)[None,:]*2*pi/slots
    D0=capy(s,u)
    x0=95.*s
    star=abs((u+.198)%(2.*pi/10)-pi/10)*10/pi
    y0=1011.+5.4*np.cos(u)-11.*star
    c=spline([(0.,66.,76.),(4.11,69.,81.),(13.7,68.,77.),(22.6,62.,64.),(26.,51.,58.)],1)
    h,w,d=[u[:,None] for u in c.T]
    w+=1.4;d+=1.4
    y=y0+h+soft(6.,27.,h)*star*15.12
    f=1.-soft(8.,27.,h)*.19+0.*u
    barrel('Cuff • interior return',[(980.,56.,.79,60.),(993.,64.6,.82,71.),(1015.,65.,.83,73.1),(1022.,62.,.741,69.)],'788671',42,.34,group=PANT)
    place(data[-1],[x0,0.,2.])
    grid('Scalloped cuff',parallel(x0+w*np.sin(u),y,d*np.cos(u)+3.),color('859481',f),35,.72,PANT,True)
    if s<0:
        # A shallow plated guard with three bronze catches and two high points.
        cycle=np.abs(np.arctan2(np.sin(u),np.cos(u)))
        peak=1.-clamp(abs(cycle-.701)/.502)
        y0=982.-21.8*peak+4.9*np.cos(u)
        rows=np.array([[.0,56.,65.,.67],[.97,77.,94.7,1.14],[2.5,78.,95.6,1.07],
                       [6.,78.4,96.,.953],[24.,75.,91.,1.],[27.,72.,86.,1.046],
                       [31.,68.,82.,.925],[31.6,61.,77.,.72],[25.,53.,62.,.57]])
        h,w,d,g=[row[:,None] for row in rows.T]
        y=y0+h+soft(.0,29.,h)*(11.*peak+2.2*np.cos(u))
        p=parallel(x0+w*np.sin(u),y,d*np.cos(u)+2.)
        grid('Storm olive • boot guard',p,color('777965',g+0.*u),34,.751,PANT,True)
        for a in (-.942,0.,.942):
            sigma=1.-clamp(abs(abs(a)-.701)/.502)
            cen=[x0+78.3*sin(a),995.3-16.8*sigma+4.53*cos(a),2.+96*cos(a)]
            m=mark()
            radial('Guard • brass catch',[(.12,5.2),(5.,4.5),(8.1,2.2),(8.4,.2),
                     (8.15,-1.06),(6.7,-3.2)],'856553',34,.54,PANT,seg=16)
            radial('Guard • press fit',[(6.2,2.71),(7.7,3.06),(8.6,2.36),(9.31,.36),(9.38,-1.33)],
                   '564943',34,.147,PANT,seg=15)
            place(m,cen,rotY(a))
    at(n,'Hip'+side)
    if s<0:return
    m=mark()
    # A single folded strap, hung *below* the coloured textile.
    anchors=np.array([patchAt(1,u,974.,2.94) for u in (.246,.753)])
    a0,a1=anchors
    path=[(*a0,4.,3.),(34.,994.,93.,5.38,4.4),(43.,1014.,98.,5.8,4.6),
          (62.,1036.,101.,5.84,4.6),(88.,1051.,100.,5.79,4.51),(101.,1053.,99.,5.8,4.3),
          (114.,1050.,99.,5.79,4.3),(136.,1034.,97.,5.8,4.4),(152.,1011.,92.,5.76,4.1),
          (160.,993.,83.,5.38,4.),(*a1,4.,3.)]
    loop=sweep('Port • hanging loop',path,'54405f',37,.637,PANT,k=3,seg=9,power=.69)
    for p in anchors:
        q=mark()
        radial('Loop • keeper',[(.08,3.),(5.,3.13),(7.1,2.89),(8.,1.43),(8.,-4.),(7.1,-8.)],
            '77664e',34,.461,PANT,seg=14)
        place(q,p,rotY(-.51 if p[0]<60 else .665))
        sweep('Keeper • leather',[[p[0],p[1]-21,p[2]-9,7.,8.],[p[0],p[1]-13,p[2]-4.,8.,6.],
              [p[0],p[1],p[2]-4.,6.,6.]],'5f4650',37,.42,PANT,k=2,seg=8)
    at(m,'Hip.L')
    t=soft(1011.,1070.,loop['p'][:,1])
    loop['weights']={'Hip.L':1.-.641*t,'Knee.L':.641*t}
def boots():
    n=mark();joint=mark()
    D=np.linalg.norm(ANKLE-KNEE)
    egg('Knee • ball',(0.,0.,0.),(55.,55.,54.),'303644',34,.71,SHIN,seg=27,steps=14)
    at(joint,'Hip.L')
    m=mark()
    barrel('Shin • neck',[(-14.,42.,.63),(-5.,51.,.755),(22.,53.,.85),(32.,54.,.924)],'323a4a',33,.661,group=SHIN)
    barrel('Shin • cobalt enamel',[(10.,43.,.6),(11.2,50.,.808),(13.1,53.,1.11),(16.6,54.7,1.045),
          (33.,57.2,1.),(77.,56.8,.991),(142.,56.25,.996),(186.,56.8,1.001),(215.,57.31,1.01),(231.,57.9,1.036),
          (234.,57.93,1.1),(236.,57.84,.89),(237.,55.85,.663),(241.,55.41,.712),(249.,53.35,.84),(256.,49.,.719)],'292e40',38,.85,group=SHIN)
    barrel('Shin • lower joint',[(224.,52.,.68),(235.,55.1,.784),(247.,55.42,.716),
           (254.,55.8,.71),(261.,52.,.748),(267.,42.,.612)],'293042',32,.651,group=SHIN)
    stroke('Shin • seam',[(53.47,44.,-19.96,.21),(53.09,97.,-19.96,.77),
              (53.14,182.,-19.96,.81),(54.16,224.,-19.96,.22)],'1f2434',SHIN,k=2,kind=34)
    at(m,'Knee.L')
    place(n,KNEE,axis(ANKLE-KNEE))
    m=mark()
    egg('Ankle • pivot',(0.,0.,0.),(55.77,54.,54.3),'292f40',34,.731,SHIN,seg=26,steps=14)
    for s in (-1.,1.):
        p=mark()
        radial('Ankle • disc',[(.05,5.3),(16.,4.6),(22.,4.09),(23.77,4.01),(24.56,4.38),(26.,3.8),(26.4,1.33),(25.4,-4.2)],
              '1f2533',34,.657,SHIN,seg=27)
        radial('Ankle • joint',[(.04,6.),(13.,5.91),(18.9,5.67),(21.6,5.44),(22.1,4.7),(22.2,3.6)],
              '394052',34,.47,SHIN,seg=24)
        radial('Ankle • wear rim',[(18.24,5.76),(19.11,6.09),(20.03,6.11),(20.69,5.95),(21.21,5.05)],
              '495162',34,.076,SHIN,seg=28)
        radial('Ankle • retaining ring',[(21.86,4.47),(22.81,4.64),(23.78,4.82),(24.94,4.03)],
              '1b2130',34,.136,SHIN,seg=28)
        place(p,[s*59.1,2.4,.0],rotY(s*pi/2))
    # The bevel of the hard toe leads the lower opposing ankle plate.
    ax=np.arange(48)[None,:]*2*pi/48
    ux,uz=rounded(ax,.89)
    def shape(name,levels,c,mixC=True):
        s=np.array(levels)
        h,a,b,d,di,g0=[row[:,None] for row in s.T]
        Y=h+uz*di
        X=a*ux;Z=b+d*uz
        # The steel overlap sweeps up over the instep. It forms a shallow
        # inverted arc in front view while the toe rises continuously beneath.
        front=np.maximum(uz,0.)**1.71
        if name.endswith('vamp'):
            k=soft(-22.,25.,h)
            Y-=31.17*k*front;Z-=26.91*k*front;X*=1.+.034*k
        elif name.endswith('toe'):
            k=soft(72.,21.,h)
            Y-=10.73*k*front;Z+=1.061*k*front;X*=1.+.075*soft(-6.,52.,h)
        else:
            X*=1.075
        # Deliberately seat the round pivot in the side of the cuff. Its
        # central cap and the narrow outside ring remain visibly distinct.
        radialDistance=np.hypot(Y-2.4,Z)
        X-=np.sign(X)*np.maximum(0.,abs(X)-58.25)*soft(33.5,25.,radialDistance)
        clr=col(c)*g0[...,None]+0.*Y[...,None]
        o=grid(name,parallel(X,Y,Z),clr,34,.74,SHIN,True)
        if not name.endswith(('sole','welt')):
            o['uv'][:,1]+=6.
        return o
    toe=shape('Boot • rigid toe',[
        (-5.,43.,10.,47.,6.,.691),(2.,51.,17.,62.,10.,.791),
        (15.,56.,24.,76.,12.,.897),(19.,57.4,26.7,79.,12.,.98),
        (28.,60.,30.,86.,12.,1.05),(34.8,61.18,31.56,90.88,10.11,1.031),
        (41.,62.,33.,93.,9.,1.),(55.,63.94,35.,98.,5.,.984),
        (69.,64.,36.,99.88,3.,.976),(76.,63.72,36.,99.8,1.,1.031),
        (81.,62.87,36.,99.,.37,.889),(84.5,60.,36.,97.,.0,.693),(86.,51.,36.,86.,.0,.665)],
        '292f41')
    vamp=shape('Boot • vamp',[
        (-27.,46.,.2,50.,-.61,.6),(-22.,55.8,.6,56.,.4,.829),(-20.,57.,1.2,57.,1.,1.077),
        (-17.,57.34,2.,58.21,1.94,.881),(-14.,57.56,3.61,60.44,2.8,.977),
        (-5.,58.1,5.,63.,4.6,1.),(2.,58.62,8.,68.,6.,1.),
        (10.,59.87,16.69,80.9,9.64,1.01),(17.,61.47,22.8,86.,12.,1.011),
        (22.,63.4,29.3,93.6,15.3,1.036),(25.,63.81,31.4,95.88,16.8,1.09),
        (27.,64.12,31.8,96.3,17.2,1.275),
        (29.,64.16,32.1,97.2,17.46,.82),(29.91,61.1,31.2,93.47,17.5,.62),
        (27.,58.74,25.,85.11,17.,.63)],'2e3345')
    skirt=vamp['p'].reshape(-1,48,3)[-3]
    stroke('Boot • hard instep seam',skirt,'161b27',SHIN,1.56,k=1,closed=True,kind=34)
    # The dark gasket under the raised arc reveals its projection at the
    # sides of the hard instep. Hinge clearance is built into the section.
    shape('Boot • turned vamp',[(27.61,63.96,32.,97.13,17.19,.91),
        (30.2,64.1,32.19,96.71,17.47,.83),(33.1,63.19,31.18,95.86,17.73,.74),
        (33.4,60.2,28.1,92.11,17.73,.716),(31.3,58.9,23.61,82.1,17.44,.86)],'1b2130')
    sole=shape('Boot • sole',[
        (81.,56.,36.,93.,.0,.654),(83.,62.,36.,99.1,.0,.831),(84.9,63.,36.,99.8,.0,.953),
        (89.,63.1,36.,99.5,0.,.769),(94.,62.2,35.,97.5,.0,.719),(97.,58.,32.,91.,.0,.639),
        (99.,53.,29.,83.,.0,.65),(99.,39.,28.,63.,.0,.821),(98.,3.,27.,4.,.0,.85),
        (98.,.09,27.,.1,.0,.914)],'20202b')
    # Two-step welt. Use identical longitudinal weights to the flexing sole.
    welt=shape('Boot • welt',[(80.78,62.36,36.,98.,.0,.69),(82.41,62.53,36.,98.94,.0,.93),
        (83.14,63.08,36.,99.41,.0,1.12),(84.27,63.19,36.,99.69,.0,.91),
        (84.9,62.43,36.,98.29,.0,.82)],'252b3a')
    at(m,'Ankle.L')
    for o in (toe,sole,welt):
        tip=soft(48.,89.,o['p'][:,2])
        o['weights']={'Ankle.L':1.-tip,'Toe.L':tip}
    place(m,ANKLE,rotY(.076))
    pair(n)
def make():
    panels(-1);panels(1);emblem();hems(-1);hems(1);boots()
