"""Hand-shaped landmarks at the lower fault and the two threshold cliffs.
No texture or geometry import. World metres, entrance side -Z, up +Y."""
from Strata import *

def pillar(s,name,path,seed,shade,light,flutes=8,master=False,tilt=.13,grain=.063):
    """Planar splinters at a displaced fault. The ledges are in horizontal
    weathering bands, not orthogonal hoops on a tube."""
    steps=s.n(4 if master else 2,1)
    f=spline(path,steps)
    centre=f[:,:3];height=centre[-1,1]-centre[0,1]
    wx=f[:,3,None];wz=f[:,4,None]
    level=np.linspace(.0,1.,len(f))[:,None]
    N=flutes
    a=TAU*np.arange(N)[None]/N+seed
    a=a+.063*np.sin(a*3.34+seed)
    a=a+.111*np.sin(5.52*level+seed)+.132*level
    r=1.+.138*np.sin(a*2+2.712*seed)+.131*np.cos(a*3+seed)+grain*np.cos(7*a+16.4*level+seed)
    x=signed(np.sin(a),.691)*r*wx
    z=signed(np.cos(a),.639)*r*wz
    y=(.102*np.cos(4*a+seed)+.068*np.sin(17*level+a*2)+tilt*x)*np.minimum(1.,wx)
    y+=soft(.789,1.,level)*(.147*np.sin(4*a+seed)+.241*x)
    P=centre[:,None]+point(x,y,z)
    c=.222+.578*level+.079*np.sin(level*43+seed)+.126*np.sin(level*7+seed*2)
    C=hue(shade,light,c+.087*np.cos(a*4+level*8+seed)+.049*np.cos(31.*level+a))
    if master:
        C=hue(C,'9f9196',.29*soft(.63,.95,np.cos(41*level+.797*np.sin(4*a)+seed))*(.6+.359*np.cos(7*a-.13*seed)))
    K=4 if not s.far and master else 2
    corners=np.array([.0,.083,.914,1.]) if K==4 else np.array([.0,1.])
    pts=[];swatches=[];tri=[];uv=[]
    for j in range(N):
        nxt=(j+1)%N
        u=corners[None,:,None]
        pos=mix(P[:,None,j],P[:,None,nxt],u)
        value=mix(C[:,None,j],C[:,None,nxt],u)
        value*=1.+.101*sin(seed+.754*j)+.087*cos(2.416*j)
        if K==4:
            # Changes of angle and brightness near broad edges.
            relief=np.array([.0,.019,.023,.0])[None,:,None]
            pos+=relief*(pos-centre[:,None,:])
            value*=np.array([.861,1.014,1.032,.871])[None,:,None]
        tri.append(triangles(quads(len(f),K))+j*len(f)*K)
        pts.append(pos.reshape(-1,3));swatches.append(value.reshape(-1,3))
        uv.append(curve_uv(corners[None],level*height*.52).reshape(-1,2))
    for end,direction in ((-1,1),(0,-1)):
        center=centre[end]+direction*UP*.09
        base=sum(map(len,pts))
        pts.append(np.vstack([P[end],center]))
        tri.append(np.array([[base+i,base+((i+direction)%N),base+N] for i in range(N)]))
        swatches.append(np.vstack([C[end],np.mean(C[end],axis=0)]))
        uv.append(curve_uv(np.r_[x[end],.0],np.r_[z[end],.0]))
    o=addmesh(name,np.vstack(pts),np.vstack(tri),np.vstack(swatches),ROCK,s.group,st=np.vstack(uv))
    if master and not s.far:
        # Hairline fractures regularly cross the plane at the fault.
        for j in range(N):
            rng=np.random.default_rng(1327+j+round(seed*319))
            left=P[:,j];right=P[:,(j+1)%N]
            for i in range(1+j%3):
                lo=rng.uniform(.03,.74)
                hi=lo+rng.uniform(.121,.238)
                t=np.linspace(lo,hi,10)
                u=np.clip(rng.uniform(.049,.949)+rng.uniform(-.061,.059,10)+.032*np.sin(t*119),.01,.99)[:,None]
                inv=np.arange(len(f))/float(len(f)-1)
                def seam(line):return np.array([np.interp(t,inv,row) for row in line.T]).T
                q=mix(seam(left),seam(right),u)
                q=q+.023*(q-seam(centre))
                s.stroke('Tension crack',q,.006+.016*np.sin(np.linspace(.0,pi,10)),shade,ROCK,4,1)
    return P

def crooked(s):
    s.group='31 Broken fold'
    A=[
        (-1.48,-1.918,.411,2.12,1.756),(-1.953,.181,.136,1.729,1.431),
        (-2.752,4.451,-.075,1.271,1.342),(-3.109,6.632,-.23,1.142,1.348),
        (-3.037,7.061,-.061,1.251,1.309),(-2.743,7.527,.103,1.434,1.345),
        (-.611,10.345,.241,1.377,1.074),(.616,11.735,.313,1.411,1.173),
        (.96,12.315,.43,1.101,1.313),(.98,12.937,.59,.981,1.295),
        (.72,16.912,.781,1.081,1.115),(.532,21.672,1.117,.793,.913),
        (.367,22.38,1.148,.674,.765)]
    B=[
        (.84,-1.142,-.117,1.439,1.37),(1.417,2.713,.063,1.349,1.327),
        (1.847,6.294,.12,1.07,1.278),(2.314,9.943,.144,.994,.903),
        (2.63,10.495,.092,1.035,1.088),(3.217,10.836,.017,1.17,.939),
        (3.714,11.4,-.216,1.097,.998),(3.609,12.683,-.53,.917,.852),
        (2.714,16.081,-.951,.813,.658),(2.174,17.652,-1.01,.568,.471)]
    C=[
        (1.611,-.99,1.374,1.254,1.448),(.43,3.241,1.786,.911,1.114),
        (-.732,7.569,1.513,.73,.839),(-.946,7.822,1.537,.714,.752),
        (-2.713,9.123,1.257,.863,.742),(-3.063,9.704,1.073,.824,.754),
        (-3.39,12.682,.911,.661,.692),(-3.683,14.271,.627,.421,.537)]
    pillars=[]
    for j,shape in enumerate((A,B,C)):
        P=pillar(s,'Break %d'%(j+1),shape,.693+j*1.72,
            ['282836','1e2333','202b39'][j],['817785','777e86','737684'][j],
            s.n([13,10,9][j],[9,8,7][j]),True,[.337,-.261,.046][j])
        pillars.append(P)
    s.group='32 Parallel joints'
    # Branching offsets line up diagonally with the shafts in the world map.
    ribsets=[(A,0,12,.727,-.685,.452),(A,0,7,-.686,.877,.364),
             (A,1,8,1.118,-.286,.317),(A,0,4,-.537,-.714,.411),
             (A,5,12,.411,.831,.576),(A,6,11,-.716,-.369,.418),
             (B,0,6,-.491,-.797,.382),(B,1,5,.727,.779,.409),
             (B,2,9,.719,-.643,.319),(B,4,8,-.721,.386,.491),
             (C,0,5,-.771,.75,.313),(C,0,7,.266,.832,.413)]
    for i,(seq,lo,hi,x,z,r) in enumerate(ribsets):
        f=np.array(seq[lo:hi+1])
        f[:,0]+=f[:,3]*x
        f[:,1]+=np.linspace(.0,-1.64+.78*sin(i*2.749),len(f))
        f[:,2]+=f[:,4]*z
        f[:,3:]*=r
        f[-1,3:]*=.613
        pillar(s,'Schist seam',f,.139+1.693*i,'282738','73727e',s.n(7,5),tilt=.211*cos(i),grain=.079)
    s.group='33 Fault fans'
    for j,(course,lo,hi,n) in enumerate(((0,3,7,13),(0,7,9,9),(1,4,7,13),(2,3,6,8))):
        axis=(A,B,C)[course]
        rng=np.random.default_rng(1601+j)
        for k in range(n):
            if s.far and k%3:continue
            row=axis[rng.integers(lo,hi)]
            a=k*2.4+1.55*j
            p0=np.array(row[:3])+arm(a)*np.array([row[3],1.,row[4]])*.818
            p0+=UP*rng.uniform(-.247,.182)
            size=rng.uniform(.236,.851)
            s.flake('Scarp',p0,rot_y(a)@rot_x(rng.uniform(-.14,.46)),size,1.21*size,.449*size,
                  '2e3041','8e8188',ROCK,a)
            if s.far:continue
            if k%2==0:
                for l in range(4):
                    b=a+.192*l
                    q=p0+arm(b)*size*.516-size*(.082+.139*l)*UP
                    r=size*(.239+.083*sin(1.53*k+l))
                    s.flake('Flint inclusion',q,rot_y(a)@rot_x(.296),r*1.73,r*2.87,r*.411,'423d4c','97818a',ROCK,b)
            if k%3:continue
            root=p0+arm(a)*size*.71+UP*(.182*size)
            for n0 in range(2+(k%2)):
                a1=a+.169*n0
                h=rng.uniform(.364,2.071)
                path=root+arm(a1)*n0*.092+point(.046*np.cos(np.arange(9)*1.17),-np.arange(9)*h/8,.067*np.sin(np.arange(9)*.83+a1))
                s.stroke('Lithophyte',path,np.linspace(.036,.009,9),'4c5156' if k%2 else '6e604d',BARK,5,1)
                for step in range(2,8):
                    b=a1+step*2.404
                    q=path[step]-.195*UP+.132*arm(b)
                    s.blade('Leadwort',path[step],q,.053,side(b),'364034','757b4b',LEAF,
                         bend=.082*arm(b),roll=.39,steps=5,cols=3,weight=.369)
    s.group='34 Column tops'
    if not s.far:
        for n,P in enumerate(pillars):
            # Step fractures grow directly from the cut face.
            ctr=P[-1].mean(axis=0)
            for idx in range(0,len(P[-1]),2):
                root=P[-1,idx]
                size=.24+.111*cos(n+idx*1.624)
                p0=mix(ctr,root,.776)
                base=p0-UP*(.91+size)
                h1=.336+.896*cos(2.438*idx+.79*n)**2
                path=[[*(base+.11*RIGHT),size,size],[*p0,size*.933,size*.961],
                        [*(p0+h1*UP-.14*RIGHT),size*.779,size*.677]]
                pillar(s,'Split crest',path,.391+idx,'464453','99909b',7,tilt=.593*sin(idx*.693))
            for idx in range(len(P[-1])):
                near=(idx+1)%len(P[-1])
                if idx%2==n%2:continue
                color='b49a80' if (idx+n)%5==0 else '818183'
                trace=P[len(P)//4:,idx]
                fine=P[len(P)//4:,near]
                for offset in (.012,.137,.153):
                    q=mix(trace,fine,offset)
                    centre=P[len(P)//4:].mean(axis=1)
                    q+=.033*(q-centre)
                    r=np.linspace(0.,1.,len(q))
                    width=.008+.016*np.sin(pi*r)
                    s.stroke('Mineral streak',q,width,color,ROCK,4,1)
    s.group='35 Scree and torn edges'
    rng=np.random.default_rng(50)
    for j in range(48):
        if s.far and j%3:continue
        a=j*2.4
        p=point(2.97*np.sin(a),rng.uniform(-.537,.847),2.39*np.cos(a))
        p+=arm(a)*rng.uniform(-.967,.832)
        w=rng.uniform(.351,1.171)
        h=rng.uniform(.58,3.893)
        q=p+arm(a)*rng.uniform(.09,.613)+UP*h
        f=[[*(p-.731*UP),w,1.126*w],[*mix(p,q,.779),w*.871,w*.817],[*q,w*.639,w*.719]]
        pillar(s,'Clinker',f,j*.352,'242537','625e69',s.n(7,5))
        if s.far:continue
        for i in range(5):
            r=rng.uniform(.157,.728)
            p0=p+arm(a+.32*i)*rng.uniform(.08,.755)
            p0[1]=rng.uniform(-.183,.031)
            s.flake('Slate splinter',p0,rot_y(a)@rot_x(.11+.37*sin(j+i))@rot_z(.29*cos(i-j)),
                r,.69*r,.391*r,'242535','6d6374',ROCK,j+.34*i)

def make(name,s):
    if name=='Crooked':crooked(s)
    elif name=='Chute':
        import Cutbank
        Cutbank.chute(s)
    elif name=='Tide':
        import Starless
        Starless.tide(s)
    else:raise KeyError(name)
