"""A school in the shallow pool and dark spiked eggs on its far wall.
Vertex movement is computed from the same rest frames in Tidevine.hlsl."""
from Bramble import *
radius=6.24
lake=v(0.,-.45,8.42)
def shell(s,spawn,size,axis,phase,shade):
    # Only the end of the egg projects beyond its broad bark socket.
    t=np.array([0.,.165,.39,.69,.947,1.])[:,None] if not s.far else np.array([0.,.28,.985])[:,None]
    m=s.n(7,4);b=np.arange(m)[None,:]*TAU/m+phase
    a=norm(np.cross(UP,axis));u=norm(np.cross(axis,a))
    y=.48*size*(.008+(1.-t)**.913)*(1.+.204*np.cos(3*b))
    p=spawn+size*((t-.29)*axis+(-.151*t*t)*UP)[:,None,:]
    p=p+(np.sin(b)*y)[...,None]*u+(np.cos(b)*y)[...,None]*a
    c=hue('351e28','ac5644',.127+.29*t+.16*np.cos(b)+.14*np.cos(3.*b+phase)+.103*shade)
    s.mesh('Pointed red egg',p,c,CLUTCH,loop=True,st=curve_uv(b/TAU,t))
    if not s.far and shade>.31:
        s.orb('Egg socket',spawn-axis*.041,v(.61,.61,.173)*size,'52403c',Xylem,6,4,ruffle=.117)
def wall(u,v):
    x=5.16*u+.081*np.sin(v*2.87+u*1.8)
    y=-1.13+v*(4.17+1.41*np.sin(u*3.2-.531)+.36*np.cos(9.2*u))
    z=12.646-1.88*u*u-.817*v*v+.32*np.cos(v*4.816+u)
    z+=.049*np.cos(23.46*u+1.89*v)+.097*np.sin(v*12.4+u*1.77)
    return point(x,y,z)
def eggs(s):
    count=s.n(55,24)
    turns=s.n(26,12)
    u=np.linspace(-1.,1.,count)[None,:];t=np.linspace(0.,1.,turns)[:,None]
    p=wall(u,t)
    shade=hue('343e51','698086',.57+.166*np.sin(29.*t+2.74*u)+.083*np.cos(71*u+6*t)+.127*np.cos(29.*u))
    s.mesh('Undercut bank',p,shade,Xylem,st=curve_uv(u,t),flip=True)
    # The backing bank ends inside the cup, with deep plates on either shoulder.
    last=wall(u[0],1.)
    down=wall(u[0],0.)
    fill=last+point(0,.071+.153*np.sin(19*u[0]),.489+.382*np.sin(u[0]))
    slope=mix(last,down,.421)+BACK*1.268
    far=mix(last,down,.862)+BACK*1.147
    rim=np.stack((last,fill,slope,far,down))
    var=hue('42493b','909457',np.array([.621,.81,.42,.2,.094])[:,None]+np.cos(53*u)*.142)
    s.mesh('Shaded hummock',rim,var,TURF,flip=True)
    for i in range(2):
        u=-1+2*i
        on=wall(u,np.linspace(0.,1.,6))
        column(s,'Splintered wood',on,np.linspace(.71,.186,len(on)),n=s.n(10,6),bias=RIGHT,rough=.14)
        p=wall(u,.876)
        leafgroup(s,p,.952,41+i)
        s.orb('Moss overhang',p+.28*BACK,[.623,.466,.734],'586440',TURF,s.n(11,7),s.n(7,5),ruffle=.36)
    for j in range(s.n(16,7)):
        u=-.935+j*1.82/s.n(16,7)
        p=wall(u,1)+BACK*(.113+.087*cos(j*1.638))
        leafgroup(s,p,.233+.126*sin(j*21),j+81)
    for i in range(s.n(11,6)):
        u=s.n(51,21)
        t=.197+.071*i*(1 if not s.far else 1.91)+.015*cos(3.79*i)
        r=np.linspace(-.617-.371*cos(.647*i)**2,.678+.274*sin(1.322*i)**2,u)
        spine=wall(r,t+.024*np.cos(i+r*4.332)+.018*np.sin(16.4*r+2.73*i))
        column(s,'Cross-grain',spine,(.032+.009*np.cos(13*r+i))*(.643+.422*np.sin(21.*r+2.449*i)),n=s.n(5,3),bias=UP)
    rng=np.random.default_rng(987)
    for j in range(12):
        for i in range(28):
            x=-.957+.070*i+rng.uniform(-.019,.019)
            y=.16+.071*j+rng.uniform(-.028,.028)
            p=wall(x,y)
            r=rng.uniform(.094,.217)
            strength=rng.random()
            if p[1]<-.479 or strength<.13 or (s.far and (i+j)%4==0):continue
            axis=unit(v(-.56*x+rng.uniform(-.22,.17),-.313+rng.uniform(-.31,.26),-1.))
            shell(s,p,r,axis,.291+i+.341*j,strength)
    for j in range(s.n(13,6)):
        centered=-.94+.143*j*(1 if not s.far else 2)
        p=wall(centered,1.)+.127*BACK
        thorns(s,p,j+.31,.746+.37*sin(13*j),j,sharp=.224)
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
    b.body();b.growth(27.8)
    s.group='02 Spawning wall'
    eggs(s)
    for index,scale in enumerate([.893,.721,.796,.968,.671,.55,.62,.573]):
        s.group='03 Swim %d'%(index+1)
        stroke(s,index,scale)
