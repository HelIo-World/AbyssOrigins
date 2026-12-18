"""Dark blued armour. Lathed plates have an actual clearance, double lip,
narrow glint and a low wear band rather than a painted plastic gradient."""
from Cut import *
from Tailor import fit
def metal(o,part=48):
    o['channel']=part
    o['outline']='191725'
    return o

def spindle(origin,end,face=(0,1,0)):
    v=norm(np.array(end)-origin)
    u=norm(np.cross(v,face));d=np.cross(u,v)
    def cast(z,w=0,h=0):
        z,w,h=np.broadcast_arrays(z,w,h)
        return origin+v*z[...,None]+w[...,None]*u+h[...,None]*d
    return cast,u,d,v

def turn(axis,n,sections,base='Blueing',k=28,ink=.46,fn=None,channel=48,power=1,sub=1,caps=True):
    rows=np.array([list(a)+[a[1],1][len(a)-2:] for a in sections])
    z,w,dep,h=rows.T[:,:,None]
    a=np.arange(k)[None,:]*2*pi/k
    p=axis(z,w*ss(a,power),dep*cc(a,power))
    shade=np.broadcast_to(h,p.shape[:2]).copy()
    if fn:fn(p,a,shade)
    return metal(grid(n,p,base,sub,shade,ink,hint=True,caps=caps),channel)
def detail(base,v,n,r,l,c,ink=.24,channel=48):
    pivot,u,d,a=spindle(base,np.array(base)+v,[1,0,0] if abs(v[1])>.92 else [0,1,0])
    return turn(pivot,n,[(-.6,r*.69),(0,r*.98),(l*.23,r),(l*.79,r),(l*.98,r*.901),(l,r*.73)],
        c,18,ink,channel=channel)
def groove(p,v,r,side=1):
    detail(p,v,'Joint  /  dark gasket',r,r*.18,'Oxide')
    detail(p+r*.12*v,v,'Joint  /  hub',r*.894,r*.238,'Grey')
    detail(p+r*.31*v,v,'Joint  /  cap',r*.74,r*.20,'Star',.141)
def foot(b):
    A.use('43 • Leg shells','shin'+str(b))
    # A firm forward arc and slight shift towards the supporting foot.
    x0=64.*b
    heel=np.array([b*(69.+1.*b),b*13.2-6.5,88.])
    kpos=np.array([x0,5.5+6.*b,270.])
    shaft,u,d,v=spindle(kpos,heel)
    turn(shaft,'Shin  /  upper gasket',[(-26,28),(-11,35),(10,36),(15,35),(18,31)],'Oxide',24)
    turn(shaft,'Shin  /  ferrule',[(-.5,34),(1.,37),(3.2,37.5),(13.,36.5),(16,35),(16.7,31)],'Slate',28)
    turn(shaft,'Shin  /  tempered greave',[(3.2,33,34,.728),(5.,34.47,34.91,.758),
        (9.,34.65,35.12,.86),(42,35.41,36.67,1.),(78,38.51,40.66,1.02),
        (125,40.28,42.55,1.),(153,40.6,42.71,.912),(164,40.5,42.,.803),(168,36,39,.78)],
        'Blueing',36,.513)
    turn(shaft,'Greave  /  throat',[(141,36),(150,40.11),(162,41.3),(171,41),(177,36)],'Oxide',28,.31)
    def greave(p,a,h):
        # Swoop up at the arch and dip on either side of the ankle.
        p[...,2]+=10.83*np.cos(a)+8.9*np.cos(2*a)-5.21*np.sin(a)*b
        p[...,1]-=1.41*np.sin(a)*b
    turn(shaft,'Ankle  /  border',[(134.,39.41,42.61,.72),(135.,41.72,43.33,.73),(138.,42.,43.6,1.),(142.,41.,41.,.83)],'Oxide',36,.17,greave)
    turn(shaft,'Ankle  /  raised band',[
        (136.,40.89,42.6,.85),(137.,42.14,44,.983),(138.4,43.,44.5,1.37),
        (140.6,43.,44.89,1.),(147.35,43.,45.,1.),(171.,44.15,46.6,.9),(178.,44.42,46.9,.89),
        (180.89,44.87,47.04,1.08),(182,43.4,45.16,.79),(182.4,39.4,42.,.61)],
        'Blueing',36,.516,greave)
    for s in [-1,1]:
        middle=shaft(171,42.9*s,1.17)
        normal=s*u
        detail(middle,normal,'Retainer  /  socket',5.42,1.26,'Oxide')
        detail(middle+normal*1.16,normal,'Retainer  /  stud',4.22,1.31,'Grey')
    A.use('44 • Sabatons','boot'+str(b))
    theta=radians(6+b)
    w=np.array([b*cos(theta),-sin(theta),0.])
    f=np.array([b*sin(theta),cos(theta),0.])
    def frame(dx,depth,z):
        return heel+np.array([0,0,-88.])+np.asarray(dx)[...,None]*w+np.asarray(depth)[...,None]*f+np.asarray(z)[...,None]*[0,0,1]
    def boot(name,rows,c,exp=.91,k=32,mod=None,ink=.46):
        h,r,q,z,m=np.array(rows).T[:,:,None]
        t=np.arange(k)[None,:]*2*pi/k
        x=r*ss(t,exp)*(1.-.083*smooth(.1,-.93,np.cos(t)))
        y=q*cc(t,exp)+z
        sh=np.broadcast_to(m,x.shape).copy()
        h=h+np.zeros_like(x)
        if mod:mod(x,y,h,sh,t)
        return metal(grid(name,frame(x,y,h),c,1,sh,ink,hint=True,caps=True),54 if c in ('Coal','Suede') else 48)
    def sole(x,y,z,h,t):
        z+=6.32*smooth(4.,16.,y)*smooth(34.,22.,y)*smooth(14.,4.,z)
        z+=1.98*smooth(72.,94.,y)
    boot('Sole  /  charcoal rubber',[(.1,46,71,25,.79),(.33,49.,73.,25,.83),(1.8,50.5,74.,25,.99),
        (5.3,50.51,74.3,25,.876),(15.,50.45,74.,25,.86),(18.4,50.,73.5,25,.94),(20,49.6,73.,25,.74),(21,46,72.,25,.72)],
        'Coal',.75,40,sole)
    boot('Sole  /  wire welt',[(17.,48,73,25.,.78),(18.2,50.24,74.,25.,.825),(20.7,50.4,74.2,25.,1.14),(22.6,50.,74.,25.,.9),(23,47.,72,25.,.78)],'Grey',.75,36,sole,.26)
    boot('Sole  /  keyline',[(21.,47.4,72.25,25.,.8),(22.3,49.,73.,25.,1.),(24.,49.,73.,25.,1.),(25.3,47.,72.,25.,1.)],'Oxide',.757,36,sole,.241)
    # reverse of the sole is visible while stepping.
    for i,(depth,width) in enumerate([(-37,29),(-23,36),(-9,37),(4,37),(37,39),(54,39),(71,36),(85,27)]):
        for side in [-1.,1.]:
            cen=frame(side*(width*.69),depth,.35)
            plate=tablet('Sole  /  tread',cen,(w,f,[0,0,-1]),(width*.481,5.24,1.08),2.2,'Seam',ink=.01,sub=0)
            plate['channel']=54
    detail(frame(0,48,.16),np.array([0,0,-1.]),'Sole  /  hub',17.25,1.,'Grey',.11)
    detail(frame(0,48,-.33),np.array([0,0,-1.]),'Sole  /  centre',12.81,1.,'Oxide',.11)
    boot('Boot  /  instep',[(21.3,43,63,17.,.75),(23,44.,66.,17.,.89),(28,45.1,66.1,17.,.956),
         (48.1,43.27,61.,14.,1.),(62.,41.82,49.,6.19,1.03),(81.8,39.48,41.61,1.,1.),
         (92.,38.,39.24,-.1,.956),(112.,36.,37.,-1.,.71),(136.,33.,32.,0,.65)],'Midnight',.872,36)
    toe=frame(0.,27.,22.6)
    # Dome cut off behind the toe panel, slanted dovetail in the arch.
    def plate(name,rows,c,ink):
        h,w1,d1,sh=np.array(rows).T[:,:,None]
        a=np.arange(32)[None,:]*pi/16
        x=w1*ss(a,.903)
        d=37.4+.429*(h-22.)+d1*cc(a,.942)
        z=h+.0268*d
        return metal(grid(name,frame(x,d,z),c,1,sh,ink,hint=True,caps=True))
    plate('Boot  /  toe guard',[(19.7,42.,56.4,.71),(20.73,46.73,58.,.981),(22.8,47.,58.,1.),
        (39.,46.4,54.,1.),(51.,43.,46.,1.024),(61.,34.,33.,1.03),(66.1,23.,21.,1.066),
        (68.7,10.,10.,1.),(69.,4.,4.,1.)],'Blueing',.439)
    # Quarter joints of the heel and short compression notches at the welt.
    for j in (-1.,1.):
        path=np.array([(44.91,14.,24.),(44.51,14.82,34.),(43.4,17.83,46.),(41.46,21.32,56.),
                       (37.59,27.47,61.9),(30.,38.98,65.),(26.13,42.2,65.94)])
        path[:,0]*=j
        cord('Instep  /  quarter line',frame(*path.T),.714,'Oxide',s=2,face=w)
    a=np.arange(48)*pi/24.
    path=frame(49.8*ss(a,.75)*(1.-.083*smooth(.1,-.93,np.cos(a))),73.6*cc(a,.75)+25.,18.95)
    metal(cord('Boot  /  fine steel welt',path,.856,'Star',k=6,face=(0,0,1),s=1,loop=True))
    return heel
def make():
    for b in (-1,1):foot(b)
    import Gauntlet
    for b in (-1,1):Gauntlet.make(b)
