"""A continuous mantle with a turned back lining, irregular cut hem and
two independent leather streamers. Authored in the settled state."""
from Cut import *
from Tailor import fit
# Crosscuts from the vertebrae to the front of the shoulder.
# Coat fibres run from the gorget towards the lower edges.
cuts=np.array([
 [712, 0,-85,  34,-78,  68,-52,  84,-9,  71,34,  38,62],
 [700, 0,-83,  40,-74,  76,-44,  87, 1,  73,38,  41,64],
 [685, 0,-82,  49,-73,  81,-43,  96, 1,  86,37,  54,61],
 [659, 0,-84,  52,-75,  92,-47,  106,-6, 99,29,  78,54],
 [621, 0,-87,  61,-81,  105,-52, 119,-14,120,13,104,42],
 [587, 0,-88,  66,-85,  111,-58, 134,-24,144,8,129,32],
 [554, 0,-93,  67,-87,  123,-64, 157,-36,163,-5,160,25],
 [517, 0,-97,  70,-91,  129,-72, 166,-40,178,-14,182,19],
 [476, 0,-106, 70,-99,  132,-84, 172,-54,188,-20,192,22],
 [422, 0,-115, 77,-108, 142,-91, 179,-53,194,-25,199,17],
 [365, 0,-130, 81,-121, 149,-101,184,-57,196,-20,201,12],
 [313, 0,-145, 84,-131, 152,-102,187,-59,199,-23,205,14],
 [274, 0,-154, 89,-137, 155,-106,186,-66,197,-29,205,11],
 [237, 0,-162, 94,-142, 161,-114,188,-79,201,-33,211,8]
])
samples=sample(cuts,6)
def hem(u):
    # narrow V-shaped tears alternate with a few broad worn arcs.
    a=abs(u)
    depth=18.23*np.cos(5*u+.2)**2+6*np.sin(11.*u+.44)+6.8*np.cos(41.*u-.51)
    for x,r,h in [(-.997,.025,19),(-.929,.024,12),(-.85,.028,27),(-.705,.051,18),(-.623,.016,33),
          (-.555,.022,19),(-.455,.036,41),(-.379,.017,13),(-.32,.028,16),(-.204,.026,29),(-.136,.028,17),
          (-.086,.027,26),(-.009,.019,13),(.062,.031,33),(.108,.02,16),(.223,.022,11),(.328,.050,46),
          (.395,.021,15),(.48,.027,19),(.548,.015,35),(.64,.022,18),(.734,.032,24),(.787,.021,31),
          (.865,.011,18),(.899,.034,16),(.938,.019,24),(.999,.018,12)]:
        depth+=h*np.maximum(0,1.-np.abs(x-u)/r)**.946
    return depth-12.4*np.cos(5.11*u+1.1)+6.8*np.sin(33*u+.04)+5.47*np.sin(139.*u)+2.79*np.sin(363.*u)+11.3*smooth(.89,1,a)
def drape(u,v):
    u,v=np.broadcast_arrays(u,v);a=abs(u)
    sec=fit(samples,v*6)
    # Us=0 is the spine. The body is continuous at the centre seam.
    r=sec[...,1:].reshape(*u.shape,6,2)
    r=np.concatenate([r[...,1:2,:]*[-1.,1.],r,2*r[...,-1:,:]-r[...,-2:-1,:]],axis=-2)
    t=np.interp(a,[0,.255,.491,.725,.867,1.],[0,1,2,3,4,5])
    i=np.minimum(np.floor(t).astype(int),4)
    def P(k):return np.take_along_axis(r,(i+k)[...,None,None],axis=-2)[...,0,:]
    A,B,C,D=P(0),P(1),P(2),P(3)
    s=(t-i)[...,None]
    x,y=np.moveaxis(B+.5*s*(C-A+s*(2*A-5*B+4*C-D+s*(3*(B-C)+D-A))),-1,0)
    x*=np.sign(u)
    z=sec[...,0]
    v1=v/13.
    edge=smooth(.695,.99,a)
    gt=smooth(3.9,10.,v)
    taper=smooth(0,2.62,v)
    a1=u-.029*np.sin(v*.63+u*3.14)-.078*v1+.148*(1.-v1)**1.64
    a2=u-.054*np.sin(v*.32+.84)+.164*(1.-v1)
    drop=(3.92*np.sin(a1*20.-2.6)+2.41*np.sin(a1*32.+1.3)+1.97*np.sin(a2*43.4+.81))*(.41+v1*.75)
    drop+=3.71*np.cos(u*10+v*.4-.74)
    # Tension fan under the right shoulder and two deep diagonal hanging folds
    for x0,sl,bend,width,amt in [(.64,.14,.03,.080,6.),(.285,.24,.074,.089,8.91),(-.162,.46,.115,.097,12.36),(-.524,.29,-.032,.067,7.6),(-.808,.041,-.014,.06,5.1)]:
        k=u-x0-sl*(1.-v1)+bend*np.cos(v*.302+.26)
        drop+=amt*(.92*np.exp(-((k+width*.685)/width)**2)-.813*np.exp(-((k-width*.41)/(width*.51))**2))
    # Draped arcs interrupt the vertical falls, pinned high on the shoulders.
    depth=(taper*(.59+v1*.23))*drop*(1.-.72*edge)
    center=u+.079-.026*v1
    arc=np.sqrt(center**2+.033)-.169
    core=smooth(.766,.358,abs(u))
    ridge=np.zeros_like(u)
    for height,amp,rate,span,slant in [(4.13,15.,4.92,.526,-.77),(6.4,20.3,6.64,.627,.14),
                                            (9.64,23.7,8.22,.842,1.46),(12.1,12.26,9.34,.698,2.02)]:
        q=v-height+rate*arc+slant*center+center*.891
        ridge+=amp*(.971*np.exp(-(q/span)**2)-.49*np.exp(-((q+span*.986)/(span*.881))**2))
    depth+=ridge*core*taper*.695
    z-=ridge*core*.214*taper
    shade_fold=(.00456*ridge-.089*np.exp(-((v-7.52+arc*7.)/.71)**2))*core*taper
    # shoulder edge tips towards the arm, then folds under its own weight.
    a=np.minimum(a,1.)*(1.92+.603*(1.-gt))
    x+=depth*np.sin(a)*np.sign(u)
    y-=depth*np.cos(a)
    x+=3.67*taper*np.sin(.49*v+u*4)*(.21+.78*gt)
    y+=7.2*np.sin(v*.56+u*5)*edge*taper
    x+=np.sign(u)*edge*taper*gt*(4.5+1.8*np.sin(v*1.2))
    x+=np.sign(u)*smooth(.36,.76,abs(u))*(4.13*np.sin(1.03*v-.78)*smooth(8.,13.,v)+7.35*smooth(8.9,13.,v))
    x+=np.sign(u)*edge*smooth(6.,3.,v)*taper*3.17
    y-=edge*smooth(6.,3.,v)*taper*4.71
    # A swept elbow, not a cone under the shoulder. Ease both sides over
    # the metal with room for the forward and return stroke.
    support=smooth(.637,.84,abs(u))*smooth(3.84,6.24,v)*smooth(9.84,7.21,v)
    x+=np.sign(u)*support*(3.32+1.43*np.cos(2.72*v))
    y-=support*1.275
    y-=smooth(.4,.2,abs(u))*smooth(2.6,5.4,v)*smooth(11.,7.53,v)*9.22
    y-=gt*(2.91+2.78*np.sin(11*u+v*.712))
    z+=hem(u)*smooth(10.6,13.,v)**1.3+taper*3.62*np.sin(u*3.1+.35*v)
    shade=(.95+.0078*depth+shade_fold+.032*np.sin(u*7+.645))*(.79+.218*smooth(.02,2.,v))
    shade*=1.-.104*smooth(10,13,v)
    return cols(x,y,z),shade
def cloth():
    A.use('60 • Mantle','cape')
    # More columns near the tears. Crosscuts are denser around both shoulders.
    a=np.linspace(-1,1,225)
    v=np.r_[0.,.73,1.,1.66,2.,np.arange(2.29,7.97,.29),np.linspace(8.,11.3,12),11.66,11.97,12.39,12.68,12.88,13.]
    U,V=np.meshgrid(a,v)
    q,h=drape(U,V)
    vx=np.gradient(q,axis=1);vy=np.gradient(q,axis=0)
    n=-norm(np.cross(vx,vy))
    mid=q-2.03*n
    color=rgb('b85542')*(1.-.13*smooth(9.7,12.97,V))[...,None]
    color=color*(h+.046*np.sin(U*12.-V*.21))[:,:,None]
    # Double face with a real turned hem, each surface has different dye.
    ob=grid('Mantle  /  outer face',q,'Red',1,color,.419,closed=False,flip=False)
    ob['outline']='502627';ob['channel']=57
    lining=grid('Mantle  /  inner russet',mid,'Umber',1,h*.91,.29,closed=False,flip=True)
    lining['channel']=57
    ly=np.stack([q[-1],q[-1]-n[-1]*1.1,mid[-1]])
    grid('Mantle  /  cut edge',ly,'Umber',1,1.,0.,closed=False,hint=[0,0,-1])
    for b in [-1,1]:
        k=0 if b<0 else -1
        path=q[:,k]-.58*n[:,k]
        cord('Mantle  /  side binding',path,1.84,'Carmine',s=2,k=8,sub=1)
        c=1 if b<0 else -2
        p=q[:,c]+.28*n[:,c]
        cord('Mantle  /  piping',p[:27],.59,'Bone',s=2,k=6)
        stitch('Mantle  /  fine thread',p[26:-2],'Copper',step=4.45,ratio=.675,r=.419,s=2)
    return q
def streamer(b):
    A.use('61 • Streamers','tie'+str(b))
    # Independent attachments tucked under the collar at identical angles.
    right=b>0
    rows=np.array([
       [40,68,711,11.5,.54],
       [44,72,696,12.8,.50],
       [57,70,670,13.3,.44],
       [74,65,644,13.2,.35],
       [87,64,614,12.9,.26],
       [94,63,581,12.1,.172],
       [100,66,539,11.86,.13],
       [104,78,496,11.47,.11],
       [109,85,458,11.15,.16],
       [114,88,422,10.86,.31],
       [118,88,379,10.49,.34],
       [122,87,335,10.23,.24],
       [125,86,291,10.21,.35],
       [125,85,280,9.76,.415],
       [125.1,84.4,271,7.21,.45],
       [125.2,84,263,3.21,.476],
       [125.4,83,259,.26,.48]])
    t=np.linspace(0,1,len(rows))
    rows[:,0]+=smooth(.15,.82,t)*(2.41+np.sin(t*6.83)*4.36*b)
    rows[:,1]+=smooth(.16,.8,t)*(11.36-4.6*b+np.cos(t*7.2+.9*b)*5.73)
    rows[:,2]+=smooth(.36,.89,t)*3.76*b
    seq=sample(rows,3)
    def F(v,u,h):
        v,u,h=np.broadcast_arrays(v,u,h)
        x,y,z,w,a=np.moveaxis(fit(seq,v*3),-1,0)
        k=np.gradient(rows[:,0])/np.maximum(1,-np.gradient(rows[:,2]))
        swing=np.interp(v,np.arange(len(rows)),np.arctan(k))
        s=u*w
        return cols((x+s*np.cos(a)*np.cos(swing)+h*np.sin(a))*b,
            y+h*np.cos(a)-s*np.sin(a)+1.58*(1.-u**2),z+s*np.sin(swing))
    v=np.linspace(0,len(rows)-1,len(seq))
    U,V=np.meshgrid([-1,-.94,-.839,-.56,0,.56,.839,.94,1],v)
    q=F(V,U,0.)
    h=.996-.139*U*U-.234*smooth(2.,.42,V)-.104*smooth(13,15,V)
    strap=grid('Streamer  /  burnished hide',q,'Ribbon',1,h,.36,closed=False,hint=[0,1,0],th=2.38,bevel=.426)
    for edge in [-1,1]:
        cord('Streamer  /  bound edge',F(v,edge*.952,.25),.728,'Bone',s=1,k=6)
        path=F(v[:-5],edge*.818,.27)
        stitch('Streamer  /  overcast',path,'Carmine',step=4.92,ratio=.52,r=.303,s=1)
    ctr=F(13.42,0.,.19)
    d=norm([.414*b,.913,-.078])
    u=norm(np.cross(d,[0,0,1]))
    for no,(rx,h,c) in enumerate([(5.78,.72,'Shadow'),(5.18,1.23,'Burnish'),(3.69,1.36,'Carmine'),(2.89,1.49,'Peat')]):
        sphere('Streamer  /  eyelet',ctr+h*d,(rx,.63,rx*1.31),c,cols(u,d,np.cross(u,d)),k=16,l=7,ink=.094 if no==0 else 0)
def make():
    cloth()
    streamer(-1);streamer(1)
