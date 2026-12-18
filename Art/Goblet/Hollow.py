"""The lived-in hollow. First-season background boards 08, 11, 16, 17, 20, 22.
Recessed walls, plaited rush, and a dry-grass mattress under a loose cover.
"""
from Nest import *
from Apothecary import bottle

def bristles(s,label,p,y,side,up,colors0,colors1,seed=128):
    """A growth shares one mesh but each blade is individually editable."""
    n=len(p)
    if n==0:return
    rng=np.random.default_rng(seed)
    t=np.arange(3,dtype=float)[None,:,None]*.5
    w=side[:,None,:]*(1.-t*t*.933)
    mid=p[:,None,:]+up[:,None,:]*t+y[:,None,:]*np.sin(t*pi)
    pos=np.stack([mid+w,mid-w],axis=2)
    c=hue(colors0,colors1,(.17+.79*t[:,:,0]+rng.normal(.0,.105,(n,1))))[:,:,None,:]
    c=np.broadcast_to(c,pos.shape)
    faces=quads(3,2)[None,:,:]+np.arange(n)[:,None,None]*6
    addmesh(label,pos,faces.reshape(-1,4),c,MOSS,s.group,n=np.broadcast_to(norm(np.cross(up,side))[:,None,None,:],pos.shape))

def reed(s):
    s.group='12 Woven rush mat'
    c=v(.0,.016,4.302)
    s.orb('Rush mattress',c,(.546,.026,.549),'ae8d4c',THREAD,s.n(36,12),s.n(8,4),power=.52)
    if s.far:return
    t=np.linspace(.0,TAU,144,endpoint=False)[None,:]
    d=np.linspace(.04,.484,11)[:,None]
    y=.026-.008*(d/.48)**7+.0013*np.sin(t*60+d*84)
    color=hue('946936','debd70',.57+.11*np.sin(d*74)+.22*np.cos(48*t+d*4)+.21*np.cos(64*t))
    s.mesh('Woven rays',c+point(d*np.sin(t),y+.0015,d*np.cos(t)),color,THREAD,loop=True)
    for k in range(4):
        a=k*1.33
        r=.398+.022*k
        s.ellipse('Circular binding',c+UP*.026,r,r,.007,['725033','916239','996d36','d0a657'][k],THREAD,(RIGHT,BACK),47,4)
    for i in range(2):
        t=np.linspace(0.,TAU,146,endpoint=False)
        r=.495+np.sin(43*t+i*pi)*.011
        p=c+point(r*np.sin(t),.013+.012*np.cos(43*t+i*pi),r*np.cos(t))
        s.stroke('Twisted edge',p,.015,['cfad60','b58c4d'][i],THREAD,5,1,True,axis=UP)
    s.orb('Woven knot',c+UP*.024,(.039,.008,.039),'ac8740',THREAD,10,5)

def bedding(s):
    s.group='13 Grass bedding'
    c=v(-.709,.003,6.215)
    # Rectangular but indented by the weight of a sleeper.
    a=np.linspace(.0,TAU,s.n(74,24),endpoint=False)[None,:]
    for cover in (False,True):
        thickness=.261 if cover else .116
        h=np.linspace(-1.47,1.5707963,s.n(17,7))[:,None]
        mass=np.cos(h)**.688
        x=mass*signed(np.sin(a),.673)*(1.289 if cover else 1.415)
        z=mass*signed(np.cos(a),.691)*(.648 if cover else .748)
        edge=soft(.64,1.,mass)
        fold=np.sin(5*a+1.)*.028+np.cos(9*a-.2)*.018+np.cos(15*a-.6)*.011
        x*=1.+fold*mass
        z*=1.+fold*mass
        y=(.205 if cover else .074)+thickness*signed(np.sin(h),.818)
        y=y+.028*np.cos(3*a)*mass+.011*np.sin(8*a+h)*mass
        if cover:
            y-=.106*np.exp(-((x/.73)**2+(z/.412)**2))*soft(.07,1.34,h)
            y-=edge*.021*soft(.21,1.,h)*np.sin(16*a+.37*np.sin(h*4.))**14
            fore=hue('809891','c2d1cc',.29+.72*soft(-.73,.62,h)+.229*field(x,z,1.23))
            b=hue(fore,'d1ddd9',soft(.24,1.13,h+x*.31+z*.45))
        else:
            b=hue('766033','c2a459',.52+.38*np.sin(h)+.133*np.cos(6*a))
        p=c+point(x,y,z)
        s.mesh('Cool cotton cover' if cover else 'Loft of dried grass',p,b,FABRIC if cover else THREAD,loop=True)
    if s.far:return
    N=556
    r=np.random.default_rng(5214)
    a=r.uniform(0.,TAU,N)
    d=point(signed(np.sin(a),.68),a*.0,signed(np.cos(a),.68))
    tangent=point(np.cos(a),a*.0,-np.sin(a))
    p=c+v(.0,.075,.0)+d*[1.18,.0,.597]
    u=r.uniform(.112,.277,N)[:,None]*d+r.normal(.0,.079,N)[:,None]*tangent+UP*r.uniform(-.062,.066,N)[:,None]
    w=(UP*.53+tangent*r.uniform(.223,1.27,N)[:,None])*r.uniform(.008,.027,N)[:,None]
    bristles(s,'Split straw',p,UP*r.uniform(-.014,.073,N)[:,None],w,u,'70562c','c4a464')

def wall_z(x,y):
    return 7.10+.173*y-.162*(x+.32)**2+.047*field(x,y,2.24,7.)+.032*field(x,y,4.23,8.9)
def wall_tint(x,y):
    return hue('2c4d32','80a047',.47+.333*field(x,y,1.25)+.23*field(x*.73,y*.49,6.21)+.113*field(x,y,13.13))
def herb(s,p,c0='425729',c1='87a54d',length=.45,seed=.0,light=False):
    # pairs of leaves hanging on a drying stem
    q=p+v(.049*sin(seed*23.),-length,-.013)
    s.stroke('Hanging string',[p,q],.007,'5a6331',THREAD,4,1,axis=FRONT)
    steps=int(length*8+1)
    for i in range(steps):
        a=seed+.34*i
        for k in (-1,1):
            x=mix(p,q,(i+.42)/steps)
            r=(1.-i*.47/steps)*(.73+.42*sin(a+4*i)**2)
            s.blade('Leaf tips',x,x+r*v(.075*k,-.084,-.014+.04*cos(a+i)),.034*r,
                v(.84,.13*k,.41*cos(a+1.6)),c0,c1,kind=LEAF,bend=v(.019*k,.017,-.015),cols=3,steps=4)
def niches(s):
    s.group='14 Niches in the moss'
    rng=np.random.default_rng(22)
    limits=[-2.599,-1.80,-.967,-.175,.694,1.534]
    for j in range(2):
        y0,y1=[(.016,1.598),(1.598,3.80)][j]
        for i in range(5):
            x0,x1=limits[i:i+2]
            xmid=(x0+x1)*.5-.071+.14*j
            ymid=[1.203,1.011,1.218,1.062,.938,1.902,2.244,1.95,2.223,1.943][j*5+i]
            w=s.n(8,5);h=s.n(10,5)
            rx=.23+.075*rng.random()
            ry=.238+.085*rng.random()
            ax,ay=oval(w,h,rx,ry,ymid,.086*cos(i*3),i*3.2)
            ax+=xmid
            u,b=perimeter(w,h)
            t=np.linspace(.0,1.,s.n(6,3))[:,None]
            t=t*.61+.39*t*t
            x=mix(ax,x0+(x1-x0)*u,t)
            y=mix(ay,y0+(y1-y0)*b,t)
            z=wall_z(x,y)-.043*np.exp(-t*t*8.)
            rgb=hue(wall_tint(x,y),'afc771',.43*np.exp(-t*t*9.))
            s.mesh('Moss wall %02d'%(i+5*j),point(x,y,z),rgb,MOSS,loop=True)
            # Deep cutout with a cornice, full shelf and luminous felt at back.
            edge=point(x[0],y[0],z[0])
            t=np.array([.0,.168,.721,1.])[:,None]
            ctr=v(xmid,ymid,wall_z(xmid,ymid)+.37)
            ring=mix(edge,ctr,(.28*t*t-.061*np.sin(pi*t))[...,None])
            ring[:,:,2]=mix(z[0],ctr[2],t)
            s.mesh('Carved oval',ring,hue('738e44','b7bf6e',t**.63),MOSS,loop=True)
            screen=mix(ring[-1],ctr,np.array([0.,.86,.9998])[:,None,None])
            s.mesh('Sunlit pollen',screen,hue('bcc682','eef2bc',np.array([.17,.76,1.])[:,None]),LIGHT,loop=True)
            sill=v(xmid,ymid-.71*ry,wall_z(xmid,ymid)+.038)
            s.orb('Ledge',sill-.032*UP,(rx*.889,.042,.227),'597042',MOSS,s.n(14,8),s.n(6,4),power=.642)
            k=i+j*5
            hpot=[.30,.34,.38,.357,.35,.28,.382,.338,.301,.375][k]
            bottle(s,sill+.005*UP,hpot,rx*(.438+.19*sin(k*8.)**2),k*3+1)
            if not s.far and k%4!=1:
                start=v(xmid+rx*.54*(-1 if k%2==0 else 1),ymid+ry*.826,ctr[2]-.373)
                herb(s,start,length=.283+.114*sin(k)**2,seed=k)
    # Continue the living wall to the ground. Curved upper ledge sits above.
    x=np.linspace(limits[0],limits[-1],s.n(35,9))[None,:]
    y=np.linspace(-.084,.016,3)[:,None]
    s.mesh('Toe of the wall',point(x,y,wall_z(x,y)),wall_tint(x,y),MOSS)
    if not s.far:
        n=790
        x=rng.uniform(-2.532,1.497,n);y=rng.uniform(.03,3.725,n)
        keep=(y<.663)| (y>2.611)| (np.abs(y-1.616)<.148)
        x=x[keep];y=y[keep];n=len(x)
        p=point(x,y,wall_z(x,y)+.029)
        bristles(s,'Velvet wall',p,FRONT*rng.uniform(.011,.074,n)[:,None],
              RIGHT*rng.uniform(.015,.055,n)[:,None],UP*rng.uniform(.09,.29,n)[:,None]+RIGHT*.04,'39603c','7caa5a')
    s.group='15 Store for remedies'
    # Raised shelf under the vaulted roof, above the waking room.
    for j in range(5):
        p=v(-.53,3.317,6.256+.328*j)
        s.timber('Gnarled timber shelf',p,(4.147+.092*cos(3.4*j),.133,.351),WOODROW[j],bevel=s.n(.016,.0))
    for i in range(4):
        x=-2.25+i*1.12
        s.pipe('Tenon bearing the shelf',[(x,2.927,6.54,.043),(x,3.053,6.393,.064),(x,3.273,6.132,.077)],
             '5e472f',WOOD,6,1,axis=RIGHT)
    if s.far:return
    for i in range(11):
        x=-2.31+.333*i+.082*sin(i)
        p=v(x,3.38,6.28+.06*cos(i))
        bottle(s,p,.32+.34*sin(i*.97)**2,.12+.027*sin(2.6*i)**2,i*5)
    for i in (1,3,4,5,8,9,12):
        herb(s,v(-2.43+.267*i,3.289,6.081),length=.122+.409*cos(17*i)**2,seed=i)

def side_x(z,y,k):
    turn=soft(4.41,6.11,z) if k==-1 else soft(4.38,5.47,z)
    return k*(1.347+turn*(1.29 if k==-1 else 1.82)+.053*field(z,y,1.65)+.028*field(z,y,5.27))
def chamber(s,k):
    s.group='16 Left arch' if k<0 else '17 Right arch'
    # Two sides of a wall with an actual opening. Roll into the living space
    # at the far end. A little skew keeps the two arch profiles independent.
    w=s.n(18,8);h=s.n(13,6)
    x,y=keyhole(w,h,.797,-.061,1.729,.774)
    x+=3.55
    u,f=perimeter(w,h)
    zmax=6.48 if k<0 else 5.65
    rims=[]
    for side_k in (-1,1):
        t=np.linspace(.0,1.,s.n(13,5))[:,None]
        t=.35*t+.65*t*t
        z=mix(x,.50+u*(zmax-.5),t)
        b=mix(y,-.193+f*3.72,t)
        a=side_x(z,b,k)+.122*side_k*k
        p=point(a,b,z)
        c=hue(wall_tint(z,b),'354835',.23+.36*np.exp(-t*t*21.))
        rims.append(p[0])
        s.mesh('Passage',p,c,MOSS,loop=True,flip=(k*side_k<0))
    s.mesh('Recess in wall',np.stack(rims),'3a663d',MOSS,loop=True)
    # Solid moss returns at either end of the partitions.
    for bound in (.50,zmax):
        y=np.linspace(-.193,3.527,s.n(13,6))[:,None]
        x=side_x(bound,y,k)+k*np.array([-.122,.122])[None,:]
        s.mesh('Hinge leaf',point(x,y,bound),wall_tint(x,y),MOSS)
    # The right rear docking plate projects from the opposite side.
    if k==1:
        y=np.linspace(-.13,3.527,s.n(13,6))[:,None]
        z=np.linspace(6.65,8.23,s.n(12,4))[None,:]
        x=1.431+.415*(z-6.65)+.052*field(y,z,3.76)
        s.mesh('Pollen wall return',point(x,y,z),wall_tint(x,y),MOSS)
    y=np.linspace(.0,1.,s.n(13,7))[:,None]
    a=np.linspace(-.5*pi,.5*pi,s.n(29,11))[None,:]
    # Side-room ceilings bend into the shell above curtains, preventing a
    # toy-box silhouette inside the aperture. Radius follows the inner shell.
    z=4.05+.012+np.sin(a)*3.986
    u=(np.maximum(.0,4.533**2-(z-4.05)**2))**.5
    x=k*mix(np.full_like(z,1.365),u,y)
    b=3.382+.343*np.sin(pi*y)+.072*field(x,z,2.11)
    s.mesh('Side room overhead',point(x,b,z),wall_tint(x,z),MOSS)
def framing(s):
    # Moss extends over the cut edge into each side room. Retain a dark
    # band of exposed wood where the living wall was cut and braced.
    s.group='25 Roots and fronds'
    for k in (-1,1):
        n=s.n(14,6)
        z,y=keyhole(n,n,.823,.018,1.723,.779)
        z=z[n:]+3.55;y=y[n:]
        x=side_x(z,y,k)-.14*k
        p=point(x,y,z)
        s.pipe('Bentwood frame',np.column_stack((p,.055+.011*np.sin(np.arange(len(p))*1.667))),
               '534935',WOOD,s.n(9,5),1,axis=RIGHT,rough=.051)
        if s.far:continue
        for i in range(n-3,n*2+2):
            root=p[i]
            q=UP*(.036+.064*sin(i*.77)**2)
            s.orb('Seep moss',root+q+.036*RIGHT*k,(.092,.081,.088),'538443',MOSS,8,5,ruffle=.096)
        for i in range(12):
            z0=2.67+i*.167
            y0=2.604+.091*sin(i*2.443)
            root=v(side_x(z0,y0,k)-.127*k,y0,z0)
            herb(s,root,length=.173+.172*sin(i*1.59)**2,seed=i)
    if s.far:return
    # Sparse hanging herbs break the edge of the deep wall.
    for i in range(16):
        x=-2.396+.238*i
        y=3.279
        z=wall_z(x,y)
        p=v(x,y,z-.058)
        q=p+v(.151*sin(i*2.3),-.407-.524*sin(i)**2,-.125)
        s.stroke('Runner',[p,mix(p,q,.363)-BACK*.105,q],[.018,.023,.009],
                   '477039',BARK,5,2)
        herb(s,q+UP*.126,length=.263,seed=i)
    # Recessed ladder to the medicine loft, out of the way of the bed.
    for d in (-1,1):
        s.stroke('Upright',[[ -2.63,.01,5.67+.19*d],[-2.387,1.53,5.786+.19*d],
                 [-2.19,3.34,5.957+.19*d]],.048,'745733',WOOD,8,2)
    for j in range(10):
        t=(j+1)/11
        p=mix(v(-2.63,.01,5.67),v(-2.19,3.34,5.957),t)
        s.stroke('Rung',[p-.232*BACK,p+.232*BACK],.037,'806441',WOOD,8,1,axis=RIGHT)
def nap(s):
    # Plant long, irregular moss at the transition from the arch to the
    # floor, never in the footway. The pod wall picks up only short fibres.
    if s.far:return
    s.group='31 Pinched moss'
    rng=np.random.default_rng(28815)
    for k in (-1,1):
        count=810
        z=rng.uniform(.841,4.811,count)
        y=rng.uniform(.031,2.993,count)
        frame=abs(z-3.55)
        arch=1.671+np.sqrt(np.maximum(.0,.93**2-frame**2))
        keep=(frame>.893)|(y>arch+.138)
        wave=np.sin(11.*z+.636*y)+.517*np.cos(y*4.87+z*.631)+.513*np.cos(24.*z+1.431*y)
        keep&=wave>-.491
        z=z[keep];y=y[keep]
        p=point(side_x(z,y,k)-.114*k,y,z)
        n=len(p)
        stretch=mix(.69,1.29,.5+.5*np.cos(7.*z+1.769*y))
        length=rng.uniform(.078,.202,n)*stretch
        w=rng.uniform(.014,.039,n)
        mid=point(-k*rng.uniform(.011,.041,n),w*.17,w*.131)
        side=point(-k*w*.216,w*.27,w)
        up=point(-k*w*.792,length,length*(.104+.281*np.cos(y*2.411+5.*z)))
        bristles(s,'Hanging nap',p,mid,side,up,'384e2d','799644')
        # Fold the tufts over into the hole, scattering on the lower corners.
        for sign in (-1,1):
            count=75
            z=3.55+sign*rng.uniform(.894,1.151,count)
            y=rng.uniform(.013,.609,count)
            p=point(side_x(z,y,k)-.124*k,y,z)
            wide=rng.uniform(.012,.029,count)
            up=point(-k*wide*.69,rng.uniform(.032,.141,count),-sign*wide*.91)
            bristles(s,'Pollen border',p,-k*wide[:,None]*RIGHT,
                wide[:,None]*BACK,up,'32412d','688049')
    count=1388
    x=rng.uniform(-2.47,2.81,count)
    z=rng.uniform(.582,6.951,count)
    w=.704+.161*np.sin(2.341*z+1.351*x)
    keep=(abs(x)>w)&(abs(z-3.55)>.674)&(x*x+(z-4.05)**2<3.491**2)
    keep&=(np.sin(z*7.91+x*2.77)+.474*np.sin(x*7.113)>.171)
    keep&=~((x>1.49)&(abs(z-4.97)<1.59))
    keep&=~((x>.04)&(abs(z-4.213-x)<1.123))
    keep&=~((x>-.7)&(x<.7)&(z<4.651))
    keep&=~((x<-.862)&(abs(z-3.514)<1.32))
    x=x[keep];z=z[keep]
    p=point(x,.0+.0093*field(x,z,.713,5.3)+.006*field(x,z,4.92,7.4),z)
    n=len(p)
    sign=np.sign(x)
    height=rng.uniform(.004,.024,n)
    w=rng.uniform(.009,.019,n)
    axis=point(-sign*.04,height*1.05,.077+.041*np.cos(7.*x+3.*z))
    bristles(s,'Softer bed',p,UP*height[:,None],w[:,None]*RIGHT,axis,'476638','889d46')

def decorate(s):
    reed(s)
    bedding(s)
    niches(s)
    chamber(s,-1)
    chamber(s,1)
    framing(s)
    import Alcove,Apothecary
    if hasattr(Alcove,'room'):Alcove.room(s)
    if hasattr(Apothecary,'kitchen'):Apothecary.kitchen(s)
    if hasattr(Apothecary,'cases'):Apothecary.cases(s)
    import Keepsakes
    Keepsakes.make(s)
    nap(s)
