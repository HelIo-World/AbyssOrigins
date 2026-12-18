"""Waterfall shelves on the verge of the fifth layer.
The parent world supplies the water plane at local y=0 and the plume.
The colour ramp follows Thresholds 023, 024 and 069."""
from Cleft import *

BASALT=('242738','303747','374553','536477','8496a6')
RIME=('223448','314961','597590','9cbcc2','dce6e3')

def table(s,level,rear,brink,width,front,base,seed):
    def shape(u):
        return brink+.582*u*u+.19*np.cos(4.351*u+seed)+.076*np.sin(9.311*u-1.39*seed)+.082*u
    # One uninterrupted surface curls around the lip. The long ribbons in
    # front are allowed to separate, but the lip always follows the top.
    def geometry(u,t):
        u,t=np.broadcast_arrays(u,t)
        arc=soft(.44,.754,t)
        plunge=((t-.431)/.569).clip(.0,1.)
        depth=mix(shape(u),front+.269*u*u,1.-np.exp(-3.447*plunge))
        depth=np.where(t<.431,mix(rear,shape(u),t/.431),depth)
        x=width*u*(1.-.062*arc)+.071*plunge*np.sin(t*7.891+u*4.15+seed)
        y=level+.029*np.cos(19.21*u-4.*t+seed)-((level-base)*plunge**2.041)
        z=depth+.036*np.sin(25.144*u+seed)+.019*np.sin(43.72*u-.27*seed)+.04*np.cos(16.*t+seed+u*13.)*arc
        return point(x,y,z)
    u=np.linspace(-1.,1.,s.n(86,27))[None]
    t=np.linspace(.0,1.,s.n(32,12))[:,None]
    p=geometry(u,t)
    c=hue('2b3148','4e5677',.43+.24*np.cos(6.71*u+2.*t)+.24*np.cos(46.999*u-6.*t+seed))
    pale=.463+.097*np.cos(87.421*u+3.*t)+.139*np.sin(24.*u+seed)+.127*np.cos(46.*u+3.*t+seed)
    c=hue(c,'b7bbd7',(.071+.91*soft(.4,.97,t))*pale.clip(.072,.96))
    s.mesh('Overfall',p,c,FALL,st=curve_uv(u*width,t*(level-base)),weight=-1.)
    if s.far:return
    for j in range(44):
        rng=np.random.default_rng(3287+j+round(129*seed))
        u0=(j+.31+.264*sin(j))/22.-1.
        delta=rng.uniform(.008,.077)
        plane=delta*np.linspace(-1.,1.,4)[None]/width
        a=rng.uniform(.349,.821)
        t=np.linspace(a,a+rng.uniform(.181,.631),s.n(21,7)).clip(.0,1.02)[:,None]
        t=np.linspace(t[0,0],t[-1,0],len(t))[:,None]
        T=(t-t[0])/(t[-1]-t[0])
        b=np.sin(pi*T).clip(0.,1.)
        u=u0+.009*T*np.cos(16*t+j)+plane*(.02+.922*b**.79)
        P=geometry(u,t)
        P+=FRONT*(.007+.021*b+rng.uniform(.04,.13)*soft(.369,.986,t)*b)[...,None]
        P+=UP*(.008+.02*b)[...,None]
        c=hue('4e5775','cad0e3',.163+.302*b+.148*soft(.77,.93,t)+.137*np.sin(33*u+seed))
        s.mesh('Cold stream',P,c,FALL,st=curve_uv(u*3.,t*2.91),weight=-1.)
    # Intermittent white water and tiny raised drops near the impact point.
    for j in range(72):
        rng=np.random.default_rng(618+j+round(139*seed))
        u=rng.uniform(-.943,.933)
        p=geometry(u,1.)
        p[1]=max(.028,base+.239)
        p[2]-=rng.uniform(.02,.173)
        size=rng.uniform(.041,.169)
        s.orb('Spume',p,(size*1.441,.711*size,1.337*size),'a5adc9',FALL,7,4,
            ruffle=.243,weight=-1.)
        if j%3==0:
            q=p+FRONT*size+.61*UP*size
            tip=q+UP*rng.uniform(.134,.341)+FRONT*rng.uniform(.014,.054)
            s.stroke('Froth', [q,tip], [size*.271,.005], '9ba3c4',GLASS,4,1)
            s.orb('Drop',tip+.097*UP,(.021,.036,.019),'b3bdd9',GLASS,6,4)
def ice_shard(s,p,h,r,angle,seed,cap=True):
    axis=arm(angle)
    drift=.03*axis
    lean=h*(.124+.192*cos(2.44*seed))*axis
    y=h*(.856+.237*sin(seed*1.74))
    q=p+UP*y+lean+drift
    path=[[*(p-.71*UP),r,1.214*r],[*(p+UP*(y*.211)+lean*.269),r*1.01,r*1.144],
            [*(p+UP*(y*.816)+lean*.673),r*.756,r*.827],[*q,r*.68,r*.663]]
    pillar(s,'Sheared basalt',path,.471+seed,'1b1f2c','485469',s.n(8,5),tilt=.326*cos(seed),grain=.037)
    if cap:
        frame=rot_y(angle)@rot_x(.21+.176*cos(1.39*seed))
        cr=r*(.863+.217*cos(seed*1.65))
        cap_centre=q+UP*(.112*r)
        s.flake('Crazed snow',cap_centre,frame,cr,1.08*cr,.317*r,'7986a5','d8e0e1',ROCK,.4+seed)
        for sub in range(s.n(4,1)):
            step=arm(angle+.24*sub)*r*(.39+.139*sub)+UP*r*(.053*sub-.121)
            qh=cap_centre+step
            w0=.337*r+.079*cos(1.324*sub+seed)
            s.vein('Splinter',qh,UP*(.254+.873*sin(seed+sub*1.756)**2)*cr+
                   arm(angle+2.)*w0,w0,BASALT if sub%2==1 else RIME,ICE,broken=sub%3==1,seed=seed+2.*sub,prongs=6,jewel=False)
        if s.far:return
        for m in range(4):
            b=seed+2.39*m
            q0=q+arm(b)*r*.503-.04*UP
            s.flake('Snow scallop',q0,frame,.37*r,.49*r,.214*r,'617f9b','c5cdda',ROCK,m+b)
            for n in range(4):
                q1=q0+arm(b-.421+.305*n)*r*.251
                delta=arm(b)*r*.194-r*UP*(.317+.759*cos(n*1.21+b)**2)
                s.vein('Icicle',q1,delta,.136*r,RIME,ICE,seed=.131*n+b,prongs=5,jewel=False)
def tide(s):
    s.group='51 Terrace at the sea'
    # The contact patch extends beneath the main water plane; slate is
    # protected from z fighting at the edge by the lip of the lower pool.
    core=[[.0,-1.571,.943,3.934,1.914],[-.067,.27,.919,3.963,1.089],
          [.13,1.988,1.007,3.633,1.321],[-.024,2.557,1.193,3.481,1.113],
          [-.16,4.964,1.316,3.357,.796]]
    pillar(s,'Water ramp',core,.617,'181a26','414667',s.n(13,8),tilt=.03)
    face=[[.061,-.918,.53,3.317,1.823],[.017,.347,.23,3.544,1.282],
          [.08,1.827,.248,3.431,1.224]]
    pillar(s,'Mid ledge',face,2.056,'1c1d2a','454861',s.n(16,9),tilt=.019)
    for j in range(11):
        x=j*.619-3.142
        p=v(x,.0,2.314+.343*sin(j))
        ice_shard(s,p,5.977+.766*cos(1.29*j)+.911*cos(.741*j),.651+.166*cos(3.191*j),.839+j*1.162,j*1.673)
    for sign in (-1,1):
        bank=[[sign*2.901,.114,.18,.619,.567],[sign*3.12,2.013,-.178,.589,.747],
             [sign*2.862,3.019,-.217,.54,.566],[sign*2.88,4.568,.027,.485,.421],
             [sign*2.89,5.621,.256,.309,.395]]
        pillar(s,'Wet ledge',bank,sign*3.265,'272837','637384',s.n(8,5))
    s.group='52 Twin cataracts'
    table(s,5.647,2.271,.207,2.946,-.667,1.922,1.893)
    table(s,2.147,.053,-1.38,3.103,-2.174,-.266,.763)
    s.group='53 Broken shore'
    edge=[
      (-2.908,1.353,8.713,.831),(-3.673,.146,9.131,.937),(-4.437,1.043,6.72,.859),
      (-4.736,-.923,5.069,.827),(-3.611,-1.174,4.672,.619),(-3.056,-1.452,2.839,.477),
      (-3.437,-2.122,2.219,.676),(-2.892,-2.454,1.497,.441),(-4.121,-2.474,2.981,.773),
      (3.018,1.156,6.483,.861),(3.297,.179,7.913,.767),(4.783,1.438,8.884,.667),
      (4.173,-.352,6.091,.921),(3.018,-.686,3.76,.617),(3.815,-1.176,3.981,.791),
      (4.991,-1.694,4.592,.637),(3.413,-1.785,2.513,.673),(2.742,-2.491,1.86,.569),
      (4.278,-2.413,1.276,.939)]
    for i,(x,z,h,w) in enumerate(edge):
        p=v(x,-.14,z)
        a=np.sign(x)*(1.844+.72*cos(i))
        ice_shard(s,p,h,w,a,i*2.718+1.147,cap=(i%4!=3))
        if i%3==1 or i%4==3:
            q=p+arm(a)*.611*w
            s.vein('Slanted rime',q,arm(a)*1.242+UP*h*.976,w*.893,BASALT,ICE,broken=True,
               seed=.319*i,prongs=7,jewel=not s.far)
        for j in range(s.n(6,2)):
            tilt=1.419*j+3.268*i
            q0=p+.554*w*arm(tilt)
            rise=h*(.286+.537*cos(tilt)**2)
            q1=q0+UP*rise+arm(tilt)*(.75+.384*cos(1.4*j))+RIGHT*np.sign(x)*.212
            d=w*(.291+.194*sin(j+1.119*i)**2)
            teeth=[[*(q0-.41*UP),d,d*1.07],[*mix(q0,q1,.769),d*.784,d*.618],[*q1,d*.241,d*.081]]
            pillar(s,'Serrac',teeth,tilt,'151628','6b7388',s.n(6,4),tilt=.437)
    s.group='54 Edge of the sea'
    for i in range(s.n(69,17)):
        rng=np.random.default_rng(714+i)
        a=i*2.399
        p=v((4.936+.43*cos(3.5*i))*sin(a),rng.uniform(-.317,-.036),3.046*cos(a)+.149)
        if abs(p[0])<2.473 and p[2]<.0:continue
        r=rng.uniform(.318,.896)
        s.stone('Pack',p,(r,r*.584,1.131*r),'273046','9eafc5',ICE,i,s.n(10,5),s.n(5,4),dip=.186)
        if s.far:continue
        for j in range(3):
            b=a+2.399*j
            q=p+arm(b)*r*.666+.146*r*UP
            size=r*rng.uniform(.132,.59)
            s.flake('Floe',q,rot_x(.21*sin(1.19*j+i))@rot_y(b),size,size*1.21,.489*size,'304151','b0c2d2',ICE,b)
