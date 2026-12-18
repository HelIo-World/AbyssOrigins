"""Expedition hats. Shell seams, wear, frames and lamp are actual sections.
Axes: +x right on drawing, +y down and +z towards viewer. Millimetres."""
from Form import *
from Atelier import layer,bind
from Headdress import HAT,TRIM,GLASS
def frame(origin,normal,side=(1.,0.,0.)):
    n=unit(normal)
    j=norm(np.cross(n,side))
    i=norm(np.cross(j,n))
    o=np.asarray(origin)
    def locate(x,y,z):
        X,Y,Z=np.broadcast_arrays(x,y,z)
        return o+X[...,None]*i+Y[...,None]*j+Z[...,None]*n
    return locate
def turning(base,name,sections,part=13,ink=.63,group=TRIM,steps=56,aspect=1.,flip=False,k=2,lens=False):
    # Sections run from the outside towards the optical axis.
    v=np.array([list(p[:2])+col(p[2]).tolist() for p in sections])
    v=spline(v,k)
    radius=np.maximum(.005,v[:,:1]);h=v[:,1:2]
    t=np.arange(steps)[None,:]*(2*pi/steps)
    x=radius*np.cos(t);y=radius*np.sin(t)*aspect
    c=np.broadcast_to(v[:,None,2:],x.shape+(3,))
    uv=None if not lens else np.stack([x,y/aspect],-1)/radius.max()
    return grid(name,base(x,y,h),c,part,ink,group,loop=True,uv=uv,flip=flip)
def dome(S,name,sections,part=5,ink=.72,n=100,k=2,group=HAT,paint=None):
    v=spline([list(row[:3])+col(row[3]).tolist() for row in sections],k)
    a=np.arange(n)[None,:]*(2*pi/n)
    r=np.maximum(v[:,0:1],.02)
    d=np.maximum(v[:,1:2],.02)
    t=v[:,2:3]
    P=S(r*np.sin(a),-t,d*np.cos(a))
    C=np.broadcast_to(v[:,None,3:],P.shape)
    if paint is not None:C=paint(C,P,a,t)
    return grid(name,P,C,part,ink,group,loop=True)
def rectangle(base,name,w,h,c,d=2,r=3,z=0,group=TRIM,kind=7,pen=.67):
    p=[]
    for i in range(4):
        start=i*pi/2
        tx=(w*.5-r)*(1 if i in (0,3) else -1)
        ty=(h*.5-r)*(1 if i<2 else -1)
        for a in np.linspace(start,start+pi/2,6):
            p.append([*base(tx+cos(a)*r,ty+sin(a)*r,z),d,d*.8])
    return sweep(name,p,c,kind,pen,group,seg=10,k=1,guide=base(0,0,1)-base(0,0,0),power=.672,closed=True)
def domeBase(angle,center):
    return frame(center,[0.,-sin(angle),cos(angle)])
def riko():
    theta=.467
    S=domeBase(theta,(0,-12,-6))
    def shade(c,p,a,t):
        tint=.966+.022*np.sin(a*6+1.844)+.025*np.cos(a*12)
        return c*tint[...,None]
    dome(S,'Pith • six panels',[(.08,.08,156,'e0be84'),(21,24,154.23,'e1bf83'),(45,51,146,'e4c385'),(69,78,131,'dfbd7a'),
        (88,102,112,'dbb975'),(104,121,90,'d8b572'),(117,136,63,'d9b674'),(124,146,37,'d9b771'),(126,149,18,'c9a35c'),
        (127,150,8,'b99052'),(124,148,-1,'917043'),(117,141,-1,'624a31'),(112,133,14,'5a432c')],14,.78,k=5,paint=shade)
    dome(S,'Pith • bound lip',[(123,145,11,'967445'),(126,149,13,'b89055'),(129,152,9,'e3c47f'),(136,162,3,'e7c785'),
        (142,170,-6,'efce8d'),(143.6,171.5,-10,'d2ac6c'),(143.1,171.4,-12.9,'b49452'),(141,170,-14,'927047'),
        (137,166,-12.1,'a0814b'),(122,148,-4.,'947442'),(115,139,-2.,'624c35'),(110,130,1,'463429')],5,.785,k=3,n=112)
    for idx in range(6):
        a=idx*pi/3
        seq=[(.07,.07,156.25,.25),(21,24,154.65,.42),(45,51,146.31,.5),(69,78,131.51,.51),
        (88,102,112.51,.5),(104.45,121.55,90,.51),(117.45,136.5,63,.55),(124.41,146.3,37,.49),(126.4,149.3,18,.47),(127.4,150,8,.51)]
        for i,c in enumerate(['907149','efd294']):
            x,y,z,r=spline(seq,5).T
            aa=a+i*.011
            wire('Panel • welt',np.c_[S(x*sin(aa),-z,y*cos(aa)),r*(1.-i*.28)],c,group=HAT,k=1,kind=5)
    for i in range(94):
        angles=(i+np.arange(3)*.269)*2*pi/94
        wire('Pith • seam',S(131.82*np.sin(angles),9.96,158.31*np.cos(angles)),'664938',.571,group=HAT,k=1,seg=5)
    dome(S,'Lamp • strap',[(122.5,141,50,'372825'),(123,144,50.4,'4b382c'),(124.4,145.3,49.5,'594136'),
        (127.,149.5,36.,'3a2c26'),(128.14,151.7,31.7,'49332b'),(127.4,151.5,30.,'2f241f'),(123,145.,29.,'271b17')],5,.745,k=2)
    # Two small leather keepers and a brass cinch flank the housing.
    for side in (1,-1):
        a=side*1.069
        P=S(126*sin(a),-40.,149.5*cos(a))
        n=S(sin(a),-.17,cos(a))-S(0,0,0)
        frame0=frame(P,n,S(cos(a),0,-sin(a))-S(0,0,0))
        rectangle(frame0,'Lamp • slide',20,23,'988062',1.7,3.2,3.4,kind=13)
        pts=frame0([0,0],[-12.,12.],[2,2])
        wire('Keeper tongue',pts,'826952',1.44,TRIM,k=1,kind=13)
        for j in [1,2,3]:
            a1=a-j*side*.083-.075*side
            q=S(127.77*sin(a1),-40.,149.47*cos(a1))
            egg('Strap • punch',q,[1.93,1.73,1.87],'201b19',4,.07,TRIM,seg=10,steps=6)
        a1=.271*side
        O=S(127.24*sin(a1),-40,149.22*cos(a1))
        n=S(sin(a1),-.27,cos(a1))-S(0,0,0)
        pad=frame(O,n)
        p=egg('Anchor • leather',O,(14,13.3,4.8),'513c30',5,.452,TRIM,seg=24,steps=12,power=.39)
        p['p']=pad(*(p['p']-O).T)
        turning(pad,'Anchor • brass',[(1.77,3.6,'534435'),(2.21,5.,'a58253'),(1.24,6.6,'d2b57c'),(.01,6.7,'b49860')],steps=16,part=13)
    housing=S(0,-44.,147.)
    B=frame(housing,(0,-.573,.82))
    cp=egg('Lamp • seat',housing,(28.95,18.25,6.2),'372a26',4,.58,TRIM,seg=32,steps=16,power=.41)
    cp['p']=B(*(cp['p']-housing).T)-[0,1.49,1.47]
    # The upper carrying loop shares two feet with the shell.
    mount=frame(housing+[0,-32.1,-.8],[0,-.196,.981])
    arc=[(-24,-8,0),(-24,-16,0),(-23.9,-22.,0),(-22.,-25,0),(-18.1,-26.2,0),(0,-26.2,0),(18.1,-26.2,0),(22.,-25,0),(23.9,-22.,0),(24.,-16.,0),(24.,-8.,0)]
    path=[(*mount(x,y,2.-.19*y),3.67,3.91) for x,y,z in arc]
    for side in [1,-1]:
        a=0 if side<0 else len(path)
        pt=(*B(side*23,-7.,1.),3.72,4.2)
        path.insert(a,pt)
    sweep('Lamp • carry loop',path,'3a302b',13,.93,TRIM,k=3,guide=(0,-.26,1.),power=.628)
    for s in [-1,1]:
        cp=egg('Lamp • loop shoe',B(s*23,-11.5,1.),(4.99,7.4,6.35),'342c28',13,.663,TRIM,seg=16,steps=8,power=.48)
    turning(B,'Lamp • shade',[(17,-8,'261c19'),(22.3,-3,'2d211d'),(22.93,1.8,'5a4437'),(22.67,8.,'45322a'),(21.48,10,'2a201d'),
        (21.87,13,'77533b'),(20.92,15,'917057'),(18.44,15.04,'544032'),(17.26,14.73,'282526'),(16.3,12.4,'221e21'),
        (15.7,11,'907557'),(14.7,10.,'322b2c')],13,.66,k=2)
    turning(B,'Lamp • blue glass',[(15.91,9.8,'467d8b'),(15.46,11.,'334750'),(13.,12.4,'323c44'),(10.,13.65,'24333c'),(5,14.6,'2b3c44'),(.01,14.83,'31434b')],47,0,TRIM,lens=True)
def glasses(H):
    # Keep the sight line clear. The actual rim only describes the low arc;
    # the clear upper part is a separate curved lens with a polished bevel.
    def depth(x,y):
        d=abs(x)-16.
        return 111.2-.138*d-.00382*d*d-.00183*(y-4.76)**2+.056*(4.76-y)
    g=GLASS
    for s in [-1,1]:
        path=[(15.97,7.35),(15.95,11.1),(17.45,17.8),(23.19,23.0),(34.77,25.96),(50.14,26.53),(66.34,25.36),(78.02,22.22),(83.02,16.71),(84.39,8.44),(84.07,5.01)]
        x,y=spline(path,5).T
        line=np.c_[s*x,y,depth(x,y)]
        wire('Half rim • silver',line,'867769',.741,g,k=1,seg=9,kind=13)
        sx,sy=spline([*path,(81.42,-9.86),(70.74,-20.63),(52.,-24.24),(34.,-23.41),(23.,-17.78),(18.,-8.)],5,True).T
        r=np.linspace(.001,.985,13)[:,None]
        x=50.18+r*(sx-50.18);y=1.1+r*(sy-1.1)
        q=np.stack([s*x,y,depth(x,y)],-1)
        uv=np.stack([(s*x-50.18*s)/34.2,(y-1.1)/25.48],-1)
        grid('Crown glass • optical',q,'d6e8e6',50,0,g,True,uv=uv,flip=s<0)
        # A small toe at eye height, unique nose pad and side pivots.
        b=depth(16,9.)
        tip=H.skinpos(15.87*s,11.68,2.99)
        pad=egg('Bridge • pad',tip,(1.87,3.23,2.84),'c0a489',13,.28,g,seg=18,steps=12,tilt=.23*s,pitch=.203)
        # Fit the back of each nasal support to the actual nasal root.
        px,py,pz=pad['p'].T
        depthShift=.033-np.min(pz-H.skinpos(px,py)[:,2])
        pad['p'][:,2]+=depthShift
        wire('Bridge • carrier',[[16*s,8.,b],[15.78*s,8.4,b-2.41],[15.1*s,9.32,tip[2]+2.21+depthShift],[15.61*s,11.35,tip[2]+depthShift]],'9a8777',.88,g,k=3,kind=13)
        # A lens anchor carried by the nose arm. Connect the stud through
        # the glass, so it reads as hardware even in a transparent lens.
        point=(s*19.06,12.76,depth(19.06,12.76))
        wire('Bridge • leaf',[(s*16.03,9.82,b-.65,.49),(s*17.19,11.84,point[2]-.46,.59),(point[0],point[1],point[2]-.04,.72)],'928372',group=g,k=4,kind=13,seg=8)
        egg('Bridge • stud',point,(1.15,1.59,1.067),'8f8178',7,.33,g,seg=14,steps=9,tilt=-.487*s)
        dx=depth(84.39,6.13)
        frame0=frame((84.4*s,6.2,dx),(s*.548,0,.836))
        turning(frame0,'Hinge • rivet',[(2.77,-2.,'7b6b65'),(3.18,1.,'bea78c'),(2.26,2.,'6e6461'),(1.83,2.42,'ae9884'),(.049,2.56,'bda187')],part=13,steps=18)
        socket=[(84.32*s,6.,dx,1.27),(90.24*s,5.45,dx-4.,1.22),(95.88*s,4.2,dx-15.,1.08),(96.62*s,1.,52.,1.08),(97.2*s,-.02,37.,1.02),(98.47*s,-.81,24.,1.19),(101.32*s,-4.37,8.,1.24),(101.83*s,-2.39,-5.,1.56),(101.7*s,6.,-13.,1.61)]
        wire('Temples • pewter',socket,'786856',group=g,k=4,kind=13,seg=8)
    wire('Saddle • bridge',[(-15.96,7.73,110.99,1.31),(-11.87,5.08,111.65,1.32),(-5.33,.47,112.06,1.25),(0.,-.42,112.13,1.32),(5.33,.47,112.06,1.25),(11.87,5.08,111.65,1.32),(15.96,7.73,110.99,1.31)],'8c7966',group=g,k=4,kind=13,seg=10)
def brim(a):
    u=np.arctan2(np.sin(a+.04),np.cos(a+.04))
    # One arch from the low band beside the ear to the rise over the middle brow.
    return -(11.2+7.3*np.sin(a))*np.abs(np.sin(a))**2.67-2.1-27.7*np.cos(a)-40.2*np.exp(-(u/.857)**2)+8.1*np.sin(a)+2.94*np.sin(2*a)
capRow=spline([(-172.5,.05,.06,-10),(-169.9,24,28,-10),(-162.3,46,53,-9),(-150.,66,78,-7.8),(-135,83,96,-7),(-115,98.3,113.7,-6.24),
    (-97,108,126,-5.71),(-77,115,135.6,-5.9),(-57,119.5,140.59,-5.8),(-35,122,142.9,-5),(-17,122.6,143.28,-4.85),
    (3,121.4,142.13,-5.1),(22.,118.6,139.22,-5.1),(38.,115.,135.77,-5.)],10)
def capsection(y):
    return [np.interp(y,capRow[:,0],c) for c in capRow[:,1:].T]
def cap(a,y,bump):
    w,d,z=capsection(y)
    return np.stack(np.broadcast_arrays((w+bump)*np.sin(a),y,(d+bump)*np.cos(a)+z),-1)
def abrasion(a,h):
    # Drawn as an indentation in both sections. A chipped edge, not rivets.
    x=(a-.766)*130
    y=22.3-h+.052*x
    outline=[(-19,-1),(-14,-2.2),(-9,-4.6),(-6.3,-4.1),(-5.1,-5.64),(-.4,-4.72),(3.7,-4.8),(8.2,-3.55),(14.,-2.1),
             (16,1.67),(19.,3.5),(16.,4.35),(14.3,6.5),(9.,5.87),(5.6,7.3),(2.6,6.34),(1.,8.7),(-3.4,6.1),(-8.,6.3),(-10.,4.5),(-14.1,3.2)]
    odd=False
    near=999.
    def line(x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1
        t=np.clip(((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy),0,1)
        return np.hypot(x-x1-t*dx,y-y1-t*dy)
    for (x1,y1),(x2,y2) in zip(outline,outline[1:]+outline[:1]):
        d=line(x1,y1,x2,y2)
        near=np.minimum(near,d)
        odd=odd^(((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1+.0000001)+x1))
    sd=np.where(odd,-near,near)
    for x1,y1,x2,y2 in [(-11.3,-4.1,-14.66,-17.),(-2.,-3.1,-5.36,-27.42),(10.,-2.1,6.,-20.7)]:
        d=line(x1,y1,x2,y2)-1.35*np.clip(1.-y/y2,.11,1.)
        sd=np.minimum(sd,d)
    raw=soft(1.1,-2.,sd)
    bevel=np.exp(-((sd-.7)/.66)**2)
    col=mix([1.,1.,1.],[.461,.446,.462],soft(1.5,.12,sd)[...,None])
    col=mix(col,[2.44,2.148,1.875],soft(-.32,-1.23,sd)[...,None])
    return -2.77*raw+.234*bevel,col
def reg():
    start=len(data)
    # The damaged area has extra control loops. Keep the rest of the
    # crown sparse and attach the band in a second swept section.
    a=np.r_[np.linspace(0,.563,15)[:-1],np.linspace(.563,.989,80)[:-1],np.linspace(.989,2*pi,120)[:-1]][None,:]
    m=brim(a)
    for body in [True,False]:
        if body:
            t=np.r_[np.linspace(0,.526,21)[:-1],np.linspace(.526,1,44)][:,None]
            y=-172.5+(m-18+172.5)*(1.-np.cos(t*pi*.5))
            bump=np.zeros_like(y)
            c=mix([48,55,72],[42,48,65],t[...,None])
            c*=1.+.026*np.sin(t*pi)[...,None]
        else:
            row=spline([(24.8,-2.16,29,31,44),(24.41,1.17,32,34,47),(23.86,2.22,47,51,66),(23.04,2.97,73,80,94),
                (21.75,3.24,61,68,88),(18.,3.28,53,58,76),(13.5,3.37,52,58,77),(8.,3.56,53,59,78),(4.65,3.63,50,56,74),
                (2.42,3.37,55,62,79),(.91,2.95,42,47,62),(.087,1.94,32,36,50),(0.,-.142,20,23,32),(.18,-4.4,26,26,33),
                (2.,-8.,19,20,27),(6.,-10.5,28,29,37),(12.,-14.,27,28,33)],4)
            y=m-row[:,0:1]
            bump=row[:,1:2];c=row[:,None,2:]
        dent,scuff=abrasion(a,m-y)
        mark=dent if body else dent*soft(-6.,1.,bump)
        p=cap(a,y,bump+mark)
        C=c*scuff
        grid('Forged • crown' if body else 'Forged • bevelled brow',p,C,48,.81,HAT,loop=True)
    # Crown divisions die into the band. Short chamfers on either side of the seat.
    for a in [.244,1.456,2.489,4.021,5.136,5.457]:
        t=np.linspace(0.,1.,40)
        u=a-.237*soft(1.,0.,t)*(1 if a<pi else -1)
        y=-170.56+(brim(a)-23.6+170.56)*t
        wire('Steel • join',cap(u,y,.097),'20222e',.474,HAT,k=1,kind=48)
    for side in [-1,1]:
        for a in ((.21,1.63,2.27) if side>0 else (-1.062,-1.63,-2.27)):
            t=np.linspace(0,1,18)
            u=a+.03*(t-.5)
            p=cap(u,brim(u)-2.-20.*t,3.155)
            wire('Band • side joint',p,'222431',.648,HAT,k=1,kind=48)
    # A pronounced, hooked horn with an angular polished inside termination.
    # At the tip the outer edge reaches higher than the inside of the hook.
    hornA=[(-113,-54,-92,-103,4,17),(-130.6,-65,-101,-102,3,17.25),(-141,-81,-112,-103,2,14),
       (-146,-101,-120,-112,1,11.9),(-144.8,-122,-124,-126,-1,9.),(-140.4,-141,-121,-140,-3,8.),
       (-134,-158,-115.,-151,-5,8.4),(-130,-167,-109,-155.5,-5.5,8.7),(-126,-175.6,-106.4,-158,-6,6.8),
       (-124.7,-176.7,-106,-159.5,-6,5.8),(-123.8,-175.4,-107,-161,-6,3.9)]
    u=spline(hornA,4)
    a=np.arange(24)[None,:]*pi/12
    s=.5+.5*signed(np.sin(a),.788)
    outside=u[:,None,:2];inside=u[:,None,2:4]
    coords=mix(outside,inside,s[...,None])
    z=u[:,4:5]+u[:,5:6]*signed(np.cos(a),.76)
    pos=np.concatenate([coords,z[...,None]],axis=2)
    def hornShade(c,a,t):
        q=1.+.15*soft(.11,.18,np.cos(a+.94))-.21*soft(-.04,.04,np.sin(a-.951))
        return color(c,q*(.836+.173*soft(.12,.49,t)))
    c=hornShade('35394b',a,np.linspace(0,1,len(u))[:,None])
    grid('Horn • curl',pos,c,48,.835,HAT,loop=True,flip=True)
    P=mix(pos[-1][None,:,:],pos[-1].mean(0)+[0,-.67,0],np.linspace(0,.999,5)[:,None,None])
    grid('Horn • bevel',P,'303449',48,.26,HAT,loop=True,flip=True)
    other=[(94,-67,-9,13.5,12.6),(110,-64.,-10,18.66,16.2),(123,-66,-12,16.2,14.3),(135,-72.,-14.,12.54,11.7),
        (143.8,-81,-15.1,8.4,7.5),(150.1,-91,-15.4,4.12,3.98),(152.7,-99.,-15.3,.12,.1)]
    sweep('Horn • upswept',other,'34384c',48,.939,HAT,seg=24,k=4,power=.79,paint=lambda c,p,a,t:hornShade(c,a,t))
    # Recessed, offset living lens. Glass is below the inner ledge.
    B=frame((-52.,-80.,112.),(-.416,-.409,.842))
    # Sink all steel in the seat beneath the recessed lens, with a radiused transition.
    m=np.array([B(1,0,0),B(0,1,0),B(0,0,1)])-B(0,0,0)
    for o in data[start:]:
        local=(o['p']-B(0,0,0))@m.T
        d=np.hypot(local[:,0],local[:,1]/1.046)
        change=soft(49.31,34.,d)*np.maximum(0.,local[:,2]+6.1)
        o['p']-=change[:,None]*m[2]
    for j in (1,-1):
        ang=-.382+j*.429
        y=brim(ang)-13
        center=cap(ang,y,2.55)
        shoe=egg('Bezel • step',center,[9.7,10.78,3.81],'394056',48,.53,HAT,steps=14,seg=20,power=.433)
        left=(cap(ang-.031,brim(ang-.031)-13.,2.55)-center)
        v=frame(center,[sin(ang),-.119,cos(ang)],-left)
        shoe['p']=v(*(shoe['p']-center).T)
    turning(B,'Eyepiece • socket',[(40,-28,'1d212b'),(49,-19,'171a25'),(51,-10,'272a37'),(51.7,-7,'222633'),
       (51.7,-2.1,'252835'),(50.8,2.9,'383c50'),(50.14,4.87,'44485b'),(49.1,6.1,'34374b'),(46.2,6.35,'282b3b'),
       (43.9,6.34,'242735'),(40.1,6.61,'1e2230'),(39.,7.14,'191c26')],48,.858,HAT,72,1.057,k=3)
    turning(B,'Eyepiece • locking bezel',[(42.2,5.5,'1e212f'),(41.89,7.82,'42475e'),(40.33,10.1,'3f455d'),
          (38.78,11.1,'454960'),(36.28,11.8,'42465c'),(34.12,11.5,'3b4055'),(33.16,10.67,'737487'),(32.32,9.3,'474962'),
          (31.96,3.89,'201e2e'),(31.4,-.5,'1a1926'),(30.7,-3.,'49394f')],48,.65,HAT,72,1.046,k=3)
    turning(B,'Orb • violet',[(31.83,-1.6,'7d6985'),(30.89,.21,'67527b'),(26,2.87,'694a74'),(21,4.2,'3a2949'),
                (13,5.08,'2a233b'),(.023,5.42,'251c36')],49,0,TRIM,72,1.046,k=3,lens=True)
def make(H):
    j=len(data)
    if H.g:reg()
    else:
        glasses(H)
        riko()
    fit_lining(H,j)
def fit_lining(H,j):
    # Comb the hidden knots under the actual hat, keeping an air gap from
    # the lip and blending at the last visible lock. Do not cut or mask hair.
    g=H.g
    def cushion(o,delta):
        # Compress a whole lock under the band. Preserve the distance
        # between neighbouring locks instead of clamping them to one skin.
        band=.036
        h,w,loop,closed=o['layout']
        q=np.maximum(0.,delta+band)
        gap=(q*q/(band+q)).reshape(h,w)
        if w<26:
            ridge=gap.max(1,keepdims=True)
            gap=mix(gap,ridge,.38)
        return gap.ravel()
    for o in data[:j]:
        if o['kind'] not in [45,46]:continue
        p=o['p']
        o['loose']=p.copy()
        x,y,z=p.T.copy()
        if g:
            a=np.arctan2(1.17*x,z+5.)
            w,d,z0=capsection(y)
            dist=np.hypot(x/w,(z-z0)/d)
            edge=brim(a)
            gap=y-edge
            reserve=soft(36.,1.,gap)
            maxD=.949-.089*soft(-32.,-8.,gap)
            change=.5*(dist-maxD+np.sqrt((dist-maxD)**2+.0013))
            t=1-reserve*change/np.maximum(.05,dist)
            p[:,0]=x*t;p[:,2]=z0+(z-z0)*t
            # Allow for the recessed monocle, which sits behind the dome.
            B=frame((-52.,-80.,112.),(-.416,-.409,.842))
            m=np.array([B(1,0,0),B(0,1,0),B(0,0,1)])-B(0,0,0)
            q=(p-B(0,0,0))@m.T
            r=np.hypot(q[:,0],q[:,1]/1.046)
            clip=soft(58.,35.,r)*np.maximum(0.,q[:,2]+9.4)
            p-=clip[:,None]*m[2]
        else:
            S=domeBase(.467,(0,-12,-6))
            m=np.array([S(1,0,0),S(0,1,0),S(0,0,1)])-S(0,0,0)
            v=(p-S(0,0,0))@m.T
            h=-v[:,1]
            mag=np.linalg.norm(v/[126,156,149.],axis=1)
            maxD=.95-.101*soft(51.,3.,h)
            change=cushion(o,mag-maxD)
            change=mix(.5*(mag-maxD+np.sqrt((mag-maxD)**2+.00064)),change,soft(-27.,-7.,h))
            t=1-soft(-39.,-3.,h)*change/np.maximum(mag,.03)
            p[:]=S(*(v*t[:,None]).T)
