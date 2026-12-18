"""The narrow weathered markers and the low field of white flowers.
Local reference numbers Hideout 05, 14 and cast 129.
"""
from Sprigs import *

def marker(s):
    s.group='01 Water-worn stone'
    # A fissure in the front face, broad chips along the outer arrises.
    a=np.array([[-.94,-.76],[-.86,-.941],[-.59,-.966],[-.074,-.96],[.018,-.841],
               [.117,-.97],[.704,-.95],[.876,-.79],[.946,-.421],[.932,.621],[.806,.858],
               [.37,.917],[-.679,.938],[-.926,.719],[-.964,-.21]])
    t=np.array([-.14,.029,.171,.336,.415,.457,.522,.641,.768,.841,.913,.952,.985,.997])
    if s.far:
        a=a[[0,1,3,5,7,9,10,12,13]]
        t=t[[0,2,4,8,11,13]]
    t=t[:,None]
    u,w=a[:,0][None,:],a[:,1][None,:]
    stain=field(u+2.16*w,t,2.672,7.11)
    chip=field(u-1.37*w,t,6.14)
    edge=np.exp(-((t-.441)/.047)**2)
    taper=(1.-.096*t-.066*edge+.054*stain+.033*chip)
    x=.148*u*taper+.024*t+.008*t*t
    z=.124*w*taper-.029*t
    y=1.103*t+.021*chip+.014*stain+.013*u
    y-=.044*soft(.86,1.,t)*soft(.6,1.,u)
    pos=point(x,y,z)
    sides=soft(.431,.878,u)
    base=hue('736f5d','b9b79c',.48+.42*stain+.317*chip+.279*t)
    base=hue(base,'244e39',.52*soft(.43,.06,t+.05*chip)+.21*sides)
    base=hue(base,'35473d',.88*soft(.05,.02,abs(u-.018))*soft(.741,.922,t))
    # Dark fissure dies into the lower face halfway up the shaft.
    pos[:,:,2]-=.014*np.exp(-((u-.018)/.03)**2)*soft(.78,.56,t)
    if not s.far:
        pos[:,:,0]+=.016*soft(.91,.998,np.abs(u))*field(w,t,16.31)
        pos[:,:,2]+=.022*soft(.91,.945,np.abs(w))*field(u,t,12.17)
        pos[:,:,0]+=np.exp(-((t-.522)/.049)**2)*.013*u
        pos[:,:,1]+=.013*stain
        base=hue(base,'514939',.473*soft(.392,.773,field(u+w*2.17,t,6.94)))
    # Semi-hard edges match the broad cut of the original sandstone.
    normals=norm(point(u**7,.142*chip,w**7))
    s.mesh('Rainstone',pos,base,ROCK,loop=True,n=normals,flip=True)
    q=pos[-1].mean(0)+.016*UP
    p=mix(pos[-1],q,np.array([.0,.135,.994])[:,None,None])
    s.mesh('Worn top',p,hue('b2ac90','d8c79f',np.array([[.0],[.87],[.53]])),ROCK,loop=True,n=colors(UP,p),flip=True)
    s.group='02 Lichen'
    # One side has been covered by the flowering ground. The front groove
    # remains readable even when neighbouring stones are y-rotated.
    s.orb('Fern moss',v(-.078,1.094,.003),(.088,.037,.098),'558947',MOSS,s.n(12,6),s.n(8,4),power=.723,ruffle=.173)
    for i in range(s.n(22,5)):
        x=-.114+.047*sin(5.722*i)
        p=v(x,1.104-.306*(i/22)**1.3,.065+.041*cos(5.2*i))
        s.orb('Lichen',p,(.035,.038,.044),hue('347348','8aba53',cos(4.92*i)**2),MOSS,
              s.n(7,5),s.n(5,3),ruffle=.186)
    for i in range(s.n(23,5)):
        a=2.399*i
        p=arm(a)*.121-UP*.064
        q=p+arm(a)*(.071+.094*sin(3*i)**2)+(.136+.152*cos(2.07*i)**2)*UP
        s.blade('Sward',p,q,.026,side(a),'295139','679b4e',bend=.029*UP,cols=3,steps=4)
    for j in range(s.n(2,1)):
        c=v(-.068-.074*j,1.162+.027*j,-.062+.074*j)
        s.stroke('Small stem',[c-UP*.092,c],.004,'47723b',LEAF,5,1)
        flower(s,c,.059-.015*j,norm(UP+.425*FRONT+.173*RIGHT),.9+j,s.n(2,0))
    if s.far:return
    for i in range(17):
        a=i*2.3991
        q=v(-.08,1.111,.037)+arm(a)*.045
        s.blade('Liverwort',q,q+arm(a)*(.055+.022*cos(i*1.6))+.043*UP,.028,side(a),
              '39693a','9bc764',bend=UP*.031,cols=3,steps=4)
def bamboo(s,base,tip,r,n,tint):
    unit=norm(tip-base)
    R=rotate(unit)
    s.stroke('Culm',[base,tip],[r*1.083,r*.864],tint,BARK,s.n(8,5),1)
    for k in range(1,n):
        q=mix(base,tip,k/n)
        if s.far and k%2==0:continue
        s.lathe('Raised node',q,[(-.013,r*.981),(-.006,r*1.21),(.003,r*1.24),(.011,r)],
                '8b7542',BARK,s.n(8,5),1,R)
def resting(s):
    s.group='01 Straw dais'
    # Wrapped grass platform, its upper edge almost taut and lower corners
    # brushed outward over the white layer of flowers.
    a=np.linspace(.0,TAU,s.n(102,22),endpoint=False)[None,:]
    y=np.array([-.033,.049,.172,.266,.313,.322,.331])[:,None]
    d=np.array([1.,1.,.997,.981,.947,.801,.0003])[:,None]
    t=y/.331
    d=d+.012*np.sin(32*a+.87*t)*(1.-t)
    x=1.157*d*signed(np.sin(a),.35)
    z=.536*d*signed(np.cos(a),.39)
    y=y+.006*np.sin(15*a-.46*t)*d+.008*np.sin(5*a+1.23*t)*d
    p=point(x,y,z)
    tint=hue('997546','d1b57e',.12+.81*t+.082*np.cos(a*32))
    s.mesh('Golden cotton',p,tint,FABRIC,loop=True)
    if not s.far:
        s.stroke('Frayed edge',p[3],.005,'b99a5c',THREAD,5,1,True,axis=UP)
    s.group='02 Field of white'
    rng=np.random.default_rng(53123)
    # A double row around the platform. Soft underlay fills gaps at distance.
    a=np.linspace(0.,TAU,s.n(98,34),endpoint=False)[None,:]
    t=np.linspace(0.,1.,s.n(8,4))[:,None]
    x=(.977+t*.408)*signed(np.sin(a),.326)
    z=(.456+t*.369)*signed(np.cos(a),.355)
    y=-.035+.074*np.sin(t*pi)**.61+.013*np.cos(a*31+t*4)
    c=hue('a2a29a','d4cfca',.15+.71*np.sin(t*pi))
    s.mesh('White bank',point(x,y,z),c,FABRIC,loop=True)
    count=s.n(337,103)
    for i in range(count):
        a=2.399963*i
        # Larger intervals along the flat sides use a superellipse projected
        # from the diamond, to avoid a high density on the corners.
        x=1.22*signed(np.sin(a),.592)
        z=.635*signed(np.cos(a),.585)
        scale=(abs(x/1.224)**5+abs(z/.656)**5)**(-.2)
        offset=rng.uniform(-.109,.123)
        q=v(x*(scale+offset),.049+.047*rng.random(),z*(scale+offset*1.71))
        n=norm(UP+rng.uniform(.067,.49)*arm(a)+rng.uniform(-.218,.216)*side(a))
        flower(s,q,rng.uniform(.079,.109),n,a,s.n(1 if i%8==0 else 0,0))
    s.group='03 Bamboo shelter'
    poles=[]
    for i in range(4):
        a=TAU*(i+.5)/4+.091
        p=v(.373*sin(a),-.127,.731*np.sign(cos(a)))
        tip=arm(a)*.042+UP*(2.339+.057*cos(a))
        bamboo(s,p,tip,.022,8,['817e3b','91853d','6d7a3b','6d7734'][i])
        poles.append((p,tip))
    for i,(p,tip) in enumerate(poles):
        c=mix(p,tip,.585)
        for k in (-1,1):
            if (i==0 and k<0) or (i==3 and k>0):continue
            q=v(1.271*k,-.074,.698 if i in (0,3) else -.688)
            bamboo(s,q,c+UP*.043,.018,6,'68743a')
        for k in range(s.n(7,2)):
            q=c+(k*.012-.036)*UP
            s.ellipse('Grip',q,.032,.039,.009,'765336',THREAD,(RIGHT,BACK),10,4)
    for i in range(s.n(7,2)):
        s.ellipse('Main binding',UP*(2.185+.014*i),.087,.081,.011,'6a502f',THREAD,(RIGHT,BACK),12,4)
    s.group='04 Hanging treasures'
    if s.far:return
    for i in range(7):
        q=arm(i*2.399)*.079
        bottom=q+UP*(1.453+.31*cos(i*.877)**2)
        s.stroke('Hanging line',[q*.53+UP*2.213,q+UP*1.902,bottom],.004,'735632',THREAD,4,2)
        col1=['dba458','8e8359','5a6968','839075','766c8a','a3705e','49857c'][i]
        s.orb('Banded stone',bottom,(.025,.043+.039*sin(i)**2,.023),col1,ENAMEL,10,7)
        s.ellipse('Ring',bottom+UP*.026,.034,.031,.004,'9a8353',BRONZE,(RIGHT,BACK),10,4)
        for j in range(3):
            d=q+UP*(1.881+.069*j)
            s.orb('Bead',d,(.012,.017,.013),col1,ENAMEL,7,5)
