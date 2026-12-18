"""Balloon breeches. Two legs blend into one waist through a short
gusset. Mapped tailoring keeps the embroidery fixed to the cloth."""
from Cut import *
from Tailor import fit
rows=sample([
# hem to waist: height, centre x & depth, x / depth radii, lighting
    [276,64,-4,44,48,.75],[294,64,-2,51.,55.,.81],[312,64,-2,57.,65.,.9],
    [336,64,-2,64.,76.,.956],[356,66,-2,66.,81.,1.],[385,65.,-2,65.,83.,1.],
    [415,60.,-2,60.,79.5,1.],[444,53.4,-3.,53.4,72.,1.],[468,45.7,-3.,45.7,62.,1.],
    [492,38.,-4.,38.,56.8,.96],[512,33.,-5.,33.,54.,.78],[528,31.,-5.,31.,51.,.68]
],6)
def trousers(side,u,v,lift=0.):
    # u=0 CF until the fork, 1 outseam, 2 centre back.
    u,v,lift=np.broadcast_arrays(u,v,lift)
    z,x,d,w,r,tone=np.moveaxis(fit(rows,v*6),-1,0)
    a=u*pi*.5
    spread=smooth(2.84,5.58,v)
    join=smooth(2.65,3.1,v)
    x=x*(1.-join)+join*w
    left=x-w*np.cos(2*a)
    right=x*ss(a,.978)*2
    X=left*(1.-spread)+right*spread
    D=r*(ss(2*a,.875)*(1.-spread)+cc(a,.879)*spread)
    fore=smooth(1.065,.76,u)
    if side>0:D+=2.7*(1.-smooth(2.,6.4,v))*smooth(.0,.29,np.minimum(u,2-u))
    if side<0:D-=3.8*(1.-smooth(2.,5.8,v))*smooth(.0,.29,np.minimum(u,2-u))
    # Extra fullness at outer knee and a shallow saddle.
    Z=z-18.4*smooth(8.627,11.,v)*np.cos(a)-(1.-cc(a*2,1))*2.1*np.exp(-((v-3.65)/2.)**2)
    Z+=side*2.*np.sin(a)*(1.-.64*spread)
    ba=np.exp(-((v-2.87)/1.4)**2)
    Z-=5.4*ba*ss(a*2,2.)*ss(a*2,1)
    folds=(1.5*np.cos(12*a+.49*v+side*.12)+.74*np.cos(18*a-.61*v))*smooth(.0,1.8,v)*smooth(7.,3.,v)
    folds-=4.4*np.exp(-((v-2.23-.38*np.sin(9*a+side))/.286)**2)
    folds+=2.9*np.exp(-((v-2.94-.51*np.sin(10*a+side))/.452)**2)
    folds-=2.87*np.exp(-((v-9.282+.38*np.sin(6*a-side))/.38)**2)
    folds+=2.04*np.sin(24*a+side-.19*v)*smooth(6.1,9.,v)
    folds-=2.96*np.exp(-((u-1.79+.106*np.sin(1.1*v))/.087)**2)*smooth(2.,5.,v)
    folds-=4.16*np.exp(-((v-4.29-1.4*(u-.49))/.601)**2)*np.exp(-((u-1.34)/.37)**2)
    # diagonal tucks at the fly and left pocket
    for h,tilt,width,amount in [(7.69,.92,.20,3.69),(6.06,-1.41,.275,4.79),(4.52,1.63,.28,4.27),(3.61,2.1,.18,2.05)]:
        q=(v-h-tilt*u+side*.18*u)
        shape=np.exp(-((u-.14)/width)**2)
        folds+=shape*amount*(np.exp(-((q-.35)/.29)**2)*.67-np.exp(-(q/.263)**2))
    if side<0:
        folds+=6.29*np.exp(-((u-.26)/.24)**2)*(np.exp(-((v-5.62-3.76*(u-.36))/.381)**2)-.71*np.exp(-((v-6.07-3.76*(u-.36))/.28)**2))
        folds+=5.72*np.exp(-((u-.45)/.185)**2)*np.exp(-((v-3.91-2.53*(u-.36))/.45)**2)
    folds*=smooth(.024,.17,u)*smooth(2.,1.83,u)
    dz=folds+lift
    X+=dz*(-np.cos(2*a)*(1.-spread)+np.sin(a)*spread)
    D+=dz*(np.sin(a*2)*(1.-spread)+np.cos(a)*spread)
    # shared gusset: the two inner edges meet exactly
    D*=1.-.23*np.exp(-((v-3.9)/2.57)**2)*smooth(.26,0,np.minimum(u,2-u))
    light=tone*(.935+.035*folds+.057*np.cos(1.53*a-.362))*(.995-.088*smooth(1.2,1.91,u))
    return cols(side*X,D+d,Z),light
def bounds(b,v):
    a=smooth(2,7,v)
    if b<0:
        return .141-.059*a+.015*np.cos(.63*v),.779-.25*a+.039*np.sin(.8*v+.32)
    front=.215-.091*a+.234*smooth(6.63,9.39,v)
    outer=.848-.084*a-.403*smooth(6.68,9.39,v)
    front+=.008*np.cos(v*2.3)
    return front, np.maximum(front+.001,outer+.012*np.sin(v*1.32))
def cloth(b):
    A.use('34 • Trousers','trouser'+str(b))
    v=np.linspace(0,11,58)
    f,e=bounds(b,v)
    panel='Grape' if b<0 else 'Fennel'
    # Sewn colour fields share the exact same vertices at both edges.
    back=1.51+.055*np.sin(v*.594-.18)
    center=np.zeros_like(v)
    bot=2.+center
    knee=1.168+np.sin(v*.807)*.029
    panels=[(center,f,14,'Field'),(f,e,21,panel),(e,knee,15,'Moraine' if b<0 else 'Field'),(knee,back,13,'Field'),(back,bot,17,'Field')]
    for a,c,k,color in panels:
        u=np.linspace(a,c,k,axis=-1)
        p,shade=trousers(b,u,v[:,None])
        obj=grid('Breeches  /  '+color,p,color,0,shade,.45,closed=False,flip=b<0)
        # all five strips run inside-front to inside-back while rising.
        obj['outline']='39313e'
    for i,s in enumerate([f,e,knee]):
        stop=49 if i<2 and b>0 else 58
        p=trousers(b,s[:stop],v[:stop],.18)[0]
        cord('Breeches  /  narrow seam',p,.65 if i!=2 else .41,'Reed' if b>0 else 'Verdigris',s=1)
    # shaped knee patch at side with small leather rivets
    if b==1:
        u,vv=np.meshgrid(np.arange(32)*2*pi/32,np.array([.01,.34,.58,.73,.87,.98,1.]))
        q=1.021+.184*ss(u,.77)*vv
        h=5.01+2.18*cc(u,.78)*vv+.39*np.sin(u)*vv
        mesh=trousers(b,q,h,.968)[0]
        grid("Knee  /  leaf inset",mesh,'Ash',1,.946,.12,caps=False,flip=False)
        cord('Knee  /  stitch line',mesh[-1],.68,'Reed',s=1,loop=True)
        for i in range(3):
            pt=trousers(b,.976-.018*i,3.64+1.39*i,1.55)[0]
            button('Knee  /  stud',pt,[1,.17,.21],5.39,'Peat')
            button('Knee  /  stud cap',pt+[1.19,.22,.5],[1,.17,.21],4.66,'Button')
    # the points of the stocking cuff and its internal ring
    A.use('35 • Spats','knee'+str(b))
    def crown(points,t,shade):
        x,d,z=np.moveaxis(points,-1,0)
        val=abs(1-2*((t*(4/pi)+.54)%1))
        z+=val*(14.-7*smooth(276,301,z))
        d+=3.6*b
    loft('Bottom tab  /  raised fold',[(300,40,46,-3,b*64),(293,44.78,49,-3,b*64),(282,43,48,-3,b*64),
          (273.5,48,51,-3,b*64),(264,50,54,-3,b*64),(262,49,53,-3,b*64),(263,44,49,-3,b*64)],
          'Cream' if b<0 else 'Field',64,fn=crown,ink=.46)
    if b==1:
        loft('Elastic  /  small rolled opening',[(280,43,47,1.,64,.66),(282,50.,54.,1.,64,.82),(288,51.,58.,1.,64,.97),(291,50.,57.,1.,64,.88),(292,46.,50.,1.,64,.74)],'Field',28)
    else:
        # crenellated gaiter with a high central point
        def edge(a,h,off=0):
            v=np.abs((a*3/pi+1.)%2.-1)
            ht=328-23.4*v+5.5*np.cos(a)*np.exp(-9*v**2)
            z=(1-h)*280+h*ht
            d=np.interp(z,[280,304,334],[54.4,68.,82.56])
            r=np.interp(z,[280,304,334],[49.9,58.9,67.23])
            return cols(-64-(r+off)*np.sin(a),-4.52+(d+off)*np.cos(a),z)
        a,h=np.meshgrid(np.arange(96)*pi/48,[.0,.05,.15,.47,.79,.91,.987,1.])
        grid('Crown  /  moss leather',edge(a,h,1.9),'Ash',1,.78+h*.139,.57,closed=True,hint=True,th=2.4)
        edgepath=edge(a[-1],1.,1.9)
        cord('Crown  /  edging',edgepath,2.19,'Cream',loop=True,s=1,k=8,face=(0,0,1))
        cord('Crown  /  shadow',edge(a[-1],.86,2.2),.741,'Peat',loop=True,s=1,k=6,face=(0,0,1))
        for t in np.arange(6)*pi/3:
            pt=edge(t,.657,2.74)
            n=norm([-sin(t),cos(t),-.24])
            button('Crown  /  stud base',pt,n,6.1,'Peat')
            button('Crown  /  bronze',pt+n*1.42,n,5.06,'Button')
def fly():
    A.use('34 • Trousers','fly')
    u,v=np.meshgrid(np.linspace(-1.,1.,19),np.linspace(4.1,10.02,36))
    p,h=trousers(1,np.abs(u)*(.100+.024*np.sin(v*1.27)),v,.96)
    p2,h2=trousers(-1,np.abs(u)*(.100+.024*np.sin(v*1.27)),v,.96)
    q=np.where((u<0)[:,:,None],p2,p)
    q[...,1]+=1.15*(1.-u*u)
    grid('Fly  /  facing',q,'Field',1,.935*h,.23,closed=False,hint=[0,1,0],th=.93)
    for side in [-1,1]:
        cord('Fly  /  seam',q[:,0 if side<0 else -1],.53,'Reed',s=1)
        stitch('Fly  /  thread',q[:,1 if side<0 else -2]+[0,.41,0.],'Grey-green',4.19,r=.26,s=1)
    cord('Fly  /  fold',q[:,9],.33,'Reed',s=1)

def panel(x,z,off=1.53):
    # Invert the face of the leg in XZ for a single continuous emblem.
    x,z=np.broadcast_arrays(x,z)
    u=x/130.
    v=np.interp(z,rows[:,0],np.arange(len(rows)))/6.
    for step in range(6):
        p=trousers(1,u,v)[0]
        u=np.clip(u+(x-p[...,0])/184,.006,.981)
        v=v+(z-p[...,2])/25.
    p=trousers(1,u,v)[0]
    return cols(x,p[...,1]+off,z)
def ribbon(n,points,lift=.0):
    profile=sample(points,4)
    x,z,w=profile.T
    u=norm(np.stack([np.gradient(z),-np.gradient(x)],axis=1))
    a=np.array([-.997,-.86,-.54,0.,.54,.86,.997])[None,:]
    q=panel(x[:,None]+a*(w*u[:,0])[:,None],z[:,None]+a*(w*u[:,1])[:,None],1.25+lift-.11*a*a)
    grid(n,q,'Plum',1,1.-.188*a**10,.0,closed=False,hint=[0,1,0],th=.34)
def embroidery():
    A.use('34 • Trousers','trouser1')
    # Full kite and returning hook, then the two ties. These are fabric.
    u,v=np.meshgrid(np.linspace(-1.,1.,11),np.r_[0.,.02,np.linspace(.05,.45,9),.49,.51,.55,np.linspace(.58,.97,8),.98,1.])
    width=.69+16.64*(1.-np.abs(v*2-1))**.843
    x=65.7+width*u+3.8*(.5-v)
    z=452.-57.72*v-1.3*u
    p=panel(x,z,1.65)
    grid('Inlay  /  indigo kite',p,'Plum',1,1.-.149*u**10,0.,closed=False,hint=[0,1,0],th=.57)
    ribbon('Knot  /  long return',[(62.,409.,4.72),(66.1,399.2,6.5),(73.8,390.2,6.44),(79.4,383.18,5.75),
                      (80.,379.,5.3),(76.92,377.,4.),(71.32,377.43,3.68),(68.87,381.,2.87),(69.,385.,.2)],.29)
    ribbon('Knot  /  foot',[(66.35,400.7,5.89),(62.46,394.5,6.32),(55.29,386.77,6.06),
                      (52.9,381.1,5.9),(55.6,374.94,5.74),(63.2,366.6,5.95),(69.21,362.85,6.14)],.14)
    ribbon('Knot  /  bridge',[(34.8,317.92,3.78),(32.4,324.,5.57),(30.7,333.,5.89),
                      (30.94,337.43,6.),(39.,343.,6.31),(55.42,354.47,6.),(66.9,363.,6.54),
                      (75.,357.82,6.1),(96.46,345.,5.98),(102.68,340.,5.81),(102.19,334.,5.29),
                      (98.32,322.5,4.25),(96.42,318.,3.67)])
    for b in (-1.,1.):
        pt=panel(66+b*31.,320.,1.9)
        p=pt-[b,0,1.]
        p[1]=max(p[1],65.76)
        sphere('Fob  /  keeper',p,(7.62,7.55,12.07),'Plum',ink=.38,l=10,k=16,pow=.68)
        # shorter upper segment with a clear gap inside the sleeve
        cord('Fob  /  binding',[p+[-6,6.,3.69],p+[0.,7.71,3.69],p+[6.,6.,3.69]],1.24,'Vetch',sub=1)
    A.use('36 • Loose ring','fob')
    arc=[[35.,62.,321.,4.9],[34.43,68.67,310.,5.28],[36.4,77.6,287.,5.38],
        [47.1,79.9,270.,5.65],[65.,80.32,258.3,5.7],[83.,79.9,270.,5.7],
        [94.8,76.92,287.,5.5],[98.,68.,310.,5.4],[97.,60.89,321.,4.9]]
    tube('Fob  /  amethyst link',arc,'Berry',k=14,power=.78,s=3,ink=.55)
    for x in [35.,97.]:
        tube('Fob  /  ferrule',[(x,63.,312.,6.01),(x,67.,310.,6.44),(x,70.,307.,5.78)],'Vetch',sub=1,k=12,s=1)
def sash():
    A.use('30 • Waist','waist')
    def bend(p,t,h):
        x,d,z=np.moveaxis(p,-1,0)
        v=np.cos(t)
        z-=14.86*v+.167*np.sin(2*t)+4.1*np.cos(2*t)+2.91*np.sin(t)
        d-=.68*np.sin(t)
    loft('Belt  /  worn underside',
        [(502,67.92,55.83,-3,0,.56),(504,72.18,61.91,-3,0,.72),(506,74,62.93,-3,0,.99),
         (518,71,60.89,-3,0,1.),(520,70,60.,-3,0,1.1),(521.,68.7,58.,-3,0,.87),
         (520.,64,51,-3,0,.76)],'Peat',48,fn=bend)
    for h,col in [(505,'Black tea'),(518,'Ash')]:
        a=np.arange(56)*2*pi/56.
        p=cols((74-(h-505)*.214)*np.sin(a),(62.8-(h-505)*.139)*np.cos(a)-3.,h)
        bend(p,a,1)
        cord('Belt  /  piping',p,1.06,col,face=(0,0,1),loop=True,s=1)
    # twin folded ribbons wrap the belt in a soft V
    def loop(q,t,h):
        bend(q,t,h)
        x,d,z=np.moveaxis(q,-1,0)
        q[...,2]+=2.85*np.sin(t*3)*np.cos(t)
        q[...,1]+=1.17*np.sin(3*t)
        h*=.99+np.cos(t*5)*.043
    loft('Silk  /  low knot',
         [(517,58,50,-4,0,.71),(518,71,62,-4,0,.92),(523,74.,62.9,-4,0,.98),
          (532,75.7,61.,-4,0,1.14),(537,76.,58.3,-4,0,1.13),(539,71.,54.,-4,0,1.04),
          (539,64,51.,-4,0,.9),(533,58,49.,-4,0,.79),(526,52,44,-4,0,.62)],'Vetch',48,fn=loop,caps=False)
    for b in [-1,1]:
        rows=np.array([(1.,60.,502.,4.,2.8),(6.86,59.84,510.,8.5,4.5),(14.7,55.22,520.,9.31,4.2),
            (24.83,50.4,528.,7.89,3.88),(32.,46.,535.,3.74,2.5),(33.7,45.63,537.,.44,.42)])
        rows[:,0]*=b
        if b<0:rows[:,2]-=np.arange(len(rows))*.8
        def split(q,a,h):
            cut=np.cos(a)**40
            q[...,1]-=1.26*cut
            h*=1.-.18*cut
        tube('Silk  /  folded ends',rows,'Vetch',k=18,fn=split,ink=.405)
    seat('Clasp  /  seat',[0.,61.,498],[0,1,0],23.7,11.7,3.66,9.,'Black tea')
    a=np.linspace(0,2*pi,36,endpoint=False)
    cord('Clasp  /  eye',cols(26.*ss(a,1.7),66.-2.*np.sin(a)**2,498.+10.1*cc(a,1.14)),3.36,'Pewter',loop=True,s=1,k=10,sub=1)
    sphere('Clasp  /  hammered centre',[0.,66.1,498.],(14.8,4.83,9.13),'Cream',ink=.37,k=20,l=10)
    cord('Clasp  /  engraved slit',[(-14,67.21,498.1),(-9.,69.9,498.6),(0,70.9,498.72),(9.,69.9,498.6),(14.,67.21,498.2)],.83,'Peat')
def make():
    for side in [-1,1]:cloth(side)
    fly()
    embroidery()
    sash()
