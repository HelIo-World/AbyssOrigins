"""Green-hollow home. Constructed in metres from the first-season exterior
and the 4th layer cutaway, independently of the terrain and the game camera.
All three entrances and three windows are holes in both walls of the shell.
"""
from Calyx import *

C=v(0.,2.8,4.05)
R=4.925
IN=R-.217
REAR0=v(2.68,.0,6.95)
REAR1=v(5.8,.64,10.30)
REAR=atan2(REAR0[0],C[2]-REAR0[2])
SIDE=atan2(4.,.50)
RAMP_AXIS=norm((REAR1-REAR0)*[1.,0.,1.])
RAMP_SIDE=np.cross(RAMP_AXIS,UP)
CORK='394a37';COPPER='7c5741';GILT='ac8e59';UMBER='493b2d';BONE='b49d71'
WOODROW=('71533a','674f39','684331','64462d','745a3e','725337','59442d')

def vec(a):return v(sin(a),.0,-cos(a))
def lat(a):return v(cos(a),.0,sin(a))
def skin(y,theta,inside=False,offset=.0):
    """A continuous ellipsoid in the angular coordinate of the main door."""
    r=IN if inside else R
    q=np.sqrt(np.maximum(.000006,r*r-(y-C[1])**2))
    u=point(q*np.sin(theta),y-C[1],-q*np.cos(theta))
    p=C+u
    n=norm(u)
    x,y0,z=p[...,0],p[...,1],p[...,2]
    a=field(x+.31*z,y0-.44*z,.657,1.7)
    b=field(x+.59*z,y0+.37*z,2.97,9.3)
    h=field(x-.76*z,y0-.71*z,8.13,11.)
    c=field(x-.37*z,y0+.88*z,.995,7.27)
    if inside:
        n=-n
        color=hue('334a2d','70894e',.48+.278*c+.182*a+.187*b+.136*h)
        color*=1.-.589*soft(3.23,4.41,y0)[...,None]
        d=.054*c+.034*b+.023*h
    else:
        top=soft(2.4,7.3,y0+.8*a-.73*b)
        d=.093*a+.041*b+.023*h+.042*c*top
        shadow=soft(-.85,2.69,y0+1.1*a+.34*b)
        color=hue('a1cb6e','447d4f',shadow)
        color=hue(color,'194936',top)
        color=hue(color,'7d623f',soft(.358,.867,c-.187*h-.17*a)*.26*shadow)
        color*=np.clip(.97+.16*a+.136*b+.103*c+.076*h,.61,1.237)[...,None]
    return p+n*(d+offset)[...,None],n,color

def perimeter(w,h):
    """Ordered samples from the bottom left, one entry per boundary edge."""
    a=np.arange(w,dtype=float)/w
    b=np.arange(h,dtype=float)/h
    t=np.r_[a,np.ones(h),1.-a,np.zeros(h)]
    y=np.r_[np.zeros(w),b,np.ones(w),1.-b]
    return t,y

def keyhole(w,h,rx,lo,rise,arch):
    a=np.arange(w,dtype=float)/w
    b=np.arange(h,dtype=float)/h
    x=rx*np.r_[2*a-1.,np.ones(h),np.cos(pi*a),-np.ones(h)]
    y=lo+np.r_[np.zeros(w),rise*b,rise+arch*np.sin(pi*a),rise*(1.-b)]
    return x,y

def oval(w,h,rx,ry,y0,tilt,phase):
    a,b=perimeter(w,h)
    t=np.arctan2(2.*b-1.,2.*a-1.)
    d=1.+.057*np.sin(3*t+phase)+.031*np.cos(5*t+phase)
    x=rx*np.cos(t)*d
    y=y0+ry*np.sin(t)*d+x*tilt
    return x,y

class House(Sketch):
    def walls(self):
        self.group='01 Fern hollow'
        self.edges={}
        # Bands use identical boundaries on all sides of a drilled opening.
        # The aperture coordinates are reused by the reveal and the trim.
        az=[-pi,-2.10,-1.23,-.811,-.256,.254,.653,1.123,1.831,2.85,pi]
        an=[self.n(a,b) for a,b in [(18,8),(14,6),(7,4),(12,8),(14,9),(9,6),(13,7),(13,7),(17,9),(6,4)]]
        lv=[self.n(a,b) for a,b in [(15,5),(14,8),(15,8),(18,8)]]
        forms={(1,4):('entry',0.,(.805,-.125,1.724,.836)),
               (1,7):('wing',SIDE,(.736,-.135,1.815,.71)),
               (1,8):('rear',REAR,(.836,-.121,1.718,.77)),
               (2,3):('large',-.412,(.665,.688,4.15,.048,.36)),
               (2,5):('top',.432,(.412,.264,4.80,.526,1.7)),
               (2,6):('visor',.897,(.592,.551,3.626,-.388,2.43))}
        for inside in (False,True):
            bed=len(data)
            radius=IN if inside else R
            ylevels=[C[1]-radius+.000007,-.282,2.776,5.49,C[1]+radius-.000007]
            for j,h in enumerate(lv):
                if inside and j==0:continue
                y0,y1=ylevels[j:j+2]
                for k,w in enumerate(an):
                    az0,az1=az[k:k+2]
                    cut=forms.get((j,k))
                    if cut:
                        key,angle,form=cut
                        x,y=(keyhole if j==1 else oval)(w,h,*form)
                        r=np.sqrt(np.maximum(.01,radius**2-(y-C[1])**2))
                        b=angle+np.arcsin(x/r)
                        a,v0=perimeter(w,h)
                        t=np.linspace(.0,1.,self.n(8,4))[:,None]
                        t=.44*t+.56*t*t
                        theta=mix(b,az0+a*(az1-az0),t)
                        ys=mix(y,y0+v0*(y1-y0),t)
                    else:
                        theta=np.linspace(az0,az1,w+1)[None,:]
                        if j in (0,3):
                            ph=np.linspace(asin((y0-C[1])/radius),asin((y1-C[1])/radius),h+1)
                            ys=(C[1]+radius*np.sin(ph))[:,None]
                        else:ys=np.linspace(y0,y1,h+1)[:,None]
                    p,n,c=skin(ys,theta,inside)
                    if cut:
                        self.edges[key,inside]=p[0]
                        if inside: c[0]*=.71
                    self.mesh(('Room' if inside else 'Hummock')+' %d %02d'%(j,k),
                        p,c,MOSS,loop=bool(cut),n=n,flip=(not inside)!=bool(cut))
            if inside:
                for o in data[bed:]:o['ink']=2.
        for key in ('entry','rear','wing','large','top','visor'):
            p=self.edges[key,False]
            q=self.edges[key,True]
            t=np.array([.0,.16,.72,1.])[:,None,None]
            bridge=mix(p[None,:],q[None,:],t)
            c=hue('38633b','273630',t[...,0])
            if key in ('large','top','visor'):c=hue('224535','162820',soft(.0,.76,t[...,0]))
            self.mesh('Moss reveal '+key,bridge,c,MOSS,loop=True)
        self.group='02 Worn moss floor'
        a=np.linspace(-pi,pi,self.n(166,38),endpoint=False)[None,:]
        b=pi-a
        collar=np.maximum.reduce([soft(.216,.157,np.abs(periodic(b-theta))) for theta in (0.,REAR,SIDE)])
        d=np.linspace(.0002,1.,self.n(63,9))[:,None]*(3.894+.281*collar)
        x=d*np.sin(a);z=C[2]+d*np.cos(a)
        grain=field(x,z,.713,5.3);s=field(x,z,4.92,7.4)
        y=.0025+.012*grain+.0074*s
        wear=.79*soft(1.581,.13,np.abs(x+.17*np.sin(2.141*z)))+.582*soft(1.117,.11,np.abs(z-3.497+.091*np.cos(x*1.783)))
        c=hue('456134','91b65b',.417+.186*grain+.089*s+.124*field(x,z,1.41)+.183*wear)
        p=point(x,y,z)
        self.mesh('Pressed spring moss',p,c,MOSS,loop=True,n=colors(UP,p),weight=2.,flip=True,st=point(x,y,z)[...,(0,2)])
    def bridge(self):
        self.group='03 Knotted timber piles'
        rng=np.random.default_rng(833)
        for i in range(11):
            a=TAU*i/11+.175
            top=C+arm(a)*(1.31+.644*cos(2.11*i)**2)-UP*4.32
            base=top+arm(a)*(.78+.688*cos(i)**2)+side(a)*.35*sin(5*i)
            base[1]=-5.136-rng.uniform(0.,1.43)
            size=rng.uniform(.12,.192)
            self.pipe('Split pole',[(*base,size*.82),(*mix(base,top,.81),size),(*top,size*1.23)],WOODROW[i%7],
                       WOOD,self.n(10,6),2,rough=.081,power=.78)
            if self.far:continue
            q=mix(top,base,.25)
            for n in range(3):
                self.ellipse('Willow lashing',q+n*.034*UP,size*1.23,size*1.17,.021,'6c6741',THREAD,(RIGHT,BACK),10,4)
        for k in (-1,1):
            self.pipe('Ladder stringer',[(.481*k,-4.22,-5.777,.098,.098),(.471*k,-3.998,-5.61,.102,.121),
                     (.439*k,-1.86,-2.51,.093,.105),(.458*k,-.074,.088,.108,.117),(.474*k,-.055,.471,.106,.12)],
                     '594533',WOOD,self.n(9,5),1,rough=.031,power=.53)
        # Keep the long rung rhythm of the drawing. A separate ramp plane in
        # the controller provides continuous travel between the planks.
        count=13
        for i in range(count):
            t=(i+.5)/count
            p=v(.021*sin(1.664*i),-3.95*(1.-t)-.044,-5.60*(1.-t))
            R0=rot_y(.059*sin(2.52*i))@rot_z(.027*cos(i*2.3))
            width=1.568+.053*cos(i)
            from Moor import tread
            tread(self,p,R0,width,i)
            if self.far:continue
            for k in (-1,1):
                q=p+R0@v(.447*k,.061,-.013)
                self.orb('Peg',q,(.043,.021,.042),'524031',WOOD,7,4)
                if i%3==1:
                    self.orb('Reclaimed corner',p+R0@v(.638*k,.042,.025),(.082,.044,.196),
                            '63753e',MOSS,9,5,ruffle=.104)
        self.timber('Landing',(0.,-.06,.142),(1.54,.117,.613),'694c33',WOOD,bevel=.022)
        self.group='04 Rootway to the meadow'
        rot=np.column_stack((RAMP_SIDE,UP,-RAMP_AXIS))
        for i in range(9):
            t=(i+.5)/9
            p=mix(REAR0,REAR1,t)-UP*.269
            self.timber('Rootway',p,(1.688+.114*sin(i*3.51),.504,.581),WOODROW[(i+3)%7],WOOD,rot,bevel=.043)
            self.orb('Turf on tread',p+.191*UP,(.921,.107,.326),'628348',MOSS,
                self.n(12,6),self.n(6,4),frame=rot,power=.53,ruffle=.016)
        for side_i in (-1,1):
            a=RAMP_SIDE*side_i
            for blade in range(self.n(4,2)):
                P=[]
                for i in range(8):
                    t=i/7
                    r=.34-.053*blade
                    p=mix(REAR0,REAR1,t)+a*(.831+.076*sin(1.26*i+blade))-.28*UP-.136*blade*UP
                    P.append([*p,r,r*1.37])
                self.pipe('Braided bridge root',P,['688146','526b47','455642','504b39'][blade],MOSS,
                            self.n(11,6),2,axis=RIGHT,rough=.093)
        self.timber('Side deck',(4.482,-.086,3.55),(2.71,.143,1.50),WOODROW[4],WOOD,bevel=.025)
    def build(self):
        self.walls()
        self.bridge()
        import Canopy
        Canopy.make(self)
        for o in data:
            if o['ink']==.0 and o['kind'] in (MOSS,WOOD,THREAD):o['ink']=-9.
        import Hollow
        start=len(data)
        Hollow.decorate(self)
        for o in data[start:]:o['ink']=2.
def make(low):House(low,64).build()
