"""Single weathered right hip pouch, crossed tabs, waist strap and hanging tool keeper."""
from Kit import *
from Coat import trace,stitch,snap,tailored,LEAF
WEB='d9c6a7'
STRAP='967653'
BURNT='503a28'
SUEDE='9b784e'
PALE='e5cba3'
def belt():
    k=len(data)
    # Broad waist strap, visible uninterrupted to the opening of the jacket.
    rows=[(686.,108.,1.1,85.,0,.795),(688.,115.,1.1,90.,0,.799),(692.,116.,1.1,91.,0,.795),
          (713.,120.,1.2,94.,0,.799),(716.,119.,1.2,93.,0,.796),(718.,112.,1.,85.,0,.79)]
    def tipped(p,a,t):
        p[:,:,1]+=3.*np.sin(a*1.6)-2.09*np.cos(a*2.)
        return p
    o=loft('Flax belt',rows,WEB,4,.63,BELT,k=2,seg=48,fn=tipped)
    p=o['p'].reshape(-1,48,3)
    for i in (2,-3):
        ring('Belt edge',np.column_stack((p[i],np.ones(48))),'735a43',BELT,4)
    cx=14.;cy=699.;z=98.
    buckle=pos([(-23,-9),(-22,-16),(-17,-18),(15,-18),(21,-17),(23,-12),(23,11),(21,16),(15,18),(-15,18),(-21,16),(-23,11)])
    loop=spline(buckle,2,True)
    ring('Rectangular buckle',[(cx+x,cy+y,z-.043*x-.004*x*x,3.28) for x,y in loop],'c2b39d',BELT,6,seg=8)
    ring('Buckle bright edge',[(cx+x,cy+y-.92,z-.043*x-.004*x*x+2.21,.61) for x,y in loop],'e5d9bd',BELT,11)
    bead('Buckle backing',(14.,699.,93.6),(19.,14.,4.1),'927b62',BELT,4,.215,14,7,power=.41)
    contour('Keeper pin',[(34.,699.,97.,2.03),(24.,699.,101.8,2.46),(13.,699.,101.,1.94),(9.,700.,100.7,.84)],'e0d6bf',BELT,6,7,2)
    for x in (-37.,-24.,-13.):
        z=89.2+.091*(x+35.)
        bead('Belt punch',(x,699,z),(1.83,1.83,1.57),'5a442e',BELT,4,.17,9,5)
    strap('Belt stop',[(-43,680.,86.,5.8,3.),(-44.,690.,91.,6.28,3.),(-45,710.,92.,6.29,3.1),(-46.,717.,88.,5.54,3.)],
          '70563b',BELT,4,2,9,.54,.42)
    # D-ring anchors the standing end of the belt next to its plate.
    path=spline([(-10.,-8.),(-15.,-9.),(-19.,-9.),(-23.,-5.),(-24.,2.),(-21.,8.),(-16.,11.),(-11.,11.),(-9.,7.),(-9.,-4.)],2,True)
    ring('Waist D return',[(x,699.+y,94.44+.017*x,2.63) for x,y in path],'ad9173',BELT,6,seg=7)
    strap('Waist foldback',[(-11.,686.,91.22,4.42,3.1),(-12.,689.,95.15,4.12,3.19),(-12.,708.,95.42,4.44,3.28),
        (-11.,714.,91.76,4.23,2.87)],'c5ac83',BELT,4,2,7,.22,.48)
    tagged(k,'Belt')

def holder():
    k=len(data)
    # Secondary tapered hanger on the other hip, following the thigh.
    y,mid,half,z=spline([(681.,58.,5.,79.),(683.,58.,9.,87.),(694.,58.,10.,93.),(730.,60.,11.,102.),
                       (768.,63.,17.5,107.),(791.,68.,25.,106.),(800.,69.,25.,105.),(806.,70.,23.,103.),(811.,71.,17.,101.)],3).T
    u=np.linspace(-1.,1.,11)[None,:]
    x=mid[:,None]+half[:,None]*u
    yy=y[:,None]-12.68*gap(u,0.,.34)*soft(772.,818.,y[:,None])
    zz=z[:,None]+9.2*(1-u*u)-3.24*u
    p=cross((x,yy,zz))
    tailored('Tool hanger',p,p-[0.,0.,6.2],'795330',BELT,4,.49,'543827')
    for i in (0,-1):
        trace('Hanger piping',p[:,i],3.57,PALE,BELT)
        snap('Hanger stud',p[-5,1 if i==0 else -2]-[0.,0.,.83],'44362f',BELT,4.72)
    trace('Hanger return',p[-1],3.71,PALE,BELT)
    trace('Hanger top lip',p[0],2.74,PALE,BELT)
    snap('Hanger hinge',p[5,5],'6d5442',BELT,4.6)
    # Return behind the belt with a pressed-through pivot. At rest the tab
    # itself stands a few mm out from the belt to leave room for the buckle.
    loop=[(58.,701.,73.,8.66,3.86),(58.,685.,75.,9.8,3.93),(58.,680.,85.,9.9,4.25),
          (58.,684.,94.,9.72,4.37),(58.,693.,99.,9.24,3.87)]
    strap('Keeper folded return',loop,'90714f',BELT,4,3,10,.41,.53)
    contour('Through rivet',[(58.,696.,74.,3.63),(58.,696.,87.,4.65),(58.,696.,103.,3.66)],'493a2e',BELT,6,8,2)
    tagged(k,'Keeper')

def pack():
    k=len(data)
    # The small oiled pouch seen on the expedition sheet has a circular
    # section. One saddle wraps the entire dark core with two forked stops.
    ref=np.array([-115.,741.,108.])
    rx=.422
    def rotate(q):
        u,v,w=q.T
        u=u+.041*v
        return np.column_stack((u*cos(rx)-w*sin(rx),v-.011*u,u*sin(rx)+w*cos(rx)))+ref
    rows=[(-64.,12.,-4.,10.),(-61.,25.,-5.,17.),(-55.,33.,-5.,23.),(-36.,35.,-3.,24.),
          (-19.,38.,-1.,28.),(1.,43.,0.,33.),(20.,43.,1.,33.),(40.,38.,2.,30.),
          (51.,30.,2.,24.),(57.,21.,1.5,17.),(60.,8.,1.,8.),(60.45,.17,1.,.13)]
    def creases(p,a,t):
        y=p[:,:,1]
        sf=gap(y,17.+18.*np.sin(a),8.)-.54*gap(y,22.+17.*np.sin(a),11.)
        ox=.82*np.sin(4.*a+.047*y)*sf+.54*np.sin(5.*a+.028*y)
        p[:,:,0]+=ox*np.sin(a);p[:,:,2]+=ox*np.cos(a)
        return p
    def shade(base,p,a,t):
        y=p[:,:,1]
        val=.953+.096*np.cos(a)-.163*gap(y,-39.,15.)-.146*gap(y,55.,18.)
        val+=.053*np.sin(4.*a+.047*y)
        return color(base,val)
    bag=loft('Oilskin pouch',rows,'45452e',4,.69,PACK,seg=36,k=3,div=.941,fn=creases,paint=shade)
    bag_points=bag['p'].reshape(-1,36,3)
    for i,r,c in [(11,2.86,'342819'),(14,1.43,'71613c')]:
        ring('Recessed opening',np.column_stack((bag_points[i],np.full(36,r))),c,PACK,4)
    # The long grain of the hide follows the rounded front and folds back
    # under the lower end. The shadow seam is carried just below the strap.
    tab='ad8956'
    controls=[(-49.,22.,-24.),(-59.,25.,-18.),(-64.,28.,-3.),(-61.,28.,12.),(-53.,27.,21.),(-44.,26.,24.),(-36.,25.,25.)]
    y,x,z=spline(controls,3).T
    u=np.linspace(-1.,1.,15)[None,:]
    top=cross((x[:,None]*u,y[:,None]+u*u*3.64,z[:,None]+3.5-5.*u*u))
    bottom=top.copy()
    bottom[:,:,2]-=np.linspace(-4.,5.,len(top))[:,None]
    bottom[:,:,1]+=5.
    tailored('Folded saddle strap',top,bottom,tab,PACK,4,.53,'715134')
    trace('Upper saddle return',top[-1],1.35,'d2b272',PACK)
    for i in (2,-3):stitch('Pouch • turnover',top[1:,i]+[0.,0.,.84],'d5b77b',PACK,11,r=.588)
    stitch('Pouch • edge',top[-3,1:-1]+[0.,0.,.92],'785535',PACK,9,r=.537)
    trace('Clasp leather press',top[-3]+[0.,0.,.24],.79,'83562e',PACK)
    # Project the open Y yoke and reverse lower V directly onto the rounded
    # canvas. The aperture cut-outs remain dark canvas at every angle.
    samples=spline(rows,3)
    def surface(x,y):return loft_depth(samples,x,y)
    def sewn(name,rail):
        rail=spline(rail,3)
        axis=norm(np.gradient(rail[:,:2],axis=0))
        x=rail[:,0:1]+axis[:,1:2]*rail[:,2:3]*u
        y=rail[:,1:2]-axis[:,0:1]*rail[:,2:3]*u
        z=surface(x,y)+3.97+.67*(1.-u*u)
        p=cross((x,y,z))
        tailored(name,p,p-[0,0,5.3],tab,PACK,4,.45,'694924')
        for i in [0,-1]:
            trace('Pouch saddle seam',p[:,i],.91,'87663d',PACK)
        if name=='Harness backbone':
            for col in (3,-4):
                stitch('Harness • saddle',p[1:-1,col]+[0.,0.,.65],'d1af78',PACK,8,r=.462)
        return p
    sewn('Harness backbone',[(0.,-16.,6.84),(0.,-9.,7.03),(.5,7.,6.44),(.8,23.,6.12),(1.,31.,6.37)])
    for s in (-1,1):
        sewn('Fork at clasp',[(s*23.,-35.,4.21),(s*21.,-29.,4.2),(s*14.,-21.,4.47),(s*7.,-15.,4.62),(0.,-12.,5.41)])
        sewn('Lower fork',[(0.,27.,6.24),(s*9.,34.,4.47),(s*17.,41.,4.61),(s*23.,49.,4.25)])
    u=np.linspace(-1.,1.,21)[None,:]
    x=22.5*u
    y=np.linspace(48.,55.,4)[:,None]-5.61*u**2
    p=cross((x,y,surface(x,y)+4.4))
    tailored('Pouch cradle',p,p-[0,0,5.31],tab,PACK,4,.52,'684825')
    trace('Pouch cradle piping',p[-1],1.14,'8e6739',PACK)
    # Catch the pack's curved side at grazing angles. Front silhouette
    # remains the forked oilskin tab on sheet 005.
    for c0 in (8,-8):
        edge=bag_points[4:-4,c0]
        trace('Side gusset',edge,.97,'302b1a',PACK)
        stitch('Side pick',bag_points[5:-5,c0-int(np.sign(c0))]+[.31*np.sign(c0),0,.38],'978054',PACK,18,r=.5)
        for y0 in [-30.,36.]:
            q=bag_points[np.argmin(abs(bag_points[:,c0,1]-y0)),c0]
            bead('Pouch tab seat',q+(1.28*np.sign(c0),0.,0.),(2.46,3.79,3.88),'907047',PACK,6,.36,11,6)
    p0=pos([(x,-34.6+y,surface(x,-34.6+y)+6.33) for x,y in spline([(-8.,-3.4),(-11.,.21),(-9.,5.6),(-2.,9.45),(5.,8.43),(10.,4.),(9.,-2.1)],2,True)])
    ring('Saddle clasp',np.column_stack((p0,np.full(len(p0),1.61))),'bca476',PACK,6,6)
    for y0 in [-24.,39.]:
        q=np.array([0.,y0,surface(0.,y0)+.46])
        snap('Oxidised popper',q,'514530',PACK,3.36)
    strap('Pouch anchor',[(16.,-52.,-18.,11.,5.),(24.,-64.,-18.,12.,5.),(34.,-70.,-34.,13.,5.),
          (48.,-58.,-56.,11.,5.),(47.,-34.,-65.,11.,4.)],
          '896540',PACK,4,3,10,.48,.45)
    for obj in data[k:]:transform(obj,rotate)
    tagged(k,'Pouch')
def make():
    belt();holder();pack()
