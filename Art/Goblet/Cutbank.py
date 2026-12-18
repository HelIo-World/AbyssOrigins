"""Terminal third-layer crumbly sandstone burrow. Thresholds 038, 041, 078.
A continuous, broken oval throat connects both cliff faces."""
from Cleft import *

def hole(a,z,w):
    # w conveys normalized rock distance from opening silhouette to outer mass.
    # The unrolled aperture extends through the sandstone. Texture fields and
    # aperture radius are independently displaced to avoid mechanically bent rings.
    x0=-.171+.163*np.cos(z*1.27)+.07*np.sin(z*2.89)
    y0=3.37+.126*np.cos(z*.87)
    r=2.114+.123*np.cos(2*a+1.22)+.134*np.sin(5*a+z*.46)+.066*np.sin(a*13.-z*1.217)+.048*np.cos(21*a+z*.42)
    u=z+.107*np.cos(11*a+z*.473)+.124*np.sin(31*a-.783*z)+.042*np.sin(49*a+z)
    s=np.sin(a);c=np.cos(a)
    x=x0+r*s
    y=y0+1.028*r*c
    xo=4.016*signed(s,.419)+.188*np.sin(6*a)+.192*np.cos(8*a+z)
    yo=3.887+5.19*signed(c,.452)+.289*np.sin(8*a)+.14*np.cos(6*a+z)
    p=point(mix(x,xo,w),mix(y,yo,w),u)
    d=field(p[...,0]+p[...,1],p[...,2],1.524)
    p+=point(.087*d*s,.083*d*c,.149*d)
    return p

def spike(s,p,size,seed,direction=FRONT,colour='746340'):
    # The tall swept knobs which break the sheer drop, with a pale uphill ridge.
    t=np.linspace(.0,1.,s.n(12,5))[:,None]
    a=np.linspace(.0,TAU,s.n(16,7),endpoint=False)[None]
    f=unit(direction)
    left=unit(np.cross(f,UP))
    growth=t*(1.969+.544*cos(seed*3.))
    r=(.508+.559*(1.-soft(.0,.26,t)))*(1.-.992*t**1.223)
    r*=.851+.249*np.cos(t*8.47+seed)
    r=r*(1.+.21*np.cos(a*3+1.44*seed)+.102*np.sin(7*a-2.*t)+.061*np.sin(11*a+t))
    h=1.193*t**1.593+.14*t
    width=.815*r*np.sin(a)
    arc=.934*r*signed(np.cos(a),.749)
    P=p+size*((growth-.36)[...,None]*f+width[...,None]*left+(h+arc)[...,None]*UP+.198*(t**1.31)[...,None]*left)
    color=hue('493c31',colour,.256+.53*t+.186*np.sin(3*a)+.111*np.cos(6*a+seed))
    color=hue(color,'8a9256',soft(.17,.89,np.cos(a))*(.192+.691*t))
    s.mesh('Hanging tooth',P,color,ROCK,loop=True)
    if s.far:return
    for j in range(3):
        row=P[:,j*2]
        s.stroke('Stratum',row,.064*size*(1.-t[:,0]*.971),'675139' if j else '928359',ROCK,5,1,axis=UP)
    for j in range(4):
        b=1+j*2
        p0=P[b,j%2]
        r0=size*(.112+.049*sin(1.865*j+seed))
        s.orb('Lichen',p0,(r0,r0*.45,r0*1.373),'647741' if j%2 else '737849',MOSS,8,5,ruffle=.21)

def chute(s):
    rng=np.random.default_rng(28315)
    s.group='41 Burrow mouth'
    a=np.linspace(.0,TAU,s.n(109,41),endpoint=False)[None]
    # From the inside of the front rim, through the rough passage, around
    # the back face, back to the nearest rock lip.
    curve=[
        (-2.394,.188),(-2.413,.117),(-2.254,.051),(-2.012,.016),(-1.815,.0),
        (-1.611,.054),(-1.436,.023),(-1.134,-.011),(-.817,.038),(-.654,.011),
        (-.432,-.041),(-.331,-.008),(-.17,.082),(.063,.061),(.211,.039),(.416,.046),
        (.643,-.023),(.842,.031),(.942,.0),(1.124,-.038),(1.371,.029),(1.613,.113),
        (1.738,.248),(1.644,.431),(1.721,.78),(1.632,.959),(1.329,1.),
        (.631,.986),(.227,1.036),(-.217,1.018),(-.759,.974),(-1.241,1.011),
        (-1.494,.961),(-1.731,.852),(-1.818,.699),(-1.717,.612),(-1.811,.483),
        (-1.868,.361),(-2.089,.289),(-2.22,.227)]
    if s.far:curve=curve[::2]
    z,w=np.array(curve).T
    z=z[:,None];w=w[:,None]
    P=hole(a,z,w)
    x,y,h=P.transpose(2,0,1)
    shadow=soft(.44,2.136,np.abs(z))
    f=field(x+y*1.44,h,.821)
    wash=.188+.52*shadow+.19*f+.083*np.sin(17*a+3*z)+.092*np.cos(y*12.459)
    c=hue('493b33','bfa784',wash)
    c=hue(c,'847950',soft(.35,.89,field(x,h+y*1.07,.678))*.461)
    s.mesh('Wormway',P,c,ROCK,loop=True,closed=True)
    # Feathered deposits arranged radially around the excavated exit.
    for j in range(s.n(76,21)):
        rng=np.random.default_rng(128+j)
        b=j*2.39996
        d=rng.uniform(.067,.236)
        ai=round(b*P.shape[1]/TAU)%P.shape[1]
        p=mix(P[-1,ai],P[0,ai],.6)
        f=unit(point(np.sin(b),np.cos(b),.0))
        axis=unit(np.cross(f,FRONT))
        size=rng.uniform(.106,.29)
        h=.121+size*.943
        t=np.linspace(.0,1.,s.n(7,4))[:,None]
        a=np.linspace(.0,TAU,s.n(9,5),endpoint=False)[None]
        r=size*(1.-.943*t**2.78)*(.856+.194*np.cos(a*4.+j)+.173*np.sin(a*2.-t*4))
        x=.62*r*np.sin(a)
        y=r*np.cos(a)
        q=p+(t*h)[...,None]*(FRONT*.826+f*.616)+y[...,None]*f+x[...,None]*axis
        c=hue('58453a','b4a57c',.19+.57*t+.111*np.sin(3*a+b))
        s.mesh('Accretion',q,c,ROCK,loop=True)
        if s.far:continue
        for k in range(3):
            yi=int(rng.integers(-3,4))
            xi=(ai+k-1)%P.shape[1]
            co=rng.dirichlet((1.,1.,1.))
            grain=co[0]*P[yi,xi]+co[1]*P[yi,(xi+1)%P.shape[1]]+co[2]*P[yi+1,xi]
            r0=rng.uniform(.059,.243)
            s.stone('Crumb',grain,(r0,r0*rng.uniform(.53,1.32),r0*.899),'5e4a3a','ab936e',
                 seed=b+k,k=7,lev=4,dip=.391)
        if j%4 or cos(b)<.019:continue
        q0=P[3,ai]+.19*f
        q1=P[4,ai]-.129*f
        q2=q1-f*rng.uniform(.093,.437)+axis*.169+FRONT*.476
        s.stroke('Broken tooth',[q0,q1,q2],[.182,.104,.009],'86725a',ROCK,6,2,axis=axis)
    s.group='42 Sheared shaft'
    core=[(.063,6.146,-.198,3.467,1.457),(.238,7.373,-.011,3.972,1.808),
          (.0,9.463,.111,3.828,1.65),(-.187,10.731,.149,3.791,1.53),
          (-.316,10.928,.35,3.802,1.71),(-.467,11.321,.466,3.879,1.615),
          (-.431,13.987,.211,3.469,1.446),(-.706,16.462,.123,3.721,1.384),
          (-.811,17.021,.113,3.351,1.247)]
    pillar(s,'Fault scarp',core,.367,'534739','b5a186',s.n(19,12),True,.043,.041)
    for j in range(13):
        a=j*2.3996
        path=np.array(core[j%3:len(core)-j%2])
        if s.far and j%2:continue
        path[:,0]+=path[:,3]*sin(a)
        path[:,1]-=.138+.157*cos(j*.735)
        path[:,2]+=path[:,4]*cos(a)
        path[:,3]*=.113+.078*cos(1.732*j)**2
        path[:,4]*=.27+.174*sin(.396*j)**2
        pillar(s,'Fissure',path,.345+j,'514638','988d6f',s.n(7,5),grain=.113)
    s.group='43 Strata ledges'
    for j in range(65):
        if s.far and j%3:continue
        rng=np.random.default_rng(3837+j)
        x=rng.uniform(-3.967,3.422)
        y=rng.uniform(6.671,16.518)
        depth=1.497-.787*(abs((x+.38)/4.))**3
        p=point(x,y,-depth)
        size=rng.uniform(.224,.789)
        tilt=rot_x(rng.uniform(.077,.36))@rot_z(.128*cos(j*1.618))
        s.flake('Laminated shelf',p,tilt,1.25*size,.717*size,.258*size,'574335','968469',ROCK,j)
        if s.far:continue
        for k in range(3):
            s.flake('Eroded folia',p+.113*UP*k+.127*RIGHT*(k-1),tilt,1.237*size,.563*size,.097*size,
                '67503d','a18e74',ROCK,j+k*.112)
    for j in range(s.n(34,9)):
        rng=np.random.default_rng(1442+j)
        half=1 if j%2 else -1
        y0=rng.uniform(.65,5.613)
        p=point(half*rng.uniform(2.636,3.818),y0,-1.543)
        w0=rng.uniform(.288,.686)
        s.stone('Exposed strata',p,(w0,.811*w0,.84*w0),'59463a','9b8c61',seed=j*.855,k=s.n(9,5),lev=s.n(5,4),dip=.39*half)
    s.group='44 Needle perches'
    for j,row in enumerate([(-2.79,2.31,-1.713,.932),(.74,.78,-1.983,.558),(2.672,3.81,-1.974,.832),
               (-1.476,6.107,-1.788,1.242),(2.52,7.191,-1.418,.606),(-3.09,8.163,-1.373,.91),
               (.507,9.443,-1.112,.637),(-2.081,10.869,-1.05,.881),(2.46,11.833,-.959,1.169),
               (-.768,13.127,-1.282,1.292),(-3.29,14.191,-.793,.776),(1.961,15.644,-1.287,.768),
               (-2.13,15.882,-.968,1.365)]):
        p=np.array(row[:3])
        spike(s,p,row[-1],j+1.,unit(v(.237*sin(j*3.91),.241*sin(j*1.96),-1.)))
    s.group='45 Entrance shale'
    for j in range(54):
        if s.far and j%3:continue
        a=j*2.3999
        p=v(3.14*sin(a),.066,1.829*cos(a))
        r=.317+.427*cos(j*1.63)**2
        s.stone('Fragment',p,(r*1.29,.617*r,r),'3f322b','827754',seed=j,k=s.n(9,6),lev=s.n(5,4))
        if s.far:continue
        for k in range(3):
            r2=r*(.19+.29*sin(.957*j+k)**2)
            p0=p+arm(a+.173*k)*r*1.211
            s.flake('Gravel',p0,rot_y(a)@rot_x(.186+.417*sin(k*1.011+j)),r2,r2*.719,r2*.449,'513e32','968772',ROCK,j+2*k)
