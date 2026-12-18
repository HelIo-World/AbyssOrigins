"""The acid cascade. A broken fan of shale over a warm, actively cut tarn."""
from Concretions import *
ANGLES=[((0,16.,-47),(0,15.81,2),53.,.827),((-21,6,-26),(0,11,2),68.,1.16),
    ((2.6,3.41,-24.6),(-.41,5.13,-1.81),78.,1.78),((8,22,-25),(-1.4,2.91,-1.),61.,1.47)]
COOL=('334556','708694');TEAL=('28505a','6e998c');VIOLET=('4a495e','778794')
SAND=('6a7956','ddce89');CALCITE=('7c956d','d7e2b5');SEDIMENT=('4a6973','a9b07e')
def pondEdge(a):
    return .933+.084*np.cos(4*a-.176)+.052*np.sin(5*a+1.11)+.047*np.cos(8*a)
class Spill(Mineral):
    def ridge(self):
        self.wall('Gathered limestone',[(0,-7.7,1.2,13.22,8.84),(0,-5.,.11,14.56,10.98),
                  (0,-1.67,.32,15.14,10.71),(0,-.54,-.3,14.32,10.06),
                  (-.11,-.72,-1,8.2,7.61),(-.24,-1.21,-2.,1.34,1.4)],COOL,15,.077,.73,kind=SLATE,collection=FLOOR)
        self.wall('Supply throat',[(.2,-5.,7.,7.93,3.74),(.13,2,7.78,8.14,3.19),
            (.732,9.38,7.82,6.56,3.59),(.62,17.,8.6,6.4,2.93),(.38,21.,9.31,5.68,2.23),
            (.43,29.7,9.33,5.08,1.97),(.5,33.72,9.68,4.11,1.66),
            (.4,34.55,9.72,3.82,1.41),(.59,34.84,9.73,1.21,.91)],TEAL,43,
            jag=.054,power=.94,slant=(.027,-.071),grain=(53,18),steps=(4,2))
        dye=[VIOLET,COOL,TEAL]
        blocks=[(-12.,4.31,19.47,4.01,4.18,2.37,1.2),(-7.9,7.94,28.06,4.42,3.09,-.54,.4),
          (-4.47,8.5,39.68,3.89,2.53,1.85,.22),(-3.39,8.26,37.16,2.86,3.21,-1.,.32),
          (-10.89,9.58,23.71,2.78,2.84,1.82,-.53),(-8.26,7.008,32.68,2.7,2.16,-2.31,-.87),
          (4.21,8.77,37.38,3.87,3.41,-1.21,.26),(7.36,8.53,34.67,4.49,3.,-.42,.43),
          (10.2,5.41,27.21,3.46,3.96,.13,1.04),(12.6,6.5,24.39,3.87,3.66,-1.97,.42),
          (11.93,3.1,14.38,4.87,4.37,2.,.71),(-10.91,.047,12.81,3.6,3.69,-3.84,.16),
          (8.09,4.31,18.91,3.13,2.64,1.17,-2.35),(-5.,5.87,20.43,3.11,2.57,-1.96,-1.66)]
        for j,(x,z,h,w,d,u,k) in enumerate(blocks):
            self.finger(12+j,(x,-4.36,z),h,(w,d),dye[j%3],SLATE,(u,k))
        self.gullet()
        # Long cleavage lines propagated past the source shelf. The central
        # recessed face is deliberately left dark behind the brightest ribbon.
        for j in range(self.detail(17,11)):
            x=-8.86+(.93*j if self.hi else j*1.43)
            if abs(x)<1.96:continue
            y=13.7+6.9*(1+sin(1.14*j))+4.17*(1.-abs(x)/9.)
            a=abs(x)
            self.wall('Blue quartz seam',[(x,-2,4.94,.32,.67),(x*.87,8.61,5.64,.82,1.21),
               (x*.91,.45*y+4.71,5.93,.749,1.17),(x*1.04,y-.98,5.54,.446,.71),
               (x, y,6.17,.071,.35)],('394958','789686'),482+j,.066,.77,kind=MARL,
               grain=(12,7),steps=(2,1),tilt=.16)
        self.seam((0,0,8.56),34.29,4.37,3.22,184,SEDIMENT,slope=(.031,.11),height=1.55)
        shelves=[(-9.13,26.54,6.11,4.18,3.02),(-10.,19.72,4.,6.78,4.19),
                (8.57,23.,5.63,6.16,3.69),(-8.52,10.99,2.86,5.79,3.42),
                (9.,16.77,3.71,5.7,3.21),(10.91,8.94,2.14,5.,3.58),
                (11.04,6.37,.41,4.74,3.38),(-10.11,5.58,.8,5.16,2.29),
                (4.13,8.74,4.57,3.54,2.78),(-3.43,14.39,5.73,2.47,2.11)]
        rand=seed(23115)
        for j,(x,y,z,w,d) in enumerate(shelves):
            side=np.sign(x);rise=(.071+.186*cos(.94*j))*side
            self.seam((x,0,z),y,w,d,j+35,SEDIMENT,slope=(rise,.12),height=rand.uniform(1.2,2.42))
            if self.hi:
                self.seam((x,0,z),y-.76,w*.926,d*.958,j+58,TEAL,slope=(rise,.12),height=.78)
            for k in range(self.detail(8,3)):
                angle=rand.uniform(-1.17,1.16)
                tx=x+w*.78*sin(angle);tz=z-d*.72*cos(angle)
                ty=y-(x-tx)*rise-(z-tz)*.12
                r=rand.uniform(.146,.486);h=rand.uniform(.81,3.91)
                self.cone((tx,ty,tz),(tx-.16*side,ty-h,tz-.18),r,j+k,('779473','889878'),RIND,MARL,.43)
            if self.hi:
                for k in range(5):
                    u=rand.uniform(-.56,.51);x0=x+w*u
                    y0=y+.11+w*u*rise
                    self.wort(x0,y0,z-.46*d,rand,rand.uniform(.31,.811))
    def gullet(self):
        # Two opening leaves frame the cutting water. Their diagonals echo
        # the tilted outer strata and broken ice columns further down.
        blades=[(-14,3,-15,18,4.9,1.97),(-11,3,-12,29,6.94,2.21),(-8,3,-13,27,5.8,1.19),
           (-7,3,-9.52,35.16,5.47,1.491),(-6.,2.88,-4.74,41.19,6.72,2.24),
           (-3.81,4.63,-2.74,36.31,6.11,.984),(4.54,3.91,3.74,37.17,6.94,1.31),
           (6.4,4.09,8.71,33.34,5.7,1.94),(9.03,3.72,12.14,29.81,4.53,1.1),
           (11.,.61,14.7,24.84,3.41,1.61),(13.,-.38,17.21,17.91,.61,1.36),
           (10.,-1.,8.13,14.41,.83,1.24),(-9.,-1.51,-12.73,14.21,1.82,1.47)]
        rand=seed(875314)
        for j,(x,z,u,h,w,d) in enumerate(blades):
            y=rand.uniform(-2.7,.1)
            self.flake((x,y,z),(u,h,w),(d,1.161*d),j+710,TEAL if j%3==0 else COOL)
            for s in range(self.detail(2,1)):
                sh=rand.uniform(.24,.91)*np.sign(-x)
                tx=x+sh*d
                a=rand.uniform(.886,1.13)
                self.flake((tx,-1,z-.36*d),(u+sh*d,h*rand.uniform(.62,.96),w-.61*d),
                    (.536*d,a*d),j*52+s,('334e59','809787') if s else COOL)
        for j in range(self.detail(21,11)):
            x=rand.uniform(-13.,13.)
            if abs(x)<3.61:continue
            h=rand.uniform(3.8,13.87)
            z=3.7-abs(x)*.285
            self.flake((x,-1.96,z),(x+rand.uniform(-2,2),h,z+rand.uniform(-1.71,2.7)),
              (.649+rand.uniform(.134,.411),1.36),j*16,SEDIMENT if j%3 else TEAL)
        # A deep bight cut behind the falling sheet, with tarn stains.
        self.flake((.11,8.,8.23),(-1.91,39.11,10.18),(2.71,1.32),82,('2d473e','476253'))
        self.flake((.37,6.,7.19),(1.97,37.94,11.14),(2.02,1.49),83,('345255','58725a'))
        self.seam((-.38,0,7.86),34.38,3.83,2.58,416,CALCITE,slope=(.021,.182),height=1.27)
        for j,(x,z,h) in enumerate([(-10.28,-5.2,4.61),(-8.96,-8.36,3.42),
             (6.61,-9.23,2.47),(7.71,-8.07,4.97),(10.42,-5.71,6.02)]):
            for k in range(self.detail(4,2)):
                a=x+rand.uniform(-1.11,1.71);b=z+rand.uniform(-1.19,1.2)
                self.flake((a,-1.07,b),(a+.23*np.sign(a)*h,h*rand.uniform(.48,1.09),b-.217*h),
                       (.91,.95),j*81+k,CALCITE if k==3 else COOL,layer=0.)
    def wort(self,x,y,z,rand,h):
        for j in range(4):
            th=2.*pi*j*.25+.2;rx=cos(th)*h;rz=sin(th)*h
            path=[(x,y-.28,z,h*.082),(x+rx*.46,y+h*.66,z+rz*.481,h*.221),
                  (x+rx,y+h*1.32,z+rz, .031*h)]
            tube('A tuft of sourgrass',path,'6c9652',MAT,MOSS,seg=5,k=2,guide=(.36,.32,1.),
                 shade=lambda p,t,a,n,f:palette('426942','b6cc69',t+.069*f))
    def dish(self):
        self.tarn('A lake under the vein',(-.58,0,-3.45),(10.37,8.26),19,'215e55','a5cc6b',POOL,0.,pondEdge)
        a=rings(self.detail(162,73))
        s,c=angles(a);f=pondEdge(a)
        xs=10.37*s;zs=8.26*c
        u=np.array([1.24,1.198,1.158,1.126,1.086,1.042,.997,.976,.948,.829,.621])[:,None]
        heights=np.array([-3.,-.684,-.173,.127,.316,.387,.341,.184,-.056,-.39,-1.62])[:,None]
        k=np.array([.16,.26,.41,.56,.79,.96,.89,.82,.71,.42,.019])[:,None]
        crown=soft(.993,1.07,u)
        Y=.712*heights+(.42+.56*c)*(.784+.331*np.sin(5.*a+1.91)+.247*np.cos(9.*a))*crown
        Y+=k*(.091*np.sin(18.*a)+.35*np.sin(4.*a+1.07)+.19*np.cos(7*a))
        p=point(xs*u*f-.58,Y,zs*u*f-3.45)
        hue=palette('3f6d65','c4c77d',k+.084*np.sin(14.*a+.31))
        sheet('Warm brim',p,hue,CRUST,MOUTH,True,st=plane([a/(2*pi),u]))
        rand=seed(9082311)
        for sgn in [-1,1]:
            spots=[]
            for j in range(self.detail(38,19)):
                a=rand.uniform(.71,2.447)*sgn
                r=rand.uniform(1.061,1.179)
                X=10.37*sin(a)*r-.58;Z=8.26*cos(a)*r-3.45
                scale=rand.uniform(.311,1.54)
                spots.append((X,.11+rand.uniform(-.41,.42),Z,scale,scale*rand.uniform(.8,1.87),scale*.775))
            self.rubble(spots,324+int(sgn),SEDIMENT)
        for j,(x,z) in enumerate([(-8.37,-7.13),(-10.,-4.),(8.42,-6.71),(8.187,-3.41),(6.26,2),(-4.02,4.39)]):
            for k in range(self.detail(9,4)):
                dx,dz=rand.uniform(-1.08,1.08,2)
                h=rand.uniform(.8,3.7)
                self.cone((x+dx,-.21,z+dz),(x+1.82*dx,h,z+dz*1.45),rand.uniform(.186,.53),j*6+k,CALCITE)
    def water(self,origin,end,width,j,thin=0.):
        # Gravity plus a small inward drift. Longitudinal paint coordinate
        # is travel time, so water accelerates continuously after the brim.
        u=np.linspace(-1.,1.,self.detail(38 if not thin else 12,13 if not thin else 5))[None,:]
        n=self.detail(79 if not thin else 36,31 if not thin else 18)
        start=5 if self.hi else 3
        t=np.r_[np.linspace(-1.,-.23,start),np.linspace(0.,1.,n)][:,None]
        start=range01(-t)
        t=np.maximum(0.,t)
        x0,y0,z0=origin;x1,y1,z1=end
        dx=t*(1.26-.26*t);dy=t*t
        z=mix(z0,z1,dx)+start*4.77;x=mix(x0,x1,dx)
        y=mix(y0,y1,dy)+.193*start
        ripple=.043*np.sin(6.*u+9.*t+j)+.013*np.cos(13.*u-2.*t)
        w=width*(.993-.311*soft(.0,.318,t)+.161*t+.157*soft(.786,1.,t))
        x=x+.296*np.sin(8*t+2.*j)*t*(1.-t)+w*(u*(1.+ripple)+.029*np.sin(5.*t+u+j))
        face=.301*u*u+.094*np.sin(11.*u+.226)+.053*np.cos(17.*u-4.*t)
        z=z+w*face
        y=y+.125*np.sin(3.*u-.23*j)*soft(.31,.0,t)
        pigment=palette('6aa791','e4efd4',.453+.151*np.sin(21.*u+.2)+.14*np.cos(4.*u+5.*t)+.237*t)
        sheet('Riven veil',point(x,y,z),pigment,CHUTE,SOURCE,False,
               st=plane([u+.001,t-.184*start]),weight=thin)
    def overflow(self):
        self.water((.07,35.217,4.067),(-1.047,-.73,-3.497),2.83,0)
        self.water((-2.62,35.16,3.581),(-3.56,-.64,-2.11),.414,3,.5)
        self.water((3.09,35.078,4.15),(2.31,-.925,-2.24),.61,4,.4)
        self.water((8.63,23.89,.884),(6.083,-.71,-3.677),.728,2,.7)
        self.water((-7.161,11.424,-1.178),(-5.791,-.81,-3.78),.383,1,.7)
        if self.hi:
            rng=seed(5361)
            for j in range(15):
                f=rng.uniform(-1.,1.)
                tx=-1.047+2.37*f
                self.water((.07+2.86*f,35.225,4.081),(tx,-.762,-3.61+rng.uniform(-1.04,.627)),rng.uniform(.034,.157),j+13,.86)
        for j,(x,z,rx,rz) in enumerate([(-1.02,-3.37,2.42,1.166),(-3.5,-2.11,.73,.681),
               (2.27,-2.26,1.07,.924),(6.041,-3.61,.839,.581),(-5.778,-3.72,.719,.417)]):
            th=rings(self.detail(79,37))
            u=np.array([1.34,1.13,.94,.686,.51,.02])[:,None]
            h=np.array([-.144,.016,.164,.254,.336,.376])[:,None]
            f=1.+.084*np.sin(5*th+j)+.092*np.sin(9*th)
            Y=h+.052*np.cos(7*th+j)+.041*np.sin(3*th+5*u)
            p=point(x+rx*np.sin(th)*u*f,Y,z+rz*np.cos(th)*u*f)
            sheet('Crown of foam',p,palette('699670','e3f7c9',.22+.85*(1.-u)+.144*np.sin(th*5.)),
               FOAM,FRESH,True,st=plane([th/(2*pi),u]),weight=.71*j)
def make(low=False):
    model=Spill(low)
    model.ridge();model.dish();model.overflow()
