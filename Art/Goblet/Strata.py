"""Geologic markers for the descent. The sweep and contours are hand-specified,
the fracture spacing and secondary inclusions grow from a fixed seed."""
from Calyx import *

FROST=('313f6d','497994','62a6b4','a8e4df','d9fbec')
SAPPHIRE=('1d2d46','3d5078','748fa3','9bd5d8','e8faf2')
JADE=('0e2227','183437','234340','245661','638989')
CHALK=('112028','162d36','293f43','3b5a57','87a598')
INDIGO=('101527','1a2534','283041','324761','7093a3')
GARNET=('101921','142a32','194044','2e5650','579572')

class Quarry(Sketch):
    def vein(self,name,base,delta,radius,palette=JADE,kind=QUARTZ,broken=False,seed=0.,prongs=6,jewel=True):
        # Duplicate the seam of each longitudinal facet to keep flat, hard
        # planes. The crown is sheared and cut again on a second oblique plane.
        R=np.array(base);axis=unit(delta);h=magnitude(np.array(delta))
        across=unit(np.cross(axis,RIGHT if abs(axis[0])<.764 else BACK))
        other=unit(np.cross(across,axis))
        k=prongs
        phase=.736*seed
        a=np.arange(k)*TAU/k+phase
        a+=.079*np.cos(a*2.41+3.8*seed)
        depth=.80+.18*cos(seed*.72)
        form=1.+.1*np.cos(a*3+seed)+.096*np.sin(2*a+seed*1.5)
        beams=(np.sin(a)[:,None]*across+depth*np.cos(a)[:,None]*other)*form[:,None]*radius
        n=7 if not self.far and jewel else 4
        t=np.array([0.,.069,.221,.629,.812,.864,1.] if n==7 else [0.,.63,.826,1.])
        w=np.array([1.044,1.021,.984,1.,.944,.883,.012] if n==7 else [1.01,1.,.938,.012])
        if kind==QUARTZ:
            # The broken facets in Layer4 025 narrow in several distinct steps.
            # On the blade-like pieces a single large facet ends well below the point.
            t[-2]=.738+.079*sin(seed*4.)
            t[-3]=.618+.033*sin(seed)
            if n==7:t[-4]=.49+.08*cos(seed*1.526)
            w[-2]=.682+.116*cos(seed)
            w[-3]=.87
        if broken:
            t[-2]=.875;t[-1]=.941
            w[-2]=.869;w[-1]=.65
        layer=t[:,None]
        skew=radius*(.32*np.cos(2.17*a+seed)+.37*np.sin(a*2+seed))*(.38+.48*broken)
        end=radius*(.275*other*sin(seed*1.84)+.19*across*cos(seed*1.57))
        if kind==QUARTZ:
            end+=radius*(.48*other+.26*across*cos(seed*1.41))
        drift=(1.-soft(.85,.96,layer)) if not broken else 1.
        move=layer*h+skew[None,:]*soft(.04,.57,layer)*drift
        p=R+move[...,None]*axis+w[:,None,None]*beams+soft(.68,1.,layer)[...,None]*end
        if kind==QUARTZ:
            roll=radius*(.33*np.cos(a+seed*1.92)+.18*np.cos(a*2.))
            p[-2]+=roll[:,None]*axis
            if broken:p[-1]+=roll[:,None]*axis
        tone=np.array([col(c) for c in palette])
        tint=np.array([np.interp(t,[0,.19,.59,.86,1.],row) for row in tone.T]).T
        # Independent strips are combined as a single editable object.
        P=[];C=[];U=[];F=[]
        kx=4 if n==7 else 2
        u=np.linspace(0.,1.,kx)
        if kx==4:u=np.array([0.,.053,.962,1.])
        start=0
        for i in range(k):
            j=(i+1)%k
            pts=mix(p[:,None,i],p[:,None,j],u[None,:,None])
            light=1.+.172*sin(i*2.36+phase)+.102*sin(4.*phase+i*.69)
            band=1.+.014*np.cos(layer*36.+i)
            tint_i=light*tint[:,None,:]*band[...,None]+((.263 if kind==QUARTZ and n==7 else .082)*np.abs(u*2.-1.)**8)[None,:,None]*tone[4]
            # Split the vertex normals along the tip bevel. Slender and
            # fractured columns should read differently even in silhouette.
            for lo,hi,edge in ((0,n-1,1.),(n-2,n,1.077)):
                P.append(pts[lo:hi].reshape(-1,3))
                C.append(tint_i[lo:hi].reshape(-1,3)*edge)
                U.append(curve_uv(u[None,:],layer[lo:hi]).reshape(-1,2))
                F.append(triangles(quads(hi-lo,kx))+start)
                start+=kx*(hi-lo)
            if n!=7:continue
            if i%3==1 and h>.85 and jewel:
                path=p[2:,i]
                self.stroke('Shaved bevel',path,np.linspace(.017,.001,len(path))*min(1.45,radius*2.),
                            tone[4]*(1.81 if kind==QUARTZ else 1.04),kind,4,1)
            if i%4==0 and h>1.42 and jewel:
                # Fine twinning planes, broken and embedded just at the edge.
                u0=np.array([.02,.237,.284,.53,.817])
                y0=np.array([.0,.141,.096,.252,.316])
                def point_on(u0,y0):
                    return mix(mix(p[2,i],p[2,j],u0[:,None]),mix(p[3,i],p[3,j],u0[:,None]),y0[:,None])
                path=point_on(u0*.76,y0+.174+.137*sin(j))
                self.stroke('Cleavage',path,.016*radius*(1.-u0*.83),tone[3],kind,4,1)
        for row,sign in ((0,-1),(-1,1)):
            centre=p[row].mean(axis=0)+sign*axis*radius*(.018 if broken else .004)
            P.append(np.vstack([p[row],centre]))
            C.append(np.broadcast_to(tone[row],(k+1,3)))
            U.append(np.column_stack((np.r_[np.sin(a),0],np.r_[np.cos(a),0])))
            F.append(np.array([[i,(i+sign)%k,k] for i in range(k)])+start)
            start+=k+1
        return addmesh(name,np.vstack(P),np.vstack(F),np.vstack(C),kind,self.group,st=np.vstack(U))
    def stone(self,name,p,radii,c0,c1,kind=ROCK,seed=0.,k=9,lev=6,lean=.0,dip=.0):
        angle=np.linspace(0,TAU,k,endpoint=False)[None,:]+seed*.671
        b=np.linspace(-pi*.5+.0003,pi*.5-.0003,lev)[:,None]
        h=signed(np.sin(b),.57)
        w=np.cos(b).clip(0)**.57
        d=1.+.078*np.cos(3*angle+seed*1.13)+.061*np.sin(7*angle-seed*2.7+.61*b)+.067*np.sin(seed+4*b)
        x=w*signed(np.sin(angle),.752)*d
        z=w*signed(np.cos(angle),.834)*d
        v0=h+.055*np.cos(3*angle+seed)*w+dip*x
        P=p+point(x+lean*h,v0,z)*radii
        c=hue(c0,c1,.44+.47*h+.09*np.sin(7*angle+seed+b)+.07*np.cos(2*b-seed))
        return self.mesh(name,P,c,kind,loop=True)
    def flake(self,name,centre,axis,width,depth,thick,c0,c1,kind,seed):
        # Thin fragments with a bevel on the windward edge.
        ang=np.linspace(.0,TAU,self.n(8,6),endpoint=False)[None]+seed
        r=np.array([.682,1.,.957,.734,.009])[:,None]
        y=thick*np.array([-.799,-.206,.316,.816,.885])[:,None]
        x=width*r*signed(np.sin(ang),.63)*(1.+.125*np.cos(5.*ang))
        z=depth*r*signed(np.cos(ang),.82)*(1.+.187*np.sin(3.*ang))
        h=y+thick*r*.119*np.cos(4.*ang+seed)
        p=point(x,h,z)
        if np.isscalar(axis):axis=rot_y(axis)
        p=p@axis.T+centre
        c=hue(c0,c1,.373+.541*h/thick+.16*np.sin(ang+seed))
        self.mesh(name,p,c,kind,loop=True)
    def crystal(self):
        self.group='10 Fragmented foundation'
        rng=np.random.default_rng(622)
        self.stone('Porphyry shelf',v(0.,-.251,.15),v(2.13,.562,1.71),'101c24','29463b',seed=8.,k=self.n(17,8))
        for i in range(self.n(36,10)):
            b=i*2.41
            t=arm(b)
            d=rng.uniform(.65,1.745)
            p=t*d+v(.08,.124,.141)
            r=rng.uniform(.123,.412)
            self.stone('Loose shale',p,(r,.87*r,.96*r),'141d20','35513e',seed=i,k=self.n(8,5),lev=self.n(5,4),dip=.211)
        if not self.far:
            for j in range(64):
                a=j*2.399
                radius=.817+rng.uniform(.014,1.082)
                p=arm(a)*radius+UP*(.559-.269*radius+rng.uniform(-.047,.101))
                w=rng.uniform(.062,.413)
                d=rng.uniform(.109,.541)
                tilt=rot_y(a)@rot_x(rng.uniform(.05,.61))@rot_z(.453*sin(a*8))
                self.flake('Split slate',p,tilt,w,d,.137,'142033','365350',ROCK,a)
            for j in range(333):
                a=j*2.3999
                root=arm(a)*rng.uniform(1.056,2.187)+UP*.099
                h=rng.uniform(.097,.331)+.126*cos(a*8.49)
                reach=.174*sin(3.277*j)
                p=root+UP*max(.09,h)+arm(a)*reach
                self.blade('Moss spire',root,p,rng.uniform(.012,.047),side(a+j*.59),'172623','587747',LEAF,
                    bend=UP*.06,roll=.296,steps=3,cols=2,reach=.56,weight=.326)
        self.group='11 Dead crystal choir'
        cluster=[
            ((-.42,-.31,.54),(.611,6.09,.318),.543,JADE,False),
            ((-.914,.12,.01),(-1.263,4.62,.34),.414,INDIGO,True),
            ((.5,.089,.165),(1.668,4.394,-.12),.527,CHALK,False),
            ((.225,.04,-.321),(.628,2.33,-.481),.412,JADE,True),
            ((-.599,.187,-.423),(-.336,3.36,-.893),.302,GARNET,False),
            ((-1.291,.178,.179),(-1.16,1.731,-.122),.432,JADE,False),
            ((1.32,.221,.102),(1.11,1.873,.388),.445,INDIGO,True),
            ((-.391,.211,1.142),(-.61,2.521,.756),.542,CHALK,False),
            ((.127,.063,1.177),(.94,3.278,.872),.428,INDIGO,False)]
        for j,(p,h,r,c,t) in enumerate(cluster):
            self.vein('Crown %02d'%j,p,h,r,c,broken=t,seed=j*.442,prongs=5+(j%3))
        self.group='12 Daughter crystals'
        for i in range(27):
            rng=np.random.default_rng(781+i)
            a=TAU*i/27+.093
            r=rng.uniform(.133,.295)
            p=arm(a)*rng.uniform(.58,1.431)+UP*rng.uniform(-.02,.33)
            h=arm(a)*rng.uniform(.246,1.127)+UP*rng.uniform(.72,2.174)
            self.vein('Daughter',p,h,r,[INDIGO,JADE,GARNET,CHALK][i%4],seed=i,prongs=5,jewel=not i%3)
            if self.far:continue
            for j in range(3):
                d=a+j*2.46
                rr=rng.uniform(.027,.085)
                self.vein('Face',p+arm(d)*r+.174*UP,arm(d)*.164+UP*rng.uniform(.174,.563),
                          rr,JADE if j else CHALK,seed=j+i*.321,prongs=5,jewel=False)
        if self.far:return
        self.group='13 Ochre lichen and spore branches'
        for i,a in enumerate((-.72,-.4,2.36,2.82,4.25)):
            rng=np.random.default_rng(785+i)
            p=1.69*arm(a)+.017*UP
            self.stone('Weathered piece',p-.1*UP,(.583,.244,.516),'10232a','324f3e',seed=i)
            for j in range(6):
                angle=a+.23*sin(j*2.31)
                h=.25+rng.uniform(.174,.912)
                r=rng.uniform(.025,.069)
                root=p+arm(angle)*rng.uniform(.11,.336)
                tip=root+h*(UP+arm(angle)*.34)+.12*side(angle)
                mid=mix(root,tip,.513)+.071*arm(angle-.84)
                self.stroke('Ochre stem',[root,mid,tip],[r,.749*r,r*.2],'61372c',BARK,6,2)
                for v0 in range(10):
                    t=(v0+1)*.071+.263
                    f=angle+v0*2.3996
                    m=mix(root,tip,t)+.071*sin(pi*t)*arm(angle-.84)
                    h2=r*rng.uniform(.66,2.139)
                    q=m+h2*arm(f)+UP*h2*.69
                    self.stroke('Oxide tip',[m,q],[h2*.337,h2*.201],'764735' if v0%4 else '8b5a37',BARK,5,1)
            for j in range(8):
                b=a-.147+.032*j
                point0=arm(b)*rng.uniform(1.66,2.03)+UP*.081
                q=point0+arm(b)*.162+UP*rng.uniform(.16,.46)
                self.blade('Slategrass',point0,q,.062,side(b),'152d2c','466238',LEAF,bend=.102*UP,roll=.37,steps=5,cols=3)
    def spiral(self):
        self.group='20 Twisted central prism'
        def point_at(t):
            return point(.631*np.cos(3.916*t+.74)-.342*t,-1.1+20.7*t,.41*np.sin(5.74*t-.38)-.442*t)
        def height(t):
            return mix(1.168+.237*np.cos(7.23*t),.15,soft(.747,1.,t))+.169*soft(.26,.0,t)
        def turn(t):
            return .212+TAU*(1.492*t+.124*t*t)+.184*np.sin(8.*t)
        def flank(t,angle,inset=0):
            h=height(t)
            w=.142*np.cos(4*angle+2.8*t)+.093*np.sin(7*angle+1.72*t)+.048*np.cos(11*angle)
            a=turn(t)+angle
            r=h*(1.+w)+inset
            return point_at(t)+point(r*np.sin(a),t*0,r*np.cos(a))
        t=np.linspace(0.,1.,self.n(118,36))[:,None]
        a=np.linspace(0.,TAU,self.n(56,17),endpoint=False)[None,:]
        P=flank(t,a)
        c=hue('33516d','7fb4bf',.22+.531*t+.251*np.cos(a*4)+.164*np.sin(7*a+t*5.23))
        self.mesh('Glassy marrow',P,c,ICE,loop=True)
        self.group='21 Frozen eddies'
        # Ridges are attached closed cross-sections with thick upper lips.
        # The translucent break-up is authored as a second strip, not a helix float.
        for j in range(3):
            phase=j*TAU/3
            # Keep the same erosion samples and icicle attachment points in
            # both tiers. Drop every other ring only at mesh submission time.
            step=135
            t=np.linspace(.011+j*.018,1.-j*.042,step)[:,None]
            a=turn(t)+phase
            bend=.71+.17*np.sin(8.1*t+1.42*j)+.076*np.sin(19.*t+3.2*j)
            d=(1.12+.467*cos(j*2.11))*bend*(.93+.23*soft(.1,.52,t))*(1.-.935*soft(.754,1.,t))
            sections=np.array([(-.41,-.93),(.11,-.51),(.39,-.294),(.68,-.179),(.92,-.081),
                  (1.,.0),(.966,.069),(.91,.111),(.543,.23),(.13,.42),(-.43,.91)])
            u,v0=sections[:,0],sections[:,1]
            w=height(t)+u*d
            h=.824*v0*d
            h+=.165*np.sin(22*t+phase)+.074*np.sin(54*t+phase)*u
            w+=.131*d*np.sin(45*t+phase)*u
            erosion=.65*np.sin(38*t+phase)+.58*np.sin(134*t-phase)+.41*np.cos(71*t+phase)
            w-=.29*d*soft(.44,1.21,erosion)*u
            h+=.143*erosion*u+.105*erosion*v0
            P=point_at(t)+point(w*np.sin(a),h,w*np.cos(a))
            c=hue('385e83','c7ebde',.217+.64*u+.118*np.sin(t*19.+j*3.57)+.086*np.cos(47*t+1.5*j))
            if self.far:
                strip=[0,2,5,8,10]
                color=c[::2,strip].copy()
                color[:,2]=hue(color[:,2],'ddeee3',soft(-.19,.51,np.sin(t[::2,0]*61.+phase))*.47)
                self.mesh('Rime wing %d'%j,P[::2,strip],color,ICE,loop=True,flip=True)
            else:self.mesh('Rime wing %d'%j,P,c,ICE,loop=True,flip=True)
            path=P[:,6]
            for m in range(7):
                if self.far:continue
                lo=round((.019+.136*m+.017*sin(2.45*m+j))*step)
                hi=round((.078+.136*m+.027*sin(1.34*m+j))*step)
                if hi-lo<3:continue
                w0=.018+.051*d[lo:hi,0]*np.sin(np.linspace(0.,pi,hi-lo))**.38
                self.stroke('Hoarfrost',path[lo:hi],w0,'cbe1df',ICE,5,1)
            for n in range(3,step-3):
                if sin(.95*n+1.755*j)+.54*cos(.24*n+1.23*j)<.32:continue
                p=mix(P[n,4],P[n,3],.27)
                angle=a[n,0]
                length=.261+1.492*abs(sin(3.72*n+.47*j))**4
                if n>step*.8:length*=.38
                if self.far:
                    if sin(.236*n+2.3*j)>.843:
                        # The broken ledges jut up above the leading rim.
                        # Anchor to an even row so the bases touch the ice.
                        base0=P[n//2*2,8]-.065*UP
                        pole=(.31+.66*cos(n*.63)**2)*UP+arm(angle)*.461
                        self.vein('Broken ledge',base0,pole,.152,SAPPHIRE,ICE,seed=n*.175,prongs=3,jewel=False)
                    if length<.417:continue
                    # A folded nine-face blade anchored to the reduced rim.
                    point0=mix(P[n,5],P[n,2],.221)
                    if n%2:
                        point0=mix(mix(P[n-1,5],P[n-1,2],.221),mix(P[n+1,5],P[n+1,2],.221),.5)
                    point0+=.048*UP
                    width=.119+.063*cos(n*3.16)
                    v1=.897*width*side(angle)
                    v2=width*arm(angle)
                    low=point0-.699*length*UP+.096*arm(angle)
                    pts=np.array([point0+v1,point0-v1,point0-.66*v2,low+v1,low-v1,
                                  low-.66*v2,point0-length*UP+.179*arm(angle)])
                    F=np.array([[0,3,1],[3,4,1],[0,2,3],[2,5,3],[2,1,5],[1,4,5],[3,6,4],[4,6,5],[5,6,3]])
                    tipcol=hue('477491','cdf6e2',np.array([.02,.04,.0,.718,.641,.528,1.]))
                    addmesh('Drip',pts,F,tipcol,ICE,self.group)
                    continue
                self.vein('Drip',p+.061*UP,-length*UP+arm(angle)*.179,.123+.066*cos(n*3.16),
                                    FROST,ICE,seed=n*.123,prongs=5,jewel=False)
                for k in range(2):
                    if cos(2.1183*n+j*2.399+k*13.466)>.638: continue
                    p0=P[n,7+k]-.036*UP
                    tx=unit(P[n+1,7+k]-P[n-1,7+k])
                    ty=unit(np.cross(P[n,6]-P[n,8],tx))
                    if ty[1]<.0:ty=-ty
                    tz=unit(np.cross(tx,ty))
                    tilt=np.column_stack([tx,ty,tz])@rot_y(.19*sin(n*3.+j))
                    self.flake('Drift',p0,tilt,.214+.113*sin(.918*n+j),.135+.076*k,
                         .046+.018*cos(n*1.37),'7898ad','daede4',ICE,.64*n+j)
                if sin(.236*n+2.3*j)>.843:
                    p=P[n,8]-.065*UP
                    self.vein('Broken ledge',p,(.31+.66*cos(n*.63)**2)*UP+arm(angle)*.461,.143,SAPPHIRE,ICE,seed=n*.175,prongs=5,jewel=True)
        self.group='22 Crown and debris'
        for i in range(13):
            b=i*2.43
            p=point_at(.889)+arm(b)*.21
            h=.684+2.149*cos(i*1.763)**2
            self.vein('Spire',p,UP*h+arm(b)*.467,.18+.091*sin(i*.54),FROST,ICE,seed=i*.77,jewel=not i%2)
        self.vein('Needle',point_at(.891),UP*3.81+RIGHT*.312,.567,FROST,ICE,seed=3.)
        for i in range(26):
            b=i*2.43
            p=arm(b)*(.939+.61*sin(i*1.29)**2)-.411*UP
            size=.482+.405*cos(i*2.14)**2
            self.stone('Ice foot',p,(size,size*1.18,.91*size),'3d5b79','a1cdc8',ICE,
                       i,self.n(9,5),self.n(6,4),lean=.184,dip=.14)
            if self.far:
                # Narrow bevels disappear at distance. Keep a broad,
                # rock-coloured footprint with the tips of the two fans.
                for k in (1,3):
                    a0=b+k*.216
                    org=p+arm(a0)*(.568+.224*k)+UP*(.448-.086*k)
                    w=.284+.161*cos(i*.82+k*1.334)
                    R=rot_y(a0)@rot_x(.119+.39*cos(i+k))
                    xy=np.array([[.0,-.572,.0],[1.,.0,.0],[.0,.0,1.912],[-1.,.0,.0],[.0,.0,-1.534],[.0,.639,.0]])
                    F=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,1],[5,2,1],[5,3,2],[5,4,3],[5,1,4]])
                    C=hue('374862','94c1cd',np.array([.0,.351,.521,.529,.432,1.]))
                    addmesh('Ice ledge',org+w*xy@R.T,F,C,ICE,self.group)
            else:
                for k in range(4):
                    r=b+k*.216
                    p0=p+arm(r)*(.568+.224*k)+UP*(.448-.086*k)
                    w0=.284+.161*cos(i*.82+k*1.334)
                    self.flake('Glacial fan',p0,rot_y(r)@rot_x(.119+.39*cos(i+k)),w0,w0*1.7,
                               w0*.62,'374862','94c1cd',ICE,b)
            self.vein('Broken clutch',p,arm(b)*(.52+.731*cos(2.*i)**2)+UP*(.71+2.66*sin(1.23*i)**2),
                      .57*size,FROST if i%3 else SAPPHIRE,ICE,broken=not i%3,seed=i*.379,jewel=not i%3)
def landmark(name,low):
    s=Quarry(low,13)
    if name=='Spiral':s.spiral()
    elif name=='Crystal':s.crystal()
    else:
        import Cleft
        Cleft.make(name,s)
