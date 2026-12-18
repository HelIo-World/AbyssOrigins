"""Leaves that read as small value clusters from across the glade.
Each LOD uses the same seeds and growth axes. Long leaves have a camber,
a tip twist and a lighter rachis. All four species are genuine geometry."""
from Geo import *
SHADE='06 Shade leaves'
AIR='07 Curtains'
MOSS='08 Cushion moss'
SPREAD='09 Feather ferns'
def lamina(root,tip,facing,bend,w,swatch,kind,group,k,twist=.0,axis=Yup,taper=.61,title='Blade'):
    # Width is measured normal to the plane of the blade, giving it room to rotate.
    d=norm(tip-root)
    u=norm(np.cross(d,facing))
    b=norm(np.cross(u,d))
    if k==0:
        m=np.array([.0,.217,.49,.727,.904,1.])[:,None]
        s=np.array([-1.,.0,1.])[None,:]
    elif k==1:
        m=np.array([.0,.46,.769,1.])[:,None]
        s=np.array([-1.,1.])[None,:]
    else:
        m=np.array([.0,.509,1.])[:,None]
        s=np.array([-1.,1.])[None,:]
    if kind==59 and k==0:
        m=np.array([0.,.15,.284,.49,.681,.81,.922,1.])[:,None]
        s=np.array([-1.,-.25,.0,.25,1.])[None,:]
    radius=w*(.018+np.sin(pi*m)**taper*(1.122-.244*m))
    ridge=mix(root,tip,m[...,None])+bend*np.sin(pi*m)[...,None]
    du=u*np.cos(twist*m)[...,None]+b*np.sin(twist*m)[...,None]
    db=np.cross(du,d)
    pts=ridge+du*(radius*s)[...,None]+db*(radius*(.19-.204*abs(s)))[...,None]
    if kind==59:
        # Ear-like margins, a lifted rib and irregular twists near the apex.
        lobe=np.sin((m+twist)*16.1+s*1.31+tip[0]*13.8)
        crease=.143*np.exp(-s*s*19.)-.068*s*s
        curl=.031*np.sin(twist*5.+m*13.)+.116*lobe*abs(s)**2
        pts+=db*(radius*(crease+curl))[...,None]
        pts+=du*(radius*s*lobe*.083)[...,None]
        pts+=axis*(w*soft(.665,1.,m)**2*(-.574+.48*sin(twist*17.)))[...,None]
    normals=norm(.39*db+.24*s[...,None]*du+.711*axis)
    rgb=color(swatch,.713+.312*soft(.07,.96,m)+.073*s+.076*(1.-abs(s)))
    if kind==59:
        rgb*=((.786+.264*soft(.0,.58,m)+.038*lobe+.046*np.sign(s)))[...,None]
        if k==0:
            ns=norm(np.cross(np.gradient(pts,axis=1),np.gradient(pts,axis=0)))
            ns*=np.where(((ns*db).sum(axis=-1)>0)[...,None],1.,-1.)
            normals=norm(.631*normals+.369*ns)
    uv=np.stack(np.broadcast_arrays(s,m),-1)
    if k==2:
        # Omit redundant vertices at very small sizes. Keep a distinct leaf point.
        pos=np.array([root,pts[1,0],tip,pts[1,1]])
        tex=np.array([[0.,0.],[-1.,.506],[0.,1.],[1.,.506]])
        addmesh(title,pos,[(0,1,3),(3,1,2)],color(swatch,[.71,.886,1.02,.98]),kind,group,tex,
            n=np.tile(norm(.36*b+.641*axis),(4,1)),weight=1.)
    else:sheet(title,pts,rgb,kind,group,st=uv,n=normals,weight=1.)
def moss(k):
    r=np.random.default_rng(1593)
    for i in range((18,12,7)[k]):
        a=2.39*i+.256*r.random()
        f=v(cos(a),0.,sin(a))
        s=v(-sin(a),0.,cos(a))
        h=r.uniform(.031,.146)
        p=f*r.uniform(.013,.098)-Yup*.032
        end=p+f*r.uniform(.051,.143)+Yup*h
        c=palette('47833a','a7c654',r.uniform(.07,.98))
        w=r.uniform(.014,.039)
        if k==0:
            lamina(p,end,Yup,.37*h*Yup,w,c,56,MOSS,1,r.uniform(-.29,.54),norm(Yup+.4*f),title='Cushion leaf')
        else:
            gid=1.19 if k==1 else 1.54
            w*=gid
            q=np.array([p-s*w,p+s*w,end+.019*Yup])
            addmesh('Cushion',q,[(0,1,2)],color(c,[.597,.746,1.09]),56,MOSS,
                st=np.array([(-1.,0.),(1.,0.),(0.,1.)]),n=np.tile(norm(Yup+.4*f),(3,1)),weight=1.)
def hanging(k,index):
    # In placement, up points down. Layer the ends to make an irregular fringe.
    r=np.random.default_rng(6145+index)
    long=index==1
    for i in range([(15,9,5),(14,9,5)][index][k]):
        a=2.396*i+r.uniform(-.357,.357)
        f=v(cos(a),0.,sin(a))
        s=v(-sin(a),0.,cos(a))
        q=(i*3.71)%1.
        h=r.uniform(.416,1.18) if long else r.uniform(.102,.357)
        width=r.uniform(.145,.469) if long else r.uniform(.057,.244)
        p=-Yup*.031+f*r.uniform(.0,.057)
        end=p+f*width+h*Yup+(.033+index*.042)*s
        tone=palette('185846','81b948',r.uniform(.137,1.))
        w=(r.uniform(.02,.059) if long else r.uniform(.012,.033))*(1.+.225*k)
        side=r.uniform(-.32,.32)
        lamina(p,end,f+.26*Yup+side*s,
            .56*width*f-.12*h*Yup+.21*width*s,w,tone,57,AIR,k,r.uniform(-.54,.795),
            norm(-.65*Yup+f),.903,title='Aerial leaf')
def cluster(k):
    r=np.random.default_rng(4731)
    for j in range((22,16,8)[k]):
        a=2.398*j+r.uniform(-.21,.21)
        f=v(cos(a),0.,sin(a));s=np.cross(f,Yup)
        p=-.112*Yup+f*r.uniform(.0,.042)
        h=r.uniform(.189,.549);t=r.uniform(.167,.512)
        c=palette('195e4e','84b74e',r.uniform(.036,.935))
        lamina(p,p+f*t+h*Yup+s*r.uniform(-.097,.174),
               Yup-f*.216+s*r.uniform(-.416,.421),.31*Yup*h-.122*f*t,r.uniform(.044,.102)*(1.+.146*k),
               c,59,SHADE,k,r.uniform(-.81,.966),norm(.76*Yup+.447*f),.742,title='Rain-gathering leaf')
def lace(k):
    r=np.random.default_rng(269)
    for i in range((6,5,4)[k]):
        a=i*2.392+r.uniform(-.24,.22)
        f=v(sin(a),0.,cos(a));s=v(cos(a),0.,-sin(a))
        length=r.uniform(.36,.697);up=r.uniform(.131,.283)
        hue=palette('248151','89ba51',r.random())
        def branch(t):
            return (f*(t*length*(.64+.36*t))+Yup*(-.037+up*(.971*t+.84*sin(2.947*t)))
                  +s*t*t*.16*length)
        segments=(9,6,5)[k];steps=np.linspace(0.,1.,segments)
        points=np.array([branch(t) for t in steps])
        if k==0:
            tube('Fern stalk',[(*pt,.005*(1.-.72*t)) for pt,t in zip(points,steps)],'8eb953',60,SPREAD,seg=5,k=1)
        if k>0:
            radius=(.42+k*.197)*np.sin(steps*pi)**.75
            h=radius[:,None]*(.223*length)
            w=np.array([-1.,1.])[None,:]
            P=points[:,None]+s*(w*h)[...,None]
            l=norm(np.cross(np.gradient(points,axis=0),s))
            n=np.broadcast_to(l[:,None],P.shape)
            colr=color(hue,.672+steps[:,None]*.321+.081*w)
            sheet('Fern midrib',P,colr,60,SPREAD,
                st=np.stack(np.broadcast_arrays(w,steps[:,None]),-1),n=norm(n+Yup*.531),weight=1.)
        if k==2:continue
        for j in range((10,6)[k]):
            u=.177+.75*j/((10,6)[k]-1)
            for sign in [-1.,1.]:
                t=u+.013*sign
                b=branch(t)
                dx=sin(u*pi)**.731*length*.188
                end=b+f*length*(.088+.047*u)+s*sign*dx+Yup*up*(.093-.316*u)
                lamina(b,end,Yup+.203*f,.012*Yup-.06*dx*f,
                    length*(.027 if k==0 else .036),hue,60,SPREAD,1+k,.323*sign,Yup,title='Pinna')
species=[('Cushion',moss,None),('Sedge',hanging,0),('Withe',hanging,1),('Bract',cluster,None),('Osmund',lace,None)]

