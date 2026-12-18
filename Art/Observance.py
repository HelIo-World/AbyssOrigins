from Geo import *
import Basin
COVE='11 Shrine of wind'
GATE='12 Weeping sanctuary'
COILS='13 Unfurling ferns'
SILL='14 Verge stones'
OVER='15 Suspended roots'
CENTER=v(-6.59,1.15,4.924)
ARCH=v(13.45,4.226,16.316)
SIDE=unit([.952,0.,-.307]);AHEAD=np.cross(SIDE,Yup)
def at(x,y,z):
    return ARCH+x*SIDE+y*Yup+z*AHEAD
def local(p):
    return ARCH+np.asarray(p)@np.stack([SIDE,Yup,AHEAD])
def gate():
    rng=np.random.default_rng(351)
    # The canopy rises around a real opening and rolls over the top.
    a=np.linspace(-.5*pi,.5*pi,61)[None,:]
    shape=[
        [2.54,3.712,.312,-.2,.35],[2.38,3.683,.028,-.196,.289],
        [2.27,3.477,-.32,-.154,.236],[2.08,3.13,-.57,-.159,.194],
        [1.65,2.841,-.754,-.092,.134],[1.344,2.637,-.813,-.071,.1],
        [1.076,2.49,-.761,-.041,.061],[.908,2.413,-.597,-.033,.034],
        [.849,2.347,-.212,-.029,.017],[.859,2.346,.178,-.032,.025],
        [.882,2.223,.733,-.086,.036],[.851,2.076,1.262,-.18,.04],
        [.752,1.837,1.981,-.33,.085],[.656,1.356,2.392,-.46,.069],
        [.29,.73,2.641,-.642,.019],[.029,.051,2.796,-.49,.002]]
    r=spline(shape,3)
    h=np.linspace(0,1,len(r))[:,None]
    width,height,z,base,lean=[r[:,j:j+1] for j in range(5)]
    u=signed(np.sin(a),.841)
    cap=np.cos(a)**.681
    lv=height*cap
    x=width*u+cap*lean
    y=base+lv
    x+=.055*np.cos(7.*a+z*3.4)+.021*np.sin(12*a-8*h)
    y+=.054*np.cos(11*a+2.*z)+.041*np.cos(17*a-6.*z)
    d=z+.104*np.sin(7*a+z*2.67)+.071*np.cos(19.*a+2.6*z)
    d+=np.abs(u)**2*.191
    p=local(point(x,y,d))
    tint=palette('1e5342','7cac46',.716+.181*np.cos(7.*a+z*3.1)+.25*np.sin(4.54*a+6.*z))
    tint*=((1.-.923*soft(.34,.713,h))*(.878+.073*np.cos(a*31.-h*5.)))[...,None]
    sheet('Vault • ridged almond opening',p,tint,37,GATE,reverse=True)
    # Ribbed, earthward surface. The crown is seated in the larger tree behind it.
    for i in [-1,1]:
        for j in range(5):
            f=j/4.
            path0=[(2.447+f*.668,-.55,.047+f*.94,.62),(2.067+f*.846,.531,.26+f,.554),
                (2.004+f*.685,1.374,.345+f*1.52,.512),(1.677+f*.617,2.399,.288+f*1.33,.646),
                (1.149+f*.48,3.12,.242+f*1.421,.653),(.174+f*.144,3.298,.268+f*1.39,.593)]
            path=[(*at(x*i,y,z),r) for x,y,z,r in path0]
            tube('Plait of the vault',path,'2c6648',32,GATE,seg=17,k=4,rough=.164,seed=2*i+j,twist=1.73)
        for j in range(4):
            q=rng.uniform(.45,1.377)
            path0=[(1.772,1.71,.37,.297),(1.687,1.372,.19,.324),
                (1.701,.791,-.118,.368),(1.766+.126*j,.21,-.378,.274),
                (2.09+.61*j,.009,-.73-q,.216),(2.51+.719*j,-.411,-1.32-q,.033)]
            path=[(*at(x*i,y,z),r) for x,y,z,r in path0]
            tube('Willow • rooting stalk',path,'2c5848',32,GATE,seg=12,k=4,rough=.122,seed=j,twist=.932)
    # Soft, stepped floor in the recess.
    for i in range(4):
        place=at(0.,-.114+.028*i,-.395+.618*i)
        blob('Entrance flagstone',place,(.91,.17,.655),'245247',37,GATE,rng,segments=19,layers=8,depth=.049,power=.56)
    # Also close the recess below its sill. Neither grassy hill nor pale trunks
    # beyond it should show through between the receding flagstones.
    for i in (0,1):
        x=at(-.23+i*.422,.75,2.482+i*.19)
        blob('Rear of the hollow',x,(.787,1.436,.978),'071818',37,GATE,rng,segments=29,layers=13,depth=.089,power=.88)
    X=np.linspace(-1.26,1.26,21)[None,:]
    Y=np.linspace(-.56,2.4,31)[:,None]
    P=local(point(X,Y,1.957-X**2*.27+.066*np.sin(4.*Y+9.*X)))
    sheet('Cavity',P,'041511',37,GATE,reverse=True)
    # Main suspended green fibres and outer ribbons, tapering right down to the ground.
    for j in range(97):
        x=rng.uniform(-2.356,2.4)
        q=x/2.46
        top=3.57*max(.1,1.-q*q)**.487
        l=top-rng.uniform(.081,.506)
        inner=soft(1.34,.506,abs(x))
        l-=inner*2.063
        s=rng.uniform(.035,.788)
        l=max(l,.43)
        a=rng.uniform(.011,.103)
        dz=rng.uniform(-.341,.156)
        bend=rng.uniform(-.174,.177)
        path=[]
        for t in np.linspace(0.,1.,9):
            y=top-.141-l*t
            d=.061-.859*soft(.0,.433,t)+dz-.19*t+.036*sin(t*pi*2+s*19.)
            d-=.233*inner*soft(.0,.481,t)
            u=x+.046*cos(6*t+j)+t*bend
            path.append((*at(u,y,d),(.004+(.041+.031*s)*(1.-t)**.67)))
        tube('Stream of foliage',path,palette('28693e','72a63e',rng.random()),38,GATE,seg=6,k=2,rough=.111,seed=j,twist=1.38)
    # Curving stem over the aperture and a thin second returning stem.
    for l in [0.,.12]:
        path=[(*at(x,y+l,-.985-.046*sin(6*x)),r) for x,y,r in [
            (-1.15,2.45,.052),(-.574,2.53,.021),(-.225,2.343,.015),(.152,2.279,.018),(.751,2.44,.024),(1.086,2.633,.033)]]
        tube('Lintel vine',path,'544c33',38,GATE,seg=8,k=4)
def memorial():
    rng=np.random.default_rng(4052)
    # A quiet, low sandstone oval encircled by leaning stalks and a braid.
    a=np.arange(56)[None,:]*pi/28.
    profile=[(-.223,1.313,.588),(-.069,1.321,.623),(.022,1.287,.61),(.114,1.266,.607),
        (.179,1.217,.594),(.199,1.134,.534),(.209,.615,.33),(.21,.006,.003)]
    y,rx,rz=[spline(profile,2)[:,i:i+1] for i in range(3)]
    p=point(rx*signed(np.sin(a),.58),y+.014*np.cos(6*a)*rx,rz*signed(np.cos(a),.631))+CENTER
    tint=palette('67593c','d8bc88',soft(-.031,.207,y)+.089*np.cos(7.*a+y*5.))
    sheet('Remembrance • low altar',p,tint,39,COVE,True)
    # Short seam through the top surface.
    for row in range(4):
        x=rng.uniform(-.872,.9)
        path=[]
        for j in range(7):
            u=j/6.
            pt=CENTER+point(x+.076*sin(8.*u+row*6.),.209+.008*cos(7*u),-.54+u*.46)
            path.append((*pt,.006*(1.08-u)))
        tube('Weather line',path,'98744d',39,COVE,seg=4,k=1)
    crown=CENTER+v(.044,1.96,.018)
    for i,(x,z) in enumerate([(-1.445,-.63),(-.127,-.89),(1.422,-.552),(.785,.774),(-.736,.767)]):
        base=Basin.landpoint(x+CENTER[0],z+CENTER[2],-.13)
        path=[]
        for j in range(9):
            u=j/8.
            pt=mix(base,crown,u)+v(.018*sin(u*pi*3+i),.0,.016*cos(9.*u+3*i))
            path.append((*pt,mix(.022,.014,u)))
        tube('Reed hoop %d'%i,path,'747138',39,COVE,k=2,seg=9,rough=.039,seed=i)
        for k in [.678,.795]:
            ring=[(*mix(base,crown,k+j*.0054),.024) for j in range(4)]
            tube('Copper binding',ring,'936037',39,COVE,k=2,seg=8)
    for i in range(9):
        a=i*2.4
        end=rng.uniform(.427,.988)
        dx=.136*sin(a);dz=.11*cos(a)
        tip=crown+[dx,-end,dz]
        path=[(*crown,.0085),(*(crown+v(dx*.76,-.226,dz*.61)),.0074),(*tip,.0048)]
        tube('Prayer thread',path,'674330',39,COVE,seg=5,k=3)
        for j in [0,1,2]:
            pos=mix(crown,tip,.486+j*.13)
            blob('Amber bead',pos,(.018,.027,.018),'c7a446',39,COVE,rng,segments=6,layers=5,power=.862)
        r=rng.uniform(.021,.045)
        blob('Remembrance bell',tip,(r,1.82*r,r),'b5aca5' if i%2 else '7a7977',39,COVE,rng,segments=8,layers=6,power=.83)
    for j in range(5):
        q=[(crown+v(.039*sin(a),-.093+.007*j,.038*cos(a))) for a in np.arange(10)*pi/5.]
        tube('Bound reed',[(x,y,z,.0085) for x,y,z in q],'ac8e42',39,COVE,k=2,seg=6,guide=(0,1,0),periodic=True)
def bud():
    rng=np.random.default_rng(997)
    for j,(x,z) in enumerate([(-3.8,-1.53),(-2.629,1.09),(.156,.786),(3.99,2.6),(4.88,4.45),
            (-5.47,6.81),(-2.3,12.8),(3.485,15.334),(5.7,8.192),(6.159,6.2),(-3.14,-4.78),
            (-5.48,4.21),(-7.78,3.98),(1.178,-2.15),(5.283,-1.1),(-7.29,14.2),
            (10.24,11.68),(13.78,12.1),(12.22,15.621)]):
        h=Basin.height(x,z)
        for k in range(rng.integers(2,5)):
            s=rng.uniform(.634,1.51)
            a=rng.uniform(0.,pi*2)
            R=v(cos(a),0.,sin(a))
            height=.446*s
            start=v(x,h-.066,z)
            top=start+v(0.,height,0.)+R*(.127*s)
            track=[(*start,.013*s),(*(mix(start,top,.495)-.049*R),.012*s),(*(mix(start,top,.847)+.009*R),.009*s)]
            r=.078*s
            for i,t in enumerate(np.linspace(0,1,22)):
                phi=t*pi*2.92
                pos=top+Yup*r*(1.-t*.784)*sin(phi)+R*r*((1.-t*.784)*cos(phi)-1.)
                track.append((*pos,(.009+.006*t)*s))
            tube('Crozier',track,'346e32',38,COILS,seg=7,k=1,twist=.5)
            for n in (0,1,2):
                q=.355+n*.157
                t=mix(start,top,q)-R*.021
                reach=.076*s
                f=(2*n+1)*cos(j*2.13)+a
                tip=t+reach*v(sin(f),.623,cos(f))
                r=tip-t
                leaf('Unfurling leaf',[t,t+r*.45+Yup*.017,t+r*.834+Yup*.012,tip],[.002,.019,.01,.001],'56903a',38,COILS,Yup)
def vergemounds():
    rng=np.random.default_rng(10033)
    for i,(x,z,r) in enumerate([(-1.1,5.2,.43),(3.27,6.49,.561),(1.18,8.56,.281),(-3.95,9.291,.613),
          (-3.061,14.71,.281),(5.31,9.886,.971),(1.049,1.34,.278),(5.127,1.362,.338),
          (7.465,7.466,.56),(11.711,9.77,.74),(12.706,15.38,.429),(-4.8,3.33,.858),
          (-6.1,-2.493,.535),(-5.941,-4.311,.783),(6.766,-3.196,.907),(7.981,-6.331,1.131),
          (4.773,16.85,.971),(-8.541,11.388,1.747),(-9.176,17.85,1.01),(-10.563,16.58,.942),
          (9.331,1.849,1.43),(3.947,22.01,1.866),(-3.751,22.452,1.866),(-5.61,21.91,.96),
          (-7.33,21.62,1.516),(5.746,-9.461,1.018),(5.532,-9.93,1.711)]):
        for j in range(5):
            u=x+r*rng.uniform(-1.19,1.19)*(j!=0);w=z+r*rng.uniform(-1.12,1.12)*(j!=0)
            length=r if j==0 else r*rng.uniform(.235,.696)
            origin=Basin.landpoint(u,w,-.176*length)
            rr=(length*1.12,length*rng.uniform(.45,.826),length*.876)
            blob('Moss moraine',origin,rr,'326947',34,SILL,rng,segments=13,layers=9,depth=.193,power=.63,lean=.274)
def make():
    memorial();gate();bud();vergemounds()

