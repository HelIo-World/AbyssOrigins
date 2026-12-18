"""Patterned helmet shell, two real rims, harness, and lamp with inset eye."""
from Kit import *
from FormStudy import shell
HELM='c9ae72'
VISOR='d9bf82'
SHADOW='a38b58'
STITCH='7f6246'
TAPE='40322e'
EDGE='362a28'
ROWS=[(-187,.29,.3),(-185.3,24,31),(-176.5,55,71),(-156,91,118.7),(-132,121,149.2),
 (-95,143,178.4),(-60,155.8,191.2),(-23,162.4,195.4),(-12,163.,196.),(-8,163.3,196.)]
PROFILE=spline(ROWS,6)
def radii(d):
    return (np.interp(d,PROFILE[:,0],PROFILE[:,1]),np.interp(d,PROFILE[:,0],PROFILE[:,2]))
def cylinder(h,a,r=0.):
    x,z=radii(h)
    return shell((x+r)*np.sin(a),h,(z+r)*np.cos(a))
def swept_ring(name,h,rx,rz,offset,c,g,wt=.65,k=12,n=80):
    t=np.arange(n)*2*pi/n
    path=shell(rx*np.sin(t),h,rz*np.cos(t))
    wire(name,np.column_stack([path,np.full(n,wt)]),c,group=g,kind=k,k=1,seg=6,closed=True)
def surface(name,rows,c,g,kind=14,k=2,n=72,ink=.74,paint=None,close=False):
    h,x,z=spline(rows,k,closed=close).T
    az=np.linspace(0.,2*pi,n,endpoint=False)[None,:]
    p=shell(x[:,None]*np.sin(az),h[:,None],z[:,None]*np.cos(az))
    if paint is not None:c=paint(col(c),h[:,None],az)
    return grid(name,p,c,kind,ink,g,loop=True,closed=close)
def dome():
    def felt(c,h,t):
        base=.939+.021*np.cos(t*6.)+.017*np.sin(3.*t)*soft(-179.,-106.,h)
        # Softer felt between the raised radial seams. Short pressure waves
        # only appear where the fastening meets the headband.
        base+=.039*soft(.09,.58,np.abs(np.sin(t*3.)))
        base-=.046*gap(h,-31.+7.*np.sin(5.*t),17.)*gap(np.cos(t),.58,.61)
        return color(c,base+.047*soft(-82.,-161.,h))
    surface('Felt crown • six gores',ROWS,HELM,CROWN,k=4,n=84,paint=felt)
    # Subtle piping runs to the bracket, without scoring the lamp glass.
    for j in range(6):
        t=j*pi/3
        h,x,z=PROFILE[2:].T
        p=shell((x+.31)*sin(t),h,(z+.31)*cos(t))
        contour('Pressed radial joint',np.column_stack((p,.27+.39*soft(-184,-162,h))),STITCH,CROWN,4,5,k=1)
        p=shell((x+.39)*sin(t+.012),h,(z+.39)*cos(t+.012))
        contour('Rolled joint edge',np.column_stack((p,.11+.326*soft(-177,-136,h))),'f0cf88',CROWN,14,5,k=1)
    # Turned lip from the exterior into the recessed sweat band.
    rows=[(-11.6,157,187),(-12.,163.1,197.2),(-9.5,168.6,202.4),(-5.,174.7,208.5),(1.8,179.,213.55),
          (8.,179.2,214.23),(12.75,177.3,212.88),(15.5,172.5,207.7),(15.8,155.,183.2),(12.1,148.6,176.),
          (6.8,147.,173.1),(-29.,145.,170.)]
    def brim(c,h,t):
        under=soft(8.,16.,h)
        return mix(c,col('b19760'),under[...,None])*(.975+.025*np.cos(t*2.))[...,None]
    surface('Turned edge • welt',rows,VISOR,CROWN,k=2,n=88,paint=brim)
    swept_ring('Crown and brim join',-11.3,164.8,199.8,0,'76583c',CROWN,.84,4)
    swept_ring('Turned lip',11.,178.75,213.76,0,'f2d496',CROWN,.79,14)
    swept_ring('Inset sweatband',15.45,155.,182.98,0,'6d5235',CROWN,.86,4)
    for j in range(70):
        t=j*2*pi/70.
        q=np.linspace(t,t+.041,3)
        p=shell(161.1*np.sin(q),16.65,192.5*np.cos(q))
        contour('Fine • visor stitch',np.column_stack((p,[.54,.69,.55])),STITCH,CROWN,4,5,k=1)
    # Small hidden top cap, inset seam and two perforations.
    p=shell(0,-187.,0)
    egg('Seam keeper',p,(5.2,1.8,5.2),'c1a06a',14,.63,CROWN,seg=17,steps=6,pitch=.49)

def leather():
    # A forehead lamp attached to the two side retainers. In both the
    # standing and turn sheets the rear dome is uninterrupted above the rim.
    # Offset the rounded ends in angle, not in front projection.
    span=1.207
    hs=np.array([-79.66,-79.48,-78.68,-77.,-73.4,-67.5,-61.,-56.3,-53.72,-52.22,-51.36,-51.32])[:,None]
    ring_z=np.array([.2,2.63,4.7,5.77,6.21,6.34,6.29,5.91,5.44,4.11,2.64,.12])[:,None]
    r=abs((hs+65.43)/14.34)
    end=span-.047*r**2-.022*r**6
    u=np.linspace(-1.,1.,69)[None,:]
    t=end*u
    slip=gap(abs(t),.91,.058)*1.06
    p=cylinder(hs,t,ring_z-slip)
    q=cylinder(hs,t,-2.1)
    col0=color('493730',(.805+.207*soft(-79,-73,hs)*soft(-52,-57,hs))*(1.-.058*np.cos(5.*t)))
    grid('Lamp harness • lined',p,col0,4,.78,CROWN)
    for it in (0,-1):
        grid('Pressed end',np.stack((p[:,it],q[:,it])),'302220',4,.56,CROWN)
        contour('Harness tip',np.column_stack((p[:,it],np.full(len(hs),.76))),'876848',CROWN,4,6,k=1)
    for row in (3,8):
        contour('Harness folded edge',np.column_stack((p[row]*[1.001,1.,1.001],np.full(len(u[0]),.739))),
            '826247',CROWN,4,5,k=1)
    for s in (-1,1):
        for angle,width,clasp in ((.296,.097,False),(.944,.068,True)):
            h=np.array([-82.24,-80.,-76.,-56.,-52.,-49.1])[:,None]
            t=np.linspace(angle-width,angle+width,9)[None,:]*s
            a=abs((t-s*angle)/width)
            offset=7.9+1.6*soft(1.,.42,a)+1.22*soft(-79.,-74.,h)*soft(-53.,-57.,h)
            p=cylinder(h,t,offset);q=cylinder(h,t,-1.4)
            color0=color('574437',.89+.11*soft(8.,10.14,offset))
            grid('Leather slide',p,color0,4,.52,CROWN,flip=s<0)
            for r,surface in ((p[:,0],q[:,0]),(q[:,-1],p[:,-1]),(q[0],p[0]),(p[-1],q[-1])):
                grid('Slide bevel',np.stack((r,surface)),'32231d',4,.28,CROWN)
            if not clasp:
                n=cylinder(-65,angle*s,10.81)
                bead('Harness rivet seat',n,3.16,'3d302a',CROWN,4,.22)
                n=cylinder(-65,angle*s,11.88)
                bead('Harness rivet',n,2.46,'b29968',CROWN,6,.24)
            else:
                # Open keeper wraps the band at its end. Brass is only
                # exposed along the turned edges and the short outer tongue.
                path=spline([(-81,-.041),(-81,-.018),(-81,.034),(-79,.055),(-72,.057),
                 (-57,.057),(-51.1,.04),(-50.,.01),(-50.,-.042),(-53.,-.053),(-58,-.054),(-77.,-.054)],2,True)
                h,t=path.T
                p=cylinder(h,s*(t+angle),10.71)
                ring('Harness side keeper',np.column_stack((p,np.full(len(h),1.21))),'9b8261',CROWN,6,6)
                contour('Harness clamp',[(shellpoint[0],shellpoint[1],shellpoint[2],1.36) for shellpoint in
                   cylinder(-65.9,s*np.array([.94,.989,1.02,1.048]),np.array([11.12,12.18,9.26,5.84]))],'998062',CROWN,6,7,k=2)
                n=cylinder(-65.93,1.115*s,6.02)
                bead('End punch',n,2.1,'281c17',CROWN,4,.12)
        for row in (3,8):
            # Stitches follow the raised edge, not the hat below.
            for j in range(10):
                t=s*(.418+.0485*j+np.array([0.,.016,.027]))
                p=cylinder(hs[row,0],t,6.02)
                contour('Fine • harness stitching',np.column_stack((p,[.21,.46,.29])),'987854',CROWN,4,4,k=1)
def lamp():
    # Small cylinder normal to the harness (front faces -Z after export).
    def optic(z,r,a):
        # flip sine so the outward cap faces +Z
        return shell(r*np.cos(a),-65-r*np.sin(a),z)
    def turn(name,knots,c,kind=6,k=2,ink=.66,cols=42,fx=None):
        z,r=spline(knots,k).T
        a=np.arange(cols)[None,:]*2*pi/cols
        p=optic(z[:,None],r[:,None],a)
        if fx:c=fx(col(c),z[:,None],r[:,None],a)
        return grid(name,p,c,kind,ink,LAMP,loop=True,flip=True)
    turn('Lamp • tapered socket',[(172,25),(186,30.57),(194,31.5),(204.,31.4),(206.,30.),(206.7,27.)],EDGE,4)
    turn('Bezel • proud lip',[(203.,27.2),(205.,29.8),(207.8,30.4),(211.,30.),(215.1,28.94),(216.4,24.7),(215.7,23.66),(207.7,21.)],'55473a',6)
    turn('Polished outer bevel',[(213.8,29.4),(215.19,28.95),(215.77,27.4)],'90744b',6,k=1,ink=.21)
    turn('Stepped socket lip',[(214.9,23.47),(215.46,23.28),(216.3,23.91)],'282125',4,k=1,ink=.13)
    turn('Black gasket',[(207.35,22.8),(209.,23.65),(210.,23.4),(210.25,21.6),(206.,20.5)],'302525',4,k=1)
    turn('Optical rim',[(208.,20.1),(209.6,20.6),(209.9,21.57),(209.,22.3)],'b2a389',6,k=1,ink=.21)
    def lens(c,z,r,a):
        d=.5-.5*np.sin(a)*(r/21.)
        core=soft(.26,.95,d)
        chroma=mix([24,33,37],[83,128,136],core[...,None])
        edge=gap(r,17.12,1.9)
        chroma+=edge[...,None]*(.27+.73*core[...,None])*[54.,66.,48.]
        chroma+=gap(r,7.8,5.1)[...,None]*[4.,8.,13.]
        rim=soft(17.,20.77,r)
        return chroma+rim[...,None]*[36,38,35]
    turn('Lamp • inset vitreous',[(208.,21.3),(209.4,19.3),(209.94,17.),(210.34,15.25),(210.45,13.),(211.,8.),(211.3,2.7),(211.4,.05)],'324651',13,k=2,ink=.12,fx=lens)
    for x,y,rx,ry in [(-9.55,-8.,7.2,4.16),(8.6,9.9,2.22,1.55)]:
        c=shell(x,-65.+y,211.1)
        egg('Lamp • reflected sky',c,(rx,ry,.71),'d7f7fb' if x<0 else 'b7d7da',11,.0,LAMP,seg=16,steps=5,tilt=-.43,pitch=.49)
    # Short bracket ears straddle the lamp. Each has a dark gasket under
    # the latch and a polished turned pin that reads from a slight angle.
    for s in (-1,1):
        for x,z,y,c,part in ((31.2,188.,-65.,'33261f',4),(31.8,194.4,-65.,'534033',4)):
            p=shell(x*s,y,z)
            egg('Lamp side yoke',p,(7.1,17.48,5.94),c,part,.5,LAMP,seg=12,steps=8,power=.49,pitch=.49)
        bead('Bail pivot ring',shell(s*32.,-65.,200.44),(4.81,4.73,2.17),'967951',LAMP,6,.32,12,7,pitch=.49)
        bead('Bail pivot pin',shell(s*32.,-65.,202.01),(2.72,2.67,1.76),'554631',LAMP,6,.26,11,6,pitch=.49)
        path=np.asarray([shell(s*32.+u,-65.+.79*u,203.69) for u in [-1.76,-.13,1.81]])
        contour('Fine • pivot slot',np.column_stack((path,[.17,.48,.17])),'211a16',LAMP,4,4,k=1)
        # Reflected crescent set into the inner optical ring.
        a=np.linspace(3.88,5.65,14)
        p=optic(210.04,17.47,a)
        if s<0: contour('Fine • cool edge under glass',np.column_stack((p,.059+.61*np.sin(np.linspace(0.,pi,len(a))))),
               '9dbcb3',LAMP,11,5,k=1)
    # Low rounded rectangular frame over the lantern.
    ctr=[(-22.8,39.,135.,4.45,5.31),(-23.75,17.2,126.,4.47,5.41),(-22.2,6.4,119.,4.4,5.4),(-18.3,4.6,117.,4.4,5.4),
        (0.,4.6,117.,4.45,5.32),(18.3,4.6,117.,4.4,5.4),(22.2,6.4,119.,4.4,5.4),(23.75,17.2,126.,4.47,5.41),(22.8,39.,135.,4.45,5.31)]
    strap('Folding lamp bail',ctr,'443732',LAMP,4,3,12,.82,.49)
    grip=[(-21.8,5.23,122.72,.14),(-12.8,2.14,121.77,.48),(8.32,2.24,121.77,.4),(18.54,3.,121.62,.13)]
    contour('Fine • bail edge',grip,'8c7359',LAMP,6,5,k=3)
    for s in (-1,1):
        egg('Keeper',(s*24.15,49.,136.),(7.1,14.,8.),'382e27',4,.62,LAMP,seg=12,steps=7,power=.52,pitch=.46)
        bead('Keeper screw',(s*27.82,44.15,142.),3.,'958564',LAMP,6,.54)
def make():
    i=len(data)
    dome();leather();lamp()
    tagged(i,'Head')
