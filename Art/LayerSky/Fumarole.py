"""The gas deposit. Warm ochre sinter in a cold indigo fracture. The
repeated nozzles are keyed to the gas plumes, not decorations on top."""
from Concretions import *
ANGLES=[((0,6.32,-24.83),(.21,4.11,.23),61.,1.5),
        ((-17.2,9.46,-14.31),(0,2.53,.26),67.,1.42),
        ((4.6,3.7,-17.98),(.81,.63,-1.31),62.,1.7),
        ((5.47,27.8,-9.72),(0,.9,-.6),57.,1.4)]
# x, y, z, throat width, depth, phase
NOZZLES=((2.17,3.86,.34,2.017,1.761,.039),
         (-5.56,6.69,2.14,1.393,1.024,.491),
         (6.74,1.07,-3.37,1.154,1.381,.61),
         (-3.63,1.81,-4.01,1.28,.897,.221),
         (8.14,7.69,4.03,1.14,1.411,.836))
PLATE=(('3e4663','798399'),('475066','687998'),('434451','778284'))
BRINE=('666776','b8a485')
CHALK=('635454','d9c39a')
STRIPE=('6c5b60','c49069')
SPARS=('483e56','deb682')
BOWL=[(1.29,-1.54,.13),(1.21,-.41,.36),(1.134,-.17,.51),(1.126,.011,.76),
      (1.133,.07,.75),(1.197,.09,.76),(1.207,.158,.876),(1.168,.267,.884),
      (1.123,.317,.895),(.988,.341,.998),(.92,.289,.881),(.87,.241,.674),
      (.85,.099,.584),(.78,-.071,.221),(.557,-.692,.021)]
def mineralHot(p,a,hue,m):
    band=field(p[...,0],p[...,2],1.13,5)
    amount=np.clip(.31+.36*np.cos(4.*a+.37)+band*.31,0.,1.)
    frost=palette('918881','e4e0bf',amount)
    return mix(hue,frost,(amount*m*.681)[...,None])
class Ore(Mineral):
    def apron(self):
        self.wall('Amber vent bed',[(0,-7.87,.13,9.57,6.98),(-.314,-3.36,.436,10.71,7.93),
           (.11,-1.18,-.31,11.63,7.87),(.12,-.41,-.42,11.21,7.81),
           (.42,-.18,-.14,9.94,7.04),(.14,.028,.67,5.78,4.8),(0,.081,.66,1.,1.)],
           PLATE[0],1224,.071,.783,slant=(.006,.032),kind=SLATE,collection=FLOOR)
        self.wall('Upper lahar',[(-.37,-5.54,4.,9.76,3.46),(.12,.71,4.79,9.71,3.8),
            (.33,1.84,4.61,9.09,3.87),(-.41,2.6,5.61,8.37,2.9),
            (-.3,2.92,5.,2.08,1.93)],BRINE,721,.092,.78,slant=(.013,.017),kind=OXIDE,collection=FLOOR)
        # Scattered banks, tallest on the far left to preserve a clear view of
        # the active central vent and the innermost spring.
        wedges=[(-9.88,4.1,(-11.2,15.87,5.4),1.48),
             (-7.98,5.41,(-9.41,18.16,6.17),1.47),
             (-5.17,6.21,(-6.72,14.87,7.23),1.286),
             (-3.19,5.68,(-4.61,10.96,6.61),.94),
             (8.83,5.71,(11.07,12.673,6.81),1.741),
             (5.412,6.01,(6.016,12.86,6.83),1.29),
             (3.178,6.27,(3.917,9.32,7.461),1.024),
             (-9.141,.71,(-11.93,7.64,1.4),1.113),
             (-9.186,-1.612,(-10.18,4.043,-1.33),1.141),
             (9.48,-1.341,(11.981,5.93,-1.534),1.381)]
        rng=seed(4159)
        for j,(x,z,c,r) in enumerate(wedges):
            self.flake((x,-2.16,z),c,(1.06*r,r*1.1),j+481,PLATE[j%3],spall=.816)
            for k in range(4):
                a=sin(k*2.39)*r;b=cos(k*2.39)*r
                fac=rng.uniform(.532,.941)
                self.flake((x+a,-1.79,z+b),(c[0]+a,fac*c[1],c[2]+b),(.71*r,.832*r),
                     j*19+k+543,PLATE[(j+k)%3] if k else BRINE,spall=1.04,kind=MARL)
        for j,(x,y,z,rx,rz) in enumerate(((-8,5.73,2.,3.7,2.37),(-5.11,3.19,2.07,3.76,3.06),
                (6.63,4.34,3.62,4.41,2.47),(1.42,2.64,.94,4.19,2.19),(-6.41,1.71,-2.69,3.27,2.34))):
            self.seam((x,0,z),y,rx,rz,j+19,STRIPE,OXIDE,(rng.uniform(-.16,.16),.12),.77,1.643)
            self.seam((x,0,z),y-.571,rx*.94,rz*.94,j+17,PLATE[1],OXIDE,(.092,.14),.913,1.935)
    def nozzle(self,j,row):
        x,y,z,w,d,phase=row
        h=y+1.21
        # The edge follows a lopsided crater with a high back wall, a white
        # collar and internal copper staining below an incised overflow notch.
        profile=[(1.675,-h,.009),(1.426,-.78*h,.136),(1.101,-.638*h,.271),
            (1.056,-.624*h,.394),(1.178,-.611*h,.418),(1.161,-.534*h,.526),
            (1.019,-.518*h,.423),(.853,-.391*h,.374),(.798,-.26*h,.546),
            (.907,-.216*h,.711),(.954,-.181*h,.694),(.891,-.126*h,.642),(.817,-.097*h,.61),
            (.978,-.064*h,.765),(.987,-.029*h,.912),(.931,-.01*h,.972),
            (.815,.019*h,.956),(.71,.026*h,.718),(.622,.013*h,.624),
            (.546,-.034*h,.443),(.487,-.142*h,.166),(.424,-.831*h,.0)]
        rng=seed(431+j)
        self.spring('Exhalation throat',(x,y,z),(w,d),j*4.31,profile,CHALK,OXIDE,
                    (.566,-.049*h,'4b665d','e6bf76'),mineralHot,phase)
        # Finger-shaped channels and the finer calcite whiskers parallel
        # them under the irregular rim of the vent.
        for k in range(self.detail(17,7)):
            phi=k*.399963+phase*4.62;u=sin(phi)*w;v=cos(phi)*d
            scale=rng.uniform(.073,.21)*w
            tx=x+u;tz=z+v
            high=y-h*rng.uniform(.036,.375)
            low=y-rng.uniform(.68,.98)*h
            self.flake((x+1.217*u,low,z+v*1.21),(tx,high,tz),
               (scale*.65,scale),j*91+k,STRIPE if k%3 else BRINE,kind=OXIDE,layer=.0)
        for k in range(self.detail(8,3)):
            phi=rng.uniform(.77,5.36);u=sin(phi)*w;v=cos(phi)*d
            ty=y-rng.uniform(.109,.183)*h
            self.cone((x+.882*u,ty,z+.882*v),(x+1.14*u,ty-rng.uniform(.142,.31)*h,z+v),
               .091*w,j*3+k,('b79e6d','e0cdc3'),RIND,CRUST)
    def baths(self):
        banks=[(.81,.091,-4.173,3.02,2.56),(-4.31,.319,-2.33,1.73,1.021),
             (4.437,-.117,-5.671,1.736,1.241),(-7.47,.183,-4.12,1.836,1.921),
             (-7.2,2.04,-.66,1.483,1.192),(4.36,1.73,2.,1.39,1.14),
             (7.44,3.476,2.14,1.164,1.117),(-1.29,1.782,2.91,1.473,1.083)]
        for j,(x,y,z,w,d) in enumerate(banks):
            self.spring('Cresset bowl',(x,y,z),(w,d),j*.95,BOWL,CHALK,CRUST,
              (.836,.125,'24786f','bcd69e'),mineralHot,1.+j*.136)
        rng=seed(88600)
        spots=[]
        for j in range(93):
            th=rng.uniform(-3.14,3.14);r=rng.uniform(.794,1.018)
            x=sin(th)*11.*r;z=cos(th)*7.61*r
            scale=rng.uniform(.341,.847) if z<0. else rng.uniform(.653,1.29)
            spots.append((x,-.278 if z<0 else .518,z,scale,scale*rng.uniform(.65,1.86),scale))
        self.rubble(spots if self.hi else spots[:34],6,BRINE)
        for j,(x,y,z) in enumerate([(-8.45,.061,-1.161),(-4.83,.14,-5.62),(8.82,.371,-3.84),
               (-2.16,2.44,4.91),(5.36,-.01,-5.311),(-7.94,2.18,2.83),(5.71,3.42,4.51)]):
            for k in range(11):
                bend=rng.uniform(-.92,1.11)
                d=rng.uniform(-.86,.87)
                h=rng.uniform(.61,2.94)
                size=rng.uniform(.137,.437)
                if self.low and size*h<.37:continue
                self.cone((x+bend*.57,y-.81,z+.51*d),(x+1.341*bend,y+h,z+d),
                     size,k,SPARS,SPAR,QUARTZ,.81)
def make(low=False):
    model=Ore(low)
    model.apron()
    for j,row in enumerate(NOZZLES):
        model.nozzle(j,row)
    model.baths()
