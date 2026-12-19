"""Riparian woodland, hand-laid buttresses with clubmoss and aerial roots.
Compare References/Hideout/Thumbnails/shelter_05 and shelter_14.
All dimensions Y up in metres. No proxy terrain is part of the source."""
from Strata import *
import Climber

def at(arr,y,x):
    h,w=arr.shape[:2]
    y=np.asarray(y).clip(0.,1.)*(h-1)
    x=np.asarray(x)*w
    i=np.floor(y).astype(int).clip(0,h-2)
    j=np.floor(x).astype(int)
    k=(j+1)%w
    frac=(x-j)[...,None];t=(y-i)[...,None]
    j=j%w
    return mix(mix(arr[i,j],arr[i,k],frac),mix(arr[i+1,j],arr[i+1,k],frac),t)

def rootframe(p,d):
    a=unit(d)
    r=unit(np.cross(a,UP if abs(a[1])<.957 else BACK))
    f=np.cross(r,a)
    return np.stack([r,a,f],axis=1)
def spray(s,p,spread,sign,reach=1.,tint='83ab43',tip=0.,scale=.25):
    """A rosette of keeled, bent blades for cracks, moss beds and vines."""
    for i in range(5 if not s.far else 3):
        b=sign+i*2.399
        d=arm(b)
        u=.67+.27*cos(i*3.213+sign)
        v=.437+.416*sin(i*2.124+1.71*sign)
        q=p+spread*(d*(.31+u*.66)+UP*(reach*v+tip))
        s.blade('Rosette',p,q,spread*scale*(.44+.68*u),side(b),
                 '244228',tint,bend=UP*(.41*reach*spread),reach=.701,
                 phase=b,steps=s.n(5,3),cols=3,weight=.44)

def veil(s,start,end,hanging,seed,size=1.,thick=False):
    """Festoons with a catenary main stem and leaf-smocked roots descending
    to irregular heights. Hanging parameter is the desired vertical sag."""
    if np.linalg.norm(end-start)<.01:return
    rng=np.random.default_rng(round(43833+169*seed))
    t=np.linspace(.0,1.,s.n(23,9))
    lean=arm(seed+2.451)
    g=(np.cosh(1.57)-np.cosh((2.*t-1.)*1.57))/(np.cosh(1.57)-1.)
    p=mix(start,end,t[:,None])-UP*(g*hanging)[:,None]
    p+=(np.cos(11.7*t+seed)*g*.167)[:,None]*lean
    s.stroke('Bladder vine',p,(.03+.031*thick)*size*(1.+.33*np.cos(8.39*t+.49*seed)),
        '4b6031' if thick else '364426',BARK,s.n(5,4),1)
    w=unit(end-start)
    if s.far:return
    for i in range(2,len(p)-2):
        n=i/(len(p)-1)
        k=-1. if i%2 else 1.
        d=unit(np.cross(w,UP)+.135*RIGHT)
        length=(.147+.126*sin(i+seed)**2)*size
        q=p[i]+length*(d*k-.891*UP)
        s.blade('Heartshaped leaf',p[i],q,.423*length,unit(w+.274*lean),
             '1f4426','77964a',bend=d*length*.24*k,reach=.91,steps=4,cols=3,weight=.487)
        if not thick or i%3!=1:continue
        y=rng.uniform(.413,1.474)*size
        a=2.4*i+seed
        chain(s,p[i],y,a,size*.77,False)

def chain(s,p,h,a,r,green=True):
    t=np.linspace(.0,1.,s.n(9,5))
    spread=.03+.063*r
    path=p+point(spread*np.sin(6*t+a)*np.sqrt(t),-t*h,spread*np.sin(5.11*t+a)*t)
    s.stroke('Aerial roots',path,r*(.042-.031*t)*(1.+.27*np.cos(a+8.2*t)),'425528' if green else '323721',BARK,s.n(5,4),1)
    if s.far:return
    for j,pt in enumerate(path[1:]):
        d=a-.78+j*2.39
        w=.068+.09*sin(j*1.9+a)**2
        h0=r*(.163+.082*cos(d*1.739))
        s.blade('Beard moss',pt,pt+arm(d)*w*r-UP*h0,.042*r,side(d),
                '263c24','6f9541' if green else '535e2d',bend=arm(d)*w*r*.34,
                steps=3,cols=3,weight=.284)
    if green:
        s.orb('Dew',path[-1]-.015*UP,(.014,.022,.014),'aebab4',GLASS,6,4)

def wood(s,rows,seed,level=2,twist=.42,tip=0.):
    """Each limb follows an irregular vein field, with ochre clefts below
    the dark bark and pale lichen pooling above the buttress."""
    vert=s.n(5 if level>1 else 3,2 if level==3 else 1)
    lines=s.n([7,11,21,38][level],[5,6,9,13][level])
    r=spline(rows,vert)
    n=r[:,:3]
    w=r[:,3:4].clip(.007)
    v=norm(np.gradient(n,axis=0))
    u,f=axes(v,BACK)
    t=np.linspace(0.,1.,len(n))[:,None]
    t0=np.arange(lines)[None,:]*TAU/lines
    a=t0+t*twist+.171*np.sin(5.02*t+seed)+.056*np.sin(2*t0+4.*t+seed)
    scar=.137*np.sin(4.*a-3.*t+seed)+.101*np.cos(6.*a+4.*t+seed)+.061*np.cos(9.*a-4.*t-seed)
    bark=.037*np.sin(15.*t0+seed+1.97*t)+.018*np.cos(29.*t0+8.6*t+seed)
    bulge=1.+scar+.041*np.cos(11.*t+seed)+bark
    axis=u*np.sin(a)[...,None]+f*np.cos(a)[...,None]
    p=n[:,None]+axis*(w*bulge)[...,None]
    upness=axis[...,1]
    glow=.182+.379*t+.199*np.sin(a*2+t*3.087+seed)+.631*scar+.831*bark+.152*upness
    mc=.382+.226*np.cos(4.*a+seed)+.297*np.sin(11.*a+19.*t+.1*seed)+upness*.58
    c=hue('2a2422','9d7350',glow+.053)
    moss=hue('25452b','72954a',glow+.17)
    c=hue(c,moss,soft(.291,.738,mc)*.824)
    c=hue(c,'1b2621',.451*soft(-.07,-1.27,p[...,1]))
    if tip:c=hue(c,'697731',tip*soft(.67,1.,t))
    # Close with a shared normal but independent unwrapped grain coordinates.
    # The longitudinal metre scale and the circumferential period are based
    # on the same guide curve in both meshes; no sliding across a LOD fade.
    guide=spline(rows,6)
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide[:,:3],axis=0),axis=1))]
    sdist=np.interp(t[:,0],np.linspace(.0,1.,len(guide)),length)[:,None]
    repeat=max(1,round(2.196*guide[:,3].mean()))
    grain=curve_uv(np.linspace(0,repeat,lines+1)[None]+.071*seed,
                    sdist*.229+.148*seed)
    across=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
    N=norm(np.cross(across,np.gradient(p,axis=0)))
    outward=norm(.877*np.where((N*axis).sum(-1,keepdims=True)<0,-N,N)+.123*axis)
    def seam(A):
        return np.concatenate((A,A[:,:1]),axis=1)
    s.mesh('Old growth',seam(p),seam(c),BARK,st=grain,n=seam(outward),weight=-4.125)
    if level>=2:
        # Thumb-thick tendons stay rooted through the turn of the bark.
        for i in range(s.n(7 if level==3 else 3,1 if level==3 else 0)):
            k=i*2.398+seed
            b=.035+.134*cos(i*2.046)**2
            e=.96-.167*sin(i*3.721+seed)**2
            u0=np.linspace(.0,1.,s.n(16 if level==3 else 11,6))
            q=mix(b,e,u0);h=(k+.42*q+.129*np.sin(8.*q+k))/TAU
            pts=at(p,q,h)
            radii=np.interp(q,t[:,0],w[:,0])*.079*(.052+np.sin(pi*u0)**.449)
            s.stroke('Lipped vein',pts,radii,'526130' if i%3 else '3a3726',BARK,s.n(6,4),1)
    if level>=2 and not s.far:
        # Feathered islands follow a growing limb rather than lying in
        # horizontal layers. Each seam projects barely above the branch.
        count=24 if level==3 else 7
        for j in range(count):
            a=seed+j*2.399
            center=.493+.281*sin(a*1.552)
            length=.146+.127*cos(a)**2
            u=np.linspace(-1.,1.,s.n(10,4))[:,None]
            z=np.linspace(-1.,1.,5)[None]
            reach=(.011+.989*np.cos(u*pi*.5)**.511)*(1.+.157*np.sin(8.*u+seed))
            y=center+length*u
            y=np.maximum(.004,np.minimum(y,.996))
            if (np.diff(y[:,0])<.0001).any():continue
            angle=a*.091+.021*np.sin(4*u+seed)+.034*reach*z
            P=at(p,y,angle)
            N=norm(np.cross(at(p,y,angle+.001)-P,at(p,y+.001,angle)-P))
            G=(reach*(.042+.058*np.cos(a)**2)*(1.-abs(z)**1.67)-.021*abs(z))
            P+=N*G[...,None]
            tone=.819-.516*abs(z)+.127*np.cos(10*u+3*z+seed)
            C=hue('37462b','819445' if j%3 else '73603b',tone)
            s.mesh('Flake of bark',P,C,MOSS)
            if j%2==0:
                q=P[5,2]
                for k in range(4):
                    i=3+k
                    q=P[i,2]
                    d=P[i+2,2]-q
                    h=norm(N[i,2])
                    sign=-1. if i%2 else 1.
                    w=norm(np.cross(h,d))
                    b=.11+.177*cos(a+i)**2
                    s.blade('Clubmoss',q,q+b*(.73*h+sign*.391*w-.69*UP),.193*b,w,
                     '274025','799d47',bend=h*.09,phase=a,roll=.69,steps=5,cols=3,weight=.25)
    return p

def bark_normal(locus,u,a):
    P=at(locus,u,a)
    around=at(locus,u,a+.012)-at(locus,u,a-.012)
    along=at(locus,u+.011,a)-at(locus,u-.011,a)
    N=norm(np.cross(around,along))
    center=at(locus.mean(axis=1,keepdims=True),u,.0)
    return P,np.where((N*(P-center)).sum(-1,keepdims=True)<0,-N,N)

def surface_extents(locus,u,a,scale):
    ring=at(locus,u,a)-at(locus,u,a+.5)
    radius=.5*np.linalg.norm(ring)
    line=np.linalg.norm(at(locus,u+.05,a)-at(locus,u-.05,a))
    half=min(.133,scale*.116/max(.13,line),u-.008,.992-u)
    breadth=min(.109,.132*scale/max(.16,radius))
    return half,breadth

def knot(s,locus,anchor,azimuth,scale,seed,sprout=True):
    """A limb scar in the trunk, with a raised lip of live sapwood.
    The scar runs across the actual ridges, including on a steep root."""
    if s.far:return
    half,span=surface_extents(locus,anchor,azimuth,scale)
    t=np.arange(15)[None]*TAU/15.
    r=np.array([.023,.352,.529,.618,.716,.819,1.04])[:,None]
    curl=.159*np.sin(2.03*np.cos(t)+seed)
    lobe=r*(1.+.09*np.sin(t*3+seed)+.08*np.sin(6*t-seed))
    u=anchor+half*lobe*.76*np.cos(t)
    a=azimuth+.662*span*lobe*(np.sin(t)+curl+.26*np.cos(t))
    P,N=bark_normal(locus,u,a)
    ridge=np.array([.032,.063,.115,.182,.149,.098,-.115])[:,None]
    relief=scale*(ridge+.052*lobe*np.cos(4*t+seed)+.057*lobe*np.sin(t))
    P+=N*relief[...,None]
    rim=np.array([.04,.13,.25,.64,.7,.46,.36])[:,None]
    tone=rim+lobe*(.1*np.sin(5*t+seed)-.12*np.cos(t))
    C=hue('251f19','997348',tone)
    C=hue(C,'506235',soft(.53,.991,r)*soft(-.32,.87,np.cos(t+.63*seed)))
    s.mesh('Old branch • collar',P,C,BARK,loop=True)
    if sprout:
        i=int(np.argmax(P[4,:,1]));q=P[4,i]
        Climber.fountain(s,q,np.arctan2(N[4,i,0],N[4,i,2]),seed,scale*.916,7,.59)

def moss(s,locus,seed,count=13,scale=.37,hang=0.):
    """Trailing islands of moss adhere to the underside of each fork.
    Roll the outer edge back inside the bark, even on a crooked root."""
    if s.far:return
    from Foliage import sprays
    tufts=[]
    rng=np.random.default_rng(round(1832*seed+3911))
    az=np.linspace(-1.,1.,5)[None]
    t=np.linspace(-1.,1.,7)[:,None]
    for i in range(count):
        u=rng.uniform(.087,.88)
        a=i*.382+.631*seed
        r=scale*(.418+rng.random()*.685)
        q,n=bark_normal(locus,u,a)
        if q[1]<-.156:continue
        half,span=surface_extents(locus,u,a,r)
        leaf=(.13+.87*np.maximum(.0,1.-t*t)**.55)*(1.+.14*np.sin(8.*t+a))
        h=u+half*(.926*t+.047*az)
        b=a+span*(.172*np.sin(a+t*3.24)+az*leaf)
        P,N=bark_normal(locus,h,b)
        softcore=(1.-abs(az)**1.51)*(1.-abs(t)**2.45)
        lobe=.071*np.sin(2.4*az+9.*t+a)+.052*np.cos(7.*az-2.*t+seed)
        shell=r*((.302+lobe)*softcore-.107)
        P+=N*shell[...,None]
        tone=.53+.351*softcore+.169*N[...,1]+lobe+.091*t
        C=hue('213e2c','789a46' if i%4 else '9fa94c',tone-.114)
        s.mesh('Root felt',P,C,MOSS)
        bearing=np.arctan2(n[0],n[2])
        if i%5==1 and n[1]>-.157:
            Climber.fountain(s,P[3,2],bearing,a,r*1.46,7)
        else:
            tangent=rootframe(q,n)
            for j in range(5):
                turn=a+2.399*j
                side0=tangent@arm(turn);across=tangent@side(turn)
                origin=P[2+j%3,2]
                length=r*(.291+.183*sin(i*3.12+turn)+.134)
                tip=origin+length*(.53*n+.737*side0-.637*UP)
                tufts.append((origin,tip,.217*length,across,.375*length*n,
                    col('24472d'),hue('60843b','b9c65d',.32+.25*sin(turn)+.36*n[1])))
        if hang>0. and n[1]<.18 and i%5==2:
            fall=min(hang*(.397+.589*rng.random()),P[3,2,1]-.381)
            if fall>.29:
                Climber.tendril(s,P[3,2],fall,bearing,a,.846+.237*sin(a))
    sprays(s,'Clubmoss • frills',tufts,True,.13)

def crown(s,p,rx,h,angle,seed):
    """Folds of hanging leaves on a broad woody fork.
    Only tessellation changes with distance. All growth sites are shared."""
    from Foliage import sprays
    rng=np.random.default_rng(round(232317*seed+2117))
    turn=rot_y(angle)@rot_x(.146*cos(seed))
    def billow(name,q,frame,radii,phase,core,shade,light):
        # Nested scallops, slanted to the sun; not separate pebble normals.
        seg=s.n(23,11) if core else s.n(10,5)
        rings=s.n(7,5) if core else s.n(5,4)
        az=np.arange(seg)[None,:]*TAU/seg+phase*.71
        el=np.linspace(-1.,1.,rings)[:,None]*(pi*.5)
        H=np.sin(el)
        twist=az+.19*H
        irregular=.109*np.sin(3.*az+phase+.724*H)+.058*np.sin(5.*az-2.23*phase)+.053*np.cos(7.*az+H)
        R=(.992+irregular)*np.cos(el)**.862
        if s.far:R*=1.022 if core else 1.108
        peak=H+.212*R*np.sin(az+phase)+R*(.104*np.sin(4.*az+phase)-.071*np.cos(7.*az))
        polar=point(R*np.sin(twist),peak,R*np.cos(twist))
        surf=q+(polar*radii)@frame.T
        n=norm((polar/radii)@frame.T+UP*.352)
        C=hue(shade,light,.377+.627*peak+.12*irregular+.052*np.sin(4.*az+1.47*phase))
        # A separate ink value gives both levels the same leafy wash.
        # Collapse each polar row into a single vertex. The saved faces
        # buy a second ring of volume even in the five-sided distance fan.
        take=np.r_[0,seg:(rings-1)*seg,(rings-1)*seg]
        index=np.zeros(rings*seg,dtype=int)
        index[seg:-seg]=np.arange(1,len(take)-1)
        index[-seg:]=len(take)-1
        qu=index[quads(rings,seg,True)]
        triangles=np.vstack((qu[seg:,[0,1,2]],qu[:-seg,[0,2,3]]))
        def gather(values):
            return values.reshape(-1,3)[take]
        addmesh(name,gather(surf),triangles,gather(C),MOSS,s.group,weight=-6.,n=gather(n))
    billow('Crown • shelter',p,turn,v(.911*rx,.742*h,.711*rx),seed,True,'2d5031','72953d')
    sprays_out=[]; fringe=[]; skirts=[]
    for j in range(11):
        high=j>=8
        a=TAU*(j/8. if not high else j/3.)+seed+rng.uniform(-.146,.146)
        d=turn@arm(a)
        radius=rx*(rng.uniform(.316,.419) if not high else rng.uniform(.413,.496))
        point0=p+turn@v(sin(a),0,.816*cos(a))*rx*(.847 if not high else .412)
        point0+=UP*h*(.579+rng.uniform(-.171,.117) if high else rng.uniform(-.284,.247))
        offset=.287*sin(4.72*j+seed)
        lamp=hue('5b893c','a6bc55',(.839 if high else .346)+offset)
        shade=hue('27503c','497637',(.59 if high else .21)+offset)
        r=v(radius*1.166,radius*(.756 if high else .71),radius*.972)
        frame=turn@rot_y(a)@rot_x(rng.uniform(-.329,.329))
        billow('Crown • branch fan',point0,frame,r,seed+j,False,shade,lamp)
        for m in range(12):
            # Overlap into the pad. A tapered apex and a slight lateral turn
            # break the lower silhouette into individual hanging clusters.
            b=(m+.133*sin(j+m))*TAU/12.+.449*sin(3.11*j+seed)
            radial=frame@arm(b);w=frame@side(b)
            rise=rng.uniform(-.329,.614)
            lift=rise*radius
            base=point0+.469*(frame@(arm(b)*r))+UP*lift*.481
            edge=point0+frame@(arm(b)*r)
            span=radius*rng.uniform(.226,.549)
            tip=edge+radial*span- UP*(radius*(.427-rise*.96)+rng.uniform(.024,.318)*span)
            tip+=w*(.177*span*sin(j+3.72*m))
            bend=UP*radius*(.143+.167*rise)+.157*span*radial
            width=radius*rng.uniform(.114,.195)
            light=hue('427237',lamp,.514+rise+.187*cos(3.*m+seed))
            if not s.far or (m+j)%4!=0:
                sprays_out.append((base,tip,width,w+.274*UP*sin(b),bend,shade,light))
            if not high and sin(4.517*m+j*8.92+seed)>.059:
                # Sloping fronds lie against the edge of the pad. Carry a few
                # of the longest tips into the distant silhouette.
                count=1+round(1.7*(1.+cos(3.328*b+seed)))
                for k in range(count):
                    if s.far and (k>0 or m%2==1):continue
                    u=2.17*j+seed+4.783*m
                    phase=u+2.399*k
                    root=point0+frame@(arm(b)*r)*.41-.247*radius*UP
                    hang=(.953+.207*sin(u) if k==0 else .581+.193*cos(phase))
                    turn0=.237*sin(u+1.41)+.255*sin(phase)
                    drift=.623+.234*rise+.106*cos(phase+2.11)
                    peak=root+radius*(drift*radial+turn0*w-hang*UP)
                    comb=radius*((.138+.055*cos(phase))*radial+.097*UP+.113*sin(phase)*w)
                    width0=(.083+.034*cos(phase+.75))*radius
                    skirts.append((root,peak,width0,w+.63*sin(phase)*UP,comb,
                        hue('173c30',shade,.31),hue('284930','719043',.428+.223*sin(phase))))
            # A shorter, young leaf opens at the sun-facing shoulder.
            if m%3==j%3 and (not s.far or high or m<6):
                n=point0+.346*(frame@(arm(b)*r))+UP*radius*.163
                tip=n+radius*(.84*radial+.187*w+(.342+.157*sin(m*5.11+j))*UP)
                fringe.append((n,tip,.132*radius,w+.332*UP,radius*.179*UP,
                    hue(shade,lamp,.477),hue(lamp,'b6ce60',.217+offset*.64)))
        if not high and (j+int(seed*3))%3==1:
            # A connected, tapering beard. Limit the hanging length near
            # the natural tunnel to preserve the clear headroom of the arch.
            q=point0+.41*d*radius-UP*radius*.271
            drop=min(rng.uniform(1.43,2.92)*radius,q[1]-4.26)
            if drop>.26:
                t=np.linspace(.0,1.,s.n(9,4))
                path=q+point(radius*.13*np.sin(t*5),-drop*t,radius*.11*np.sin(t*7.1))
                s.stroke('Draped moss',path,(.049-.042*t)*radius,shade,BARK,s.n(4,3),1)
                for k in range(8):
                    f=.093+k*.111
                    q0=at(path[:,None,:],f,.0)
                    b=k*2.399+seed
                    size=(.44-.23*f)*radius
                    fringe.append((q0,q0+size*(.461*arm(b)-UP),size*.157,side(b),
                                  size*.163*arm(b),shade,hue(lamp,'628943',.67)))
    sprays(s,'Shingled blades',sprays_out,s.far,.31)
    sprays(s,'Fresh growth and moss',fringe,s.far,.41)
    sprays(s,'Hanging fronds',skirts,s.far or rx<2.431,.19)

def buttresses(s,org,seed,scale,number=10,sidewall=0):
    for j in range(number):
        a=(j+.377*sin(j+seed))*TAU/number+seed
        d=arm(a);lean=side(a)*.54*cos(a+seed)
        span=3.52+.562*sin(j*4.119+seed)*cos(j*3.41)
        if sidewall and sidewall*d[0]<0.:span*=.65
        v=org
        rim=1.26+.439*sin(j*1.665+seed)
        def anchor(t,y):
            return v+scale*(d*(span*t)+lean*sin(4*t)+UP*y)
        base=.622+.187*cos(j+seed)
        rows=[[ *anchor(.191,3.917+.882*cos(5*a)),.625*scale ],
              [ *anchor(.357,2.083),(.14+base)*scale ],
              [ *anchor(.618,.691*rim),base*scale ],
              [ *anchor(.834,.151),.566*scale ],
              [ *anchor(1.042,-.252),.271*scale ],
              [ *anchor(1.112,-.812),.083*scale ]]
        q=wood(s,rows,seed+1.137*j,2 if j%3!=1 else 1,.711)
        if s.far:continue
        moss(s,q,seed+j,6,.33*scale)
        if j%3==0:
            knot(s,q,.382+.051*cos(a),.073*j+.51,.427*scale,seed+j,j%2==0)
        fork=[[*anchor(.388,.87),.231*scale],[*(anchor(.651,.446)+side(a)*.819*scale),.34*scale],
              [*(anchor(.884,.102)+side(a)*1.121*scale),.186*scale],
              [*(anchor(.991,-.312)+side(a)*.894*scale),.079*scale]]
        wood(s,fork,a,1,.49)
        spray(s,anchor(.771,.328),scale*.456,a+.62,.57)
        # Fingers of green emerging from the trough between two roots.
        for i,t in enumerate((.553,.719)):
            ring=at(q,t,np.arange(24)/24.)
            b=ring[np.argmax(ring[:,1])]
            if b[1]>.032:
                Climber.fountain(s,b,a+(-1 if i else 1)*.937,a+i,
                                 scale*(.461+.114*cos(a*3.27+t)),7,.432)

def elder(s):
    s.group='61 Mossy saddle'
    p=wood(s,[[.0,-1.56,.0,2.22],[-.15,.19,.18,1.941],[-.41,2.27,.255,1.527],
            [-.293,3.549,.17,1.434],[.355,5.59,.31,1.288],[.551,7.39,.791,1.108],
            [-.212,9.64,.637,.866],[-.736,11.18,-.163,.714],[-.521,13.622,-.711,.515],
            [.351,14.782,-1.116,.221],[.603,16.791,-1.772,.061]],2.732,3,1.517)
    moss(s,p,6.441,33,.572,2.61)
    buttresses(s,v(0.,0.,0.),1.237,1.)
    knot(s,p,.27,.34,.92,3.881)
    knot(s,p,.214,.76,.767,5.232,False)
    knot(s,p,.381,.125,.59,2.79)
    s.group='62 Bent rafters'
    limbs=[
    ([[-.29,3.472,.14,.99],[-1.59,4.89,.012,.93],[-2.41,5.447,-.791,.764],
      [-3.69,6.847,-1.24,.787],[-4.12,8.19,-1.127,.611],[-5.718,9.61,-1.441,.489],
      [-6.149,11.593,-2.218,.323],[-5.769,12.581,-2.264,.151]],2.13,1.71),
    ([[.33,4.882,.421,.891],[1.774,6.38,.115,.913],[2.883,7.02,.29,.756],
      [3.753,8.77,-.46,.624],[5.692,10.79,-.28,.482],[5.79,12.737,.29,.269],
      [5.428,14.126,.579,.117]],2.717,1.76),
    ([[.34,6.48,.37,.763],[.551,8.26,1.826,.711],[1.791,9.252,3.818,.511],
      [1.23,10.719,4.978,.473],[1.969,12.37,5.272,.216],[2.484,13.431,5.917,.098]],2.32,1.72),
    ([[.47,7.63,.51,.755],[-.151,8.634,-1.042,.713],[.323,9.811,-2.741,.512],
      [-.881,10.23,-3.922,.471],[-1.52,11.317,-4.738,.314],[-1.247,12.189,-5.376,.146]],2.627,1.34),
    ([[-.53,10.3,-.17,.637],[-1.27,11.269,1.241,.613],[-3.123,12.237,3.541,.436],
      [-4.147,14.281,3.348,.251],[-5.30,14.733,3.617,.091]],2.218,1.87),
    ([[-.546,11.71,-.114,.581],[1.39,13.086,.272,.527],[2.113,13.904,2.48,.417],
      [3.173,15.067,2.83,.291],[2.894,16.491,3.719,.089]],2.886,1.687)]
    for i,(rows,r,h) in enumerate(limbs):
        seed=3.142*i+1.194
        b=wood(s,rows,seed,2,.513,1.)
        moss(s,b,seed,13,.383,2.119)
        endpoint=np.array(rows[-1][:3])
        p0=np.array(rows[-3][:3])
        a=np.arctan2(endpoint[0],endpoint[2])
        q=p0+2.191*side(a)+UP*(1.312+.924*sin(i*.129))+arm(a)*.41
        fork=[[*p0,.351],[*(mix(p0,q,.59)+.48*UP-.135*arm(a)),.227],[*q,.073]]
        wood(s,fork,seed+4.199,1)
        crown(s,q,r*.763,h*.806,a,seed+4.32)
        crown(s,endpoint,r,h,a+1.36,seed)
        if i in (0,2,3):
            spur=np.array(rows[2][:3])
            # Small offshoots on the outer side of each crook frame negative
            # space below the taller crown, above the playable capsule.
            end=spur+arm(a+.49*cos(seed))*2.178+UP*(.572+.44*sin(a+seed))
            Climber.thicket(s,spur,end,.165,seed+2.37,1.39 if i==0 else 1.17)
    crown(s,v(.603,16.791,-1.772),3.971,2.214,.734,3.117)
    for j,(p,q,h) in enumerate([
        ((-3.629,6.956,-1.199),(.56,7.788,.241),2.47),((.834,7.62,.319),(4.184,9.229,-.277),2.23),
        ((-4.371,8.421,-1.099),(-.293,10.113,.347),2.11),
        ((-.612,10.329,-3.907),(4.661,9.859,-.491),1.144),
        ((1.231,10.792,4.891),(-2.711,11.959,3.252),2.519)]):
        veil(s,np.asarray(p),np.asarray(q),h,3.72+j,1.14,j<2)
def vault(s):
    """Spanning the safe pocket of Nanachi's back garden."""
    s.group='63 Twin roots'
    for i in (-1,1):
        p=v(4.58*i,.0,.33*i)
        buttresses(s,p,2.917+.917*i,.891,8,i)
        b=wood(s,[[*p-1.29*UP,2.041],[*p+.09*UP,1.921],
            [*(p+v(.13*i,1.693,.086)),1.434],
            [*(p+v(-.477*i,3.341,.211)),1.499],
            [*(p+v(.13*i,4.973,.137)),1.277],
            [*(p+v(.473*i,6.388,-.529)),1.093],
            [*(p+v(-.377*i,8.418,-.391)),.934],
            [*(p+v(-.941*i,10.274,-1.409)),.379]],3.727+i,3,1.341*i)
        moss(s,b,27+i,39,.493,1.671)
        crown(s,p+v(-.941*i,10.274,-1.409),2.687,1.83,i*1.121,4.443+i)
        q=p+v(1.59*i,8.31,2.987)
        stem=wood(s,[[*(p+UP*3.27),1.035],[*(p+v(.99*i,5.274,1.644)),.871],
                    [*(p+v(.827*i,6.848,2.657)),.68],[*q,.371]],2.366+i,2)
        moss(s,stem,51.37+i,15,.281,2.871)
        crown(s,q,2.17,1.711,.811+i*.73,17.215+i)
        knot(s,b,.295+i*.072,.47-i*.226,.857,4.75+i,i>0)
        branch=p+v(.51*i,5.12+i*.461,.32)
        Climber.thicket(s,branch,branch+v(1.689*i,.324,-1.695),.148,8.2+i,1.31)
    s.group='64 Arch'
    carrier=wood(s,[[-4.621,4.347,-.471,1.273],[-3.149,5.855,.183,1.097],
         [-2.342,6.314,-.091,.89],[-1.12,6.824,-.361,.964],[.683,6.66,-.37,1.029],
         [2.083,6.1,.04,1.103],[3.593,4.686,.65,1.174],[4.681,3.986,.658,1.131]],1.184,3,1.043)
    moss(s,carrier,2.307,34,.471,1.281)
    beam=wood(s,[[-4.457,4.762,-.017,1.16],[-3.161,6.168,1.682,1.04],[-1.281,6.981,2.091,1.17],
         [.34,7.427,2.741,.916],[1.84,8.833,2.717,.842],[2.965,8.428,2.243,.931],[5.81,6.648,2.911,.363]],7.439,2,-1.139)
    moss(s,beam,38.91,21,.381,1.5)
    b=wood(s,[[.12,6.69,-.381,.81],[-1.731,7.426,-.698,.79],[-2.091,8.496,-1.621,.617],
                [-1.72,9.962,-2.215,.511],[.531,10.812,-2.769,.261]],6.37,2,1.149)
    crown(s,v(.531,10.812,-2.769),2.761,1.334,1.79,3.183)
    crown(s,v(.529,8.976,2.363),3.18,1.891,.0,7.146)
    for i in range(4):
        a=i*2.176
        q=v(-.68+.036*i,6.791,.049)
        d=q+UP*(1.68+.63*sin(a))+arm(a)*1.411
        wood(s,[[*q,.472],[*(mix(q,d,.642)+side(a)*.338),.361],[*d,.171]],a,1)
        crown(s,d,1.834,1.29,a,1.251+i)
    for i in range(s.n(22,10)):
        c=.086+.83*i/s.n(22,10)
        k=at(carrier,c,.49+.14*sin(1.273*i))
        h=min(k[1]-3.89,2.24+.81*cos(i*5.432))
        if h<=.3:continue
        if i%4==2:
            Climber.tendril(s,k,h,pi+1.014*cos(i),8.316+i,1.137)
        else:
            chain(s,k,h,1.713*i,.81+.323*sin(1.784*i)**2,i%3!=1)
    for j,(p,q,h) in enumerate([
        ((-3.196,5.856,.323),(.71,6.769,-.33),1.331),
        ((.0,6.131,.0),(3.714,5.322,.177),1.027),
        ((-4.287,8.37,-1.055),(-1.719,9.277,-2.064),2.97),
        ((-1.73,9.759,-2.133),(3.717,9.122,-.37),2.21)]):
        veil(s,np.asarray(p),np.asarray(q),h,14.357+j,1.356,j>1)
def make(name,low):
    s=Quarry(low,16)
    if name=='Elder':elder(s)
    elif name=='Vault':vault(s)
    elif name in ('Coil','Spore'):
        import Fringe
        if name=='Coil':Fringe.coil(s)
        else:Fringe.spore(s)
    elif name in ('Slate','Lichen','Spring'):
        import Thermal
        if name=='Spring':Thermal.make(s)
        else:Thermal.moraine(s,name=='Slate')
    else:raise ValueError(name)