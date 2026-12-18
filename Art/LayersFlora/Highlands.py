"""Broad basins below the third-layer threshold. Units are physical metres.
A single tree bears multiple side cups. Crown silhouettes use the same
parametric rim as Goblet/Crown.py and the principal mesh as its nearest LOD."""
from GiantCups import Chalice
from Calyx import *
from mathutils import Vector, Matrix

species=('Basin','Fan','Bud')
def sq(x):return float(np.dot(x,x))
def flat(x):return x*np.array([1,0,1])
def lateral(a,b):return hypot(a[0]-b[0],a[2]-b[2])
def radial2(p):return hypot(p[0],p[2])
def sp(val):return tuple(np.round(val,6))
def wide(q):return np.array([cos(q),0.,sin(q)])
def drop(y):return np.asarray(y)[...,None]*UP
def spun(p):return np.array([p[2],0.,-p[0]])
bodies=[Chalice(kind,True) for kind in species]
# X Z, crown height, mean radius, azimuth, vertical ratio, base in mist
sites=[
  (-67,-8,1949,16.83,3.1,.82,-944), # foreground at the garden
  (-45,43,1922,19.93,1.46,1.3,-778),
  (-15,67,1928,13.34,.67,.97,-575),
  (26,61,1954,17.95,5.3,.89,-897),
  (59,32,1900,20.61,3.76,1.24,-683),
  (69,-15,1933,17.28,1.1,1.13,-419),
  (46,-49,1909,19.21,3.0,.92,-836),
  (8,-65,1951,16.43,.03,1.1,-664),
  (-39,-51,1943,21.12,5.3,1.2,-515),
  (-6,24,1929,20.24,4.7,1.18,-892),
  (22,-13,1960,16.2,3.4,1.,-748),
  (-24,-15,1918,18.77,2.97,.86,-705)]
class Crown:
    def __init__(self,gene,p,kind,radius,a,height,stretch):
        self.gene=gene
        self.p=np.array(p,dtype=float)
        self.a=a;self.kind=kind;self.radius=radius
        self.layer=bodies[kind]
        self.r=radius*(1+.86*abs(stretch))
        sz=radius/[11.,5.78,2.18][kind]
        self.scale=sz*np.array([1.-stretch,height,1.+stretch])
        v=self.layer
        local=v.spine(-v.depth+2.1)*v.scale
        local[1]=(-v.depth+2.1)*v.scale
        self.seam=self.position(local)
        self.tipRadius=2.26*v.scale*sz
        self.maxReach=radial2(p)+self.r*1.113
        self.outpost=False
    def position(self,q):
        return self.p+(np.asarray(q)*self.scale)@rot_y(self.a).T
    def anchor(self,y):
        # Actual bent path of the authored cup centre.
        t=np.maximum(y-self.p[1],self.seam[1]-self.p[1])
        k=self.layer
        return self.position(k.spine(t/(self.scale[1]*k.scale))*k.scale)+drop(t)
    def record(self):
        return [int(self.gene),int(self.kind),*sp(self.p),self.a,*sp(self.scale),*sp(self.seam)]
landings=[
    ((0,8,11),v(-53,-1084,-27)),
    ((1,2,9),v(-23,-983,51)),
    ((3,4,5),v(54,-1058,32)),
    ((6,7,10),v(31,-1026,-47))]
class Lineage:
    def __init__(self,no,site,rng):
        x,z,y,r,a,height,base=site
        self.gene=no
        self.root=Crown(no,(x,y,z),0,r,a,height,rng.uniform(-.058,.072))
        self.p=v(x,0,z)
        self.start=self.root.seam[1]
        self.stop=base
        self.w=rng.uniform(3.2,4.296)*(1.57 if no==0 else 1)
        self.bias=no*2.357
        self.ecc=rng.uniform(.746,1.147)
        self.sons=[]
        self.interval=rng.uniform(.049,.122)
    def spine(self,y):
        y=np.asarray(y,float);q=self.bias
        x=1.711*np.sin(.028*y+q)+.829*np.sin(.112*y+1.31*q)+.373*np.cos(.169*y)
        z=1.858*np.sin(.018*y+.8*q)+.923*np.sin(.0893*y+q)+.369*np.sin(.197*y)
        h=self.p+point(x,y,z)
        return mix(h,flat(self.root.seam)+drop(y),soft(self.start-39.,self.start,y)[...,None])
    def strength(self,y):
        q=self.bias;t=np.asarray(y)
        warp=.941+.117*np.sin(.032*t+q)+.063*np.cos(.135*t+1.271*q)
        spread=1.+.642*soft(self.stop+142.,self.stop-5.,t)
        return mix(self.w*warp*spread,self.root.tipRadius,soft(self.start-26,self.start,t))
    def radius(self,y):return self.strength(y)*1.133
    def branch(self,c):
        # Follow the actual last ring of the overhanging crown. A flared
        # collar runs vertically out of the socket before bending back.
        k=c.layer
        depth=-k.depth-1.401
        q=k.spine(depth)*k.scale
        q[1]=depth*k.scale
        start=c.position(q)
        length=lateral(start,self.spine(start[1]))
        bend=.81+.37*(.5+.5*sin(c.a*2.76+self.bias))
        trunkY=start[1]-max(11.3,(c.radius*.741+length*.943)*bend)
        end=self.spine(trunkY)
        t=np.array([0.,.061,.132,.231,.341,.475,.613,.746,.843,.93,1.])[:,None]
        arm=flat(start-end)
        offset=spun(arm)*(.119*sin(c.a*5.6))
        bulge=.083+.126*cos(c.a*2.473+self.gene)
        arc=t+bulge*t*(1.-t)
        xyz=mix(start,end,soft(-.006,1.022,arc))
        xyz[0]=start;xyz[-1]=end
        xyz[:,1]=mix(start[1],end[1],t[:,0])
        xyz+=np.sin(t*pi)**2*offset
        width=np.array([1.449,1.414,1.33,1.201,1.103,1.067,1.096,1.162,1.224,1.302,1.412])*c.tipRadius
        width[-3:]=np.minimum(width[-3:],self.radius(trunkY)*np.array([1.091,.931,.734]))
        return np.vstack((c.seam,xyz)),np.r_[.626*c.tipRadius,width]
    def adopt(self,c):
        self.sons.append(c)
        c.path=self.branch(c)
    def emit(self,s,sections):
        # Shared seam rings between adjacent streaming slabs. The curve,
        # twist and surface ridges are sampled in continuous world space.
        rings=int(ceil((self.start-self.stop)/4.773))
        # Flare inside the open collar. The neck starts within the hollow
        # and emerges through the shell above its open bottom in all LODs.
        y=np.r_[self.start,self.start-1.26*self.root.scale[1],
                np.linspace(self.start,self.stop,rings+1)[1:]]
        core=self.spine(y)
        w=self.strength(y)[:,None]
        w[0]*=.68;w[1]*=1.562
        u=np.arange(14)[None,:]*TAU/14
        twist=np.sin(y*self.interval+self.bias)*.298+.361*np.cos(y*.063)
        a=u+twist[:,None]
        size=w*(1.+.106*np.sin(7.*u+self.bias)+.068*np.cos(5.*u+y[:,None]*.087)+.043*np.cos(u*3.-y[:,None]*.12))
        p=core[:,None,:]+point(size*np.sin(a),0.,size*self.ecc*np.cos(a))
        shade=.426+.207*np.cos(u*7.-.043*y[:,None])+.097*np.sin(11*a+1.226)+.164*np.sin(.0316*y[:,None])
        c=hue('243533','647554',shade)
        for b,(bottom,top) in enumerate(sections):
            cover=(y[1:]>=bottom)&(y[1:]<top)
            here=np.flatnonzero(cover)
            if not len(here):continue
            s.group=sectionName(b)
            k=slice(here[0],here[-1]+2)
            s.mesh('Parent bark',p[k],c[k],BARK,loop=True,st=curve_uv(u/TAU,y[k,None]),flip=True)
            # Independent aerial roots twist around the body, entering and
            # leaving it. Alternate leaves leave gaps for the view behind.
            for j in range(1+(self.gene%3==0)):
                a0=a[k,0]+j*2.873+np.sin(.0761*y[k]+j*1.12+self.bias)*.679+.068*y[k]
                spine2=core[k]+point(w[k,0]*.912*np.sin(a0),0,w[k,0]*self.ecc*.912*np.cos(a0))
                size2=w[k,0]*(.16+.057*np.cos(.19*y[k]+self.bias))
                s.pipe('Twined lifeline',np.column_stack((spine2,size2,size2*1.2)),'455639',BARK,5,1,axis=RIGHT,rough=.053)
        self.feet(s,sections,p[-1],c[-1])
        for i,crown in enumerate(self.sons):
            p,r=crown.path
            b=int(np.clip(floor((p[0,1]-sections[0][0])/120.),0,len(sections)-1))
            s.group=sectionName(b)
            def grain(p,t,a):
                bands=.417+.207*np.cos(5.*a-.32*i)+.107*np.sin(15*t+self.bias)+.222*t
                return hue('1d342e','607448',bands)
            normal=norm(spun(p[-1]-p[1]))
            s.pipe('Forking offshoot',np.column_stack((p,r,r*1.087)),'45573e',
                   BARK,11 if crown.radius>7 else 8,1,axis=normal,power=.91,
                   twist=.588,rough=.079,paint=grain)
    def feet(self,s,sections,first,hue0):
        # Three living trunks gradually merge above the tilted rock pillars.
        # Braided pale veins thicken into tapering mineral-clad hanging roots.
        families,base=next(z for z in landings if self.gene in z[0])
        j=families.index(self.gene)
        rng=np.random.default_rng(642+self.gene)
        offset=self.bias+2.096*j
        stop=base+arm(j*2.094)*3.141+UP*(j-1)*2.517
        length=self.stop-stop[1]
        t=np.linspace(0,1,int(ceil(length/6.33)+1))
        axis=self.spine(self.stop)
        p=mix(axis,stop,soft(.05,.951,t)[:,None])
        p[:,1]=self.stop-length*t
        a=offset+5.73*t+np.sin(t*8.+self.bias)
        p+=point(np.cos(a),0,np.sin(a))*(4.37*np.sin(t*pi))[:,None]
        w=mix(self.strength(self.stop),5.97,.331+.668*t)
        w*=.966+.113*np.sin(18.*t+self.gene)
        n=len(first);u=np.arange(n)[None,:]*TAU/n
        orient=u+.333*np.sin(t*8.363+offset)[:,None]+t[:,None]*1.73
        r=w[:,None]*(1+.097*np.cos(6.*u)+.111*np.sin(5.*orient+offset))
        q=p[:,None,:]+point(r*np.sin(orient),0,r*np.cos(orient))
        moss=hue('243e36','5c7145',.531+.25*np.sin(5.*u))
        stone=hue('263b40','567376',.476+.21*np.sin(5*orient))
        dye=mix(moss,stone,soft(.27,.897,t+.122*np.cos(37*t))[:,None,None])
        q[0]=first
        dye[0]=hue0
        for b,(bottom,top) in enumerate(sections):
            spans=np.flatnonzero((p[1:,1]>=bottom)&(p[1:,1]<top))
            if not len(spans):continue
            s.group=sectionName(b)
            k=slice(spans[0],spans[-1]+2)
            s.mesh('Mineral root',q[k],dye[k],BARK,loop=True,
                   st=curve_uv(u/TAU,p[k,1,None]),flip=True)
            for rr in range(3):
                angle=orient[k,0]+rr*2.094+.686*np.sin(t[k]*10+rr+offset)
                stem=p[k]+point(w[k]*.938*np.sin(angle),0,w[k]*.938*np.cos(angle))
                width=w[k]*(.196+.079*np.cos(7.72*t[k]+offset+rr))
                s.pipe('Veined bark',np.column_stack((stem,width,width)),('344e43','3c5261','2d4851')[rr],
                    BARK,5,1,axis=RIGHT,rough=.217)
        b=int(floor((stop[1]-sections[0][0])/120.))
        s.group=sectionName(b)
        for rr in range(7):
            shaft=arm(rr*2.399+self.bias)
            t=np.linspace(0,1,9)
            start=stop+shaft*rng.uniform(2,5.63)+UP*rng.uniform(2.,10.)
            end=stop+shaft*rng.uniform(4.,12.)-UP*rng.uniform(17.,37.)
            trail=mix(start,end,t[:,None])+np.sin(t*pi)[:,None]*spun(shaft)*rng.uniform(-3.,3.)
            w=rng.uniform(.814,2.672)*(1.01-t)**.63
            s.pipe('Rootlet',np.column_stack((trail,w,w)),('31514e','344452')[rr%2],BARK,6,1,
                    rough=.143,axis=RIGHT,twist=3.43)
def sectionName(b):return 'Stems%02d'%b
def layout():
    rng=np.random.default_rng(470138)
    family=[Lineage(k,site,rng) for k,site in enumerate(sites)]
    crowns=[b.root for b in family]
    rejected=[0]*5
    def safe(c,clan):
        if c.maxReach>95.32 or c.seam[1]<clan.stop+39:return 0
        p=c.p
        # Avoid the exposed corridor below the throat and bridge over the
        # more open floor immediately in front of the meadow.
        if -11.<p[1]<20. and p[0]<-23 and abs(p[2])<31:return 1
        if radial2(p)<c.r+8 and p[1]<1789:return 1
        for other in family:
            if other.stop>p[1]+7:
                # Below the live parent the roots converge on four bundles.
                ids,base=next(z for z in landings if other.gene in z[0])
                j=ids.index(other.gene)
                foot=base+arm(j*2.094)*3.141+UP*(j-1)*2.517
                t=(other.stop-p[1])/(other.stop-foot[1])
                if t<=1.:
                    mid=mix(other.spine(other.stop),foot,soft(.05,.951,t))
                    phase=other.bias+2.096*j+5.73*t+sin(t*8.+other.bias)
                    mid+=wide(phase)*4.37*sin(t*pi)
                    if lateral(p,mid)<c.r*1.076+8.331:return 2
                continue
            if lateral(other.p,p)>c.r+11.6:continue
            if p[1]>=other.start-4:continue
            if lateral(other.spine(p[1]),p)<other.radius(p[1])+c.r*1.071+1.52:return 2
        points,width=clan.branch(c)
        for x in near:
            offset=p[1]-x.p[1]
            if abs(offset)>159:continue
            d=lateral(x.p,p)
            if abs(offset)<4.19+.809*max(x.r,c.r):
                if d<(c.r+x.r)*1.017+.412:return 3
            # A stem or Y joint cannot enter a neighbor's upper water disk.
            for top,other in ((c,x),(x,c)):
                q=other.p
                if q[1]>top.p[1]+1.37:continue
                if q[1]<top.seam[1]-1.62:
                    path,taper=(points,width) if top is c else getattr(top,'path',(None,None))
                    if path is None or q[1]+1.25<path[-1,1] or d>other.r+39:continue
                    k=path[:,1][::-1]
                    pos=v(np.interp(q[1],k,path[::-1,0]),q[1],np.interp(q[1],k,path[::-1,2]))
                    if lateral(q,pos)<other.r+np.interp(q[1],k,taper[::-1])+.57:return 4
                elif d<other.r+top.r*.671+2.:
                    if lateral(top.anchor(q[1]),q)<other.r+top.tipRadius*1.413+.741:return 4
        return -1
    # Water levels spread out in height, but concentrate below the threshold
    # and in the upper field. A different count and bearing at every tier.
    waves=[(1892,24,58),(1843,21,47),(1766,19,61),(1668,14,71),(1554,16,76),
        (1436,16,92),(1306,21,81),(1198,15,71),(1051,24,80),(936,21,57),
        (849,16,76),(742,16,94),(604,22,96),(510,13,69),(393,22,81),(274,18,76),
        (156,25,66),(79,26,47),(35,21,41),(-39,24,49),(-121,18,77),
        (-212,14,81),(-321,17,79),(-467,13,83),(-561,9,61),(-684,6,61)]
    # Three individually placed offshoots leave breathing room between
    # hanging veils, framing the flower field and the wider shaft beyond.
    near=[]
    for p,kind,r,phase,tall in [
        ((-67.,48.,-33.),0,14.94,.136,.583),
        ((-73.,27.,12.9),0,10.5,4.042,.486),
        ((-56.,24.8,-18.8),1,5.51,1.47,.392),
        ((-81.,33.7,-5.3),2,2.73,3.42,.599)]:
        c=Crown(0,p,kind,r,phase,tall,.043)
        mark=safe(c,family[0])
        if mark>=0:
            print('Flower layout omitted',p,mark,flush=True)
            continue
        family[0].adopt(c)
        crowns.append(c);near.append(c)
    for y,capacity,spread in waves:
        slots=[x for x in family if x.stop<y-49]
        near=[c for c in crowns if abs(y-c.p[1])<225]
        if not slots:continue
        added=0
        # Larger pools are placed first. Rejection loosens only the
        # dimensions, never the overlap and path clearance tests.
        for index in range(capacity):
            kind=int(rng.choice(3,p=[.68,.172,.148])) if index/capacity>.57 else 0
            for trial in range(57):
                clan=slots[int(rng.integers(0,len(slots)))]
                ph=rng.uniform(-pi,pi)
                centreY=y+rng.uniform(-spread*.5,spread*.5)
                R0=[rng.uniform(10.17,18.71),rng.uniform(6.36,11.07),rng.uniform(2.31,4.47)][kind]
                radius=R0*mix(1.,.691,soft(9,44,trial))
                distance=radius+rng.uniform(6.88,13.93)*(1. if trial<24 else 1.2)
                at=clan.spine(centreY)+wide(ph)*distance
                height=rng.uniform(.537,1.236)
                if kind==1:height*=.717
                crown=Crown(clan.gene,at,kind,radius,rng.uniform(.0,TAU),height,rng.uniform(-.064,.083))
                reason=safe(crown,clan)
                if reason>=0:
                    rejected[reason]+=1
                    continue
                clan.adopt(crown)
                crowns.append(crown);near.append(crown);added+=1
                break
    return family,crowns,rejected