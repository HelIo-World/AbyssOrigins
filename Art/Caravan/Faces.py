"""Studio drawing of two portraits. Coordinates in mm, origin midway between
the eyes, Y down the elevation. All faces are quads. Keep mouth loops continuous
to the wet lip, with separate wall, tooth arch, and tongue meshes behind them.
"""
from Form import *
from CrownGrid import panels
from Atelier import bind,blink,speech,offset,layer
HEAD='01  Portrait'
EYE='02  Eyelids'
LIP='03  Speech'
EAR='04  Pinna'
# Height, breadth / 2, depth at side, nasion plane, back, cheek fullness.
# The last four sections sweep from mandibular angle to the under-side of chin.
R=[
(-149,1,-16,-15,-17,.02),(-147,23,-16,8,-42,.04),
(-140,48,-16,34,-69,.09),(-125,71,-15,60,-93,.11),
(-102,88,-13,82,-113,.14),(-75,98,-11,95,-123,.175),
(-46,101.3,-9,101.1,-123,.19),(-25,99.8,-6,102.1,-116,.192),
(-10,98.1,-4,100.5,-110,.214),(1,97.8,-2,100.05,-103,.223),
(13,98.2,2.,100.9,-95,.218),(23,97.8,6.,100.56,-85,.203),
(32.5,95.68,10.6,99.01,-75,.189),(41.5,91.65,16.66,97.12,-62,.173),
(49.,85.79,22.75,95.82,-49,.154),(57.,78.14,29.,95.04,-33,.142),
(66.,66.22,37.5,93.25,-16,.12),(75.,51.55,46.9,91.14,-.35,.106),
(82.,38.07,52.86,87.11,15.28,.084),(86.77,27.38,57.98,81.62,31.85,.061),
(89.83,18.77,61.79,75.29,47.,.05),(91.12,10.56,63.85,70.16,56.59,.017),
(91.68,.12,64.13,64.25,64.01,0.)]
G=[
(-143,.12,-11,-10.9,-11.1,.02),(-140,25,-11,16,-39,.04),
(-132,49,-11,42,-65,.075),(-117,72,-11,67,-90,.11),
(-96,90,-11,85,-109,.15),(-72,100.6,-10,96,-121,.19),
(-45,103.56,-8,101.3,-126,.204),(-26,101.97,-6,102.3,-121,.212),
(-10,100.2,-3,100.88,-113,.218),(2,100.25,-1,100.24,-104,.224),
(13.,101.05,2.2,101.32,-95,.224),(22.,100.72,5.77,101.67,-85,.208),
(31.,98.04,10.7,100.16,-76,.186),(40.,93.37,16.,98.15,-64,.167),
(48.,86.06,21.8,96.52,-49,.144),(56.,76.58,28.52,95.44,-33,.131),
(64.,66.07,37.08,93.82,-16,.12),(71.9,54.12,45.8,91.47,0.6,.11),
(78.6,41.13,52.57,87.84,16.3,.085),(83.24,30.48,58.47,82.38,33.9,.078),
(86.31,20.05,62.45,76.1,48.92,.056),(87.68,10.38,64.1,70.78,56.95,.024),
(88.21,.12,64.4,64.52,64.28,0.)]

def bell(x,y,u,v,w,h):
    return np.exp(-(((x-u)/w)**2+((y-v)/h)**2))
def chisel(t,r):
    # C1 positive part. Finite radius in mm, linear both sides of bevel.
    mid=np.clip(t+r,0.,2.*r)
    return np.maximum(t-r,0.)+mid*mid/(4.*r)
def profile(h,guide):
    y,r,v=np.asarray(guide).T
    m=np.diff(v)/np.diff(y)
    value=v[0]+(h-y[0])*m[0]
    for j in range(1,len(y)-1):
        value+=(m[j]-m[j-1])*chisel(h-y[j],r[j])
    return value
# Section lines measured in the portrait elevation, after the transverse
# adjustment. The short malar edge and the gonial line are intentionally
# not tangent to one another. Bevel radius is local to each landmark.
BROW_TO_CHIN_R=[
   (-85,0,88.6),(-60,6,94.9),(-40,5,94.4),(-9,6,89.3),
   (18,4,91.78),(30,4.7,89.4),(43,5.1,83.01),(57,5.7,67.87),
   (79.8,4.8,34.31),(89.,2.46,15.62),(91.68,0,.18)]
BROW_TO_CHIN_G=[
   (-85,0,90.1),(-58,4,97.8),(-37,5,96.83),(-6,5,92.18),
   (17.3,3.8,95.37),(29.5,3.2,92.03),(46,3.79,85.91),(59.5,4.81,67.47),
   (78.5,4.6,35.92),(86.4,2.6,16.89),(88.21,0,.18)]
class Skull:
    def __init__(self,g):
        self.g=g
        self.y0=364 if g else 344
        self.skin='dfbd89' if g else 'f6dabe'
        self.M=53.33 if g else 53.5
        self.W=17.73 if g else 22.46
        self.A=np.arcsin(self.W/(81. if g else 78.6))
        table=spline(G if g else R,28)
        assert np.all(np.diff(table[:,0])>0)
        self.table=table
    def sections(self,y):
        w,c,f,b,e=[np.interp(y,self.table[:,0],z) for z in self.table[:,1:].T]
        g=self.g
        edge=profile(y,BROW_TO_CHIN_G if g else BROW_TO_CHIN_R)/(.94 if g else .932)
        w=mix(w,edge,soft(-90.,-71.,y)*soft(self.table[-1,0]-.36,self.table[-1,0]-2.35,y))
        # Leave a short break between the lower lip and the mental plane,
        # then rake the chin back in two strokes. Behind the ear keep some
        # volume until the angle, away from the narrow neck.
        if g:
            contour=[(54,0,95.62),(65.4,2.93,93.01),(73.6,2.6,92.15),
                     (81.8,1.81,84.2),(86.71,1.32,75.4),(88.21,0,64.52)]
        else:
            contour=[(54,0,95.52),(65.2,2.98,92.87),(75.6,3.12,91.34),
                     (84.62,2.1,83.98),(90.13,1.1,74.5),(91.68,0,64.25)]
        f=mix(f,profile(y,contour),soft(55.,65.,y)*soft(self.table[-1,0]-.58,self.table[-1,0]-1.8,y))
        b-=(4.21 if g else 2.65)*np.exp(-((y-45.7)/10.63)**2)
        return w,c,f,b,e
    def sculpture(self,x,y):
        s=np.abs(x)
        # A continuous brow plane with a shallow orbital recess. The lateral
        # rim turns down to a short malar ridge and recedes below that line.
        g=self.g
        z=(1.82 if g else 1.74)*bell(s,y,57,18.4-.17*(s-57),27,11.98)
        z-=(2.89 if g else 2.66)*bell(s,y,49,-2.6,26.7,16.5)
        z+=1.16*bell(s,y,40,-21.85,29,10.6)-2.11*bell(s,y,87,-5,13.8,19.3)
        z-=1.42*bell(s,y,26,-1.7,12.,13.9)
        # Hand-drawn slope break. It tracks the zygoma rather than the lips.
        corner=(62.4 if g else 61.8)-.52*chisel(y-22.,4.)
        jaw=soft(5.,28.,y)*soft(80.,52.,y)
        delta=s-corner
        z-=(.262 if g else .242)*jaw*chisel(delta,6.11)
        z-=(1.39 if g else 1.08)*bell(s,y,47.,44.1,20.1,16.4)
        z+=.62*bell(s,y,25.,32.,18.4,13.)
        z+=1.08*bell(s,y,60.,23.3,24.2,8.26)
        z-=.65*bell(s,y,39.,56.,16.9,8.9)
        # Small bridge with a rounded tip. The subnasal turn sits further
        # back than the tip; there is no separate nose cone.
        ty=26.2 if g else 23.76
        z+=(2.81 if g else 2.88)*bell(x,y,0,15.1,10.46,19.87)
        z+=(3.42 if g else 3.34)*bell(x,y,0,ty,8.54,7.7)
        z+=1.02*bell(s,y,6.66,ty+2.6,5.4,4.16)
        z-=.72*bell(x,y,0,ty+9.15,10.81,6.54)+.48*bell(x,y,0,43.3,15.4,5.93)
        # Short return under the lower lip, then a separate small chin plane.
        dy=y-self.M
        z+=.89*bell(x,dy,0,-1.37,18.,8.62)+.31*bell(x,dy,0,-2.24,12.8,3.8)
        z+=1.29*bell(x,dy,0,4.63,13.,3.47)-.37*bell(x,dy,0,10.1,17.4,4.21)
        z+=(1.52 if g else 1.36)*bell(x,dy,0,20.24,21.,8.9)
        z-=.73*bell(s,dy,self.W-1,-2,6.9,5.)
        return z
    def skinpos(self,x,y,extra=0):
        w,c,f,b,e=self.sections(y)
        u=np.clip(x/w,-1,1)
        z=c+np.sqrt(1-u*u)*((f-c)*(1.+e*u*u)+self.sculpture(x,y))
        return np.stack([x+0*y,y+0*x,z+extra],-1)
    def line(self,t,lower,f): # normalized -1..1 mouth
        g=self.g
        hump=np.maximum(0.,1.-t*t)
        arch=hump**.65
        rest=(1.49 if g else 4.57)*hump**1.31-(.45 if g else .946)*t-.379*np.exp(-((t-.084)/.283)**2)
        rest+=(-.40 if g else -.47)*soft(.72,.96,abs(t))+.33*t*t*t+.32*np.exp(-((t+.48)/.32)**2)
        rest+=(.17 if lower else -.167)*arch
        openY=(13.96*arch-.57 if lower else -8.95*arch-.57) if g else (18.28*arch-4.17 if lower else -10.22*arch-4.17)
        return self.M+(1.-f)*rest+f*openY
    def planes(self,x,y,z):
        # Sculpt in final millimetres. Tangential edge loops survive each
        # cut. The same cage applies before joining the lip and speech key.
        g=self.g
        xscale=.94 if g else .932
        u=abs(x)*xscale;v=y;w=z*1.026
        def shave(phi,yc,d,k,r,rate):
            # n.x * |x| + n.z * z + k * (y-yc) <= d
            nonlocal u,v,w
            nx=cos(phi*pi/180);nz=sin(phi*pi/180)
            t=u*nx+w*nz+k*(v-yc)-d
            h=rate*chisel(t,r)/(1.+k*k)
            u=u-nx*h;v=v-k*h;w=w-nz*h
        # Short cheek wall, frontal mandibular ramp, then support cuts
        # for the far contour at 30-70 degrees. Avoid the living eye surface.
        shave(0,19,94.7 if g else 91.06,.29 if g else .247,1.3,.89)
        shave(24,20,98.04 if g else 95.61,.219 if g else .183,1.3,.89)
        shave(48,22,105.28 if g else 103.31,.314 if g else .269,1.48,.914)
        shave(65,22,107.14 if g else 105.84,.326 if g else .281,1.19,.871)
        shave(0,44,84.74 if g else 81.73,1.426 if g else 1.402,3.36,.896)
        shave(18,44,90.51 if g else 88.77,.973 if g else .944,2.88,.893)
        shave(37,48,93.73 if g else 92.18,.64 if g else .613,2.29,.924)
        shave(54,50,95.91 if g else 95.69,.474 if g else .437,1.59,.94)
        # An angular chin pad, with a narrow central rest and short facets
        # to either side. The rear edge lifts into the root of the neck.
        chin=88.21 if g else 91.68
        shave(0,chin-4.82,21.65 if g else 19.52,2.27,2.98,.92)
        shave(32,chin-5.6,56.73 if g else 56.01,1.85,3.45,.916)
        shave(52,chin-9.4,77.73 if g else 76.01,1.28,2.71,.936)
        shave(74,chin-10.8,90.54 if g else 89.7,1.08,1.84,.913)
        shave(90,chin-7.5,87.43 if g else 86.91,1.57,1.84,.96)
        shave(-30,chin-8.55,-2.21 if g else -2.7,2.23,3.46,.9)
        shave(-63,chin-7.5,-33.71 if g else -32.95,2.65,3.81,.9)
        shave(-90,chin-6.1,-47.1,3.66,3.17,.87)
        shave(90,chin-3.0,79.6,2.6,2.,.92)
        # Slightly flatten the centre; do not reduce the width to a point.
        v-=(.718 if g else .702)*chisel(v-(chin-1.44),2.43)
        return np.sign(x)*u/xscale,v,w/1.026
    def hull(self,lower,f):
        # Matched columns at mouth corners. A true gap at the lips and a
        # single unbroken surface behind the cheeks all the way to the ear.
        phi=np.r_[np.linspace(0,self.A,19),np.linspace(self.A,1.19,31)[1:],np.linspace(1.19,pi,29)[1:]]
        a=np.r_[-phi[:0:-1],phi[:-1]][None,:]
        assert a[0,a.size//2]==0
        if not lower:
            Y=np.r_[np.linspace(self.table[0,0]+8.,-110,9)[:-1],np.linspace(-110,-36,15)[:-1],
                  np.linspace(-36,14,24)[:-1],np.linspace(14,self.M-11,21)[:-1],np.linspace(self.M-11,self.M,9)]
            P=Y[:,None]
            pressure=np.clip((P-self.M+25)/25,0,1)**1.25
        else:
            end=self.table[-1,0]-2.73
            Y=np.r_[np.linspace(self.M,self.M+10,10)[:-1],np.linspace(self.M+10,end-6.8,9)[:-1],
                    np.linspace(end-6.8,end,6)]
            P=Y[:,None]
            u=np.clip((P-self.M)/(self.table[-1,0]-self.M),0,1)
            pressure=np.clip((end-P)/(end-self.M),0.,1.)**1.07
        # Ease the dense mouth loops out to evenly spaced flow as they
        # cross the forehead and approach the bottom of the chin.
        uniform=np.linspace(-pi,pi,a.size,endpoint=False)[None,:]
        weight=soft(self.table[-1,0]-22.,self.table[-1,0]-2.73,P) if lower else soft(-42.,-122.,P)
        # Propagate the displacement of each lip column along the loops.
        # Re-evaluating the mouth from the changing angle further down the
        # chin would cause the changing rows to cross during wide speech.
        t0=np.clip(a/self.A,-1,1)
        strip=self.line(t0,lower,f)
        edge=mix(strip,self.M,soft(self.A,self.A+.36,abs(a)))
        a=mix(a,uniform,weight)
        sa=np.sin(a);ca=np.cos(a)
        t=np.clip(a/self.A,-1,1)
        y=P+pressure*(edge-self.M)
        w,c,front,back,e=self.sections(y)
        x=w*sa
        # Avoid a narrowing butterfly lip at the lower edge.
        close=soft(self.A+.32,self.A,np.abs(a))
        control=np.where(abs(a)<self.A,self.W*a/self.A,self.W*sa/sin(self.A))
        x=mix(x,control,(pressure**2)*close*(.98+.02*np.abs(t)))
        # Interpolate in horizontal distance at the cheek and use the true
        # angle along the hidden occiput. Same samples at the flank seams.
        ferrule=np.sqrt(np.maximum(0.,1.-(x/np.maximum(.1,w))**2))
        z=np.where(ca>=0,c+ferrule*((front-c)*(1+e*(x/w)**2)+self.sculpture(x,y)),c+ca*(c-back))
        # Embed soft roll of the wet rim in the cheek level.
        blend=soft(self.A+.08,self.A*.93,abs(a))*soft(.66,1.,pressure)
        z+=blend*(.121-.417*f)
        # Break the uninterrupted occiput-to-chin slope. In the nape the
        # cranial turn ends above the masseter, and the angle sits under the ear.
        # Tuck in under the cheek in front of the ear. The underside
        # runs from a distinct gonial turn to the short, rounded chin.
        under=soft(24.,75.,y)
        y-=under*(8.06*bell(x,z,0,-17,61,34)+2.6*bell(np.abs(x),z,76,2,30,34))
        y-=under*(4.17*soft(61.,14.,z)*soft(-45.,-1.,z))
        # Raise the floor of the mouth behind the mental eminence. This
        # is a short bevel in profile, separate from the front chin curve.
        y-=(3.38 if self.g else 2.72)*soft(68.,88.,y)*soft(64.,32.,z)*soft(-13.,22.,z)
        x,y,z=self.planes(x,y,z)
        p=np.stack((x,y,z),-1)
        if not lower:return p,p[-1,58:95]
        return p,p[0,58:95]
    def build(self):
        top,roof=self.hull(False,0);bottom,floor=self.hull(True,0)
        top1,roof1=self.hull(False,1);bottom1,floor1=self.hull(True,1)
        h,w=top.shape[:2]
        # Join both sections everywhere except between the corners.
        assert w==152
        seam=np.arange((h-1)*w,h*w)
        center=w//2
        mi=center-17;mj=center+18
        count=mj-mi
        seam[mi:mj]=h*w+np.arange(count)
        f=quads(h,w,True)
        ix=np.r_[seam,np.arange(h*w+count,(h+len(bottom)-1)*w+count)]
        ids=np.concatenate((f,ix[quads(len(bottom),w,True)]))
        def join(a,b):
            return np.vstack([a.reshape(-1,3),b[0,mi:mj],b[1:].reshape(-1,3)])
        p=join(top,bottom);q=join(top1,bottom1)
        # Grid-filled crown and chin: no fan of microscopic quads at the
        # axis. See the independent mesh checks and the exposed clay views.
        north=np.arange(w)
        south=np.arange(len(p)-w,len(p))
        for ring,level,rev in [(north,self.table[0,0],False),
                               (south,self.table[-1,0]-1.236,True)]:
            vtx,faces=panels(p[ring],level,ring,len(p))
            ids=np.vstack((ids,faces[:,::-1] if rev else faces))
            p=np.vstack([p,vtx]);q=np.vstack([q,vtx])
        x,y,z=p.T
        fade=1.-.048*soft(14,-29,z)
        c=color(self.skin,fade)
        # No constant red circles or painted shadows on either cheek.
        uv=np.c_[x*.005,y*.006]
        head=patch('Frontal • orbits • cheek • mandible',p,ids,c,41 if self.g else 40,.81,HEAD,uv)
        speech(head,q)
        self.mouth(roof,floor,roof1,floor1)
        # Nose ink occupies only the underside.
        k=28.09 if self.g else 25.4
        xy=np.array([[.52,k-1.35,.05],[.1,k-.65,.52],[-.21,k+.23,.69],[-.44,k+1.23,.14]])
        pts=self.skinpos(*xy[:,:2].T,.285)
        wire('Nose • cut',np.c_[pts,xy[:,2]],'856148' if self.g else 'ae7e61',group=HEAD,k=3)
        self.ears() # conform to ear plane
        self.eyes()
    def mouth(self,roof,floor,r1,l1):
        # Make a cupped open throat behind the lip. The enamel and tongue
        # are nested inside even in the closed key. Outer rim mates 1:1.
        t=np.linspace(-1,1,len(roof))
        a=np.clip(1.-t*t,0,1)**.58
        def lip(r,l,lower):
            p=l.copy() if lower else r.copy()
            sign=1 if lower else -1
            d=np.c_[np.zeros_like(a),sign*a,.385*a]
            return np.array([p+d*(.64 if lower else .736),p+[0,0,.305],p+[0,0,-1.8]])
        for down in (True,False):
            s=grid('Lip • '+('lower' if down else 'upper'),lip(roof,floor,down),'774739' if down else '624037',12,0,LIP,flip=down)
            speech(s,lip(r1,l1,down))
        v=np.linspace(0,1,14)[:,None,None]
        def wall(r,l):
            p=mix(r,l,v);p[:,:,2]-=1.04+10.55*a[None,:]*(4*v*(1-v))[:,:,0]**.54
            return p
        c=mix([63,30,35],[122,51,49],v**1.56)+np.zeros_like(wall(roof,floor))
        speech(grid('Mouth • lining',wall(roof,floor),c,11,0,LIP),wall(r1,l1))
        def tongue(r,l,f):
            # Domed top surface weighted toward the lower arc.
            u=np.linspace(0,1,11)[:,None]
            p=mix(r,l,.50+.39*u[...,None])
            top=mix(r,l,.674)[:,1]+3.7*t*t+.47*t
            p[:,:,1]=mix(top[None,:],l[None,:,1]+1.44,u)
            p[:,:,2]=mix(r,l,.73)[None,:,2]-3.17-2.11*t*t-4.11*(u-.63)**2-1.5*(1.-f)
            return p
        a0=tongue(roof,floor,0.);a1=tongue(r1,l1,1.)
        u=np.linspace(0,1,len(a0))[:,None,None]
        tongues=mix([176,82,78],[247,168,144],soft(.02,.86,u))*(1.-.28*np.abs(t[None,:,None])**3)
        speech(grid('Tongue • tip',a0,tongues,11,0,LIP),a1)
        def teeth(r,f):
            u=np.linspace(0.,1.,5)[:,None]
            p=np.broadcast_to(r,(len(u),*r.shape)).copy()
            p[:,:,1]+=u*(5.61+.33*np.cos(11*t))*a[None,:]*f-.73
            p[:,:,2]-=1.49+2*t*t+.21*u+2*(1.-f)
            return p
        teethC=mix([182,151,147],[254,246,230],np.linspace(0,1,5)[:,None,None])+np.zeros_like(teeth(roof,0))
        speech(grid('Upper tooth arc',teeth(roof,0),teethC,11,0,LIP),teeth(r1,1))
    def ears(self):
        g=self.g
        # The longitudinal axis runs from the near tragus to the back,
        # with an upward turn at the tip on Reg. Front-facing and side-
        # facing landmarks are different sections through a single pinna.
        knots=[(-17,-7),(-11,-15),(2,-18),(17,-17.55),(25,-17.95),(27.5,-15.08),(23,-9),(16,1),(3,14),(-7,19),(-17,13),(-20,2)] if g else [(-13,-12),(-5,-18.6),(5,-19.87),(13.5,-15.75),(16.28,-9.06),(14.73,2.02),(9.69,12.54),(4.31,18.32),(-2.9,20.72),(-10,16.67),(-12.9,9.98),(-16.18,5.2),(-17.06,-1.82)]
        x,y=spline(knots,5,True).T
        for side in [1,-1]:
            radius=np.array([.005,.16,.24,.31,.38,.44,.49,.535,.585,.62,.665,.71,.79,.89,.955,1,.967,.82,.64,.31,.02])[:,None]
            depth=np.array([.63,.61,.65,.74,.91,1.26,1.76,2.33,3.83,5.41,6.27,6.91,7.73,7.32,6.03,3.91,.45,-2.9,-5.15,-6.93,-7.1])[:,None]
            ex=(.545 if g else .519)
            ez=sqrt(1-ex*ex)
            def pos(a,b,d):
                # Lower lobe joins the skin a little before the upper root.
                ax=(101.79 if g else 100.19)+ex*a+ez*d-.075*b
                return np.stack([ax*side,(15.1 if g else 17.4)+b,(4.1 if g else 6.)-ez*a+ex*d+b*.203],-1)
            # Both the small anterior fold and the branching inner ridge
            # are relief in the ear itself. No floating rods inside the bowl.
            U=x*radius;V=y*radius
            visible=soft(16.,13.,np.arange(len(radius)))[:,None]
            hill=bell(U,V,-7.64,1.72,4.78,5.32)
            slope=V+.214*U+(4.68 if g else 7.53)
            fold=np.exp(-(slope/1.47)**2)*soft(-11.,-5.,U)*soft(17. if g else 9.,1.,U)
            relief=(3.45*hill+1.61*fold-.51*bell(U,V,1.21,2.,4.34,4.81))*visible
            # The inner crease follows the helix downwards, ending early
            # on the lobe. The shaded ridge is part of the pinna's surface.
            arc=(np.hypot((U+.8)/6.6,(V+1.1)/10.7)-.92)
            r=soft(-8.,2.,U)*soft(8.5,3.1,V)*visible
            shade=np.exp(-(arc/.139)**2)*r
            ridge=np.exp(-((arc-.21)/.26)**2)*r
            if not g:
                valley=.214*U+V+.046*(U+1.)**2-4.37
                basin=np.exp(-(valley/1.28)**2)*soft(-9.,-4.9,U)*soft(4.,1.,U)*visible
                relief+=ridge*1.18-shade*.45-.53*basin+.73*hill
                relief+=.76*bell(U,V,-2.,7.,3.4,2.7)*visible
            else:
                relief+=.51*fold+.19*hill
            p=pos(U,V,depth+relief)
            pigment=mix(col(self.skin)*[.867,.74,.677],col(self.skin),soft(.27,.75,radius)[...,None])
            pigment=pigment*(.982-.045*np.cos((V+5)*.125))[...,None]
            pigment*=1.+visible[...,None]*(.132*hill+.12*fold-.065*bell(U,V,-.44,1.31,3.96,2.29))[...,None]
            if not g:pigment*=1.+(.138*ridge-.294*shade-.119*basin)[...,None]
            else:pigment*=1.+(.079*fold-.059*shade)[...,None]
            grid('Helix • concha '+str(side),p,pigment,2,.556,EAR,loop=True,flip=side>0)
    def eyes(self):
        g=self.g
        # Control points for each margin, from inner corner to outer corner.
        # Horizontal stations are matched so iris size is preserved on the downstroke.
        xx=([28.54,29.39,32.57,37.97,44.38,51.95,59.62,66.39,70.25,72.28,72.97] if g
            else [28.04,28.94,32.26,37.2,43.42,50.5,58.,64.,67.67,69.86,70.73])
        top=([-8.75,-11.42,-13.87,-15.84,-17.05,-16.67,-14.99,-10.89,-5.64,.36,6.66] if g
            else [-5.74,-9.03,-12.8,-16.0,-18.5,-18.76,-16.98,-13.61,-9.06,-3.46,1.43])
        bottom=([-8.29,1.71,9.47,13.82,15.84,16.71,16.6,14.69,12.97,10.57,7.61] if g
               else [-5.47,2.26,9.12,12.88,14.99,15.24,14.46,12.52,9.32,5.51,1.53])
        xx,top,bottom=spline(np.c_[xx,top,bottom],4).T
        bottom[[0,-1]]=top[[0,-1]]+.055
        u=(xx-xx.min())/np.ptp(xx)
        v=np.linspace(0,1,17)[:,None]
        bellX=np.sin(pi*u)**.77
        # Closed shape is weighted toward the bottom. Preserve an ink seam.
        closed=(7.57 if g else 6.84)+3.32*bellX+.76*(u-.5)-1.49*u**2
        for sign in [1,-1]:
            x=sign*xx
            if sign==1:original=top.copy()
            top=original-sign*(.28 if g else .36)*bellX**1.5
            def globe(shut):
                y=mix(top,bottom,v) if not shut else closed[None,:]+(v-.5)*.065
                thickness=.653+2.51*bellX*(4*v*(1-v))**.85 if not shut else .41
                return self.skinpos(x,y,thickness)
            p=globe(False)
            # Coordinates in millimetres, not normalized after deformation.
            obj=grid('Luminous iris / sclera',p,'fffff9',43 if g else 42,0,EYE,uv=p[:,:,:2],flip=sign<0)
            blink(obj,globe(True))
            def lid(down,shut):
                path=bottom if down else top
                y=closed if shut else path
                # Parallel curves give a true brushed taper along the outside.
                deriv=np.gradient(np.c_[xx,y],axis=0)
                a=norm(deriv)
                thick=(.11+.413*soft(.063,.63,u)) if down else (.15+2.22*soft(.013,.46,u)+1.08*bellX**1.17+.27*np.sin(u*pi*1.3))
                if shut:thick=thick*.29 if down else 1.08+2.02*bellX
                thick*=.23+.77*soft(0.,.082,np.linspace(0,1,len(x)))**.49
                if not down:
                    thick+=.419
                    thick*=.054+.946*soft(.999,.876,np.linspace(0.,1.,len(x)))**.74
                    if not shut:
                        thick*=1.-(.149 if g else .096)*soft(.48,.87,u)
                else:
                    thick*=(.7+.43*u)*(.99-.32*bellX)
                K=np.array([-.24,0,.43,.895,1.])[:,None]*((-1 if down else 1)*thick)
                X=(xx+K*a[:,1])*sign
                Y=y-K*a[:,0]
                return self.skinpos(X,Y,np.array([.83,1.21,1.29,.89,.38])[:,None])
            for down in [True,False]:
                shade=('99745f' if g else 'a47861') if down else ('382326' if g else '382931')
                obj=grid('Lower eye corner' if down else 'Upper • brush edge',lid(down,False),shade,12,0,EYE,flip=(sign>0)!=down)
                blink(obj,lid(down,True))
            # Little overhang at the inner side, second line at the cantus.
            if not g:
                line=np.array([[26.6,-15.7,.04],[30.3,-19.29,.41],[34.9,-21.91,.44],[37.3,-22.32,.03]])
            else:line=np.array([[25.1,-19.41,.045],[28.2,-21.33,.48],[32.3,-22.75,.44],[35.8,-23.32,.07]])
            m=self.skinpos(line[:,0]*sign,line[:,1],.325)
            wire('Fold • inner',np.c_[m,line[:,2]],'96715a' if g else 'b58971',group=EYE,k=3)
            line=np.array([[54,-22.88,.03],[60,-20.86,.36],[65.5,-17.61,.46],[69.42,-13.2,.043]])
            if not g:
                m=self.skinpos(line[:,0]*sign,line[:,1],.38)
                wire('Fold • outer',np.c_[m,line[:,2]],'936c55',group=EYE,k=3)
            self.brow(sign)
    def brow(self,s):
        if self.g:
            path=[(27.7,-31.7,.61),(28.8,-31.93,2.82),(34.3,-33.48,5.11),(41.95,-35.28,6.04),(48.13,-36.49,5.41),(54.35,-36.14,3.93),(59.9,-34.7,1.39),(60.74,-34.14,.06)]
        else:
            path=[(22.72,-32.57,.14),(30.06,-34.16,.96),(38.9,-35.78,1.45),(47.9,-36.57,1.4),(56.58,-35.47,.85),(63.29,-32.014,.05)]
        x,y,r=spline(path,4).T
        x*=s
        y-=s*(1.18 if self.g else 1.64)*np.exp(-((abs(x)-42.)/14.)**2)
        v=np.linspace(-1,1,9)[:,None]
        p=self.skinpos(x,y+v*r,.63+(1-v*v)*1.025)
        grid('Brow • crescent',p,'93919a' if self.g else 'a87e48',11,0,EYE,flip=s<0)
        if self.g:
            p=np.r_[p[0],p[-1,::-1]]
            wire('Brow • pewter rim',p,'655351',.484,EYE,k=1,closed=True)
