"""Light scattered groups for the meadow and cup banks. One render mesh,
single material each. Colour hierarchy is tuned to this project's Waterway.
"""
from Calyx import *

def rotate(d):
    forward=norm(np.cross(RIGHT if abs(d[0])<.75 else BACK,d))
    return np.column_stack((np.cross(d,forward),d,forward))

def flower(s,center,radius,normal,a,quality=2,sway=.0,cluster=False):
    """Five white leaves with lavender inner relief, backed by pointed sepals."""
    frame=rotate(norm(normal))@rot_y(a)
    if quality==0:
        # One star mesh, ten concave shoulders kept in silhouette at distance.
        t=np.arange(20)*TAU/20
        high=np.array([1.,.786,.434,.796])[np.arange(20)%4]
        high*=.993+.087*np.sin(np.round(t*5./TAU)*TAU/5.*7.62+a)
        p=point(high*np.sin(t),.137+.102*np.sin(high*pi)+.031*np.sin(t*5),high*np.cos(t))
        p=np.vstack([v(.0,.071,.0),p])
        c=np.vstack([col('d6bab4'),hue('fdf9fe','c8bbcf',1.-high)])
        st=curve_uv(np.zeros(len(p)),np.ones(len(p)))
        f=np.array([(0,1+i,1+(i+1)%20) for i in range(20)])
        addmesh('Fivefold star',center+radius*(p@frame.T),f,c,FLOWER,s.group,st=st,
            n=norm((UP+.18*p)@frame.T),weight=sway)
        return
    t=(np.array([.041,.168,.304,.471,.609,.718,.798,.899,.949,.998]) if quality>1 else np.array([.041,.341,.547,.785,.896,.998]))[:,None]
    u=np.linspace(-1.,1.,5 if quality>1 else 3)[None,:]
    angle=np.arange(5)*TAU/5
    for j,b in enumerate(angle):
        out=arm(b);width=side(b)
        d=.993+.087*sin(b*7.62+a)
        across=.413*(np.sin(pi*t)**.708)*(.694+.468*t)*(1.-.389*soft(.77,.986,t))
        q=.126*t+.122*np.sin(t*pi)+.048*np.sin(6.63*t+b)*t-.035*np.sin(19*t+b)*t*t
        x=across*u+.049*t*t*np.sin(2.83*b+a)
        z=.014+t*d-.136*across*u*u
        y=q+across*(.231*np.abs(u)-.122*u+.051*np.sin(10.*t+3.*b+u))
        if cluster:
            # High petals from the same family as the drifting field. Turn
            # the edge away from the vein and let the tip fold down just once.
            wave=np.sin(pi*t)
            x*=.91
            y+=wave*(.082*u*u-.037*np.exp(-u*u*18.)+.037*np.sin(2.19*b+3.*t))
            y-=t*t*(.076-.073*sin(2.925*b+a))
            z+=.062*across*u*u
        p=x[...,None]*width+y[...,None]*UP+z[...,None]*out
        # Penumbra around five separately readable inner lobes.
        f=soft(.747,.537,t+.21*u*u)
        c=hue('fffaff','d4cddd',f)
        c+=((.65+np.sin(17*t))*(1.-np.abs(u))*4.2+u*2.1)[...,None]
        c=hue(c,'cabbd2',.33*soft(.36,.0,t))
        c=hue(c,'f4dfda',.54*soft(.22,.05,t))
        if cluster:
            c=hue(c,'9876a3',.194*soft(.44,.126,t)*soft(.771,.136,np.abs(u)))
            c=hue(c,'fffaff',.683*soft(.667,.984,np.abs(u))+.18*soft(.81,1.,t))
        n=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
        n=norm(.63*n+.37*UP)
        if quality<0:
            # One six-triangle fan follows each real curved petal across
            # the waxy shoulders. A flat star loses most of the side view.
            ix,iz=np.array([[2,0,1,2,5,2,1],[1,1,0,0,1,2,2]])
            fan=np.array([[0,1+i,1+(i+1)%6] for i in range(6)])
            addmesh('Distant petal',center+radius*(p[ix,iz]@frame.T),fan,c[ix,iz],FLOWER,s.group,
                st=curve_uv(u[0,iz],1.-.023*(1.-t[ix,0])),n=n[ix,iz]@frame.T,weight=sway)
            continue
        s.mesh('Silken petal',center+radius*(p@frame.T),c,FLOWER,
             st=curve_uv(u,1.-.023*(1.-t)),n=n@frame.T,flip=True,weight=sway)
    if cluster:
        # A shallow turned lip closes the centre, including the smaller flowers.
        # All rings share the stem's full sway value at the throat.
        start=len(data)
        a0=TAU*np.arange(s.n(13,6))[None,:]/s.n(13,6)
        t0=np.array([[-.093,.043],[.078,.144],[.146,.189],[.186,.157],[.159,.104],[.123,.002]])
        if s.far:t0=t0[[0,2,-1]]
        h0=t0[:,0:1];r0=t0[:,1:2]*(1.+.059*np.cos(5.*a0+.39))
        p0=point(r0*np.sin(a0),h0+.103*r0*np.cos(5.*a0),r0*np.cos(a0))
        c0=hue('d6a177','fff3e4',soft(.094,.156,h0)+.057*np.sin(5.*a0))
        s.mesh('Ivory cup',center+radius*(p0@frame.T),c0,FLOWER,loop=True)
        if not s.far:
            for j in range(5):
                t0=TAU*j/5.
                q=arm(t0)
                pos=center+radius*(frame@(q*.092+UP*(.183+.017*sin(2.56*j+a))))
                s.orb('Ochre anther',pos,radius*v(.032,.033,.049),'df9a47',
                      FLOWER,5,3,frame=frame@rot_y(t0))
                q=arm(t0+.618)
                tip=center+radius*(frame@(q*.487+.037*UP))
                s.blade('Sepal',center-radius*.111*frame[:,1],tip,.101*radius,frame@side(t0+.618),
                        '407139','99bd61',steps=3,cols=3)
        for obj in data[start:]:
            obj['uv'][:,1]=1.
            obj['ink']=sway
        return
    if quality<0:
        a0=TAU*np.arange(5)/5
        p=point(.173*np.sin(a0),np.full_like(a0,.117),.173*np.cos(a0))
        p=np.vstack((v(.0,.266,.0),p))
        fan=np.array([[0,1+i,1+(i+1)%5] for i in range(5)])
        c=np.array([col('f7ca72')]+[col('eacdc0')]*5)
        addmesh('Pollen heart',center+radius*(p@frame.T),fan,c,FLOWER,s.group,
            st=curve_uv(np.zeros(len(p)),np.ones(len(p))),n=np.broadcast_to(frame[:,1],p.shape),weight=sway)
    if quality<=1:return
    start=len(data)
    n=norm(normal)
    s.orb('Throat',center+.139*radius*n,radius*v(.179,.099,.173),'ebe1df',
          FLOWER,9,5,frame=frame,weight=sway)
    for j in range(5):
        t=TAU*j/5
        s.orb('Pollen',center+radius*(frame@(arm(t)*.079+UP*.216)),
             radius*v(.036,.022,.029),'e6b879',FLOWER,7,5,frame=frame,weight=0.)
        q=arm(t+.621)
        tip=center+radius*(frame@(q*.511+.031*UP))
        s.blade('Sepal',center-radius*.115*n,tip,.167*radius,frame@side(t+.621),
                 '507940','90bb64',steps=3,cols=3,weight=sway)
    for obj in data[start:]:
        obj['uv'][:,1]=1.
        obj['ink']=sway

def fortune(s):
    s.group='01 Star cluster'
    # Three rising sprays and two just budding underneath. Centres are fixed
    # between the two distances. Per-root random streams keep the same gesture.
    for i in range(8):
        rng=np.random.default_rng(628+i)
        a=i*2.399965
        radius=rng.uniform(.082,.122)
        dist=.171*sqrt(i)
        h=[.389,.343,.268,.318,.276,.339,.275,.237][i]
        q=arm(a);base=q*.757*dist-.041*UP
        center=dist*q+h*UP
        d=norm(UP+.496*q+FRONT*.235+side(a)*.243*sin(a))
        if not s.far:
            # Painted stems shared by the same material as their leaf tips.
            mid=mix(base,center,.553)-q*.028+side(a)*.011
            o=s.stroke('Rising stem',[base,mid,center],[.010,.007,.004],'529345',LEAF,5,2)
            o['ink']=.377
            o['uv'][:,1]=np.repeat(np.linspace(0.,1.,5),5)
        else:
            t=np.linspace(0.,1.,3)[:,None];u=np.array([-1.,1.])[None,:]
            mid=mix(base,center,.553)-q*.028+side(a)*.011
            for axis in (side(a),q):
                s.mesh('Fine stem',np.stack((base,mid,center))[:,None,:]+((.010-.006*t)*u)[...,None]*axis,
                       '529345',LEAF,st=curve_uv(u,t),weight=.377)
        flower(s,center,radius,d,a,s.n(2 if i<5 else 1,-1),.377,cluster=True)
        for j in range(4):
            b=a+2.3999*j+sin(7*i)
            r=arm(b)
            # Grow from the bowed stem rather than the chord through its endpoints.
            u=.186+.139*j
            axis=np.stack((base,mid,center)) if s.far else spline([base,mid,center],2)
            v0=u*(len(axis)-1); k=int(v0)
            c=mix(axis[k],axis[k+1],v0-k)
            span=.139+rng.uniform(.002,.084)
            tip=c+span*r+UP*(.092+.048*sin(a+b+3.2))
            leaf=s.blade('Serrated green',c,tip,.048+.009*cos(b*8),side(b),'276245','82be64',
                    bend=.044*UP,roll=.36,reach=.731,cols=s.n(5,3),steps=s.n(7,4),phase=i,weight=.377)
            leaf['uv'][:,1]=u+(1.-u)*.661*leaf['uv'][:,1]
    # Dried pods are fewer than open flowers. Taper and crown match Flora 016.
    for i in range(2):
        p=v(.261-.584*i,.236+.079*i,-.068)
        tilt=rot_z(-.37+.81*i)
        if s.far:
            s.mesh('Reed',np.array([p-.315*UP,p])[:,None]+np.array([-.006,.006])[None,:,None]*RIGHT,'47713f',LEAF)
            s.lathe('Seed husk',p,[(0.,.009),(.061,.032),(.109,.017),(.144,.001)],
                    'c6aa5e',SHELL,5,frame=tilt)
            continue
        s.stroke('Pod stem',[p-.315*UP,p],.007,'47713f',LEAF,5,1)
        s.lathe('Seed husk',p,[(.0,.009),(.024,.028),(.073,.031),(.109,.014),(.144,.001)],
               'caad5e',SHELL,9,frame=tilt)
        for j in range(4):
            a=TAU*j/4
            s.blade('Calyx',p,p+tilt@(arm(a)*.03+UP*.049),.019,side(a),
                    '5f8633','9fbb4c',steps=4,cols=3)
def crozier(s,p,direction,height,rad,turns,col0,col1,loose=False,distant=0,root=None):
    # A live spiral growing from a slightly flattened shaft. Side branches and
    # undeveloped leaflets make the lower outline more irregular.
    out=arm(direction)
    tangent=side(direction)
    u=np.linspace(.0,1.,s.n(29 if loose else 47,distant or (9 if loose else 15)))
    a=u*turns*TAU
    radius=rad*(1.-u*.873)
    x=rad*.94-radius*np.cos(a)
    y=height-rad*.76+radius*np.sin(a)
    z=radius*.119*np.sin(2.*a)
    stem=np.linspace(.0,1.,s.n(8,4),endpoint=False)
    front=x[0]*stem**2-rad*.166*np.sin(pi*stem)
    lift=y[0]*stem
    twist=stem*.01
    w=np.r_[.728-.155*stem,.573-.456*u]*rad*.204
    if s.far and distant:
        # Keep the silhouette of the raised flute and the almost circular
        # trunk despite the reduction to five radial samples.
        w*=1.13
    pts=p+np.r_[front,x][:,None]*out+np.r_[lift,y][:,None]*UP+np.r_[twist,z][:,None]*tangent
    if root is not None:
        # Thread the base into the mound and follow its slope. The curls
        # share the same site and radius in the two distance meshes.
        pts[:len(stem)]+=((1.-stem)**2.741)[:,None]*(root-p)
    def wash(points,t,a):
        return hue(col0,col1,.137+.721*t+.14*np.sin(2*a)+.167*np.cos(a+.6)+.144*np.sin(a*4.14+1.52*t))
    o=s.pipe('Crozier',np.column_stack((pts,w,w*1.407)),col1,LEAF,
        s.n(8 if loose else 10,5 if distant else 4),1,axis=tangent,paint=wash,power=.78,rough=.041)
    if distant:
        o['ink']=-1.
        from Foliage import pinnae
        pinnae(s,pts,w,len(stem),tangent,direction,col0,col1,loose)
    if not s.far:
        s.orb('Uncurling tip',pts[-1],[w[-1]*1.25]*3,col1,LEAF,8,5)
        # A thin raised line splits into increasingly short leaflets.
        for lateral in (-1,1):
            path=pts+w[:,None]*lateral*tangent*1.31
            s.stroke('Raised flute',path,w*.171,'418441',LEAF,3,1,axis=UP)
        if distant:return
        for j in range(len(stem),len(stem)+int(len(u)*.63),3):
            i=j-len(stem)
            d=out*cos(a[i])+UP*(-sin(a[i]))
            tip=pts[j]+d*w[j]*2.167+UP*w[j]*.208
            s.blade('Rolled leaflet',pts[j],tip,w[j]*.61,tangent,col0,col1,steps=4,cols=3,bend=tangent*.008)
    if not s.far:
        for i in range(2,len(stem)-1,2):
            t=pts[i];b=i*.721+direction
            d=arm(b)
            tip=t+(d*.51+UP)*height*.155
            s.blade('Fiddlehead thorn',t,tip,rad*.105,side(b),col0,col1,
                   bend=out*.023,cols=3,steps=4,weight=.106)
def fern(s):
    s.group='01 Welcome frond'
    for j,(p,a,h,r,laps) in enumerate([((.014,-.119,.019),1.059,1.443,.282,1.464),
                 ((.074,-.127,.041),2.801,.932,.177,1.197),
                 ((-.133,-.094,.083),-1.013,1.139,.184,1.382),
                 ((-.016,-.109,-.097),-2.41,.643,.116,1.19)]):
        crozier(s,v(*p),a,h,r,laps,'153f34','79a83d',j>1,18 if j>1 else 27)
    for j in range(7):
        a=j*2.399
        d=arm(a);tangent=side(a)
        origin=d*.096-.071*UP
        span=.66+.213*sin(3.71*j+.1)
        h=.196+.208*cos(j*8)**2
        t=np.linspace(0.,1.,10)
        points=origin+t[:,None]*span*d+(h*(t+.88*np.sin(pi*t)))[:,None]*UP
        if not s.far:
            s.stroke('Rhachis',points,(1.24-t)*.012,'357044',LEAF,5,1)
            for i in range(1,9):
                for k in (-1,1):
                    q=points[i]
                    w=.135*np.sin(t[i]*pi)**.53+.012
                    edge=tangent*k+d*(.531+.381*t[i])+UP*(.487-.339*t[i])
                    q1=q+w*edge
                    bend=w*(UP*(.309+.151*cos(2.751*i+j))-.251*d)
                    s.blade('Pinna',q,q1,.214*w+.003,norm(np.cross(UP,edge)),
                      '1d4c37','79a843',bend=bend,reach=.74,steps=6,cols=3,weight=.229,phase=j+k*i)
            s.blade('Frond tip',points[-2],points[-1]+.126*d,.027,tangent,
                    '46753a','91b958',bend=UP*.022,reach=.81,steps=6,cols=3,weight=.237)
        else:
            s.mesh('Frond',points[:,None,:]+tangent*((.016-.013*t[:,None])*np.array([-1.,1.]))[...,None],
                '357044',LEAF,weight=.0)
            # Six contour corners per pinna, sampled along the same curved
            # midrib at 0, 1/3, 2/3, 1. Each side has its own upward roll.
            for i in range(1,9):
                for k in (-1,1):
                    q=points[i]
                    w=.135*np.sin(t[i]*pi)**.53+.012
                    edge=tangent*k+d*(.531+.381*t[i])+UP*(.487-.339*t[i])
                    q1=q+w*edge
                    bend=w*(UP*(.309+.151*cos(2.751*i+j))-.251*d)
                    theta=norm(np.cross(UP,edge))
                    face=norm(np.cross(edge,theta))
                    uv=np.array([0.,.327,.731,1.,.731,.327])
                    si=np.array([0.,1.,1.,.0,-1.,-1.])
                    width=(.225*w+.003)*(np.sin(pi*uv).clip(0.)**.74)*(.68+.56*uv)
                    mid=q+w*uv[:,None]*edge+np.sin(pi*uv[:,None])*bend
                    xy=mid+width[:,None]*(si[:,None]*theta+.254*face)
                    c=hue('1d4c37','79a843',.04+.96*uv+.06*si)
                    pair=np.array([[0,1,5],[1,4,5],[1,2,4],[2,3,4]])
                    addmesh('Pinnae',xy,pair,c,LEAF,s.group,n=np.broadcast_to(-face,xy.shape),
                        st=curve_uv(si,uv),weight=.229)
            s.blade('Frond tip',points[-2],points[-1]+.126*d,.027,tangent,
                    '46753a','91b958',bend=UP*.022,reach=.81,steps=3,cols=3,weight=.237)
def mushroom(s,p,h,r,angle,tilt,small=False):
    frame=rot_y(angle)@rot_z(tilt)
    # Broad striated foot and a rounded pointed dome. The purple edge falls
    # between five short vaults and cups beneath the hood.
    a=np.linspace(0.,TAU,s.n(23 if small else 32,7),endpoint=False)[None,:]
    t=np.array([-.058,.016,.106,.223,.358,.441,.492,.557])[:,None]
    spread=np.array([.51,.573,.502,.461,.482,.59,.716,.777])[:,None]
    d=spread*r*(1.+(.046*np.cos(6*a+t)+.036*np.sin(9*a)))
    c=hue('e6d8b8','9d6949',soft(.279,.48,t)+.17*np.sin(9*a))
    c=hue(c,'ebdcc2',soft(.156,.0,t)*.91)
    pos=point(np.sin(a)*d,h*t,np.cos(a)*d)
    s.mesh('Split stalk',p+pos@frame.T,c,BARK,loop=True)
    t=np.linspace(.0,1.,s.n(14 if small else 18,6))[:,None]
    x=np.cos(5*a+.251)
    scallop=(.107+.096*x)*np.exp(-t*6.)
    rise=.414+t*.609+scallop
    d=r*(.868+.199*np.sin(t*pi*1.37)-.167*(x+1.)*.5*np.exp(-t*13.))*(1.-t**2.26)**.472+.00011
    # Stage the soft purple core under broad lilac ridges.
    dimples=np.exp(-((t-.38)/.327)**2)*(.5-.5*x)**1.36
    d*=1.-.238*dimples
    d*=1.+.042*np.cos(3*a+6*t)*np.sin(t*pi)
    from Violet import crown,throat
    c=crown(a,t,angle*2.15)
    xyz=point(np.sin(a)*d+t*t*r*.116,h*rise,np.cos(a)*d)
    surf=p+xyz@frame.T
    s.mesh('Amethyst hood',surf,c,GLASS,loop=True,st=curve_uv(a/TAU,t),weight=-6.)
    collar=p+point(.439*r*np.sin(a),.335*h,.439*r*np.cos(a))[0]@frame.T
    throat(s,collar,surf,r,h,angle*2.15,not small)
def glow(s):
    s.group='01 Water mushrooms'
    for i,(x,z,h,r,a,tilt) in enumerate([(.0,.0,.672,.186,.043,-.122),
            (-.149,.046,.470,.149,-.264,.366),(.147,.145,.498,.132,1.14,-.462),
            (-.038,-.164,.366,.102,-1.622,.263)]):
        mushroom(s,v(x,.0,z),h,r,a,tilt,i>0)
    if s.far:return
    for k in range(9):
        a=2.398*k
        q=arm(a)
        s.blade('Needles',q*.223,q*.444+UP*(.087+.119*cos(a)**2),.022,side(a),
                 '325648','679f57',bend=UP*.084,steps=6,cols=3,weight=.304)
def scatter(name,low):
    s=Sketch(low,49)
    if name=='Fortitude':fortune(s)
    elif name=='Fern':fern(s)
    elif name=='Glow':glow(s)
    elif name in ('Marker','Resting'):
        import Farewell
        if name=='Marker':Farewell.marker(s)
        else:Farewell.resting(s)
    else:raise KeyError(name)
