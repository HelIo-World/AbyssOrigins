"""Kenzan Kazura. Anatomical study from local Flora 021 / 023, Layer4 006,
007, 008, 009, 014, 024, 026, 027. The trunk and flared underside are a
single surface with overlapping woody braided ribs that divide into the leaf.
"""
from Calyx import *
from RainLip import RainLip

BARK_SHADE=('263e31','304a37','39513a','425a3e','456649','475e44','38523c')
BARK_LIGHT=('4b6844','695f42','616d4b','628252','607543','668354','5f744e')
def wash(p,t,a):
    return hue('25473b','687a4e',.39+.211*np.sin(3*a+t*6.)+.162*np.sin(7*a-5.1*t)+.105*np.cos(21*t+a)+.111*t)
class Vessel(RainLip,Sketch):
    def __init__(self,name,low):
        super().__init__(low)
        self.name=name
        self.walk=name=='Shallow'
        self.bud=name=='Bud'
        self.fan=name=='Fan'
        self.pool=name in ('Shallow','Basin')
        self.seed={'Fan':2.3,'Bud':5.3,'Basin':.1,'Shallow':1.56}[name]
        self.ribs={'Fan':13,'Bud':10,'Basin':17,'Shallow':17}[name]
        self.scale={'Fan':.565,'Bud':.24,'Basin':1.,'Shallow':1.}[name]
        self.depth={'Fan':26.,'Bud':12.,'Basin':42.,'Shallow':42.}[name]/self.scale
        self.outlets=([-.962,1.497,2.484] if self.walk else [pi,1.373,-1.33,-.317]) if self.pool else []
        self.core=[(-self.depth-1.40,3.17),(-self.depth+.6,2.91),(-32.6,2.417),(-26.25,2.029),
                (-21.37,1.924),(-17.93,1.632),(-13.37,1.755),(-10.91,1.533),
                (-9.071,1.583),(-7.35,1.667),(-6.32,1.864),(-5.131,2.194),
                (-4.121,2.968),(-3.512,4.121),(-3.130,5.716),(-2.64,7.224),
                (-2.213,8.473),(-1.913,9.312),(-1.579,10.12),(-1.17,10.564),
                (-.812,10.818),(-.431,10.961),(-.156,10.99)]
        self.stemprofile=np.array(self.core)
    def spine(self,y):
        k=np.maximum(.0,(-y-1.)/self.depth)
        s=self.seed
        return point((2.17*np.sin(k*6.+s)+1.91*np.sin(k*2.71+3*s))*k+.265*k*np.sin(y*.81),
            np.zeros_like(k),(1.756*np.sin(k*6.1+2*s)-2.056*np.sin(k*2.-s))*k+.191*k*np.cos(y*.793))
    def mouth(self,a):
        if not self.walk:return np.zeros_like(a)
        return 1.-soft(.269,.357,np.abs(np.sin(a)))
    def overflow(self,a):
        if not self.pool:return np.zeros_like(a)
        return np.maximum.reduce([1.-soft(.026,.077,np.abs(periodic(a-theta))) for theta in self.outlets])
    def taper(self,y):
        return np.interp(y,self.stemprofile[:,0],self.stemprofile[:,1])
    def shape(self,a,d,y):
        seed=self.seed
        mouth=self.mouth(a);spill=self.overflow(a)
        twist=.086*np.sin(.51*y+seed)+.131*np.cos(.255*y)+.63*soft(-8.,-40.,y)
        root=a-twist
        s=soft(2.,9.6,d)
        wave=np.cos(root*self.ribs+.521*np.sin(3*root+.11*y))
        fleck=np.cos(2.*self.ribs*root+.846*np.sin(6.*root+.131*y))
        wood=.062*wave+.022*fleck+.041*np.sin(a*6.-.394*y)+.032*np.cos(a*3+1.45*seed+.61*y)
        top=.022*np.sin(3*a+.64*seed)+.026*np.cos(5*a-seed)+.011*np.sin(11*a+seed)+.007*np.sin(27*a)
        r=d*(1.+mix(wood,top,s))
        h=y+.117*wave*s+.091*fleck*s+.139*np.cos(3.*a+1.411*seed)*s+.057*np.sin(27*a)*s
        if self.bud:
            r*=.790+.079*np.cos(2*a)+.017*np.cos(a*11.-1.46)
            h+=(.656*np.cos(2.*a)+.236*np.sin(5*a+seed))*s
        if self.fan:
            r*=.864+.151*np.cos(2*a+1.4)
            h+=(np.cos(a+.34)*2.314+.749*np.cos(2*a+1.29)+.41*np.sin(5*a+seed))*s
        if self.walk:
            # Flat 9 m circular interior; two aligned openings receive the trail.
            r=mix(r,d+.229*top*soft(9.76,10.99,d),soft(5.,8.8,d))
            r+=mouth*.45*soft(9.17,10.99,d)
            # Narrow flutes belong to the exposed rim alone. The ends
            # of the hand sweep and the submerged foot disc stay fixed.
            ridge=.11*np.sin(16*a+.96*np.sin(5*a))+.045*np.cos(41*a)+.034*np.sin(76*a)
            r+=ridge*(1.-mouth)*soft(9.25,10.94,d)
            h=mix(h,y,1.-soft(9.69,10.672,d))
        if self.pool:
            h=mix(h,y+.387*(h-y),soft(-.8,-.16,y))
            h=mix(h,-.061+.015*np.cos(49.*a),spill*soft(-.241,-.078,y))
        if self.walk:
            h=mix(h,.001,mouth*soft(-.083,-.012,y))
        return point(r*np.sin(a),h,r*np.cos(a))+self.spine(y)
    def bank_sides(self):
        return self.n(182 if self.walk else 153,61)
    def well(self):
        self.group='01 One creeping vine'
        # Profile traverses from the buried end of the stalk, around the
        # overhang and over the weathered edge to the shallow depression.
        path=self.core[:]
        colr=['243c32','2b4135','334d38','3c4c37','354d3e','375440','3b523f',
              '3a5039','3e553b','344e3d','354e3a','405a3f','395240','426047',
              '445938','475a3a','41593c','48633f','485e3b','485a39','435538','3a533a','45633d']
        lip=[(.028,10.941,'4b7043'),(.183,10.861,'517b42'),(.246,10.623,'668e46'),
             (.218,10.398,'5c8a44'),(.121,10.227,'50774b'),(.037,10.081,'588057'),
             (-.099,9.958,'446d52'),(-.381,9.684,'42735b'),(-.693,8.914,'3b6a58'),
             (-1.172,5.284,'325c54'),(-1.541,.006,'274a45')]
        if self.walk:
            lip=lip[:5]+[(.051,9.917,'5e8a49'),(.013,9.64,'609751'),(.0,9.373,'659858'),
                    (-.061,9.131,'577852'),(-.198,8.487,'477648'),(-.482,.007,'335c4b')]
        if self.fan:
            lip=[(.163,10.81,'4a6d3b'),(.297,10.533,'70954b'),(.145,9.51,'7c9b48'),
                 (-.237,7.7,'698345'),(-.638,5.48,'5e733e'),(-1.212,3.41,'44593c'),(-1.,.006,'697d42')]
        if self.bud:
            lip=[(.639,10.787,'557744'),(1.895,10.543,'6c8a40'),(2.949,9.92,'6e8244'),
                 (3.292,9.714,'8d9655'),(3.086,9.538,'6e8a46'),(2.294,9.011,'5e7341'),
                 (1.067,8.231,'557053'),(-.983,4.623,'344a39'),(-1.13,.007,'3a6c4c')]
        self.profile=np.asarray([(*k,*col(c)) for k,c in zip(path,colr)]+[(y,r,*col(c)) for y,r,c in lip])
        l=self.n(2,1)
        f=spline(self.profile,l)
        y=f[:,0:1];r=f[:,1:2]
        a=np.linspace(.0,TAU,self.n(173 if not self.bud else 115,47 if not self.bud else 31),endpoint=False)[None,:]
        if self.pool:
            a=np.linspace(.0,TAU,self.bank_sides(),endpoint=False)[None,:]
        p=self.shape(a,r,y)
        w=.7*np.sin(a*5+y*.433)+.41*np.cos(a*9+y*.911)+.387*np.sin(a*41-y*.796)
        surface=field(p[...,0]+p[...,2],p[...,1],1.35,3.21)
        bark=1.+.196*surface+.141*np.cos(a*self.ribs-.67*np.sin(.213*y)+self.seed)+.115*w
        paint=f[:,None,2:]*bark[...,None]
        paint=hue(paint,'709141',soft(.322,.797,surface)*.42*soft(-13.,-4.,y))
        if self.pool:
            self.crown_profile(f,a,p,paint)
            return
        self.mesh('Flat-creeper',p,paint,SHELL,loop=True,st=curve_uv(a/TAU,np.linspace(.0,1.,len(f))[:,None]))
    def scaffold(self):
        self.group='02 Braided cambium'
        for i in range(self.ribs):
            if self.far and i%2==1:continue
            q=i*TAU/self.ribs+self.seed
            j=0 if (i%4==0) else 3 if i%3==0 else 6
            path=self.stemprofile[j:19]
            y,r=path.T
            twist=q+(.193+.136*cos(i*2.61))*np.cos(3.12+y*.29+q)+.674*soft(-6,-28,y)*sin(i*2.021)
            pos=self.shape(twist,r*.971,y)
            pos[:,1]-=.116*soft(1.5,5.,r)
            d=(.191+.042*sin(2*i))*(1.+1.34*soft(-9.,-29.,y)+.467*soft(-14.,-7.,y))*(1.-.866*soft(2.77,10.,r))
            if j:d[0]*=.083
            self.pipe('Interwoven root %02d'%i,np.column_stack([pos,d,d*1.37]),
                 BARK_LIGHT[i%7],BARK,self.n(9,4),self.n(2,1),axis=side(q),rough=.097,twist=.64,paint=wash)
            if self.far:continue
            for k in (-1,1):
                t=np.linspace(.0,1.,9)
                r1=mix(3.925+.387*sin(i),10.33+.172*sin(i*7),t)
                y1=np.interp(r1,self.stemprofile[11:,1],self.stemprofile[11:,0])
                aa=q+(twist[-2]-q)*(.713+.287*t)+k*(.158+.075*cos(i*2.23))*t**1.133
                root=self.shape(aa,r1,y1-.047)
                root[0]=mix(root[0],pos[len(pos)-6],.734)
                d1=.162*(1.-t*.893)
                self.pipe('Dividing vein',np.column_stack([root,d1]),BARK_LIGHT[(i+3)%7],
                        BARK,6,1,axis=side(q),rough=.092)
                if self.bud:continue
                for n in (4,6):
                    aa1=aa[n]+k*.106*t[:5]
                    r2=r1[n]+1.643*t[:5]
                    y2=np.interp(r2,self.stemprofile[11:,1],self.stemprofile[11:,0])
                    q1=self.shape(aa1,r2,y2-.05)
                    q1[0]=root[n]
                    self.stroke('Filament',q1,.058*(1.-t[:5]),BARK_LIGHT[i%7],BARK,4,1,axis=side(q))
        self.group='03 Layered plates'
        rng=np.random.default_rng(48)
        for j in range(41 if not self.bud else 19):
            if self.far and j%3:continue
            rng=np.random.default_rng(341+j)
            y0=-7.63-(j%23)*(self.depth-7.9)/23+.44*sin(j)
            a=j*2.399+2.43*self.seed
            d=self.taper(y0)
            point0=self.shape(a,d*.937,y0)
            size=.69+.56*cos(j*.966)**2+1.49*(j%13==0)
            mid0=self.shape(a+.041,d+.486*size,y0+.293*size)
            flare=self.shape(a+.126,d+.748*size,y0+.433*size)
            tip=self.shape(a+.149,d+size,y0+.626*size)
            self.pipe('Cork spur',[(*point0,size*.274,size*.397),(*mid0,size*.203,size*.229),
                 (*flare,size*.094,size*.109),(*tip,.017,.021)],BARK_SHADE[j%7],
                 BARK,self.n(8,4),self.n(2,1),axis=side(a),rough=.129,paint=wash)
            if self.far:continue
            # Broad scalloped woody plates that overlap like fish scales where
            # the vanes meet the stalk. Bent side ribs frame the dark central knot.
            h=rng.uniform(1.346,3.217)
            t=np.linspace(.0,1.,9)[:,None];u=np.linspace(-1.,1.,7)[None,:]
            a0=a-.287+.43*t+(.021+.242*np.sin(pi*t))*u
            y=y0-.326*h+(t-.5)*h
            dr=.075+.36*np.sin(pi*t)*np.cos(u*1.46)-.077*np.cos(pi*u*2)
            p=self.shape(a0,self.taper(y)+dr,y)
            color=hue('284130','6a7546',.12+.746*t+.19*u+.116*np.cos(3*pi*u))
            self.mesh('Cork scale',p,color,BARK)
        if self.bud:return
        self.group='04 Offshoots'
        # Short, strongly bent laterals rise from the same vine. Stagger their
        # height to keep them readable from under the parent cap.
        for j in range(5 if not self.fan else 3):
            a=self.seed+.616+j*2.3999
            d=arm(a);w=side(a)
            baseY=-(13.25+j*4.497)
            wide=[1.968,1.384,2.317,1.663,1.831][j]
            reach=[4.526,3.477,5.032,4.931,4.424][j]
            p=self.spine(baseY)+UP*baseY
            q=p+d*reach+UP*(3.41+1.45*sin(1.37*j)**2)
            path=[(*(p+1.15*d),.556,.511),(*(p+2.19*d+UP*.326),.474,.469),
                  (*(p+(reach-.423)*d+1.183*UP+.162*w),.316,.363),(*(q-1.22*UP),.264,.292),
                  (*(q-.383*UP),.416,.423)]
            self.pipe('New shoot',path,'38573d',BARK,self.n(10,5),self.n(3,1),axis=w,rough=.063,paint=wash)
            R=rot_y(a)@rot_x(-.097+.083*cos(a))
            table=[(-.92,.147,'394b3b'),(-.514,.228,'416247'),(-.31,.644,'4d6446'),(-.145,.913,'4e6944'),
                   (.0,1.,'587943'),(.073,.972,'72944e'),(.038,.912,'527c49'),(-.053,.704,'507444'),(-.116,.002,'456a44')]
            t=np.linspace(.0,TAU,self.n(27,12),endpoint=False)[None,:]
            r=np.array([x[1] for x in table])[:,None]*wide*(1.+.044*np.sin(4*t+a))
            y=np.array([x[0] for x in table])[:,None]*wide*(1.+.029*np.sin(7*t))
            xyz=point(r*np.sin(t)*.87,y,r*np.cos(t))@R.T+q
            c=np.asarray([col(x[2]) for x in table])[:,None,:]*(.97+.195*np.sin(9*t+a))[...,None]
            self.mesh('Secondary cup',xyz,c,SHELL,loop=True)
            if not self.far:
                for m in range(7):
                    idx=m*xyz.shape[1]//7
                    self.stroke('Branchlet',xyz[:5,idx]-.051*UP,[.099,.094,.074,.049,.013],BARK_LIGHT[m],BARK,4,1,axis=side(t[0,idx]))
    def fringe(self):
        self.group='05 Teeth below the brim'
        for j in range(58):
            if self.far and j%3 and j%13 and j%2:continue
            rng=np.random.default_rng(j+843)
            a=j*TAU/58.+.086*cos(8.54*j)+self.seed
            if self.overflow(a)>.051:continue
            d=rng.uniform(8.93,10.864)
            y=np.interp(d,self.stemprofile[11:,1],self.stemprofile[11:,0])
            p=self.shape(a,d,y+.086)
            length=.363+1.786*cos(j*4.72)**4+1.757*(j%13==0)
            w=.138+.247*(length/3.61)
            q=p-UP*length+arm(a)*.249+side(a)*.152
            mid=mix(p,q,.367)+.118*arm(a)
            self.pipe('Fluted barb',[(*p,w*1.219,w),(*mid,w*.546,w*.582),(*q,.008,.009)],
                    BARK_SHADE[j%7],BARK,self.n(7,4),self.n(2,1),axis=side(a),rough=.11)
            if self.far or j%4!=0:continue
            u=np.linspace(0.,1.,9)
            path=p-.067*UP+(.149+.167*np.sin(u*3.5))[:,None]*arm(a)+(.217*np.sin(6*u+a))[:,None]*side(a)-u[:,None]*UP*(length+1.116)
            self.stroke('Looping wisp',path,.058*(1.-.881*u),'365d3f',BARK,5,1)
