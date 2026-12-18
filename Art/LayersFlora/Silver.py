"""A school in the shallow pool and dark spiked eggs on its far wall.
Vertex movement is computed from the same rest frames in Tidevine.hlsl."""
from Bramble import *
radius=6.24
lake=v(0.,-.45,8.42)
def shell(s,spawn,size,axis,phase,shade):
    # A handful of russet plates wrapping a pearl. The submerged end is
    # wide enough to sit against both banks even on the steep broken ridges.
    t=np.array([-.24,.061,.206,.487,.713,.884,1.])[:,None] if not s.far else np.array([-.237,.221,.995])[:,None]
    m=s.n(8,4);b=np.arange(m)[None,:]*TAU/m+phase
    a=norm(np.cross(UP,axis));u=norm(np.cross(axis,a))
    turn=b+.386*t
    y=size*(.012+.46*(1.-np.maximum(0.,t)**1.44)**.868)*(.904+.096*np.cos(3.*b+phase))
    p=spawn+size*(t*axis+(.177*t*t)*UP+.113*t*t*a*sin(phase))[:,None,:]
    p=p+(np.sin(turn)*y)[...,None]*u+(np.cos(turn)*y)[...,None]*a
    c=hue('321e2b','aa4f40',.056+.49*t+.131*np.cos(b)+.156*np.cos(3.*b+phase)+.207*shade)
    c=hue(c,'dc9071',.593*soft(.61,.976,t))
    s.mesh('Russet lancet',p,c,CLUTCH,loop=True,st=curve_uv(np.cos(3*b),t))
    if not s.far:
        # Nesting lip flares into the bark instead of ending on a disk.
        ring=np.array([[.13,.141],[.49,.147],[.605,.056],[.81,-.099]])
        T=ring[:,1:2];R=ring[:,0:1]*(1.+.162*np.cos(3*b+.97))
        q=spawn+size*((np.cos(b)*R)[...,None]*a+(np.sin(b)*R)[...,None]*u+T[...,None]*axis)
        q-=UP*size*.029
        c=hue('33222b','795c52',soft(-.18,.114,T)+.214*np.cos(3*b))
        s.mesh('Bud scales',q,c,Xylem,loop=True,weight=-7.)
def wall(u,v):
    # The clutch clings to the dark inner face of a torn cup. A handful
    # of heavy folds carry the silhouette, finer grain lies on that surface.
    x=5.67*u+.127*np.sin(v*2.87+u*1.8)+.133*v*np.sin(11.79*u+v)
    edge=3.966+1.34*np.sin(u*3.2-.531)+.37*np.cos(9.2*u)
    edge+=.309*np.sin(15.41*u)+.155*np.sin(29.*u+.698)-.137*np.cos(19.73*u)
    edge-=.775*np.exp(-((u+.239)/.087)**2)+.531*np.exp(-((u-.443)/.061)**2)
    y=-1.09+v*edge+.169*v*np.sin(5.*u+2.4*v)
    z=12.646-2.69*u*u-.637*v*v+.367*np.cos(v*4.816+u)
    z+=.063*np.cos(23.46*u+1.89*v)+.142*np.sin(v*12.4+u*1.77)
    z-=.344*np.sin(u*7.87+v*3.)+.123*np.sin(14.7*u-v*1.63)
    z+=.035*np.sin(v*48.+6.3*u)*np.cos(8.37*u-4.29*v)
    return point(x,y,z)

def eggs(s):
    count=s.n(87,43)
    turns=s.n(37,17)
    u=np.linspace(-1.,1.,count)[None,:];t=np.linspace(0.,1.,turns)[:,None]
    p=wall(u,t)
    shade=hue('253047','697e7d',.54+.16*np.sin(23.*t+3.53*u)+.086*np.cos(59*u+8*t)+.171*np.cos(23.*u))
    shade=hue(shade,'263438',.464*soft(.1,-.32,p[...,1]))
    s.mesh('Undercut bank',p,shade,Xylem,st=curve_uv(u,t),flip=True,weight=-5.)
    last=wall(u[0],1.)
    down=wall(u[0],0.)
    fill=last+point(0,.063+.094*np.sin(19*u[0]),.561+.391*np.sin(u[0]))
    slope=mix(last,down,.421)+BACK*1.268
    far=mix(last,down,.862)+BACK*1.147
    rim=np.stack((last,fill,slope,far,down))
    var=hue('42493b','909457',np.array([.621,.81,.42,.2,.094])[:,None]+np.cos(53*u)*.142)
    s.mesh('Shaded hummock',rim,var,TURF,flip=True)
    # Split buttresses fold around the two ends and grow back into the shore.
    for sign in (-1,1):
        for j in range(5):
            v0=(1.,.814,.45,.589,.971)[j]
            t=np.linspace(0.,v0,s.n(17,8))
            r=sign*(.958-.07*(4-j)*(.96-t)**2+.067*np.cos(3.83*j+2.5*t))
            on=wall(r,t)+point(-.182*sign*np.sin(3.86*t+j),.0,-.167-.29*np.cos(2.811*j+t))
            # Keep their lower forks in the pond.
            on+=point(sign*.19,np.zeros_like(t),-.864)*(1.-t[:,None])**2
            radius=(.891-.161*j)*(1.-.73*t/v0)*(.87+.15*np.sin(11.*t+3.74*j))
            column(s,'Buttress scales',on,radius,n=s.n(11,5),bias=RIGHT,rough=.143,twist=.669)
            if j in (0,1,3):
                k=len(on)-2
                leafgroup(s,on[k]+FRONT*.137,(.913-.092*j),41+sign*4+j,FRONT*.671+UP*.521)
                s.orb('Attached cushions',on[k],[.46,.39,.55],'586440',TURF,s.n(11,6),s.n(6,4),ruffle=.26)
            if not s.far:
                for k in range(2,12,3):
                    a=(2.199*j+4.167*k)*sign
                    r=radius[k]
                    q=on[k]+r*(FRONT*.47+RIGHT*.258*sin(a))
                    leafgroup(s,q,r*.765,72*j+k,arm(a))
    # Dark, broken ridges follow the growth rather than making level rows.
    rng=np.random.default_rng(118)
    for j in range(34):
        a=rng.uniform(-.993,.846)
        b=min(a+rng.uniform(.137,.78),.994)
        base=rng.uniform(.173,.928)
        r0=rng.uniform(.027,.082)
        if s.far and r0<.056:continue
        t=np.linspace(.0,1.,s.n(24,10))
        r=a+(b-a)*t
        y=base+.026*np.cos(1.71*j+r*4.33)+.017*np.sin(16.4*r+2.73*j)+.023*t
        spine=wall(r,y)
        w0=r0*(.057+.94*np.sin(pi*t)**.761)*(.85+.19*np.sin(31.*r+2.449*j))
        column(s,'Torn phloem',spine,w0,n=s.n(5,3),bias=UP,rough=.137)
    # Furrows come together into a moss lip where water and air meet.
    e=np.linspace(-1.,1.,s.n(74,36))
    crest=wall(e,1.)+BACK*.071
    column(s,'Lichen lip',crest,.144+.054*np.cos(23.6*e),TURF,n=s.n(8,5),bias=UP,rough=.149)
    for j,x in enumerate([-.977,-.807,-.658,-.489,-.422,-.14,.092,.156,.341,.507,.821,.915]):
        h=wall(x,1.)
        r=.216+.113*sin(j*13.01+1.9)
        if j%3!=0:thorns(s,h+.134*BACK,j+.31,.457+.391*sin(11*j)**2,j,sharp=.224)
        leafgroup(s,h,r*1.469,j+81)
        if not s.far:
            for k in range(3):
                a=x-.083+.048*k
                leafgroup(s,wall(a,1.)+.03*UP,r*(.467+.26*k),j*6+k+421)
    # Tendrils spill out only at sheltered creases. Short waxy leaf pairs
    # hang from each stem. Their root and the crest never part in the wind.
    for j,x in enumerate([-.915,-.842,-.788,-.759,-.532,-.509,-.181,.086,.119,.147,.48,.537,.789,.883,.931]):
        h=.144+.397*cos(j*1.156)**2
        t=np.linspace(0.,1.,s.n(19,8))
        r=x+.043*np.sin(4.121*t+j)*t
        path=wall(r,1.-h*t)+(.003+.164*np.sin(t*pi))[:,None]*FRONT
        column(s,'Loose tendril',path,.027-.022*t,TURF,n=s.n(5,3),bias=RIGHT)
        if not s.far:
            for k in range(2,len(path)-1,2):
                a=1.872*min(1.,sin(k*4.17+j))
                direct=arm(a+pi)
                length=(.12+.114*cos(k+j)**2)*(1.21-.035*k)
                s.blade('Trailing shoot',path[k],path[k]+length*(direct*.76-UP),.28*length,
                        side(a),'234629','8ca846',FROND,steps=4,cols=3,bend=UP*.054,weight=.21)
    # Stable blue-noise rejection in metres across both detail levels. Do
    # not consume a different sequence just because a smaller egg is hidden.
    rng=np.random.default_rng(987)
    samples=[]
    for i in range(986):
        x=rng.uniform(-.934,.936);y=rng.uniform(.087,.974)
        size=rng.uniform(.086,.208)
        strength=rng.random()
        jitter=rng.uniform(-.274,.246)
        lift=rng.uniform(.084,.496)
        light=.51+.22*sin(15.*x+5.17*y)+.21*sin(32.*x-4.93*y)+.067*cos(y*23.)
        if light<.302 and strength<.81:continue
        p=wall(x,y)
        if p[1]<-.234:continue
        extent=max(.121,size*.943)
        if any(signedSq(o-p)<(.83*(rad+extent))**2 for o,rad in samples):continue
        samples.append((p,extent))
        if s.far and size<.112:continue
        n=unit(np.cross(wall(x,y+.007)-wall(x,y-.007),wall(x+.007,y)-wall(x-.007,y)))
        axis=unit(.39*n+v(-.28*x+jitter,lift,-.773))
        shell(s,p,size,axis,float(i*.319),strength)

def stroke(s,slot,size):
    # Local fore (+Z), lateral (+X), dorsal (+Y). The narrow mantle leads,
    # two ruffs and eight spread arms trail close to and just below the surface.
    begin=len(data)
    rng=np.random.default_rng(92+slot)
    def lathe(name,profile,color0,color1,kind):
        a=np.arange(s.n(16,8))[None,:]*TAU/s.n(16,8)
        h=np.array(profile)
        t=np.linspace(0,1,len(h))[:,None]
        r=h[:,1:2]
        x=np.cos(a)*r*1.273
        y=np.sin(a)*r*.91+h[:,2:3]
        z=h[:,:1]+.14*r*np.sin(3*a+t*.684)
        pigment=hue(color0,color1,.402+.474*np.sin(a)+.116*t)
        s.mesh(name,point(x,y,z),pigment,kind,loop=True,st=curve_uv(a/TAU,t),weight=slot)
    lathe('Mother of pearl',[
        (-.133,.023,.023),(-.14,.106,.028),(-.11,.126,.033),(-.092,.133,.041),
        (-.046,.119,.034),(.017,.104,.026),(.157,.078,.014),(.276,.072,.010),(.398,.04,.005),(.433,.002,.008)],
        '6a7794','d5eee7',MANTLE)
    lathe('First frill',[(-.164,.051,.01),(-.152,.119,.037),(-.134,.137,.037),(-.11,.132,.038),(-.101,.039,.025)],
        '697892','e8fcf3',RUFFLE)
    lathe('Hood',[(-.319,.062,.008),(-.278,.107,.031),(-.229,.097,.034),(-.156,.088,.031)],
        '698792','bcd0da',MANTLE)
    lathe('Last frill',[(-.326,.057,.014),(-.289,.116,.017),(-.254,.099,.018),(-.246,.031,.025)],
        '507082','e2efec',RUFFLE)
    for i in range(s.n(8,5)):
        phase=TAU*i/s.n(8,5)
        t=np.linspace(0,1,s.n(8,4))
        tip=-rng.uniform(.345,.44)
        width=.08+.039*t
        x=np.cos(phase)*width+.069*(t*t)*sin(i)+.009*np.sin(6.14*t+i)
        y=np.sin(phase)*width*.716+.005-.078*t*t
        z=-.276+t*tip
        o=s.stroke('Soft silver arm',point(x,y,z),.031-.028*t,'a2b2c3',ARMS,s.n(6,3),1,axis=UP)
        o['ink']=slot
        palette_y(o,'708697','c3d3dd',-.082,.077)
    for j in range(2):
        sign=-1+2*j
        t=np.linspace(0.,1.,s.n(17,8))[:,None]
        u=np.linspace(-1,1,3)[None,:]
        w=.029*(.138+np.sin(pi*t)**.761)
        x=sign*(.279*t**.654+np.cos(11*t)*t*.027+u*w)
        z=.441-1.421*t
        shade=hue('509d8b','d9ffe7',.302+.546*np.sin(t*pi)**.79-.197*abs(u))
        s.mesh('Silver wake',point(x,.013+.003*u,z),shade,WAKE,st=curve_uv(u,t),weight=slot)
    outer=slot<5
    phase=.62+1.249*slot if outer else 1.114+2.094*(slot-5)
    ring=3.482 if outer else 1.826
    pivot=lake+v(ring*sin(phase),0.,.842*ring*cos(phase))
    forward=unit(v(cos(phase),0.,-.842*sin(phase)))*(1. if outer else -1.)
    rot=np.column_stack((np.cross(UP,forward),UP,forward))
    transform(data[begin:],pivot,rot,np.full(3,size))
def brood(s):
    s.group='01 Green pool'
    center=lake+.012*radius*UP
    ascent(s,center,radius,27.3,8,72,True)
    b=Basin(s,center,radius,72,[1.451,4.61],True,False)
    start=len(data)
    b.body();b.growth(27.8)
    for body in data[start:]:
        if body['kind']==BATH:body['ink']=-5.
    s.group='02 Spawning wall'
    eggs(s)
    for index,scale in enumerate([.893,.721,.796,.968,.671,.55,.62,.573]):
        s.group='03 Swim %d'%(index+1)
        stroke(s,index,scale)
