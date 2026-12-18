"""Geological studies for the undercroft. Local metre convention: +Y up,
-Z audience, waterline 0. Each landmark is independent of the route mesh."""
from pathlib import Path
import sys,hashlib
sys.dont_write_bytecode=True
HOME=Path(__file__).resolve().parent
PROJ=HOME.parents[1]
sys.path.insert(0,str(HOME.parent))
import Form,Bake
from Geo import *
PROOF=PROJ/'Proof'/'LayerSky'
ART=PROJ/'Assets'/'Moss'/'LayerSky'/'Mesh'
Form.D=HOME
Form.OUT=ART
SLATE,MARL,CRUST,QUARTZ,OXIDE,LIME,MAT,POOL,CHUTE,SPRING,FOAM=range(180,191)
TITLES=['Blue iron','Marl lens','Sinter','Spar','Mineral skin','Cave filaments',
        'Bryophytes','Sour tarn','Shattered falls','Boiling spring','Lace']
FLOOR='01 • Seam'
PINE='02 • Violetstone'
LAYER='03 • Weathering'
RIND='04 • Sinter'
MOUTH='05 • Wells'
FRESH='06 • The plunge'
SOURCE='07 • Fluting'
SPAR='08 • Needles'
CAPE='09 • Veil'
MOSS='10 • Cave gardens'
WATER=(POOL,CHUTE,SPRING,FOAM)
def reset():
    data.clear();Form.mats.clear();Form.groups.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
def seed(n):return np.random.default_rng(n)
def rings(s):
    return np.arange(s)[None]*2.*pi/s
def angles(a):return np.sin(a),np.cos(a)
def plane(a):return np.stack(np.broadcast_arrays(*a),-1)
def space(o):return world(o['p'])
class Mineral:
    def __init__(self,low):
        self.low=low
        self.hi=not low
    def detail(self,big,small):return small if self.low else big
    def wall(self,label,rows,palette_,seedNum,jag=.064,power=.829,slant=(.042,-.039),kind=SLATE,
          collection=PINE,grain=(30,13),steps=(2,1),tilt=.0,gain=1.):
        p=spline(rows,self.detail(*steps))
        X,Y,Z,R,D=[v[:,None] for v in p.T]
        t=np.linspace(0,1,len(X))[:,None];offset=seedNum*2.289
        th=rings(self.detail(*grain))
        a=th+.076*np.cos(4.19*t+offset)+tilt*t
        s,c=angles(a)
        # Scarps and loose joints are carried through the full height.
        f=1.+jag*(.76*np.cos(4.*a+offset)+.443*np.sin(7.*a+offset*2.1)
              +.24*np.cos(13.*a+13.*t)+.56*np.sin(3.2*t+2.*a))
        f+=jag*(.42*field(s,c+1.58*t,1.43,offset)+.37*field(t*2.18,s,3.97,offset+.48))
        x=signed(s,power)*R.clip(.005)*f
        z=signed(c,power)*D.clip(.005)*f
        y=Y+x*slant[0]+z*slant[1]+(R+D)*(.022*np.cos(5.*a+1.49*offset)+.014*np.sin(9.*a-14.*t))
        p=point(X+x,y,Z+z)
        streak=field(.38*Y+.087*Z,s+.54*X,2.41,offset)
        colorpoint=.436+.337*streak+.194*np.cos(3.*a+offset)+.131*f-.108
        pigment=palette(*palette_,colorpoint)
        stratum=.81+.124*soft(.02,.32,t)+.138*soft(.67,.952,t)+.046*np.sin(1.04*Y+2.9*a)
        return sheet(label,p,pigment*(gain*stratum)[...,None],kind,collection,True,
             st=plane([th/(2*pi),Y]))
    def flake(self,foot,crown,span,seed_,swatch,spall=.54,group=PINE,kind=SLATE,layer=.37):
        # Stylised jointed rock, cut first and polished only at the arrises.
        # Three or four broad cast-shadow planes are readable at play scale.
        x,y,z=foot;x1,y1,z1=crown;w,d=span
        rng=seed(seed_);slope=rng.uniform(-.42,.454);swing=rng.uniform(-.31,.31)
        h=y1-y
        rows=[(0,.986),(.217,1.041),(.455,.916),(.714,.945),(.824,.85),(.879,.934),
              (.927,.768),(.961,.701),(.989,.671),(1.,.596)]
        if self.low:rows=[rows[i] for i in [0,2,4,7,9]]
        k,r=np.array(rows).T
        k=k[:,None];r=r[:,None]
        n=7 if max(w,d)>.439 else self.detail(7,5)
        a=rings(n)+swing*.43
        s,c=angles(a);f=rng.uniform(.81,1.174,(1,n))
        shift=rng.uniform(-.147,.21,size=2)
        groove=1.+rng.uniform(-.037,.051,size=s.shape)
        X=s*f*r*w;Z=c*f*r*d
        kx=x+(x1-x)*k+shift[0]*np.sin(6.*k)*w
        kz=z+(z1-z)*k+shift[1]*np.cos(6.*k)*d
        dx=(.514+.486*r)*spall
        Y=y+k*h+dx*(X*slope+Z*swing)+.066*np.cos(5.*a+seed_)*min(w,h*.3)
        P=point(X+kx,Y,Z+kz)
        shade=.267+.245*field(X+Z,Y,.161,seed_)+.342*soft(.784,.998,k)
        shade+=.11*np.cos(2.*a+seed_) +.121*groove
        tone=palette(*swatch,shade)
        # Flat cap follows the last local plane, inset for a cut edge.
        Q=P[-1];mid=Q.mean(axis=0);mid[1]+=.033*w
        P=np.concatenate([P,(mid+.008*(Q-mid))[None]],0)
        tone=np.concatenate([tone,tone[-1:]*1.047],0)
        slab=sheet('Fracture face',P,tone,kind,group,True)
        slab['cleave']=True
        if layer>.02 and self.hi:
            # Short transverse seam cuts the face without an unbroken stripe.
            bandt=rng.uniform(.282,.72)
            bandw=rng.uniform(.02,.069)
            ia=np.searchsorted(k[:,0],bandt)
            at=P[ia-1]+(P[ia]-P[ia-1])*((bandt-k[ia-1,0])/(k[ia,0]-k[ia-1,0]))
            j=np.arange(1,5)
            core=at[j]
            edge=(core-at.mean(axis=0))*[.06,0.,.06]
            pts=np.stack([core-.714*edge,core+edge+[0.,bandw,0.],core-.381*edge+[0.,bandw*1.82,0.]])
            sheet('Fault',pts,color(swatch[0],.76+np.sin(pts[:,:,1]*.43)*.076),MARL,LAYER)
    def finger(self,num,point_,top,radius,dye,rock=SLATE,direction=(0,0),flat=.0):
        x,y,z=point_;h=top-y
        R,D=radius;u,v=direction
        rng=seed(42450+num)
        o=rng.uniform(-1,1)
        grip=rng.uniform(.53,.88)
        f=rng.uniform(.89,1.134)
        def k(t,w,g=1.,bend=0.):return [x+u*t+bend*D,y+h*t,z+v*t+o*bend*R,R*w,D*w*g]
        hinge=.24+.29*grip
        rows=[k(.0,1.),k(.132,f,1.047,-.143),k(hinge,.927,.979,.14),k(hinge+.066,.992),
           k(.783,.821,.91,-.06),k(.827,.891,.908),k(.897,.785+.139*o,.93),
           k(.939,.794+.11*flat,.86),k(.985,.773+.09*flat,.82),k(1.,.693),k(1.017,.026)]
        return self.wall('Jointed pinnacle',rows,dye,num,.092,.642,
                 (.48*o,.119+.351*o),rock,PINE,(13,8),(1,1),.413*o)
    def cone(self,base,tip,r,seed_,palette_,group=SPAR,kind=QUARTZ,cut=.73):
        a=np.array(base);b=np.array(tip);d=b-a
        path=np.array([np.r_[a,.841*r],np.r_[a+.14*d,r],np.r_[a+cut*d,.69*r],
              np.r_[a+(cut+.021)*d,.713*r],np.r_[b+[r*.345,0.,.494*r],r*.024]])
        return tube('Cleavage crystal',path,'cfdfd6',kind,group,seg=self.detail(6,5),k=1,
             guide=(.427,.011,1.),rough=.106,twist=.229,seed=seed_,
             shade=lambda p,t,q,n,f:palette(*palette_,t+.183*f))
    def seam(self,anchor,y,rx,rz,seed_,dye,kind=MARL,slope=(.072,.071),flare=.85,height=1.24):
        x,_,z=anchor
        rows=[(x+.139*rx,y-.82*height,z+.124*rz,rx*.64,rz*.62),
             (x+.047*rx,y-.34*height,z+.063*rz,rx*.934,rz*.877),
             (x,y-.009*height,z,rx,rz),(x,y+.22*height,z,rx*.981,rz*.976),
             (x+.027*rx,y+.329*height,z+.062*rz,rx*flare,rz*flare),
             (x+.11*rx,y+.493*height,z+.11*rz,rx*.13,rz*.15)]
        return self.wall('Tilted lip',rows,dye,seed_,.064,.87,slope,kind,LAYER,(31,12),(2,1))
    def tarn(self,name,center,radius,key,dark,light,material=POOL,source=0.,outline=None,steps=(28,13)):
        th=rings(self.detail(119 if material==POOL else 62,53 if material==POOL else 27))
        k=np.sqrt(np.linspace(.00023,1.21,self.detail(*steps)))[:,None]
        x,y,z=center;rx,rz=radius
        f=np.ones_like(th) if outline is None else outline(th)
        X=k*rx*np.sin(th)*f;Z=k*rz*np.cos(th)*f
        p=point(x+X,y,z+Z)
        colour=palette(dark,light,.159+.543*k+.187*field(X,Z,.42,key)+.134*field(X,Z,.174,key))
        return sheet(name,p,colour,material,FRESH,True,reverse=True,weight=source,
               st=plane([X,Z]))
    def spring(self,label,center,radius,seed_,shape,dye,wall=CRUST,liquid=None,shade=None,phase=0.):
        x,y,z=center;rx,rz=radius
        th=rings(self.detail(58,21));s,c=angles(th)
        r,h,m=[a[:,None] for a in np.array(shape).T]
        def rim(a):
            return 1.+.074*np.sin(3*a+seed_)+.046*np.cos(7*a-.42*seed_)+.029*np.sin(12*a+.11*seed_)
        flutes=.035*np.sin(25*th+seed_)+.025*np.cos(33*th)+.067*np.cos(11*th+h)
        w=rim(th)+flutes*soft(.18,.98,m)
        vein=(np.cos(5.*th-.84*seed_)+.287*np.sin(8*th-3.*h))
        ripple=soft(.1,.67,m)*(.061*vein+.142*flutes)*min(rx,2.92)
        p=point(x+rx*r*w*s,y+h+ripple,z+rz*r*w*c)
        hue=palette(*dye,.045+.741*m+.119*vein+.127*np.cos(7.*th+seed_))
        if shade is not None:hue=shade(p,th,hue,m)
        sheet(label,p,hue,wall,MOUTH,True,st=plane([th/(2*pi),h]))
        if liquid is not None:
            r,dy,w0,w1=liquid
            self.tarn(label+' • pool',(x,y+dy,z),(rx*r,rz*r),seed_,w0,w1,
               SPRING,phase,rim,(self.detail(18,10),5))
    def rubble(self,spots,key,dye,kind=MARL,group=RIND):
        rand=seed(184+key)
        for i,(x,y,z,r,dy,dz) in enumerate(spots):
            c=palette(*dye,np.asarray(rand.uniform(.027,.937)))
            blob('Weathered fragment',(x,y,z),(r,dy,dz),c,kind,group,rand,
                self.detail(9,6),self.detail(7,5),.137,.747,rand.uniform(-.24,.23),rand.uniform(-.36,.41),
                paint=lambda p,a,h,w:color(c,.887+.137*w+.194*np.sin(h)))
