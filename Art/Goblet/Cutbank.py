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
    bed=.863*y+.201*x+.084*u+.093*np.sin(1.16*x)
    joint=np.sin(6.28*bed+.188*d)
    rift=soft(.39,.874,joint)*(.25+.75*soft(-.4,.67,d))
    p+=point((.087*d+.055*rift)*s,(.083*d+.037*rift)*c,.149*d+.079*rift)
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
    s.group='41 Burrow mouth'
    a=np.linspace(.0,TAU,s.n(157,53),endpoint=False)[None]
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
    # Differential weathering opens the existing bedding, with the
    # inside of the rock smoother than the fresh chipped reveal. The
    # aperture still follows the same passable cross section.
    strata=.863*y+.201*x+.084*h+.093*np.sin(x*1.16)
    former=np.sin(6.3*strata+.132*f)
    quartz=soft(.18,.973,np.sin(9.62*strata+.18*f))
    stain=soft(-.51,.81,field(x,h+y*1.07,.678))
    wash=.128+.52*shadow+.091*f+.053*np.sin(8*a+3*z)+.066*former+.148*quartz
    c=hue('342f30','b58c64',wash)
    c=hue(c,'606e61',stain*.427)
    c=hue(c,'343136',soft(.62,.997,-former)*.346)
    s.mesh('Wind-hollowed passage',P,c,ROCK,loop=True,closed=True,weight=-4.25)
    s.group='41b Weathered reveal'
    def apron(theta,span,width,section):
        # A set of partial layers keys into the mouth itself. Each is
        # anchored to the same base mesh on its two long sides and ends.
        nodes=P.shape[1]
        sweep=np.linspace(0.,1.,s.n(21,10))[None]
        b=theta+span*(sweep-.5)
        along=b*nodes/TAU
        i=np.floor(along).astype(int)
        t=np.array([0,.154,.31,.42,.67,.794,.862,1] if not s.far else [0,.31,.67,.82,1])[:,None]
        slices=[-5,-4,-3,-2,-1,0,1,2,3] if not s.far else [-3,-2,-1,0,1,2]
        layer=t*(len(slices)-1)
        k=np.minimum(len(slices)-2,np.floor(layer).astype(int))
        def skin(order):
            rows=np.asarray(slices)[k+order]
            return mix(P[rows,i%nodes],P[rows,(i+1)%nodes],(along-i)[...,None])
        ground=mix(skin(0),skin(1),(layer-k)[...,None])
        # Intersect the existing face at the two returns, so the fragment
        # can carry a dark overhang with no gap beneath it.
        cut=soft(.0,.16,sweep)*soft(1.,.786,sweep)
        scallop=soft(.221,.89,np.cos(21*b+section))
        weather=.916+.139*np.sin(9.861*b+section)+.084*np.sin(38.1*b+1.19*t)
        projection=width*cut*weather*(.47+.58*np.sin(t*pi).clip(0.)**.71)*(1-.34*scallop)
        overlap=.173*soft(.68,1.,t)+.196*soft(.28,0,t)+.159*(1-cut)
        step=np.interp(t,[0,.32,.447,.65,.796,.86,1],[.017,.186,.087,.168,.127,-.061,-.023])
        x=(step*.628+.017)*cut
        surface=ground+point(np.sin(b)*x,np.cos(b)*x+.17*projection,overlap-projection)
        groove=soft(.39,.71,t)*soft(.831,.773,t)
        tone=.41+.176*np.sin(11.7*b+section)+.13*np.cos(t*16.81)+.211*(1-t)-.14*groove
        c=hue('432f29','ba976d',tone)
        c=hue(c,'b3a884',.427*soft(.1,.32,t)*soft(.403,.32,t))
        s.mesh('Undercut mineral lip',surface,c,ROCK,weight=-4.25)
    for j,(a0,span,w0) in enumerate([(-2.63,.58,.158),(-1.906,.773,.319),(-1.14,.717,.168),
                 (-.627,.413,.327),(-.171,.596,.182),(.423,.471,.347),(.893,.485,.213),
                 (1.66,.709,.271),(2.13,.363,.169),(2.762,.912,.135)]):
        apron(a0,span,w0,j)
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
    s.group='43 Folded scarp'
    # One contiguous bed with its own subdued undercut. The tails taper
    # into the parent column. Short laminated ridges are part of its face.
    def bed(p,width,thickness,offset,seed):
        u=np.linspace(-1.,1.,s.n(25,11))[None]
        v=np.array([-1.,-.71,-.55,-.258,-.083,.07,.186,.329,.54,.781,1.])[:,None]
        out=np.array([-.27,.31,.69,.813,.743,.873,1.,.906,.727,.35,-.23])[:,None]
        if s.far:
            v=v[[0,2,3,6,8,10]]
            out=out[[0,2,3,6,8,10]]
        weather=soft(.56,1.,abs(u-.03*np.sin(u*3.716+seed)))
        chop=soft(-.27,.913,np.cos(11.4*u+seed+.583*v))*.124
        line=.912+.067*np.sin(5.67*u+seed)-chop+.053*np.cos(u*23.-.419*v+seed)
        x=width*(u+.068*v+.035*np.sin(3.87*v+2.661*u+seed))
        y=thickness*(v*(1.-.67*weather)+.125*np.sin(4.52*u+seed)+.036*np.sin(u*15.+v))
        z=offset*(.53*weather+.15-.68*out*(1.-weather)*line)
        p=p+point(x,y-.22*x,z+.053*np.cos(4.*u+v+seed))
        light=.276+.353*soft(-.231,.487,v)+.148*np.cos(18.69*u+seed)-.34*chop
        light+=.137*np.cos(14.*v)+.084*soft(.37,.56,np.sin(5.438*u+.2*v))
        c=hue('44352e','b49373',light)
        s.mesh('Discontinuous bed',p,c,ROCK,weight=-4.25)
    for j,(x,y,width,thickness,depth) in enumerate([
            (-1.831,8.32,1.24,.567,.446),(.317,8.816,1.264,.351,.483),(1.226,9.713,.883,.386,.326),
            (-1.29,11.261,1.98,.495,.393),(.848,11.086,1.14,.684,.659),(-.47,14.17,1.347,.514,.517)]):
        bed(v(x,y,-1.6+.496*(abs((x+.261)/4.))**2+.167*sin(j*4.718)),width,thickness,depth,j*1.541)
    for j,angle in enumerate([-2.116,-1.57,-1.324,-.796,-.413,.743,1.204,1.59,2.271]):
        k=round(P.shape[1]*angle/TAU)%P.shape[1]
        origin=P[-6 if not s.far else -3,k]
        width=.548+.312*cos(j*2.37)**2
        bed(origin+v(.0,.112*sin(1.931*j),.046),width,.173+.138*cos(1.67*j)**2,.297+.29*sin(j*3.79)**2,1.61*j)
    s.group='44 Needle perches'
    for j,row in enumerate([(-2.721,6.34,-1.427,.622),(1.437,7.992,-1.331,.448),
               (-1.476,10.61,-1.34,.742),(2.32,12.927,-1.117,.866),
               (-3.01,13.861,-.849,.41),(-1.39,15.111,-1.024,.607)]):
        p=np.array(row[:3])
        spike(s,p,row[-1],j+1.,unit(v(.237*sin(j*3.91),.241*sin(j*1.96),-1.)))
    s.group='45 Entrance shale'
    for j in range(35):
        if s.far and j%3:continue
        a=j*2.3999
        p=v(3.37*sin(a),-.017,1.787*cos(a))
        r=.241+.436*cos(j*1.63)**2
        s.flake('Slumped slate',p,rot_y(a+.31)@rot_x(.276*cos(j*1.461)),r*1.43,r*.94,r*.447,
            '412f2b','857860',ROCK,j*.21)
