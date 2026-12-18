from Form import *
HELM='03 • Crown'
def interp(x,xs,ys):
    q=spline(np.array([xs,ys]).T,9)
    return np.interp(x,q[:,0],q[:,1])
def brow(x,v):
    u=np.abs(x)
    xs=[0,14,33,59,82,100,122,144,159,175,179]
    a=interp(u,xs,[264,270,279,294,315.8,334.5,360,383.5,391.9,389.8,387])
    b=interp(u,xs,[321.4,322.,325.3,335.7,351.8,370.5,394.7,410.3,413.2,407.1,403.])
    return mix(a,b,v)
def brimpos(x,t,bias=0.):
    a=x/180.
    d=(150.5+9.*t)*np.sqrt(np.maximum(.0,1.-.959*a*a))+2.7*np.sin(t*pi)
    return np.stack((x+0*t,brow(x,t),d+bias),axis=-1)
def carapace(a,t):
    # The peak rolls backwards. Its sidewalls flare twice, at the ear cuff and the rim.
    sn=np.sin(a);cs=np.cos(a);q=np.abs(sn)
    knots=[0,.109,.201,.28,.398,.536,.671,.775,.84,.91,.957,1.]
    def pick(v):return interp(t,knots,v)
    ax=pick([.15,27,53,60,68,96,134,148,151,155,166,173])
    az=pick([.18,45,81,109,128,140,145,151,155,154,147,143])
    line=pick([.02,.093,.175,.259,.38,.507,.649,.745,.826,.91,.958,1.])
    rise=pick([4,9,4,0,-4,-3,-1,-2,-5,-9,-12,-14])
    x=sn*ax
    z=cs*az+rise
    seam=soft(-.29,.26,cs)
    low=mix(415-7*q+3*np.cos(a*2),brow(sn*173,.43),seam)
    y=194.+line*(low-194.)
    # A shallow, central keel catches the light above the rose band.
    y-=seam*4.3*np.exp(-abs(x)*.062)*np.sin(pi*t)
    y+=np.maximum(0,-cs)*np.sin(t*pi)*5.8
    return np.stack((x,y,z),-1)
def shell():
    a=np.arange(112)[None,:]*(2*pi/112)
    t=np.linspace(.0,1.,37)[:,None]
    top=carapace(a,t)
    gain=(1.04-.18*soft(.68,1.,t)+.039*np.cos(a*4))
    grid('Crown • raised central sail',top,color('acc9ca',gain),6,.73,HELM,loop=True)
    ends=top[-1]
    below=ends*[.863,1.,.814]+[0.,-1.4,0.]
    grid('Crown • underside',np.stack([ends,below]),'556973',7,.57,HELM,loop=True)
    liner=top[12:]*[.883,1.,.886]+[0.,-3.1,-.2]
    grid('Crown • dark shell',liner,'495862',7,.18,HELM,loop=True,flip=True)
    # Continuous shadow lining at the angular join, including when
    # looking upwards under the two ends of the visor.
    a=np.linspace(0,.5*pi,49)
    t=np.linspace(.0,1.,6)[:,None,None]
    v=carapace(a[None,:],np.ones((1,1)))[0]
    r=brimpos(np.sin(a)*174.8,np.ones_like(a),-9.)
    plate=mix(v[None],r[None],t)
    plate[:,:,2]-=np.sin(pi*t[:,:,0])*2.3
    mirror(grid('Bill • temple gusset',plate,'574e53',5,.16,HELM))
    def stroke(yaw,s,e,name,tint,r=.62,off=.37):
        v=np.linspace(s,e,29)[:,None];a=np.full_like(v,yaw)
        p=carapace(a,v)[:,0]
        p+=np.asarray([np.sin(yaw),-.52,np.cos(yaw)])*off
        arc=[(*x,r*(.085+.9*np.sin(pi*i/(len(p)-1))**.32)) for i,x in enumerate(p)]
        return wire(name,arc,tint,group=HELM,k=1,seg=6)
    stroke(0,.036,.68,'Sail fore seam','587074',.63,1.48)
    stroke(pi,.07,.79,'Sail aft seam','485659',.76,1.42)
    for a in (.66,2.39):
        mirror(stroke(a,.28,.773,'Plate seam','566368',.47,.85))
    for pos,thk,c,nm in [(.814,1.18,'4d656a','Band groove'),(.84,1.47,'c0d8d2','Polished edge'),(.968,1.04,'546565','Rail groove')]:
        b=np.linspace(-pi*.52,pi*.52,53)[:,None]+pi
        p=carapace(b,np.full_like(b,pos))[:,0]
        sweep(nm,[(*q,thk) for q in p],c,6,.34,HELM,seg=7,k=1,guide=(0,1,0))
    # Rounded band under the back of the helmet. Return each corner into the curled lip.
    a=np.linspace(pi*.456,pi*1.544,69)[None,:]
    t=np.linspace(.0,1.,9)[:,None]
    up=carapace(a,.966+.034*t)
    up[:,:,0]+=np.sin(a)*2.7
    up[:,:,2]+=np.cos(a)*3.
    up[:,:,1]+=t*8-2.5
    grid('Crown • flared heel',up,'829b9e',6,.81,HELM)
    for k,y in enumerate([0,-1]):
        sweep('Heel roll '+str(k),[(*p,2.39) for p in up[y]],['9cb8b6','53636a'][k],6,.47,HELM,k=1,seg=7,guide=(0,1,0))
def plate():
    # Swept folded front, separate rolled inside surface and fine edge paint.
    x=np.linspace(-1,1,105)[None,:]
    t=np.linspace(0,1,13)[:,None]
    a=x*(168.7+6.2*t)
    p=brimpos(a,t)
    grid('Bill • outer enamel',p,color('bc8781',1.012+.017*np.sin(a*.17)-.065*t),5,.19,HELM)
    under=p.copy();under[:,:,2]-=9.
    under[:,:,1]+=1.12
    grid('Bill • reverse',under,'735756',5,.43,HELM,flip=True)
    for j in (0,-1):
        tip=np.stack([p[:,j],under[:,j]],axis=1)
        grid('Bill • end',tip,'bd8b82',5,.47,HELM,flip=j==0)
    # Turn the front of the lip around the temple into the back rail.
    tip=p[:,-1,:]
    side=np.linspace(0,1,19)[None,:,None]
    v=np.linspace(0.,1.,len(tip))[:,None]
    end=carapace(np.full_like(v,.456*pi),.966+.034*v)
    end[:,0,0]+=2.69;end[:,0,1]+=8*v[:,0]-2.5;end[:,0,2]+=.33
    strip=mix(tip[:,None,:],end,side)
    strip[:,:,0]+=np.sin(pi*side[0,:,0])*2.5
    mirror(grid('Side cheek plate',strip,'8da4a5',6,.62,HELM))
    for r,c in [(0,'aecaca'),(-1,'617579')]:
        mirror(sweep('Side plate rail',[(*pt,2.55) for pt in strip[r]],c,6,.51,HELM,k=1,seg=8,guide=(1,0,0)))
    def arc(h,r,c,material,nm,dz=0.,dy=0.,ink=.52):
        pt=brimpos(x*(168.7+6.2*h),np.array([[h]]),dz)[0]
        pt[:,1]+=dy
        return sweep(nm,[(*j,r,r) for j in pt],c,material,ink,HELM,k=1,seg=10)
    arc(-.04,5.,'bfddda',6,'Pale gasket',-3.6,-1.45)
    arc(-.059,.85,'506361',12,'Lip border • teal',-1.65,-5.36,0)
    arc(.026,3.,'8e3832',7,'Red lacquer',.062,.64)
    arc(.111,.96,'d19184',5,'Faded edge',.88)
    arc(.168,.48,'8a5654',12,'Red lower sill',1.)
    arc(.417,.83,'64454b',12,'Center groove',2.01,-.65,.16)
    arc(.48,.64,'d3a399',12,'Center groove • light',1.3,-.2,.14)
    arc(.941,4.29,'deaba7',5,'Rolled visor',.87,-1.6)
    arc(.964,4.74,'885556',5,'Rolled underside',-4.3,.2)
    arc(.986,.89,'553d41',12,'Inner seam',1.7,2.4,.16)
    arc(.839,.74,'97635b',12,'Hem running ink',2.49,-.03,0.)
    ridge=brimpos(np.array([[0.]]),np.linspace(.09,.827,19)[:,None],.57)[:,0]
    wire('Brow ridge',ridge,'674846',.66,HELM,k=1)
def fin():
    # Curled coral side blades. The hard lip sits on a separate, larger blue backing.
    xs=[77.,102,118,133,145,155,159,165,170]
    ya=[307,310,318,329,333,331,328,341,359]
    yb=[345,351,355,363,366,367,366,364,359.4]
    za=[86,85,80,74,67,59,51,46,39]
    path=spline(list(zip(xs,ya,yb,za)),4)
    a=np.arange(16)[None,:]*2*pi/16
    u=np.linspace(0,1,len(path))[:,None]
    for layer in (0,1):
        cut=soft(97,140,path[:,:1])
        r=(path[:,2:3]-path[:,1:2])*.5
        x=path[:,0:1]+0*a+layer*.54
        y=(path[:,2:3]+path[:,1:2])*.5+signed(np.sin(a),.47)*r+7*(1-layer)
        z=path[:,3:4]+signed(np.cos(a),.49)*np.minimum(14,r*1.8)-11*(1-layer)
        z+=3.22*(1.-cut)+8.*(1.-cut)*soft(330.,353.,y)
        mirror(grid('Side blade '+str(layer),np.stack([x,y,z],-1),('88a7aa','97423a')[layer],(6,7)[layer],.78,HELM,loop=True,flip=True))
    for h,c,w in [(0,'673734',.83),(.94,'ca6e5c',.71)]:
        p=[(x,mix(a,b,h),z+min(9,max(.01,(b-a)*.6)),w) for x,a,b,z in path[6:]]
        mirror(wire('Blade line',p,c,group=HELM,k=1))
    # Rounded setting recessed behind the bill; paired amethysts on both sides.
    socket=[]
    for x,r in [(76,2),(85,8.7),(101,15.4),(119,16.5),(138,13.6),(153,7.9),(164,.23)]:
        q=brimpos(np.array(x),-.035)
        socket.append((x,q[1]-9,q[2]-19.,r,1.12*r))
    mirror(sweep('Stone channel',socket,'474356',7,.72,HELM,k=4,seg=17))
    for x in (105.,126.):
        _,y,z=brimpos(np.array(x),-.016)
        # Oval stones are canted with the slope of the bill.
        for j,(w,h,d,c,offset) in enumerate(((13.6,8.4,5.8,'2e2842',-6.2),(11.7,7.1,5.2,'64578d',-3.5),(9.,5.,4.63,'a08acc',-2.02))):
            mirror(egg('Gem setting %d'%j,(x,y-11.1,z+offset),(w,h,d),c,10,.31,HELM,seg=18,steps=10,tilt=.836,yaw=-.386))
        mirror(egg('Jewel spark',(x-1.,y-13.,z+2.91),(2.85,1.78,1.48),'edf8ff',11,0,HELM,seg=11,steps=7,tilt=.54))
def make():
    shell();plate();fin()

