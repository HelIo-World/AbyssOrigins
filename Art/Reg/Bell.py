"""Tilted shell, pressed hat band, chipped plate, curved horns and inset lens."""
from Bench import *
# Azimuth of an ellipse in XZ. Front is zero. The belt edge bends
# around the oculus first and then descends towards the nape.
edge=spline([(-pi,280.3),(-2.55,275.),(-2.,268.),(-1.59,256.6),
 (-1.23,243.),(-.98,234.),(-.748,223.),(-.53,213.),
 (-.318,194.),(-.135,165.),(-.018,156.8),(.105,159.),
 (.283,170.),(.494,185.7),(.678,199.2),(.856,214.),
 (1.088,229.2),(1.264,240.5),(1.486,249.),(1.84,260.),
 (2.222,269.4),(2.676,276.42),(pi,280.3)],16)
def brim(a):
    return np.interp(a,edge[:,0],edge[:,1])
def width(a):return 43.+4.71*np.cos(a)+2.35*np.cos(2.*a)
def dent(a,y):
    # Work in unwrapped millimetres. The same signed distance carves a shallow
    # depression through both sides of the metal joint. The longest two splits
    # run up into the crown. No embossed dots are part of this shell.
    x=(a-.794)*212.
    yy=y-(brim(.794)-width(.794))-.57*x
    u=x+.39*yy
    ang=np.arctan2(yy,u)
    # Irregular perimeter, including three short downward-breaking nicks.
    ripple=.062*np.sin(7.*ang+.23)+.071*np.sin(9.*ang+.16)+.041*np.cos(3.*ang)
    radius=np.hypot(u/36.5,yy/15.04)
    field=(radius-1.-ripple)*12.
    for x0,x1,span,dy in ((-17.,-27.,24.,-1.),(-5.61,-16.4,37.,-1.),(11.,4.2,27.2,-1.),
                           (-12.,-10.,16.1,1.),(6.,7.,15.8,1.),(23.,21.,11.5,1.)):
        t=dy*yy/span
        blade=np.maximum(abs(u-mix(x0,x1,clamp(t)))-3.05+2.86*t,np.maximum(t-1.,-t+.134)*12.)
        field=np.minimum(field,blade)
    w=soft(1.32,-1.08,field)
    return -w*(3.12+.51*soft(.94,.0,radius)),field
def radius(y):
    return np.sqrt(clamp(1.-((y-209.)/196.)**2))
def shellpoint(a,y,d=0.):
    r=radius(y)
    depression,_=dent(a,y)
    X=(215.46*r+d+depression)*np.sin(a)
    Z=-6.+(220.64*r+d+depression)*np.cos(a)
    return parallel(X,y,Z)
def pan():
    # Dense local rings capture the damage and the sharp brake in the band.
    a=np.unique(np.r_[np.linspace(-pi,pi,149,endpoint=False),np.linspace(.55,.998,84)])[None,:]
    edgeY=brim(a);H=width(a);key=edgeY-H
    m=np.r_[np.linspace(.003,.672,16),np.linspace(.69,.984,25),.995,1.]
    Y=209.-196.*np.cos(m[:,None]*np.arccos((209.-key)/196.))
    # Rolled shoulders of the seam approach one another across a taut dark trough.
    cut=np.array([(.55,-.46,.95),(1.06,-1.1,.74),(1.33,-1.95,.54),(1.53,-2.44,.44),
                  (2.04,-2.44,.45),(2.21,-1.64,.66),(2.5,2.12,.87),(2.84,4.65,1.02),
                  (3.3,5.8,1.18),(4.06,6.53,1.16),(5.03,6.97,1.066)])
    face=np.linspace(.0,1.,18)[:,None]
    tail=np.array([(-5.38,7.14,1.02),(-3.3,7.,1.061),(-1.9,6.4,1.134),(-.74,5.15,.976),(.06,3.,.836),
                  (.3,.8,.745),(.0,-5.,.613),(-.7,-16.4,.48),(-2.,-21.5,.38),
                  (-4.,-22.63,.42),(-10.,-22.,.57),(-26.,-22.,.46)])
    h=np.concatenate((Y,key+cut[:,:1],mix(key+6.6,edgeY-7.21,face),edgeY+tail[:,:1]))
    push=np.r_[np.zeros(len(m)),cut[:,1],7.16+.25*np.sin(pi*face[:,0]),tail[:,1]][:,None]
    pos=shellpoint(a,h,push)
    level=np.r_[np.ones(len(m)),cut[:,2],1.043-.03*face[:,0],tail[:,2]][:,None]
    blend=soft(key,key+12.,h)
    base=stops('303645','373e50',blend)
    # The rolled rim catches a thin band of sky over a dense folded return.
    low=soft(9.4,2.22,edgeY-h)*soft(-.74,1.28,edgeY-h)
    shoulder=soft(.953,3.39,h-key)*soft(8.2,4.,h-key)
    base+=low[...,None]*np.array([4.,5.,8.])+shoulder[...,None]*np.array([8.,8.,7.])
    c=base*level[...,None]
    c*=1.+.035*np.cos(a*4.+h*.017)[...,None]
    # Dark drawn cut edges are confined to the actual change in depth.
    depression,dist=dent(a,h)
    dark=soft(1.62,-.82,dist)[...,None]
    silver=soft(-.753,-2.4,dist)[...,None]
    rubbed=stops('747782','626972',soft(-5.,16.,h-key))*(.993+.057*np.sin(a*64.+h*.184))[...,None]
    c=mix(mix(c,col('171a29'),dark),rubbed,silver)
    o=grid('Deep shell and pressed band',pos,c,34,.906,HAT,loop=True)
    normal=normalise(o)
    normal[:len(a[0])]=[0,-1,0];o['n']=normal
    # Retain panel stations at all ranges. The colour break follows the recess.
    o['keep']=True
    keyangles=[-1.30,-.161,1.181,2.633]
    for j,t in enumerate(keyangles):
        y0=brim(t)-width(t)+5.23
        ys=np.linspace(y0,brim(t)-3.7,17)
        aa=t-.013*np.linspace(0.,1.,17)
        poly=shellpoint(aa,ys,7.42)
        stroke('Pressed strip joint %d'%j,poly,'1b1c2a',HAT,.861,k=1)
        stroke('Scarf joint • lip %d'%j,shellpoint(aa+.0084,ys,7.47),'4b5462',HAT,.525,k=1,kind=34)
        if j in (0,2,3):
            y0=brim(t)-width(t)-1.1
            y1=brim(t-.06)-width(t-.06)-96.
            ys=np.linspace(y0,y1,26)
            aa=t-(.17 if j!=2 else .364)*np.linspace(0.,1.,26)**1.426
            poly=shellpoint(aa,ys,.22)
            r=.865-.615*np.linspace(0.,1.,26)
            stroke('Rising panel seam %d'%j,np.column_stack([poly,r]),'242633',HAT,k=1)
    # Narrow rolled band at the rear, following the actual head shape.
    al=np.r_[np.linspace(1.82,pi,47),np.linspace(-pi,-1.768,47)[1:]]
    path=shellpoint(al,brim(al)-width(al)+9.7,7.22)
    stroke('Return edge',np.column_stack([path,.26+.293*np.sin(np.linspace(0,pi,len(path)))]),
           '4f5662',HAT,k=1,kind=34)
def horns():
    def paint(c,p,a,v):
        ridge=soft(.46,.65,np.cos(a+.53))*.093-.102*soft(.12,-.27,np.cos(a+.53))
        plane=.981+ridge-.145*soft(.334,.045,v)+.036*np.cos(4.*a)
        return c*plane[...,None]
    # The broken horn has a broad truncated end that still turns inwards.
    long=[(-155.,146.,29.,21.,28.),(-173.,139.,41.,29.,33.),(-197.,131.,50.,29.,32.),
          (-219.,112.,53.,25.,29.),(-229.,87.,55.,22.,25.),(-228.,63.,56.,20.,23.),
          (-219.,38.,57.,17.,21.),(-211.,27.,56.,16.,20.),(-201.,20.,55.,16.4,20.)]
    # Work with the end ring in its tangent basis so the break reads as a cap.
    o=sweep('Raised horn • broken',long,'323849',34,.929,HAT,seg=24,k=4,power=.743,paint=paint)
    h,w,*_=o['layout']
    rows=o['p'].reshape(h,w,3)
    ramp=soft(.0,1.,np.linspace(0.,1.,9))[:,None]**1.8
    fang=clamp((rows[-9:,:,1].mean(1)[:,None]-rows[-9:,:,1])/10.8)
    rows[-9:,:,1]-=11.31*ramp*fang**2.24
    rows[-9:,:,0]+=8.85*ramp*(1.-fang)-1.75*ramp*fang
    ring=rows[-1].copy()
    h0=ring.mean(0)
    ends=h0+((ring-h0)[None,:,:])*np.array([1.,.91,.78,.06])[:,None,None]
    nub=unit(np.array(long[-1][:3])-np.array(long[-2][:3]))
    ends[1:]+=nub*np.array([1.54,1.88,1.91])[:,None,None]
    # Last section is convex but flat across the central cut.
    grid('Raised horn • cut',ends,'464b5a',34,.57,HAT,loop=True)
    short=[(156.,160.,12.,17.,21.),(181.,157.,18.,27.,32.),(204.,150.,24.,29.,30.),
           (227.,137.,31.,24.,25.),(245.,120.,38.,17.,20.),(257.,101.,42.,9.,12.),
           (264.,85.7,44.,3.37,4.8),(265.,81.3,45.,.31,.26)]
    sweep('Waning horn • L',short,'303546',34,.912,HAT,seg=24,k=4,power=.73,paint=paint)
def lens():
    n=mark()
    # The boss is a barrel sitting in a saddle, with an actual recessed well.
    sections=[(66.,14.),(72.,13.8),(76.,14.9),(77.,18.3),(80.,23.5),(84.,25.3),
              (87.8,26.45),(89.7,26.1),(91.1,24.4),(92.,22.1),(92.,17.1),
              (91.75,-4.7),(90.91,-13.6),(89.5,-24.9),(84.,-51.7),(70.,-56.3)]
    radial('Oculus • barrel',sections,TRIM,34,.943,GLASS,seg=86)
    # Decorative facing, proud, rolled at the lip. Double bevel isolates
    # the violet glass from the blue steel. The near edge is genuinely behind it.
    ring=[(54.3,13.),(54.7,24.4),(55.15,29.4),(56.,31.1),(57.6,32.9),
          (58.46,33.74),(59.22,33.98),(60.84,33.76),(70.,33.66),(73.46,33.44),
          (74.7,33.29),(75.61,32.79),(76.59,32.77),(77.74,32.89),(78.2,32.66),(79.69,31.8),
          (80.81,29.72),(81.43,26.19),(81.,23.),(77.,16.46),(73.,11.3)]
    def bezel(c,p,a,r):
        # One contiguous facing across the machined groove. Coplanar strips
        # become a dashed halo in a three-quarter portrait at gameplay scale.
        x=r[:,:1]
        gain=.981+.446*np.exp(-((x-58.94)/1.11)**2)-.348*np.exp(-((x-76.16)/1.14)**2)
        gain+=.072*soft(76.42,78.84,x)
        return c*gain[...,None]+p*.0
    radial('Oculus • face ring',ring,'363d4e',34,.874,GLASS,seg=86,paint=bezel)
    radial('Oculus • inner lip',[(52.8,12.1),(53.5,19.3),(54.4,23.5),(55.,24.8),(55.4,18.2)],
           '191724',34,.463,GLASS,seg=84)
    radial('Oculus • cast groove',[(80.6,26.82),(82.4,25.54),(83.3,25.77),(84.3,25.21)],
           '1d1e2e',34,.49,GLASS,seg=84)
    radial('Oculus • iris bezel',[(52.46,16.38),(52.53,19.74),(53.44,21.47),(54.31,21.7),(54.92,16.21)],
           '535466',34,.142,GLASS,seg=84)
    z=np.linspace(.04,54.35,25)
    # Dish centre 23 mm behind the metal rim. Painting is a Blender fallback.
    sheet=radial('Oculus • violet glass',np.c_[z,10.6+8.622*(z/54.35)**2], '633f72',33,0.,GLASS,seg=76)
    q=sheet['p'][:,:2]/53.45
    x,y=q.T
    lens=stops('45234d','bc7cbb',soft(-.88,.72,y))
    lens+=np.array([67,82,97])*soft(.43,.887,y-.26*x)[:,None]
    d=np.hypot(x-.062,y-.151)
    tint=mix(lens,stops('21162d','5e3d52',soft(-.47,.866,y)),soft(.693,.651,d)[:,None])
    tint+=np.array([60,77,101])*soft(.39,.9,y-.271*x)[:,None]
    xx=.95*x+.312*y;yy=-.312*x+.95*y
    illum=np.maximum(soft(.225,.182,np.hypot(xx+.432,yy+.409)),soft(.121,.075,np.hypot(xx+.286,yy+.048)))
    sheet['uv']=q
    sheet['c']=mix(tint,col('faf9ff'),illum[:,None])
    # A tiny retaining bridge mates the ring to the lower brim.
    piece=mark()
    radial('Oculus • return bridge',[(.08,12.1,.17),(11.,12.1,13.8),(13.,11.6,15.77),
            (13.9,10.1,16.87),(14.4,2.8,17.1),(14.,-10.,16.8),(11.,-25.,15.)],
            '3b4252',34,.55,GLASS,exponent=.336,seg=32)
    place(piece,[80.,16.,10.5],rotZ(.277)@rotY(.233))
    axisZ=unit([-.527,-.39,.801])
    axisX=unit(np.cross([0,1.,0],axisZ))
    plate=np.column_stack([axisX,np.cross(axisZ,axisX),axisZ])
    place(n,[-105.3,122.64,155.7],plate@np.diag([.97,.97,1.]))
def make():
    start=mark();pan();horns();lens()
    for o in items(start):
        if o['kind']==34:o['uv'][:,1]-=4.
    at(start,'Head')
