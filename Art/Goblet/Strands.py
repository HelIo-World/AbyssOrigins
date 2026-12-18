"""Silicified shelf commanded by a pyritised shell.
See Layer4/004 and Thresholds/037. Close forms are original.
"""
from Fluke import *
IRON=('202231','283342','59676b','9f9985','dfcb8e')
CHERT=('141d27','273c42','465857','899184','dcd9b5')
GOLD=('281f29','664433','9d6641','bb9a53','f5dd9e')
SULPHUR=('0f1c29','1c3041','365468','678199','c4cfae')
BLUSH=('321d27','543439','8c544c','b27d65','d5b58d')

def pyrite(s,p,dim,angle,seed,main=True,paint=IRON):
    """Broad rectangular cleavage faces with broken edges and fragments.
    The sloped ends follow the inclination of mineral beds in the wall."""
    U=.5*np.array(dim)
    k=.07+.106*sin(seed*1.741)**2
    direction=angle@np.array([[1.,k*.79,.113],[.116*cos(seed),1.,-.171*k],[.061,.391*k,1.]])
    # Four faces and four chipped chamfers. Keep the same four planes in the
    # distant level, with fewer edge nicks.
    key=seed+2.67*U[0]
    if s.far:
        tint=spine_tone(.356+.116*sin(seed*2.719)**2,paint)
        o=s.timber('Cleavage face',p,U*v(2.,2.,2.),tint,ROCK,frame=direction,bevel=0)
        o['ink']=-7.
        return
    j=np.arange(8)
    k=.041+.431*np.sin(j*1.129+key*1.87)**4
    # Angles viewed from above. The major axis of each corner is shared
    # with a neighbour so facets can be peeled off along an entire edge.
    cross=np.array([[-1.+k[0],1.],[1.-k[1],1.],[1.,1.-k[1]],[1.,-1.+k[3]],
        [1.-k[3],-1.],[-1.+k[4],-1.],[-1.,-1.+k[4]],[-1.,1.-k[0]]])
    if main:rows=np.array([-.966,-.837,-.689,.121,.683,.877,1.])[:,None]
    else:rows=np.array([-1.,-.53,.756,1.])[:,None]
    height=rows+(.081+.039*rows)*np.sin((j%3)*3.13+seed+rows)
    height+=.131*np.cos((j%4)*2.667+key)*soft(.73,.917,rows)
    w=.993+.061*np.cos(j*2.081+rows*5.76+seed)+.073*np.sin(1.13*j+rows*2.13)
    w-=soft(.756,.998,abs(rows))*(.061+.263*np.sin(key+j*1.351)**4)
    P=p+point(cross[:,0]*w,height,cross[:,1]*w)*U@direction.T
    T=.391+.219*height+.164*np.cos(7.*height+2.191*j+key)+.133*np.cos(4.267*j+seed)
    C=spine_tone(T,paint)
    C=hue(C,'9c6d3f',.49*soft(.78,.979,np.sin(2.*j+seed*2.872+height*1.819)))
    pts=[];colors=[];faces=[];count=0
    for f in range(8):
        xy=P[:,[f,(f+1)%8]]
        tint=C[:,[f,(f+1)%8]]
        light=1.+.116*sin(f*2.74+seed*.57)
        if f%2:light+=.138
        pts.append(xy.reshape(-1,3))
        colors.append((tint*light).reshape(-1,3))
        faces.append(triangles(quads(len(rows),2))+count)
        count+=len(rows)*2
    for index,offset in ((0,-1),(-1,1)):
        pts.append(np.vstack([P[index],np.mean(P[index],axis=0)]))
        colors.append(np.vstack([C[index],np.mean(C[index],axis=0)]))
        faces.append(np.array([[l,(l+offset)%8,8] for l in range(8)])+count)
        count+=9
    o=addmesh('Manganese crust',np.vstack(pts),np.vstack(faces),np.vstack(colors),ROCK,
              s.group,weight=-7.)
    if not main:return
    for j in range(2+(int(seed*2.19)%3)):
        lo=.27+.128*j
        layer=lo+.076*sin(2.176*j+seed)
        span=np.linspace(.17,.709+.234*sin(1.71*j+seed)**2,6)
        line=at(P,layer+.07*span,(4.+span)/8.)
        # Fine lateral slopes break the hard cleavage planes.
        w=.021*min(U[0],U[1])*(.151+np.sin(np.linspace(.0,pi,len(line)))**.66)
        s.stroke('Striation',line,w,paint[1 if j%3 else 3],ROCK,4,1)
    if sin(key)<.4:
        q=at(P,.81,.596)
        size=min(.381,.36*U.min())
        pyrite(s,q,v(size,size*1.213,size*.864),direction@rot_z(-.237),seed+1.1,False,
               paint=GOLD if sin(seed*3.93)>.381 else CHERT)

def sample_face(grid,t,a):
    # The exporter splits each quad 0-2. Preserve coincidence even where
    # the flank changes curvature sharply at a suture.
    h,w=grid.shape[:2]
    x=np.asarray(a)*w
    y=np.clip(t,.0,1.)*(h-1)
    ix=np.floor(x).astype(int)
    iy=np.minimum(np.floor(y).astype(int),h-2)
    v=(x-ix)[...,None];u=(y-iy)[...,None]
    j=(ix+1)%w;i=ix%w
    tl=grid[iy,i]
    top=grid[iy,j]
    br=grid[iy+1,j]
    btm=grid[iy+1,i]
    return tl+(br-tl)*np.minimum(u,v)+(top-tl)*np.maximum(v-u,0.)+(btm-tl)*np.maximum(u-v,0.)

def shell(s,p,r,angle,seed,full=True,reverse=False):
    # An involute spiral. Each inner whorl enters the flank of the next.
    # Leave the mouth of the last whorl broken open. This is a solid
    # cast of a long-dead mollusc, not a mechanical flywheel.
    m=s.n(187 if full else 90,99 if full else 49)
    k=s.n(29 if full else 15,12 if full else 7)
    turns=2.147 if full else 1.688
    u=np.linspace(0.,1.,m)[:,None]
    # Keep sufficient samples per raised rib in the visible outer whorl.
    if s.far:u=u**.758
    a=np.arange(k)[None]*TAU/k
    sense=-1. if reverse else 1.
    phase=sense*(.69*pi if full else -.381*pi)
    v0=phase+sense*TAU*turns*(u-1.)
    x=np.cos(v0);y=np.sin(v0)
    d=point(x,y,.031*np.cos(3.*v0+seed))
    dir0=norm(d)
    fwd=point(-y*sense,x*sense,0.)
    origin=np.exp(turns*1.187*(u-1.))
    az=a-.136*np.sin(3.14*u)*sense+.076*np.sin(a*2+u)
    drift=.76*np.sin(a)-.498*np.cos(a*2-.41)
    line=2.*pi*(u*(28.144 if full else 18.28)+.83*u**2)+drift
    cable=np.sin(line)**5+.267*np.cos(17.*a+seed+u*8.143)
    scale=.539+.052*cable+.019*np.cos(7*a+seed+1.187*v0)+.013*np.sin(14.*a+seed+v0)+.039*np.sin(a*3.17+v0*4)+.024*np.cos(5*a+1.311*v0)
    start=origin[...,None]*d
    half=origin*scale
    # Intergrown chambers with rusty sides, fluted termini and a broad opaline centre.
    out=(np.cos(az)*half)[...,None]*dir0
    toward=(signed(np.sin(az),.781)*half*1.216)[...,None]*FRONT
    offset=(.091*np.sin(3.113*az)*soft(.916,1.,u)*origin)[...,None]*fwd
    agate=.116*soft(.91,.99,np.cos(9.71*a+3.16*v0))
    relief=.157*soft(.14,1.,np.sin(line))+.076*np.sin(8.*a+v0)
    luster=.201+.329*u+.164*np.sin(a)+relief
    rgb=spine_tone(luster,IRON)
    band=.351*soft(.74,.963,np.sin(6*a+1.69*np.sin(v0+seed)))
    rgb=hue(rgb,spine_tone(.47+.406*u,GOLD),band+agate)
    rgb*=.949+.207*cable[...,None]+.119*np.cos(3*a+4.*v0)[...,None]
    rgb=hue(rgb,'20232b',.477*soft(.438,.944,-np.sin(line)))
    outer=p+r*(start+out+toward+offset)@angle.T
    # At the break the core has darker radial stratification.
    t=np.array([.0,.142,.189,.363,.486,.717,.887,1.])[:,None]
    lip=(1.-.981*t)[...,None]
    inner=start[-1:]+lip*(out[-1:]+toward[-1:]+offset[-1:])
    inner+=.143*t[...,None]*half[-1:, :,None]*fwd[-1:]
    inner-=(soft(.154,.526,t)*.149+.028*np.cos(a*6.12)*soft(.11,.291,t))[...,None]*fwd[-1:]
    r2=spine_tone(.679-.581*t+.159*np.cos(5*a+seed),CHERT if not reverse else IRON)
    term=p+r*inner@angle.T
    pts=np.concatenate((outer,term[1:]),axis=0)
    C=np.concatenate((rgb,r2[1:]),axis=0)
    ob=s.mesh('Petrified whorl',pts,C,ROCK,loop=True,flip=reverse,weight=-7.)
    if s.far:return
    # Sculpted nacre seams follow the actual circumference of the shell.
    for i in range(22 if full else 9):
        x=(i+.318)/(22. if full else 9.)
        h=.291+.673*x
        t=np.linspace(.0,1.,s.n(37,6))
        az=-.023+.521*t
        twist=.012*np.cos(t*5.131+seed)
        q=sample_face(outer,h+twist,az)
        size=r*(.0019+.0052*x)*(.42+.58*np.sin(t*pi))
        s.stroke('Septa',q,size,'494849' if i%4 else 'b59b5f',ROCK,4,1)
        if i%3==0:
            a0=.181+.047*sin(seed+i*2.377)
            root=at(outer,h,a0)
            size0=r*(.022+.029*x)
            frame=angle@rot_x(.416)@rot_z(sin(seed+i*1.9))
            pyrite(s,root,v(1.01*size0,1.26*size0,size0),frame,i*1.437+seed,False,paint=GOLD)
    if full:
        # Small flutes of compressed sediment leading over the lip.
        for i in range(11):
            a0=.083+i*.037
            t=np.linspace(0.,1.,8)
            q=sample_face(term,.088+.789*t,a0+.017*np.sin(t*3.81))
            s.stroke('Internal ridge',q,(.015-.011*t)*r,'655036',BRONZE,4,1)

def stock(s):
    """An intrusive staircase of broken diagonal slate."""
    s.group='03 Porphyry and greenstone'
    crags=[(-6.354,1.889,4.48,1.416,1.873),(-4.553,1.013,7.01,1.712,1.769),
           (-1.837,1.357,7.713,1.821,1.611),(.677,1.214,8.054,1.778,1.911),
           (3.19,2.618,5.844,1.977,1.603),(5.232,2.629,3.093,1.662,1.407),
           (5.974,.975,1.953,2.076,2.11),(-4.957,-.731,2.533,1.976,1.374),
           (-2.141,-.887,3.15,1.611,1.74),(.011,-.429,3.413,1.881,1.574),
           (1.75,-.012,5.716,1.391,1.171),(3.271,-.072,3.00,1.651,1.429)]
    for i,(x,z,h,w,d) in enumerate(crags):
        seed=1.31*i+.03
        drift=.977+.281*cos(1.837*i)
        rows=[[x,-1.813,z,w*1.172,d*1.12],[x-.331,.937,z,w,d],[x+.118,h*.67,z+drift*.168,w*.847,d*.866],
              [x+drift,h,z+.061,w*.771,d*.633]]
        pillar(s,'Concretion',rows,seed,'152431','465866',s.n(9,6),master=i in (0,2,3),
               tilt=.24+.143*sin(i*3.11),grain=.074)
        if i%3==0:
            s.flake('Silt',v(x+drift,h-.081,z+.343),rot_y(seed)@rot_x(.19),w,d*.813,.236*w,
               '2c3f39','4a6945',ROCK,seed)
    s.group='04 Marcasite beds'
    for i,(base,w,h,turn) in enumerate([
        ((-6.21,-.318,-1.831),1.126,5,-.49),((-4.175,-.629,-2.314),.787,6,.211),
        ((.141,-.314,-2.157),.811,5,-.213),((1.947,-.239,-2.314),1.21,5,-.257),
        ((3.491,-.633,-1.064),1.347,6,-.243),((5.007,-.311,-.197),.946,7,-.317),
        ((5.815,-.57,.745),1.041,4,-.261),((-.919,-.043,2.76),1.341,6,.571),
        ((.814,-.139,2.667),1.312,7,-.334),((1.412,-.431,2.27),1.421,8,-.326)]):
        for j in range(h):
            seed=i*2.131+j*1.879
            x,y,z=base
            x+=-turn*w*j*.857+.07*sin(4.711*j+i)
            y+=w*j*.824
            z+=.11*j-.347*sin(i*1.442)
            # A vein can fracture while the adjacent columns remain coherent.
            q=v(x,y,z)
            n=rot_x(.142*cos(1.641*i))@rot_z(turn+.074*sin(seed*.789))@rot_y(.16*sin(seed*2.87))
            dim=v(1.33*w,1.19*w,1.37*w)*(1.+.184*cos(seed*2.079))
            pyrite(s,q,dim,n,seed,j%4!=1,IRON if j%3 else CHERT)
            if s.far and j%3!=0:continue
            for m in (-1,1):
                p=q+n@(w*v(.396*m,.213*cos(3.14*j+i),-.497))
                r=w*(.437+.23*abs(cos(1.748*seed+.431*m)))
                pyrite(s,p,v(r,1.091*r,1.127*r),n@rot_x(.081*m),seed+.37*m,False,
                        GOLD if (j+i*4)%11==0 else SULPHUR)
                if not s.far and (j+2*i+m)%4==0:
                    o=s.orb('Mineral blisters',p+n@v(.37*r,.44*r,-.29*r),(.67*r,.281*r,.432*r),
                           '557a3d',MOSS,8,5,frame=n,power=.716,ruffle=.15)
                    palette_y(o,'182e29','56803c',p[1]+.168*r,p[1]+.779*r)
                    spray(s,p+n@v(.37*r,.57*r,-.274*r),.756*r,seed+.216*m,reach=.694,tint='68a56b')

def ribs(s,p,angle,scale):
    s.group='02 Compression joints'
    # The last sutures stretch into a spray of corroded brackets.
    for i in range(11):
        t=i/10.
        rel=angle@rot_y(.26-.404*t)
        root=p+scale*rel@v(.33*t,.0,1.87*t)
        extent=scale*(.712+.406*sin(pi*t))
        rows=np.array([[.0,-.461,.0,.439,.591],[1.112,.624,.29,.383,.492],
                 [1.484,1.947,.256,.297,.391],[1.231,3.183,.179,.227,.293],
                 [.493,3.897,-.002,.116,.112],[.051,4.214,-.317,.036,.037]])
        rows[:,:3]=root+extent*rows[:,:3]@rel.T
        rows[:,3:]*=(.611-.101*t)*scale
        o=s.pipe('Petrified rib',rows,'655d52',ROCK,seg=s.n(9,5),k=s.n(4,1),
                rough=.129,axis=rel@BACK,power=.66)
        palette_y(o,'283d45','928871',root[1]+.3,root[1]+extent*4.873)
        if s.far:continue
        for j in (1,2,3):
            q=rows[j,:3]
            size=scale*(.143+.072*sin(i*1.332+j))
            pyrite(s,q+rel@RIGHT*size,v(size,1.26*size,1.183*size),rel@rot_x(.057*j),1.827*j+i*.796,False)

def ammonite(s):
    s.group='01 Exposed ammonoids'
    shell(s,v(-1.938,5.392,-1.308),3.301,rot_y(-.146)@rot_x(.101)@rot_z(.253),1.61)
    shell(s,v(4.879,2.891,-1.718),1.683,rot_y(-.537)@rot_x(.147)@rot_z(.381),
           4.931,False,True)
    shell(s,v(-5.316,1.114,-2.674),.941,rot_y(.346)@rot_x(.36)@rot_z(1.312),2.173,False)
    ribs(s,v(1.213,3.789,-.941),rot_z(-.282)@rot_y(-.497),1.476)
    stock(s)
    s.group='05 Carbonaceous scree'
    for i in range(s.n(18,9)):
        a=i*2.399
        x=6.972*cos(a)
        z=-2.169-1.269*sin(a)*(.319+.681*abs(sin(a)))
        r=.719+.684*cos(i*3.744+.211)**2 if i<9 else .241+.579*cos(i*1.931)**2
        p=v(x,-.363-.367*cos(a*2.741)**2,z)
        facies(s,p,v(1.217*r,r*.791,.937*r),i+2.711,True,master=i%5==0,mossy=True,worn=.79,tilt=.131)
        if not s.far:
            for j in range(4):
                q=p+r*(.44*arm(a*1.31+j*.561)+UP*(.359+.219*cos(3.873*i+2.761*j)))
                angle=rot_y(a-.691*j)@rot_z(.56*sin(j*.211+i*2.767))
                scale=r*(.176+.313*cos(j*1.218+i*4.331)**2)
                pyrite(s,q,v(1.021,1.12,.862)*scale,angle,a+j*3.117,False,
                       GOLD if cos(j*2.333+i)>.662 else CHERT)
            if i%3!=2 and p[1]+r>.211:fernblade(s,p+UP*.496*r,a,.745*r,.679*r,.138*r,a)
            if i%2==0:spray(s,p+UP*.617*r,r*.417,a,tint='7c9a5e')
        elif i%2==0:
            spray(s,p+UP*.738*r,r*.761,a)
    for i in range(9):
        # Weathering creeps along the intersections of the whorls.
        a=i*2.399
        x=-1.943+3.657*cos(a)
        y=5.373+2.273*sin(a)
        p=v(x,y,-.213)
        q=p+v(.292*cos(i),-.457,-.438)
        if i%4==0:veil(s,p,q+RIGHT*1.527,.986,a,size=.791,thick=True)
        if not s.far:
            chain(s,p,.971+.73*sin(a)**2,a,.593,True)
