"""Condensation around twisted limestone fins on the lip of the sticky clouds.
The volume itself is evaluated in local space by the Cumulus pass.
"""
from Concretions import *
ANGLES=[((0,3.06,-57),(0,1.,0),53.,.91),((-28,14,-51),(0,2.,1.84),59.,1.18),
        ((-.3,.8,-37.),(-3.7,4.71,1.8),75.,1.676)]
FINS=('454761','8398a8')
PEARL=('576480','bcd0db')
DEPTH=('363850','56788a')
BARK=('4a555f','8a9f9a')
DEW=('84a4b8','dee4da')
class CloudSpur(Mineral):
    def spine(self,num,guide,strength,colors):
        # Across the rising humid wind the folded beds are swept back. The
        # deeper and paler beds cant in opposed directions, leaving windows
        # through which the smaller cloudlets remain visible.
        p=np.array(guide)
        a=p[:,:3];r=p[:,3]
        rng=seed(517+num)
        for j in range(12):
            phi=j*2.399963+(num+1)*.213
            x=sin(phi);z=cos(phi)
            f=.78 if j>0 else .012
            core=j<4
            s=1.24 if j==0 else rng.uniform(.26,.58)
            end=(len(p)-1 if j>2 and j%3==1 else len(p))
            path=[]
            for i,(t,d) in enumerate(zip(a[:end],r[:end])):
                yaw=.23*sin(.77*i+phi)
                k=1. if core else .84+.213*cos(i*.663+2.*phi)
                w=d*strength*s*k
                pt=t+[x*f*strength*d,0.,z*f*strength*d]
                if i==end-1:
                    pt+=rng.uniform(-.48,.36)*(t-a[i-1])
                    w*=.04
                path.append(list(pt)+[w,w*rng.uniform(.572,.83)])
            dye=colors if j<1 else [DEPTH,PEARL,FINS,BARK][(j+num)%4]
            k=self.detail(4,2 if core else 1)
            o=tube('Curved fault',path,'486776',SLATE,PINE,
                seg=self.detail(12 if core else 8,8 if core else 5),k=k,guide=(.067,.13,1.),rough=.048,
                seed=49+j*2+num,twist=.427*sin(phi),exponent=.59,
                shade=lambda p,t,a,n,f:palette(*dye,.273+.462*t+.175*f+.19*np.sin(17.*t+1.37*phi)))
            if j<2 and self.hi:o['cleave']=True
    def anchor(self):
        self.spine(1,[(-17.,-32,6,5.7),(-17,-23,5.,6.04),(-18.1,-14.37,2.93,5.5),
          (-15.83,-6.98,1.37,4.34),(-13.11,1.37,-.93,3.42),(-13.8,8.21,-.56,3.81),
          (-19.01,15.71,1.,2.87),(-20.14,22.4,2.,1.381),(-17.5,28.72,3.9,.19)],.783,FINS)
        self.spine(2,[(12.81,-31,4.73,5.6),(16.7,-23.3,6.11,5.2),(17.93,-14.27,4.16,4.11),
          (15.24,-7.07,1.43,4.36),(15.67,1.91,-.21,3.97),(18.37,9.4,-1.3,2.83),
          (17.744,14.32,-.437,2.71),(13.31,19.84,1.54,1.78),(10.7,25.61,4.12,.18)],.833,DEPTH)
        self.spine(3,[(-21.17,-29.3,9.31,4.37),(-17.21,-20.9,9.21,4.37),(-14.47,-12.46,10.2,4.168),
           (-9.73,-5.94,10.13,2.69),(-8.26,3.61,11.11,1.81),(-6.14,7.46,13.73,.11)],.77,PEARL)
        self.spine(4,[(12.14,-32.,11.23,4.14),(14.72,-17.11,10.46,5.28),
           (12.76,-6.14,10.31,4.18),(8.21,.41,10.7,3.12),(5.41,9.27,11.2,2.05),
           (8.19,14.37,14.,.029)],.66,FINS)
        self.spine(5,[(-20.,-28.74,-3.17,2.61),(-19.54,-19.4,-4.16,3.11),
             (-14.64,-13.31,-3.77,2.47),(-9.92,-9.78,-5.,1.44),
             (-6.7,-2.71,-6.24,.084)],.659,BARK)
        self.spine(6,[(18.11,-30.1,-3.01,3.67),(18.31,-21.1,-4.07,3.26),
             (12.44,-16.6,-3.21,1.83),(10.4,-9.82,-4.41,.073)],.653,BARK)
    def mothers(self):
        # Pearl fringes are directional. Narrow, sticky beads collect on
        # the tip of a little overhang instead of springing from thin air.
        rows=[(-17.,15.,1.3,4.97,3.94),(-13.,5.3,-2.08,4.62,3.11),
          (-13.76,1.4,-.82,6.53,4.02),(-15.71,-8.34,-.31,4.,4.92),
          (15.86,-2.73,.52,6.19,3.79),(17.47,8.11,-.06,3.71,4.19),
          (15.0,16.68,1.82,4.98,3.91),(11.71,-15.1,-3.36,4.44,2.81)]
        rng=seed(198146)
        for j,(x,y,z,w,d) in enumerate(rows):
            slope=.249*np.sign(x)*cos(1.76*j)
            self.seam((x,y,z),y,w,d,j+217,PEARL,MARL,(slope,.041),.763,1.19)
            self.seam((x,y,z),y-.374,w*.837,d*.943,j+221,FINS,MARL,(slope,.043),.86,1.55)
            for k in range(15):
                th=2.3999*k
                u=sin(th)*w*.717;f=cos(th)*d*.731
                pt=np.array([x+u,y-.184+slope*u+.041*f,z+f])
                R=rng.uniform(.097,.273);h=rng.uniform(1.43,6.68)
                bend=rng.uniform(.47,1.77)
                if self.low and h*R<.693:continue
                def path(q,r):
                    return list(pt+[-np.sign(x)*bend*q*q,-h*q,+q*.271])+[r*R]
                self.droplet([path(-.017,1.21),path(.284,.821),path(.618,.46),path(.871,.18),
                           path(.963,.34),path(1.022,.057)],j+k)
            for k in range(4):
                th=rng.uniform(.33,2.31)*np.sign(-x)
                u=sin(th)*w*.557;f=cos(th)*d*.61
                h=rng.uniform(1.421,5.31);a=np.asarray((x+u,y+slope*u-.417,z+f))
                self.cone(a,a+[u*.56,h,f*.41],rng.uniform(.231,.591),j*117+k,DEW)
    def droplet(self,path,offset):
        tube('Hanging condensate',path,'a8c9d0',LIME,CAPE,
             seg=self.detail(7,5),k=self.detail(2,1),guide=(.11,.091,1.),rough=.068,seed=offset*151,
             shade=lambda p,t,a,n,f:palette('455873','aedbe0',t*.883+f*.19))
def make(low=False):
    model=CloudSpur(low)
    model.anchor();model.mothers()
