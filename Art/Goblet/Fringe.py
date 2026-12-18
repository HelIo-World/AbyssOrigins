"""Two mature forms for the cup benches. The young stage is in Sprigs.py.
See References/Layer4/Images/027 and References/Flora/Images/036,038."""
from Swale import *
from Sprigs import crozier

def fernblade(s,p,axis,run,tall,w,seed,shade='185342',light='82a94a',match=False):
    # Sickle-shaped leaflets trade width for the length lost to the marginal
    # notches. Both rows stay attached to the central rachis.
    d=arm(axis);q=side(axis)
    def base(t):
        return p+run*t[...,None]*d+tall*(t+.627*np.sin(pi*t))[...,None]*UP+q*(.131*np.sin(t*4.81+seed)*run*t)[...,None]
    t=np.linspace(.0,1.,s.n(19,10))
    P=base(t)
    if s.far:
        x=(.016+.178*np.sin(pi*t)**.77)[:,None]
        u=np.linspace(-1.,1.,3)[None]
        f=P[:,None,:]+(x*w*u)[...,None]*q+(.087*w*abs(u))[...,None]*UP
        s.mesh('Distant leaflets',f,hue(shade,light,(.06+.717*t)[:,None]),LEAF)
        if match:
            # Isolated scrolls retain the stagger of all pinnae. Smaller
            # sprays embedded in a rock can afford 8 broader pairs instead.
            for sign in (-1,1):
                for j in range(1,15):
                    t=(j+.242*sign)/15.
                    stem=base(np.array(t))
                    scale=(.313+.781*sin(t*pi)**.869)*w
                    edge=d*(t*.93+.186)+q*sign*(1.-.241*t)+.134*UP
                    terminal=stem+edge*scale
                    bent=scale*(UP*(.231+.116*sin(j+axis))-.291*d)
                    s.blade('Grouped pinna',stem,terminal,.153*scale,norm(np.cross(UP,edge)),
                         shade,light,roll=.387,bend=bent,reach=.713,phase=seed+j,steps=4,cols=2,weight=.358)
            s.blade('Point',P[-3],P[-1]+d*.133,.109*w,q,shade,light,bend=.057*UP,steps=3,cols=3)
            return
        for i in range(1,len(P)-1):
            for sign in (-1,1):
                start=P[i]
                scale=w*(.326+.798*sin(t[i]*pi)**.887)
                off=d*(t[i]*.93+.182)+q*sign*(1.-.241*t[i])+.134*UP
                end=start+scale*off
                s.blade('Grouped pinnae',start,end,.216*scale,norm(np.cross(UP,off)),
                    shade,light,bend=(UP*.243-d*.267)*scale,steps=3,cols=3,weight=.323)
        return
    s.pipe('Quill',np.column_stack((P,w*(.116-.109*t))),light,LEAF,6,1)
    for sign in (-1,1):
        for j in range(1,15):
            t=(j+.242*sign)/15.
            stem=base(np.array(t))
            scale=(.313+.781*sin(t*pi)**.869)*w
            edge=d*(t*.93+.186)+q*sign*(1.-.241*t)+.134*UP
            terminal=stem+edge*scale
            bent=scale*(UP*(.231+.116*sin(j+axis))-.291*d)
            s.blade('Staghorn pinna',stem,terminal,.136*scale,norm(np.cross(UP,edge)),
                 shade,light,roll=.387,bend=bent,reach=.713,phase=seed+j,steps=6,cols=3,weight=.358)
    s.blade('Point',P[-4],P[-1]+d*.133,.109*w,q,shade,light,bend=.057*UP,steps=6,cols=3)

def scroll(s,p,a,h,r,lean,curl,seed,dark=False,small=False):
    d=arm(a);w=side(a)
    # An unfolding blade spiral. A rotated section and rib trace the returning
    # curve. The last few pinnae still lie folded against the midrib.
    u=np.linspace(.0,1.,s.n(26 if small else 51,17 if small else 26))
    x=r*(1.-u*.884)
    b=curl*TAU*u
    z=.089*r*np.sin(u*7.11+seed)
    height=h-.84*r
    dx=x*np.cos(b)
    y=x*np.sin(b)
    side0=np.linspace(.0,1.,s.n(9,7),endpoint=False)
    X=lean*side0**1.29-.134*h*np.sin(pi*side0)
    Y=height*side0
    Z=z[0]*side0+.178*r*np.sin(side0*3.79)
    pts=p+np.r_[X,lean+r-dx][:,None]*d+np.r_[Y,height+y][:,None]*UP+np.r_[Z,z][:,None]*w
    t=np.r_[side0*.563,.563+.437*u]
    turn=s.n(8 if small else 13,5)
    ang=np.linspace(.0,TAU,turn,endpoint=False)[None]
    F=norm(np.gradient(pts,axis=0))
    S=norm(np.cross(w,F))
    A=ang+.178*np.sin(7.344*t[:,None])+seed*.637
    radius=r*np.r_[.187-.041*side0,.145-.111*u]
    perimeter=1.+.083*np.cos(5.*A)+.033*np.cos(9.*A+seed)
    x=radius[:,None]*perimeter*(1.074 if s.far else 1.)
    K=w*signed(np.cos(A),.726)[...,None]*(1.38*x)[...,None]+S[:,None]*signed(np.sin(A),.771)[...,None]*x[...,None]
    surface=pts[:,None]+K
    bottom='163738' if dark else '1e402c'
    top='39715e' if dark else '7eaa4e'
    C=hue(bottom,top,.109+.687*t[:,None]+.123*np.cos(4.*A)+.153*np.cos(A*2.))
    C=hue(C,'c4d473',soft(.874,1.,t)[:,None]*.239)
    s.mesh('Fiddlehead',surface,C,LEAF,loop=True,st=curve_uv(ang/pi-1.,t[:,None]))
    s.orb('Spiral bud',pts[-1],(radius[-1]*1.207,)*3,top,LEAF,s.n(8,5),s.n(5,3))
    if s.far:
        if not small:
            # Keep the four long blades responsible for the branching silhouette.
            for k in range(4):
                q=mix(pts[(k+2)*7//9],pts[(k+2)*7//9+1],((k+2)*7%9)/9.)
                b=a+1.537*(-1)**k
                s.blade('Fringed blade',q,q+arm(b)*.432+UP*.21,.122,side(b),
                    bottom,top,bend=.294*UP,roll=.38,reach=.69,steps=5,cols=3,phase=b,weight=.52)
        return
    for sign in (-1,1):
        i=np.argmax((K@w)*sign,axis=1)
        c=surface[np.arange(len(pts)),i]
        q=s.stroke('Suture',c,radius*.107,'578c51' if dark else '94be4f',LEAF,4,1)
    if small:return
    for i in range(2,len(pts)-7,2):
        q=pts[i];axis=S[i]
        f=F[i]
        size=radius[i]
        reach=size*(3.241-.923*sin(i*.421))*(1.-.729*soft(.31,.47,t[i]))
        if i>10:reach=size*1.17
        for sign in (-1.,1.):
            R=sign*w
            u=R+axis*.187
            q0=q+R*size*.792
            tip=q0+f*reach*1.521+u*reach
            bend=u*reach*.29+axis*size*.136
            s.blade('Crochet',q0,tip,.631*size,f*.226-u*.057+axis*.627,
                bottom,top,bend=bend,phase=i*3.127+seed,steps=5,cols=3,weight=.143)
        if i>10 and not i%4:
            q0=q+size*axis*.878
            s.orb('Sorus',q0,(.013,.016,.011),'ac9d39',MOSS,6,4)
    for k in range(4):
        i=2+k
        b=a+1.537*(-1)**k
        q=pts[i]
        s.blade('Fringed blade',q,q+arm(b)*.432+UP*.21,.122,side(b),
                bottom,top,bend=.294*UP,roll=.38,reach=.69,steps=9,cols=5,phase=b,weight=.52)

def coil(s):
    s.group='71 Rolled ladder fern'
    stems=[(.117,.124,1.411,3.471,.514,.251,1.328),(-.117,.109,-1.671,2.643,.431,.382,1.251),
          (.193,-.136,2.179,1.714,.283,.577,1.31),(-.11,-.119,-2.22,1.194,.257,.253,1.159),
          (.11,.11,.138,2.171,.413,.18,1.641),(-.219,-.016,-.651,1.631,.223,.376,1.218)]
    for j,(x,z,a,h,r,run,turns) in enumerate(stems):
        scroll(s,v(x,-.053,z),a,h,r,run,turns,.913+j*1.343,dark=(j>2),small=(j>3))
    s.group='72 Drooping rosette'
    for j in range(8):
        a=2.399*j+.48
        span=1.133+.34*sin(a*1.17)
        fernblade(s,arm(a)*.064-.119*UP,a,span,.693+.263*cos(13.11*j),.242+.087*cos(a*3),1.918*j,match=True)
    if not s.far:
        for k in range(5):
            a=k*2.399
            q=arm(a)*.211
            spray(s,q,.423+.113*sin(k),a,reach=1.27,tip=.151,scale=.159)
def hood(s,p,h,r,seed,turn,lean,large=True):
    """A honey-brown mantle beneath a gelatinous hood. The lobes follow
    their own grooves, interrupted in the front by a single broad aperture."""
    frame=rot_y(turn)@rot_z(lean)
    m=s.n(37 if large else 22,10 if large else 8)
    a=np.linspace(.0,TAU,m,endpoint=False)[None]
    t=np.array([-.081,.044,.153,.247,.314,.367,.531])[:,None]
    w=np.array([.356,.462,.427,.41,.421,.449,.406])[:,None]
    z=r*w*(1.+.099*np.sin(6*a-.72*t+seed)+.038*np.cos(13*a-seed*.43))
    c=hue('c4bea1','725033',soft(.191,.378,t)+.176*np.cos(6*a+seed))
    xyz=point(z*np.sin(a),t*h,z*np.cos(a))
    s.mesh('Gnarled foot',p+xyz@frame.T,c,BARK,loop=True)
    if not s.far:
        for i in range(6):
            theta=i*TAU/6+.023*seed
            axis=arm(theta)
            q0=p+frame@(axis*r*.358)
            path=point(.11*np.sin(theta+seed)*r*t,t*h,.035*t*r)
            path=q0+path[:,0]@frame.T
            s.stroke('Rib',path[:5],w[:5,0]*r*.18,'c1b593',BARK,4,1)
    u=np.linspace(.0,1.,s.n(19 if large else 13,7))[:,None]
    height=.326+.674*u
    arch=(.091-.088*np.cos(5.*(a-pi)+.067*seed))*(1.-u)**5.
    cap=.776+.334*np.sin(pi*(u*.919+.07))+.036*np.cos(4*a+seed+u)
    dome=(1.-u**1.841)**.532
    bunch=(.5+.5*np.cos(5.*a+.713*seed))**2
    lobe=soft(.421,.0,u)*bunch
    wind=np.exp(-((periodic(a-3.14+.061*seed)/.816)**2+((u-.542)/.263)**2))
    under=.287*lobe+.836*wind
    radius=r*(cap-.167*under-.121*wind)*dome+.00017
    # Centre falls into a violet hollow, the outer roll catches a pink glint.
    z=h*(height+arch)
    x=radius*np.sin(a)+r*(.139*u*u+.066*np.sin(4.*u+seed))
    y=radius*np.cos(a)-.131*r*u*u
    P=point(x,z,y)
    from Violet import crown,throat
    C=crown(a,u,seed)
    surf=p+P@frame.T
    s.mesh('Violet lobes',surf,C,GLASS,loop=True,st=curve_uv(a/TAU,u),weight=-6.)
    collar=p+point(.364*r*np.sin(a),.292*h,.364*r*np.cos(a))[0]@frame.T
    throat(s,collar,surf,r,h,seed,large)
    if not s.far:
        for j in range(3):
            theta=j*2.398+seed
            k=int(round((theta%TAU)/TAU*m))%m
            q=mix(collar[k],surf[0,k],.726)
            s.orb('Sucker',q,v(.13,.121,.106)*r,'785039',BARK,7,5)

def spore(s):
    s.group='73 Parasite rosettes'
    s.stone('Mass of roots',v(.0,.073,.0),v(1.192,.399,1.094),
            '1b2927','456139',MOSS,2.971,s.n(21,10),s.n(8,5))
    hood(s,v(.0,.057,.048),2.297,.579,1.242,-.137,.083)
    for i in range(7):
        b=i*TAU/7+.416
        q=arm(b)*(.481+.132*cos(i))
        h=1.674+.454*cos(b)+.137*cos(13.5*i)
        hood(s,q+.114*UP,h,.447+.069*cos(11.311*i),i+.16,b-pi,.132*sin(i)+.127,i%2==0)
    for i in range(13):
        a=i*TAU/13+.18
        q=arm(a)*(.911+.112*sin(i*1.071))
        h=.838+.453*cos(a*4.979)**2+.126*cos(a)
        hood(s,q,h,.294+.087*cos(i*4),i*1.146,a-pi,.173*cos(i)+.188,False)
    s.group='74 Hungry croziers'
    for j in range(s.n(16,7)):
        a=j*2.399
        d=arm(a);q=d*(1.162+.077*cos(j*1.87))-.121*UP
        h=.583+.663*cos(6.13*j-1.27)**2
        crozier(s,q,a+1.497,h,.108+.078*cos(j*1.447)**2,1.179,'163436','2e6951',True)
        if not s.far:spray(s,q+.075*UP,.326,a,.936,'427347',tip=.197,scale=.231)
