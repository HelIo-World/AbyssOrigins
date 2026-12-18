"""The sculpted rim, lip vegetation, thin discharges and landing surfaces
of the Kenzan Kazura described in Crown.py."""
from Crown import *
from Sprigs import crozier

class Chalice(Vessel):
    def spraybank(self):
        """The sparse raised edge in Layer4 014/026/027. Angular clusters
        leave the current and the two paths over the shallow plate clear."""
        for j in range(39):
            a=(j+.347*cos(j*4.21))*TAU/39.+.51*self.seed
            if self.mouth(a)>.0 or self.overflow(a)>.0:continue
            rng=np.random.default_rng(117199+112*j+round(self.seed*719.))
            c=self.shape(a,10.485+rng.uniform(-.081,.198),.167)
            w=side(a)
            d=arm(a)
            dark=['2a462a','1e4633','285434','3e4f2d'][j%4]
            light=['95b455','6d9c5e','75a75e','9d994e'][j%4]
            sign=1. if sin(j*2.671)>.0 else -1.
            hs=.639+.394*sin(j*8.432)**2
            for i in range(self.n(9,3)):
                u=i*2.39
                stem=c+(.079*sin(u*1.61))*d+.084*cos(u*1.66)*w
                h=hs*rng.uniform(.193,.481)
                reach=sign*hs*rng.uniform(.087,.512)
                q=stem+h*UP+reach*w+d*.202*sin(u+1.204)
                normal=norm(np.cross(q-stem,w+.461*d))
                edge=norm(np.cross(q-stem,normal+.71*UP))
                self.blade('River grass',stem,q,rng.uniform(.029,.084),edge,
                    dark,light,bend=UP*reach*sign*.379-w*.057*sign,
                    roll=.48,reach=.689,steps=self.n(6,3),cols=self.n(3,2),
                    phase=a+u,weight=.34)
            if self.far or self.fan:continue
            if j%4 in (1,3):
                for i in range(3):
                    a0=a+.0141*(i-1)
                    k=self.shape(a0,10.274,.103)
                    length=rng.uniform(.217,.481)
                    tip=k-d*length+.008*UP+sign*.142*w
                    # Lower leaves curl toward the surface. The palest, thin,
                    # windward edge forms a counterpoint to the raised tufts.
                    tip[1]=.051+.076*cos(a+i)**2
                    self.blade('Rain tongue',k,tip,length*.293,w,
                        '234330','7fa661',bend=UP*.144,roll=.463,reach=.637,
                        steps=8,cols=5,phase=j+i,weight=.114)
            if j%7==3:
                for i in range(3):
                    c0=c+w*.087*i
                    h=hs*(.557+.091*i)
                    q=c0+UP*h+.143*i*sign*w+.044*d
                    self.stroke('Sedge',np.stack((c0,(q+c0)*.5-.036*d,q)),
                              [.011,.009,.007],'658242',LEAF,4,2)
                    self.orb('Fawn head',q,(.028,.061,.035),
                             'ad7c44' if i%2 else 'b69e48',FLOWER,7,5,
                             frame=rot_y(a)@rot_z(-.216*sign),ruffle=.106)
            if j%3==0:
                # A small pinnate blade, bent obliquely across the shoreline.
                t=np.linspace(.0,1.,8)
                f=norm(sign*w-.59*d)
                q=c+.671*t[:,None]*f+UP*(hs*(.25*t+.317*np.sin(pi*t)))[:,None]
                self.stroke('Young fern',q,(1.11-t)*.016,'34633b',LEAF,4,1)
                for k in range(1,7):
                    for z in (-1.,1.):
                        step=.143*sin(pi*t[k])**.637
                        tip=q[k]+step*(z*d+.647*f+UP*.257)
                        self.blade('Curled tip',q[k],tip,step*.314,f,
                            dark,light,bend=UP*.063-f*.011,roll=.53,
                            steps=4,cols=3,phase=k+z,weight=.26)
    def brim(self):
        self.group='06 Gathering lip'
        if self.bud:
            # Several nested, overlapping leaves hide the apical meristem.
            self.orb('Pith',v(.0,2.58,.0),v(6.18,3.51,6.86),'597845',
                SHELL,self.n(16,9),self.n(10,5),ruffle=.068)
            for r in range(2):
                m=10-r*3
                for i in range(m):
                    a=i*TAU/m+self.seed-.627*r
                    t=np.linspace(0.,1.,self.n(13,6))[:,None]
                    u=np.linspace(-1.,1.,self.n(9,4))[None,:]
                    arc=(.048+(.41+.072*r)*np.sin(pi*t)**.54)*u
                    q=a+arc+t**1.16*(.804+.123*sin(i))
                    d=(8.27-2.79*r)*(1.-t**1.359)+t*(2.519-1.826*r)+.65*np.sin(pi*t)
                    y=1.49+(.13+.53*r)+t*(3.981+.51*r+.48*cos(2.391*i))+(2.1-.67*u**2)*np.sin(pi*t)
                    p=point(d*np.sin(q),y,d*np.cos(q))
                    c=hue('365330','a6b553',.24+.503*t+.074*r+.07*np.cos(3*pi*u)+.13*np.cos(a))
                    self.mesh('Furled leaf',p,c,SHELL)
                    if not self.far:
                        self.stroke('Midrib',p[:,4]+.029*UP,.075-.052*t[:,0],'899d4e',BARK,5,1,axis=side(a))
            return
        for i in range(53):
            rng=np.random.default_rng(123+i)
            a=(i+.411*sin(i*1.353))*TAU/53.
            if self.mouth(a)>.0 or self.overflow(a)>.01:continue
            d=rng.uniform(10.364,10.865)
            p=self.shape(a,d,.174)
            if i%4!=1 and (not self.far or i%3==0):
                length=rng.uniform(.181,.782)
                self.orb('Rim moss',p,(length,.081+.085*sin(1.62*i)**2,.286),
                   hue('36583a','649247',.48+.39*sin(i*3.487)),MOSS,self.n(8,5),
                   self.n(5,3),frame=rot_y(a),power=.85,ruffle=.121)
            if i%9 in (1,3) and not self.far:
                # Faint silhouette against the water level.
                h=.362+.382*cos(i*2.632)**2
                crozier(self,p-.011*UP,a+1.59,h,.165*h,1.132,'244637','587745',True)
            if i%3==0 and not self.far:
                for k in range(7):
                    b=a+k*2.399
                    h=rng.uniform(.176,.539)
                    q=p+h*arm(b)+h*.621*UP
                    self.blade('Bank cover',p-.021*UP,q,h*.177,side(b),
                        '27543c','668f49',bend=h*.471*UP,steps=5,cols=3,
                        phase=i+k,roll=.273,reach=.75,weight=.344)
        self.spraybank()
        rng=np.random.default_rng(801)
        n=self.n(1924,191)
        a=np.arange(n)*2.399963
        mask=(self.mouth(a)<.001)&(self.overflow(a)<.01)
        a=a[mask];n=len(a)
        d=rng.uniform(10.118,10.983,n)
        base=np.interp(d,[10.12,10.38,10.63,10.82,10.98],[.052,.181,.198,.171,-.017])
        p=self.shape(a,d,base)
        j=np.arange(n)
        orient=.877*a+.972*np.sin(a*17.72+self.seed)+.651*np.cos(j*2.791)+.49*np.cos(a*19.41)
        q=point(np.cos(orient),np.zeros(n),np.sin(orient))
        sideaxis=point(np.sin(orient),np.zeros(n),-np.cos(orient))
        h=rng.uniform(.096,.294,n)*(.907+.291*np.sin(17*a)+.203*np.cos(7*a))
        w=rng.uniform(.019,.056,n)
        steps=self.n(4,3)
        t=np.linspace(.0,1.,steps)[None,:,None]
        b=(1.-.947*t**2.13)*w[:,None,None]*sideaxis[:,None,:]
        fold=.116+.057*np.sin(j*4.196)
        m=p[:,None,:]+h[:,None,None]*(UP*(t+fold[:,None,None]*np.sin(pi*t))+t*t*q[:,None,:]*.784)
        m+=.023*np.sin(pi*t)*np.sin(j*3.649)[:,None,None]*sideaxis[:,None,:]
        pos=np.stack([m+b,m-b],axis=2)
        c=hue('234532','719e4f',(.17+.763*t[:,:,0]+.123*np.sin(5.450*j)[:,None]))[:,:,None,:]
        c=np.broadcast_to(c,pos.shape)
        st=np.stack([np.broadcast_to(np.array([-.91,.91]),pos.shape[:-1]),np.broadcast_to(t,pos.shape[:-1])],axis=-1)
        faces=quads(steps,2)[None]+j[:,None,None]*steps*2
        # Normal follows the roll of the blades rather than the vertical axis.
        nr=norm(np.cross(-sideaxis,q*.45+UP))
        addmesh('Turf at the lip',pos,faces.reshape(-1,4),c,LEAF,self.group,st=st,n=np.broadcast_to(nr[:,None,None,:],pos.shape),weight=.297)
        if self.fan:
            # Old fan leaf. The cup has split, exposing the radial veins.
            for i in range(self.n(17,7)):
                t=np.linspace(.0,1.,self.n(14,7))
                a=i*TAU/self.n(17,7)+.113*np.sin(pi*t)
                r=1.421+t*8.912
                y=np.interp(r,self.profile[-7:,1][::-1],self.profile[-7:,0][::-1])
                q=self.shape(a,r,y+.025)
                self.stroke('Spent vein',q,.119-.099*t,'60774d',BARK,self.n(6,4),1)
    def lights(self):
        if self.bud or self.walk:return
        # Flora 065. Veils of pendent yellow curls under only one side of
        # each plate. Not all cells are in flower at once.
        self.group='07 Yellow-shining grass'
        for j in range(self.n(144,34)):
            rng=np.random.default_rng(j*27+611)
            sector=j%5
            a=self.seed+[.314,2.133,2.719,3.137,4.431][sector]+rng.uniform(-.298,.296)
            r=rng.uniform(5.71,10.111)
            y=np.interp(r,self.stemprofile[11:,1],self.stemprofile[11:,0])
            p=self.shape(a,r,y)
            angle=a+rng.uniform(-.416,.583)
            sign=1 if j%2 else -1
            w=sign*side(angle)
            size=rng.uniform(.054,.112)
            tip=p-UP*(size*3.338)
            b=np.linspace(0.,1.,self.n(11,6))
            path=tip+size*((1.-(.96-.317*b)*np.cos(1.917*pi*b))[:,None]*w-(np.sin(1.917*pi*b)*(.95-.281*b))[:,None]*UP)
            path=np.vstack([p+UP*.122,tip+UP*.134,path])
            if self.far:
                pts=np.stack([path-.029*w+.015*UP,path+.029*w-.015*UP],axis=1)
                self.mesh('Yellow curl',pts,'dfda6a',LIGHT)
            else:
                thickness=np.linspace(.012,.027,len(path))
                o=self.stroke('Hanging spiral',path,thickness,'d9df69',LIGHT,4,1,axis=arm(angle))
                st=np.repeat(np.linspace(0.,1.,len(path)),4)
                set_look(o,hue('59703c','ebdf67',soft(.0,.43,st)))
                # Saturated flickers on the shaded side of the woody plate.
                # They only become distinct on approach from the lower trail.
                for k in range(3):
                    a2=a+rng.uniform(-.067,.079)
                    r2=np.clip(r+rng.uniform(-.354,.491),4.92,10.369)
                    y2=np.interp(r2,self.stemprofile[11:,1],self.stemprofile[11:,0])
                    p2=self.shape(a2,r2,y2)
                    v2=arm(a2)
                    w2=side(a2)*(-1 if k%2 else 1)
                    length=rng.uniform(.109,.417)
                    b=np.linspace(.0,1.,9)
                    path2=p2-UP*length+(length*.209)*((1.-np.cos(5.331*b))[:,None]*w2-np.sin(5.331*b)[:,None]*UP)
                    path2=np.vstack([p2+UP*.212,path2])
                    d2=norm(np.cross(arm(a2),np.gradient(path2,axis=0)))
                    d2*=.014+.013*sin(j*.532)**2
                    P=np.stack([path2-d2,path2+d2],axis=1)
                    color=hue('75803d','ded85b',soft(.0,.28,np.linspace(.0,1.,len(P)))[:,None])
                    self.mesh('Distant curls',P,color,LIGHT)
    def water(self):
        if not self.pool:return
        self.group='08 Rain pool'
        n=self.n(157,53)
        a=np.linspace(.0,TAU,n,endpoint=False)[None,:]
        r=np.linspace(.01,9.678 if self.walk else 10.217,self.n(26,6))[:,None]
        p=self.shape(a,r,.0)
        p[:,:,1]=-.004
        x=p[:,:,0];z=p[:,:,2]
        green=.16+.513*soft(2.,9.7,r)+.172*field(x,z,.53)+.191*field(x,z,1.07,12.)
        shade=soft(7.628,9.891,r+.218*np.sin(17*a))
        c=hue('357766','93caab',green)
        c=hue(c,'395e3f',.371*shade)
        self.mesh('Collector',p,c,POND,loop=True,st=curve_uv(x*.13,z*.13),weight=1. if self.walk else .0)
        if self.far:return
        for j in range(54):
            a=(j+.371*cos(3.*j))*TAU/54.
            if self.mouth(a)>.0 or self.overflow(a)>.0:continue
            rng=np.random.default_rng(280+j)
            # A pale, slightly broken wet rim, drawn in the water plane.
            d=9.381 if self.walk else 9.942
            b=a+np.linspace(-.061,.034,11)
            r=d+.041*np.sin(42*b)+.027*cos(j)
            edge=self.shape(b,r,.0)
            edge[:,1]=.005
            self.stroke('Wet edge',edge,.009+.021*np.sin(np.linspace(0.,pi,11)), 'a3d1b7',FALL,4,1)
            if j%4 in (1,3):continue
            for k in range(4):
                q=a+.056*sin(k*.674)
                p0=self.shape(q,d-.314*rng.uniform(.0,1.),.0)
                p0[1]=.003
                R=rng.uniform(.031,.114)
                t=np.linspace(-pi*.981,pi*.901,9)[None,:]+.622*k
                u=np.array([.001,.637,1.])[:,None]
                m=p0+point(u*np.sin(t)*R,.002*abs(np.sin(t*3.))*u+.005*u*u,u*np.cos(t)*R)
                self.mesh('Drift leaf',m,hue('417746','85af61',.17+.66*u+.11*np.cos(t)),LEAF,st=curve_uv(t,u))
    def falls(self):
        if not self.pool:return
        self.group='09 Veils of water'
        for j,a in enumerate(self.outlets):
            depth=[38.14,31.428,34.631,39.224][j]
            width=[.321,.206,.243,.151][j]
            for k in range(self.n(5,1)):
                rng=np.random.default_rng(581+j*17+k*3)
                da=0. if k==0 else rng.uniform(-.028,.024)
                w=width if k==0 else rng.uniform(.017,.081)
                length=depth if k==0 else rng.uniform(.235,.921)*depth
                t=np.linspace(.0,1.,self.n(36,14))[:,None]
                u=np.linspace(-1.,1.,self.n(9,4) if k==0 else 3)[None,:]
                first=9.521 if self.walk else 9.774
                arc=1.-np.exp(-14.*t)
                width0=w*(.91+.092*np.sin(t*44+k)+.127*np.cos(t*21+j)-t*.33)
                radius=first+(11.691-first)*arc+.376*t+.023*k
                width0*=1.-.984*soft(.863,1.,t)
                q=a+da+u*(width0/radius)+.023*da*arc
                p=self.shape(q,radius,.0)
                p[:,:,1]=.003-length*t**3.728+.023*np.sin(27*t+4*u+j)*arc*(1.-soft(.861,1.,t))
                p+=arm(a)*((.04*np.sin(33.*t+8.17*u+1.23*j)*(1.-soft(.861,1.,t))+.151*t*np.cos(14*t+.14*k))*arc)[...,None]
                c=hue('73aba1','d6efdf',.44+.23*np.sin(21*t+6*u+1.17*k)+.169*np.abs(u)+.11*np.cos(2*u-21*t))
                self.mesh('Silver spill %02d'%j,p,c,FALL,st=curve_uv(u,t*length),weight=.46)
            if self.far:continue
            for i in range(17):
                b=a+.032*sin(i*2.3999)
                radius=10.379+.474*cos(6.7*i)
                point0=self.shape(b,radius,.0)
                point0[1]=.018+.016*sin(i*4.313)
                r=.036+.043*sin(i*4.)**2
                self.orb('Foam at outflow',point0,(r,.616*r,r*1.842),'b0dac3',FALL,
                       7,4,frame=rot_y(a),power=.67,ruffle=.15)
    def paint(self):
        self.well()
        self.scaffold()
        self.fringe()
        self.brim()
        self.lights()
        self.water()
        self.falls()
        if self.scale!=1:transform(data,scale=self.scale)
def plant(name,low):
    Chalice(name,low).paint()
