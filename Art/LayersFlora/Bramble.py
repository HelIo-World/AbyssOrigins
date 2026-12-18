"""Upper crowns of the fourth layer. Local +Z points into the pit."""
from Calyx import *
import Bouquet
import itertools
Xylem=140; BARB=141; TURF=142; FROND=143; BEACON=144
BATH=145; POUR=146; CLUTCH=147; MANTLE=148; ARMS=149
WAKE=150; MOTE=151; RUFFLE=152
materials=['Twisting fibres','Young spikes','Wet ridges','Hooded leaves','Golden curl',
           'Spring water','Lip falls','Egg wall','White mantle','Trailing arms',
           'Foam','Pollen lights','Gill pleats']

def wood(points,t,a):
    groove=np.sin(a*3+.49*t)+.366*np.cos(a*7-1.37+t)+.167*np.cos(13*a+.9+t)
    lamella=.23*np.cos(t*17.4+points[...,0]*.31)
    green=soft(.53,.92,.33*np.sin(points[...,0]*1.1+points[...,2])+.33*np.cos(points[...,1]*.93)+.34*groove)
    colr=hue('353739','777163',.471+.227*groove+.096*lamella)
    return mix(colr,col('666839'),.61*green[...,None])
def column(s,name,pts,r,kind=Xylem,n=11,bias=BACK,wash=wood,depth=.927,rough=.04,twist=.2):
    w=np.broadcast_to(r,(len(pts),))
    return s.pipe(name,np.column_stack((pts,w,w*depth)),'64604f',kind,n,1,axis=bias,
            paint=wash,rough=rough,power=.89,twist=twist)
def leafgroup(s,center,size,seed,radial=UP):
    rng=np.random.default_rng(seed)
    stem=radial*.38+UP*.62
    for i in range(s.n(8,4)):
        a=2.4*i+seed*.521
        out=arm(a)
        reach=size*rng.uniform(.75,1.3)
        start=center+out*size*.016
        end=center+reach*((.416+.053*i)*out+stem*(1.-.052*i))
        s.blade('Glossy leaf',start,end,reach*.152,side(a),'204436','89b852',FROND,
                bend=UP*.182*reach,roll=.43,steps=s.n(6,3),cols=s.n(3,2),phase=a,lift=.58,weight=1.)
def waxward(s,p,angle,scale,surface=None):
    # The underside carries bright curled growth, not downward-facing flowers.
    n=len(data)
    Bouquet.gleam(2 if s.far else 1,s.group)
    transform(data[n:],center=p,rot=rot_y(angle),scale=np.full(3,scale))
    for part in data[n:]:
        # Each blade grips the curved underside by its own stalk.
        q=space(part).reshape(-1,2,3)
        q[:]+=.91*(q-q.mean(axis=1,keepdims=True))
        top=q[0].mean(axis=0)
        if surface is not None:
            q[:,:,1]+=surface(top)+.033*scale-top[1]
        part['p']=native(q.reshape(-1,3))
        part['kind']=BEACON
        part['ink']=angle
        part['uv'][:,1]=soft(p[1],p[1]-.11*scale,space(part)[:,1])
def lantern(s,center,scale,phase):
    # Tiny hovering insects. The outer edge folds in the shader while the
    # inner edge stays attached to the thorax.
    mat=rot_y(phase)@rot_x(.14*cos(phase))
    body=s.orb('Amber lantern',center,v(.007,.009,.027)*scale,'fabb63',MOTE,6,4,frame=mat,weight=phase)
    body['uv'][:]=0.
    for sign in [-1,1]:
        for wing in range(2):
            t=np.array([.0,.51,.874,1.])[:,None]
            u=np.array([-.97,.97])[None,:]
            w=.018*(1.-wing*.27)*np.sin(.037+t*3.091)**.561
            vertices=point(sign*t*(.061-.019*wing),.006+t*.012,.013-.024*wing-.036*t*t+w*u)
            hue0=hue('b87652','f7e8a5',.43+.37*t+.11*u)
            s.mesh('Amber vanes',center+scale*(vertices@mat.T),hue0,MOTE,
                    st=curve_uv(u,t*scale),weight=phase)
def thorns(s,p,a,L,phase,lift=.59,lean=.18,sharp=.216):
    # Low, broad shields at the base give way to a thin, upturned rim.
    r=arm(a);u=side(a)
    h=np.linspace(0.,1.,s.n(9,4))[:,None]
    b=TAU*np.arange(s.n(12,5))[None,:]/s.n(12,5)
    width=sharp*L*(.007+(1.-h)**1.361)
    spine=p+L*((-.142+.945*h**.838)*r+(.027*h+lift*h*h)*UP+lean*u*(h**1.467))
    blades=(np.sin(b)*width)[...,None]*u+(.741*width* signed(np.cos(b),.73))[...,None]*(UP*.8-r*(.216+lift*.53))
    points=spine[:,None,:]+blades
    pigment=hue('3a3d38','aaa387',.32+.54*h+.137*np.cos(2*b+phase+.51*h)+.172*np.sin(3*b))
    s.mesh('Swept thorn',points,pigment,BARB,loop=True,st=curve_uv(b/TAU,h))
def stream(s,at,angle,width,drop,number,source,trail=1.):
    # A short projected lip then a nearly vertical taper of sheets.
    forward=arm(angle)
    sideways=side(angle)
    sides=s.n(7,4)
    d=np.r_[[-.124,-.063,0.,.014,.047,.119,.262,.68,1.264],np.geomspace(1.68,drop,s.n(14,6))][:,None]
    b=np.linspace(-1.,1.,sides)[None,:]
    v=d.clip(0.)
    x=.212*np.sqrt(v)+.218*(1.-np.exp(-7.47*v))
    x=np.clip(x,0.,1.5)
    sway=.15*(v/drop)**1.444*np.sin(d*.326+number*7.48)
    cut=.924+.197*np.cos(d*.4)*np.sin(d*1.34+b+number)
    y=-v-(.007+.033*soft(.0,.57,v))*b*b+.004*np.cos(d*10+number)
    span=width*cut*(.932-.142*soft(.74,1.,d/drop))
    p=mix(source,at,soft(-.124,0.,d))[...,None,:]+forward*(x*trail+.173*span*abs(b)**1.9)[...,None]+sideways*(b*span+sway)[...,None]+y[...,None]*UP
    pigment=hue('76a6af','e1f3e7',.24+.46*abs(b)+.168*np.sin(7.*b+number+d*.24))
    s.mesh('Ledge overflow',p,pigment,POUR,st=curve_uv((.5+.5*b),d),weight=trail)
def blimp(s,center,scale,a):
    # Short fronds on one of the younger nodes.
    p=arm(a);u=side(a)
    h=np.linspace(0,1,s.n(8,4))[:,None]
    q=np.linspace(-1,1,s.n(7,4))[None,:]
    w=.351*np.sin(pi*(.022+.946*h))**.679
    v=center+scale*(p*(.671*h-.192*h**2)+UP*(.783*h-.359*h**4))
    pts=v[:,None,:]+scale*((q*w)[...,None]*u+(.297*w*abs(q))[...,None]*UP)
    shade=hue('2f473d','8c9c51',.15+.74*h+.075*q)
    s.mesh('Lance bract',pts,shade,FROND,st=curve_uv(q,h),weight=1.)
def ascent(s,origin,R,distance,nodes,seed,coarse=False):
    rng=np.random.default_rng(seed)
    phase=seed*1.34
    r=R*.179
    def route(y):
        w=np.asarray(y)/R
        return origin+point(.352*r*np.sin(w*2.07+phase)+.733*r*np.sin(w*.81+phase)*soft(-.39,-1.44,w),np.asarray(y),
                     .373*r*np.cos(w*1.174-phase)+.489*r*np.cos(w*.629-phase)*soft(-.39,-2.37,w))
    # Three wrap-around woody ribbons on a continuous inner trunk.
    rows=s.n(33 if not coarse else 21,14 if not coarse else 9)
    h=np.linspace(-distance,-.219*R,rows)
    trunk=route(h)
    shape=(.876+.047*np.sin(h*.853)+.061*np.sin(.497*h+phase))
    column(s,'Reeded bole',trunk,r*shape,n=s.n(21,10),rough=.086,twist=2.)
    for i in range(s.n(4,3)):
        h2=np.linspace(-distance,-.261*R,rows)
        w=TAU*i/s.n(4,3)+phase+.541*h2/r+.062*np.sin(h2*.987+phase+1.91*i)
        ps=route(h2)+point(np.sin(w)*r*.698,0,np.cos(w)*r*.698)
        column(s,'Winding runner',ps,r*(.366+.067*np.cos(.495*h2+phase)),n=s.n(9,5),
                    depth=.72,rough=.063)
    for i in range(nodes):
        y=-(.697*R+(.64+i)/nodes*(min(distance-.72*R,3.14*R)))
        a=phase+2.37*i
        p=route(y)+arm(a)*r*.774
        scale=r*rng.uniform(.476,1.263)
        if not s.far or i%3!=1:
            thorns(s,p,a,scale,phase,sharp=.27)
        if not coarse and i%4==0:
            leafgroup(s,p+arm(a)*r*.177,scale*.474,seed+i)
    return route
class Basin:
    def __init__(self,s,org,r,seed,holes,wet=True,coarse=False):
        self.s=s;self.org=org;self.r=r;self.a=seed*.7381
        self.seed=seed;self.holes=holes;self.wet=wet;self.coarse=coarse
        self.Z=.912+.073*cos(self.a)
    def rim(self,a):
        return 1.+.033*np.sin(3*a+self.a)+.027*np.cos(5*a-.238*self.a)+.014*np.cos(13*a+.79)
    def at(self,t,a,upper=False):
        R=self.r
        r=t*self.rim(a)
        flute=np.sin(13*a+.624*t)+.592*np.sin(19*a-1.82*t)+.33*np.sin(35*a+2.17*t)
        drop=np.minimum(1.,sum(np.exp(-(periodic(a-d)/.102)**2) for d in self.holes))
        X=r*np.sin(a);Z=r*np.cos(a)*self.Z
        height=.03*np.sin(3*a+.22)+.017*np.cos(11*a+.742)
        if upper:
            if self.wet:
                shore=.806+.023*np.sin(5*a+.6)+.012*np.cos(12*a-.244*self.a)
                rise=soft(shore-.064,shore+.079,t)
                bank=-.043+rise*(.084+.466*height+.008*flute)
                trough=-.038-.012*soft(.89,1.,t)
                height=mix(bank,trough,soft(.21,.884,drop)*soft(.633,.773,t))
            else:
                inner=.009+.028*np.sin(5*X+Z)*np.cos(4.4*Z+X)
                height=inner+height*(.55*t*t)+.007*flute*t*t
        else:
            height=-.082-.623*(1.-t)**2.39+.523*height*t+.007*flute*t
            height-=.052*drop*soft(.68,.946,t)
        return self.org+R*point(X,height,Z)
    def bottom(self,p):
        d=(p-self.org)/self.r;d[2]/=self.Z
        a=np.arctan2(d[0],d[2])
        t=min(.999,np.hypot(d[0],d[2])/self.rim(a))
        return self.at(t,a)[1]
    def framework(self):
        s=self.s;R=self.r
        count=s.n(14,8) if not self.coarse else s.n(9,5)
        for k in range(count):
            a=k*TAU/count+.57*self.a
            t=np.linspace(.052,.984,s.n(12,7))
            angles=a+.089*np.sin(4.*t+self.a)+.094*t*t
            route=self.at(t,angles)
            route-=R*(.027*np.sin(t*pi))[:,None]*UP
            taper=(.094-.084*t**.648)*R
            column(s,'Radial buttress',route,taper,n=s.n(9,4),bias=side(a),rough=.046)
            if self.coarse or s.far:continue
            # A fork, with the child initially buried in its parent.
            twig=np.linspace(.363,.921,7)
            sprout=self.at(twig,a+.089*np.sin(4*twig+self.a)+.094*twig*twig+(.474/count)*(twig-.363)*12.)
            column(s,'Root division',sprout-UP*.014*R,(.034-.031*twig)*R,n=6,bias=side(a))
    def body(self):
        s=self.s
        skip=self.coarse
        seg=s.n(63 if skip else 103,29 if skip else 42)
        nodes=np.arange(seg)*TAU/seg
        for edge in self.holes:
            sel=edge+np.array([-.075,-.042,0.,.042,.075])
            sel=sel[np.min(np.abs(periodic(nodes[:,None]-sel)),axis=0)>.017]
            nodes=np.r_[nodes,sel%TAU]
        a=np.sort(nodes)[None,:]
        t=np.linspace(.041,1.,s.n(12,7))[:,None]
        low=self.at(t,a)
        tan=.232+.24*t+.18*np.cos(a*12.2+t*1.26)+.124*np.sin(a*35+t)
        c=hue('2e3434','767463',tan)
        s.mesh('Ribbed underbelly',low,c,Xylem,loop=True,st=curve_uv(a/TAU,t*self.r),flip=False)
        t=np.r_[[.002,.211,.429,.592,.663],np.linspace(.721,.87,s.n(7,4)),[.935,1.]][:,None]
        high=self.at(t,a,True)
        base=hue('363e2e','8f9f56',.412+soft(.067,.83,t)*(.13*np.cos(15*a+t*3.)+.119*np.cos(5*a+1.)+.128*np.sin(13.373*t+4*a))+.167*np.sin(high[:,:,2]*.847+high[:,:,0]*1.27))
        s.mesh('Lichen crown',high,base,TURF,loop=True,st=curve_uv(a/TAU,t*self.r),flip=True)
        # Seal the central 2 mm to 2 cm opening on a dry disk.
        ring=high[0]
        addmesh('Crown stem plug',ring,[(0,i,i+1) for i in range(1,len(ring)-1)],
                base[0],TURF,s.group,n=np.tile(UP,(len(ring),1)))
        layers=np.array([0.,.224,.667,.913,1.])
        seam=mix(low[-1],high[-1],layers[:,None,None])
        seam+=self.r*np.array([0.,.021,.027,.017,0.])[:,None,None]*norm(point(np.sin(a[0]),0,np.cos(a[0])))
        pigment=np.array([col(k) for k in ['46443b','555648','686545','7b874f','7b8e4d']])
        s.mesh('Carved rim',seam,pigment[:,None,:],Xylem,loop=True)
        if self.wet:
            flow=sum(np.exp(-(periodic(a-d)/.102)**2) for d in self.holes)
            q=np.r_[[.0],np.linspace(.43,1.,6)][:,None]*(.892+.101*soft(.08,.726,flow))
            p=self.at(q,a,True)
            p[:,:,1]=self.org[1]-.012*self.r
            colors=hue('53baa8','8bd4af',.26+.54*q+.082*np.sin(5*a+q))
            circle(s,'Crown lake',p,colors,BATH)
        self.framework()
    def growth(self,level):
        s=self.s;R=self.r
        rng=np.random.default_rng(self.seed+913)
        if not self.coarse:
            for i in range(s.n(16,6)):
                a=self.a+i*2.39
                r=rng.uniform(.852,.957)
                base=self.at(r,a,True)-UP*.037
                if min([abs(float(periodic(a-h))) for h in self.holes]+[1])<.21:continue
                leafgroup(s,base,R*rng.uniform(.019,.086),self.seed+50+i)
        for i,d in enumerate(self.holes):
            n=1 if s.far else 3
            for j in range(n):
                edge=d+(0,-1,1)[j]*.029
                p=self.at(1.013,edge,True)
                source=self.at(.846,edge,True)
                p[1]=source[1]=self.org[1]-.012*R+.008
                w=R*(.0321 if j==0 else .008)*(.826+.181*sin(i*21.))
                stream(s,p,edge,w,level,self.seed+3*i+j,source)
        if not self.coarse:
            offset=.377*sin(self.a)
            for j in range(s.n(22,5)):
                a=pi-.147+offset+.151*(j%7-3)+.037*cos(j*2.18)
                if j>=17:a=.72+a-.037*j
                reach=.683+.125*(j//7)+.023*sin(j)
                if reach>.93:reach=.753+.043*sin(j)
                if min([abs(float(periodic(a-h))) for h in self.holes]+[1])<.128:continue
                on=self.at(reach,a)
                waxward(s,on,a,R*(.177+.041*cos(j*.69)),self.bottom)
            if not s.far:
                for j in range(11):
                    a=pi+.096*(j-5)+.231*cos(self.a)
                    r=.775+.132*cos(j*1.721)
                    perch=self.at(r,a,True)+UP*(.291+.219*sin(11.*j))
                    lantern(s,perch,rng.uniform(.6,1.14),j*4.971+self.a)
def circle(s,name,p,c,kind):
    vertices=np.vstack((p[0,:].mean(axis=0),p[1:].reshape(-1,3)))
    st=vertices[:,[0,2]]
    paint=np.vstack((c[0,:].mean(axis=0),c[1:].reshape(-1,3)))
    count=p.shape[1]
    i=np.arange(count)
    f=np.stack((np.zeros(count,dtype=int),i+1,(i+1)%count+1),axis=-1)
    faces=np.vstack((f,triangles(quads(p.shape[0]-1,count,True))[:,::-1]+1))
    return addmesh(name,vertices,faces,paint,kind,s.group,st=st,n=np.tile(UP,(len(vertices),1)))

def stretch(s):
    # At the low bend the observer crosses the upper storm of thorns, with a
    # small crescent water shelf behind and a pair of older stems a level below.
    s.group='01 North spine'
    R=11.2
    org=v(2.4,10.53,13.6)
    root=ascent(s,org,R,47.6,17,47)
    crown=Basin(s,org,9.12,47,[2.81,4.46])
    crown.body();crown.growth(42.)
    s.group='02 Kenzan'
    rng=np.random.default_rng(48)
    for i in range(31):
        a=pi+.21*(i-15)+.817*sin(i*2.3)
        h=-5.34-.571*i
        base=root(h)+arm(a)*1.55
        length=rng.uniform(2.06,4.71)*(.68+(.49 if i%3==0 else 0.))
        thorns(s,base,a,length,i,lift=.23+rng.uniform(.15,.84),
                lean=rng.uniform(-.42,.32),sharp=.174+rng.uniform(.02,.12))
        if not s.far and i%2==0:
            thorns(s,base+.33*side(a)-UP*.41,a+.337,length*.44,i,sharp=.311)
        if i%5==0:
            leafgroup(s,base+arm(a)*.65,length*.255,18+i)
    # A crossing of lignified stems is also a nursery for young bracts.
    s.group='03 Arch of spines'
    stem=spline([(-13.4,-23.3,14.7,1.93),(-10.9,-9.0,11.7,1.82),(-7.8,-2.9,8.2,1.48),
               (-5.4,-1.7,6.2,1.27),(-2.42,-1.13,5.33,1.01),(.3,-1.91,5.71,.962),
               (3.9,-4.2,6.35,.697),(5.4,-5.1,8.2,.648),(4.9,-5.7,12.8,.32)],s.n(5,2))
    column(s,'Old bridge',stem[:,:3],stem[:,3],n=s.n(22,10),bias=BACK,rough=.117,twist=4.261)
    for j in range(s.n(5,3)):
        t=np.linspace(.0,1.,len(stem))
        angle=j*1.258+11.39*t+16*.033
        arm2=point(np.sin(angle)*.27,np.sin(angle),np.cos(angle))
        p=stem[:,:3]+stem[:,3:4]*.831*arm2
        column(s,'Liana',p,.229*stem[:,3],n=s.n(8,4),rough=.064,bias=UP)
    for i in range(32):
        t=.321+.486*(i+.46)/32
        a=pi+rng.uniform(-.542,.57)
        x,y,z,r=joinpoint(stem,t)
        origin=v(x,y,z)+r*(.371*arm(a)+UP*.572)
        L=r*rng.uniform(.893,1.964)
        if i%3==0:L*=1.67
        if i%4==0:a+=pi
        thorns(s,origin,a,L,17+i,lift=.731+.777*sin(i*.338)**2,
                lean=rng.uniform(-.591,.591),sharp=rng.uniform(.201,.299))
        if i%3!=0:
            on=v(x,y,z)+r*(.917*UP+.151*FRONT)
            leafgroup(s,on,.288+rng.uniform(.022,.344),377+i)
        if i%3==0 and not s.far:
            waxward(s,v(x,y,z)-UP*(.812*r)+FRONT*r*.445,i*.852,1.14)
        if i%4==1 and not s.far:
            lantern(s,origin+FRONT*.134+UP*(.741+.916*cos(i)**2),.819+.13*sin(i),.83*i)
    for i in range(2):
        s.group='04 Twin sentinels'
        x=(-8.92,8.37)[i]
        stem=ascent(s,v(x,6.47+.39*i,15.7+i*3),6.14,37.2,18,951+43*i,True)
        cap=Basin(s,v(x,6.47+.39*i,15.7+i*3),5.971,951+43*i,[2.57+i*.697],True,True)
        cap.body();cap.growth(34.)
        for j in range(13):
            a=.358+2.399*j
            thorns(s,stem(-2.5-j*.81)+arm(a)*.741,a,2.81+sin(j*.341),i+j)
def gallery(s):
    # The descending silhouettes are shared by the two levels of detail.
    rows=[
        ('01 High cup', 1.,13.15,21.,10.242,91.,18,[1.96,3.56,3.69,4.636]),
        ('02 Left hand',-13.84,3.18,16.01,8.253,77.,26,[2.49,3.224,5.03]),
        ('03 Water garden',4.65,-3.5,12.21,7.26,73.,33,[1.26,2.817,3.148,4.976]),
        ('04 High east',17.32,19.438,27.62,10.437,92.,45,[2.607,3.72,5.033]),
        ('05 Rising',-18.7,18.63,34.61,8.323,98.,65,[2.311,3.441]),
        ('06 Hollow',-6.29,4.11,36.613,6.022,83.,75,[3.63]),
        ('07 Further',5.87,4.339,41.92,7.39,83.,84,[2.46,3.807]),
        ('08 East lip',18.71,-7.73,13.59,6.56,71.,35,[3.197])]
    for i,(label,x,y,z,R,level,phase,channels) in enumerate(rows):
        s.group=label
        center=v(x,y,z)
        coarse=i>2
        ascent(s,center,R,level,6 if coarse else 13,phase,coarse)
        cup=Basin(s,center,R,phase,channels,True,coarse)
        cup.body();cup.growth(level)
    s.group='09 New shoots'
    for start,tip,R,phase in [
        ((1.31,-5.03,21.13),(-2.48,3.152,17.51),3.281,75),
        ((1.31,-4.71,20.61),(5.7,5.213,19.75),2.773,22),
        ((-14.1,-13.81,15.79),(-9.73,-4.82,15.53),3.117,52),
        ((-14.73,-21.3,15.97),(-6.69,-7.61,10.75),4.612,32)]:
        a,b=np.array(start),np.array(tip)
        choice=arm(.396*phase)
        support=spline([a,mix(a,b,.493)-UP*1.476+.44*choice,
                        b-UP*R*.794+.52*choice,b-UP*R*.163],s.n(4,2))
        column(s,'Branching shoot',support,R*np.linspace(.195,.127,len(support)),n=s.n(12,5),bias=RIGHT)
        basin=Basin(s,b,R,phase,[],False,True)
        basin.body()
        for i in range(s.n(6,3)):
            blimp(s,basin.at(.836,2.39*i,True),R*.157,2.39*i)
