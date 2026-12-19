"""Satellite cups between the outer bracts of the central grove and the trail.
The host stem supports the whole plant. Keep every flat rim out of the walking
envelope. Large areas remain free of close cups for long glimpses down shaft."""
from Highlands import *
from math import atan2

path=Path(__file__).resolve().parent
state=np.fromfile(path/'InnerShore.bin',dtype=np.dtype([('h','<f4'),('r','<f4'),('edge','<f4'),('area','<i4')]))
assert len(state)>1 and (len(state)-1)%2048==0
phi=np.arange(len(state))*pi/1024.
shore=point(state['edge']*np.cos(phi),state['h'],state['edge']*np.sin(phi))
winding=pi/512
restricted=((570,21,27),(774,39,47),(976,23,28),(2720,17,15),(6432,31,22))

class Shore:
    def __init__(self):
        pad=np.full(len(state),12.)
        for station,radius,extra in restricted:
            known=np.arange(len(state))*.5
            pad=np.maximum(pad,extra*soft(radius+11,radius,np.abs(known-station))+3)
        self.vines=[]
        for at,w,h0,h1,length in [(570,8.83,-29.1,5.8,15.),(774,29.3,-80.6,21.,50.2),(976,16.2,-38.,13.1,25.)]:
            n=wide(at*winding)
            self.vines.append((n,spun(n),state[at*2]['r'],state[at*2]['h'],w,h0,h1,length))
        self.spans={}
        for level in range(-15,22):
            select=(state['h']>=100*level-59)&(state['h']<=100*level+158)
            self.spans[level]=(shore[select],pad[select],state['edge'][select])
    def free(self,p,r):
        # Roots from the previous revolution can hang well below their
        # road. Reserve the full local bounding box, including drip tips.
        for n,b,d,y,w,h0,h1,length in self.vines:
            if h0-r<p[1]-y<h1+r and abs(np.dot(p,b))<w+r and -r<d-np.dot(p,n)<length+r:
                return False
        points,pad,radius=self.spans[int(p[1]//100)]
        q=points-p
        mask=(np.abs(q[:,1])<43)&(np.abs(q[:,0])<r+55)&(np.abs(q[:,2])<r+55)
        if not mask.any():return True
        q=q[mask]
        dx2=q[:,0]**2+q[:,2]**2
        return bool((dx2>(pad[mask]+r)**2).all() and (radius[mask]>radial2(p)-.3).all())

class Fork(Lineage):
    def __init__(self,no,c,host,landing,phase):
        self.gene=no
        self.root=c
        self.p=flat(c.p)
        self.start=float(c.seam[1]);self.stop=landing
        self.host=host
        self.bias=phase
        self.ecc=.936+.112*sin(phase*8.1)
        self.interval=.061+.037*cos(phase*.33)**2
        self.w=c.tipRadius*(1.02+.211*sin(phase))
        self.tail=flat(host.spine(self.stop))
        self.sons=[]
        self.base=flat(c.seam)
        self.lean=spun(self.base-self.tail)*sin(phase)*.173
        self.ascend=.21+.165*sin(phase*6.)**2
    def spine(self,y):
        y=np.asarray(y,float)
        t=range01((self.start-y)/(self.start-self.stop))
        phase=self.bias
        q=soft(self.ascend,1.027,t)[...,None]
        point0=mix(self.base,self.tail,q)+drop(y)
        bend=self.lean*np.sin(q*pi)
        noise=point(2.4*np.cos(.065*y+phase)+.63*np.sin(.176*y),
                    0.,1.55*np.sin(.107*y+phase)+.62*np.cos(.139*y))
        return point0+bend+noise*np.sin(pi*t)[...,None]
    def strength(self,y):
        y=np.asarray(y,float)
        t=range01((self.start-y)/(self.start-self.stop))
        R=self.w*(1.+.142*np.sin(.117*y+self.bias)+.091*np.cos(y*.053))
        R=mix(self.root.tipRadius,R,soft(0.,.087,t))
        return mix(R,self.host.strength(self.stop)*.47,soft(.765,1.,t))
    def feet(self,s,sections,first,hue0):
        # This is a satellite of a larger, vertically continuous plant.
        # The final rings end inside the host, no orphan roots below them.
        pass

class Occlusion:
    def __init__(self,crowns):
        self.eyes=[]
        self.spines=[]
        self.bank=Shore()
        self.reasons={}
        for c in crowns:
            self.note(c)
        self.update()
    def note(self,c):
        self.eyes.append([*c.p,c.r*1.10+.71])
        k=c.layer
        h=np.linspace(c.p[1],c.seam[1],15)
        loc=c.anchor(h)
        w=k.taper((h-c.p[1])/(k.scale*c.scale[1]))*k.scale*max(c.scale[0],c.scale[2])*1.21
        self.spines.append(np.column_stack((loc,w)))
        if getattr(c,'path',None) is not None:
            p,r=c.path
            self.spines.append(np.column_stack((p,r*1.37)))
    def update(self):
        self.p=np.array(self.eyes)
        self.s=np.vstack(self.spines)
    def vertical(self,y):
        return (self.p[:,1]>y-12)&(self.p[:,1]<y+12)
    def free(self,c,direct=None):
        def reject(reason):
            self.reasons[reason]=self.reasons.get(reason,0)+1
            return False
        p=c.p
        if radial2(p)<94.33 or not self.bank.free(p,c.r*1.154+1.02):return reject('road')
        disks=self.p[self.vertical(p[1])]
        if len(disks):
            d=np.linalg.norm(disks[:,[0,2]]-p[[0,2]],axis=-1)
            if np.any(d<c.r*1.088+disks[:,3]+.629):return reject('overlap')
        pillars=self.s[np.abs(self.s[:,1]-p[1])<5.71]
        if len(pillars):
            d=np.linalg.norm(pillars[:,[0,2]]-p[[0,2]],axis=-1)
            if np.any(d<c.r*1.136+pillars[:,3]+.747):return reject('rim')
        # The bent satellite descends roughly 200m before merging. It cannot
        # straddle a different shelf on the next turn or enter another pond.
        if direct is None:
            take,rad=c.path;lock=take[-1,1]
        else:
            take=direct.spine(np.linspace(direct.start,direct.stop,35))
            rad=direct.strength(take[:,1]);lock=direct.stop
        hit=self.p[(self.p[:,1]<p[1]+3.)&(self.p[:,1]>lock-3.)]
        h=hit[:,1]
        tip=h>c.seam[1]
        local=c.anchor(h)
        q=c.layer
        size=q.taper((h-p[1])/(c.scale[1]*q.scale))*q.scale*max(c.scale[0],c.scale[2])
        shaft=take[::-1]
        x,z=(np.interp(h,shaft[:,1],shaft[:,k]) for k in (0,2))
        x[tip],z[tip]=local[tip,0],local[tip,2]
        r=np.interp(h,shaft[:,1],rad[::-1])*1.497+.61
        r[tip]=size[tip]*1.195+.53
        if np.any(np.hypot(x-hit[:,0],z-hit[:,2])<r+hit[:,3]):return reject('shaft')
        for off in (0,1,2,4,6,8,11,15,20,27):
            if off>=len(take):break
            x=take[off]
            if radial2(x)>96 and not self.bank.free(x,rad[off]*1.6+1.52):return reject('ledge')
        return True

# Entries are small families observed at different heights, not a row of
# markers tied to individual landmarks. Leave the cave, the lightwell and
# the main flower reveal open, clusters at both ends framing the vista.
score=[
(415,-46,2),(468,-19,4),(523,17,3),(653,-12,4),(691,22,3),
(854,-13,4),(905,35,3),(1014,-25,3),(1115,6,4),(1154,-7,3),
(1214,11,5),(1243,37,3),(1312,-17,4),(1376,14,2),(1503,-16,4),
(1590,25,3),(1711,-7,2),(1776,-12,3),(1816,42,4),(1878,-16,4),
(1916,14,4),(2028,-12,3),(2054,9,3),(2102,-7,4),(2167,23,3),
(2253,-9,5),(2356,-22,3),(2418,19,3),(2437,-14,4),(2502,11,4),
(2588,-22,3),(2619,23,4),(2655,-8,4),(2695,-15,3),(2763,8,4),
(2798,21,4),(2916,-6,4),(2963,-14,3),(3073,21,5),(3157,-13,2),
(3231,-13,4),(3259,22,3),(3421,-3,4),(3490,24,3),(3557,-15,4),
(3585,18,5),(3656,25,3),(3733,-9,4),(3852,-18,3),(4014,21,3),
(4085,-17,4),(4160,16,2),(4515,-19,2),(4577,24,4),(4625,-11,3),
(4668,6,2),(4794,-11,3),(5091,31,2),(5221,-14,4),(5259,12,3),
(5416,-14,5),(5462,21,4),(5497,10,4),(5532,29,3),(5739,-13,3),
(5762,31,5),(5845,-11,4),(5867,13,2),(5950,-19,4),(5971,19,3),
(6047,11,3),(6093,-26,4),(6144,34,2),(6281,-12,4),(6525,24,2)]

def extend(clans,crowns):
    frame=Occlusion(crowns)
    main=tuple(clans)
    stems=0
    num=0
    failed=[]
    for station,drop0,count in score:
        rng=np.random.default_rng(35603+station)
        h0=state[2*station]['h']
        for attempt in range(49):
            at=station+int(rng.uniform(-8,8)*(1+attempt*.052))
            phase=at*winding
            z=state[2*at]
            kind=0 if attempt<27 else 1
            radius=rng.uniform(8.7,14.32) if not kind else rng.uniform(4.97,8.33)
            height=rng.uniform(.728,1.43)
            gap=rng.uniform(14.3,28.7) if attempt<16 else rng.uniform(18,34)
            reach=min(rng.uniform(131.,154.),z['edge']-radius*1.202-gap)
            if reach<98.:continue
            p=wide(phase)*reach+UP*(h0+drop0+rng.uniform(-5.,5.))
            hosts=[t for t in main if t.stop<p[1]-154 and lateral(p,t.p)<107]
            if not hosts:continue
            hosts.sort(key=lambda t:lateral(p,t.p))
            host=hosts[int(rng.integers(0,min(3,len(hosts))))]
            c=Crown(len(clans),p,kind,radius,rng.uniform(-pi,pi),height,rng.uniform(-.072,.036))
            level=max(c.seam[1]-rng.uniform(117.,237.),host.stop+22)
            level=min(level,host.start-26)
            if level<c.seam[1]-310 or level>c.seam[1]-73:continue
            group=Fork(c.gene,c,host,level,rng.uniform(.0,TAU))
            if not frame.free(c,group):continue
            frame.note(c)
            y=np.linspace(group.start,group.stop,57)
            frame.spines.append(np.column_stack((group.spine(y),group.strength(y)*1.51)))
            frame.update()
            crowns.append(c);clans.append(group)
            stems+=1;num+=1
            break
        else:
            failed.append(station);continue
        outer=wide(phase)
        tangent=spun(outer)
        sign=1. if rng.random()>.5 else -1.
        for armNumber in range(count-1):
            for attempt in range(36):
                kind=int(rng.choice(3,p=[.57,.302,.128]))
                R=[rng.uniform(6.7,13.56),rng.uniform(4.5,8.47),rng.uniform(2.7,5.7)][kind]
                azimuth=rng.uniform(-1.285,1.285)
                offset=outer*sin(azimuth)+tangent*sign*((-1.)**armNumber)*cos(azimuth)
                high=rng.uniform(.495,1.013)*[1.,.71,1.][kind]
                top=-group.root.p[1]+group.start
                y=group.root.p[1]-rng.uniform(13.,max(-top*.84,16.))-armNumber*rng.uniform(14.,27.)
                length=R+rng.uniform(6.56,14.5)
                p=group.spine(y)+offset*length
                c=Crown(group.gene,p,kind,R,rng.uniform(-pi,pi),high,rng.uniform(-.043,.081))
                if lateral(p,group.spine(y))<R+group.radius(y)*1.41+1.:continue
                c.path=group.branch(c)
                if c.path[0][-1,1]<=group.stop+7. or c.path[0][-1,1]>=group.start-2.4:continue
                if not frame.free(c):continue
                group.sons.append(c)
                frame.note(c);frame.update()
                crowns.append(c);num+=1
                break
    print('Shore families',stems,'total vessels',num,'omitted',failed,'denied',frame.reasons,flush=True)
    assert num>=115 and stems>=46
