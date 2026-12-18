"""Hair is drawn as a silhouette, wide locks, and occasional split tips.
Riko's weight draws both gathers toward the back. Reg has a loose forelock
under the lens and a broken flame-shaped nape.
"""
from Form import *
from Atelier import layer, bind
FRINGE='06  Fringe'
BACK='07  Crown & nape'
TAIL='08  Ribbons & falls'
HAT='09  Survey helmet'
TRIM='10  Trimmings'
GLASS='11  Optical'
R0='dfcc70';R1='f5e78e';R2='eedf80';R3='faefa1'
G0='392824';G1='503a2e';G2='473128';G3='573f31'
# Trace the starting tangent across the crown. Tuck the start of a
# broad lock under the neighbouring one, leaving only a shallow ridge.
rootNet=None
def comb(knots,name,group):
    if group==TAIL:return knots,None
    pts=rootNet
    m,n=pts.shape[:2]
    short=name.startswith(('Fine','Parted')) or knots[0][3]<8.12
    back=group==BACK
    second=name.startswith(('Gather','Nape • flyaway'))
    if short:
        # Short wisps have their own buried start underneath a main lock.
        q=np.array(knots[0])
        q[:3]-=unit(q[:3]-[0,-36,-10])*(11 if name.startswith('Fine') else 10.4)
        q[3:5]*=.075
        return [q.tolist(),*knots[1:]],None
    yjoin=(-9. if second else -25.) if back else -78.
    if name.startswith(('Temple','Parting')):yjoin=-56.
    hit=next((j for j,row in enumerate(knots) if row[1]>=yjoin),len(knots)-1)
    hit=min(hit,len(knots)-2)
    item=np.array(knots[hit])
    targetY=item[1]-min(27.,.76*(item[1]-knots[max(0,hit-1)][1]))
    a=atan2(item[0],(item[2]+9.)*.875)
    prev=knots[max(0,hit-1)]
    a0=atan2(prev[0],(prev[2]+9.)*.875)
    da=np.clip(atan2(sin(a0-a),cos(a0-a)),-.264,.264)
    flow=a+da*.634
    def sample(w,th):
        r=(m-1)*w;c=th*n/(2*pi)
        i=min(m-2,int(r));j=int(floor(c))
        sec=mix(pts[i],pts[i+1],r-i)
        return mix(sec[j%n],sec[(j+1)%n],c-j)
    heights=pts[:,int(round(flow*n/(2*pi)))%n,1]
    end=np.interp(targetY,heights,np.linspace(0.,1.,m))
    bend=.13*sin(4*a+.18)+.118*sin(3*a+.59)+.173
    phase=sin(item[0]*2.456+item[2]*.11+item[1]*.573)
    high=(.38+.19*phase) if second else (.062+.045*phase)
    start=min(high,end*.71)
    count=int(np.clip(round((end-start)*7.7),2,8))
    align=.18 if back else .46
    w0=(item[3]*(1-align)+prev[3]*align)
    d0=min(item[4],w0*.445)
    head=[]
    for t in np.linspace(0,1,count+1):
        u=start+(end-start)*t
        th=flow+(1-t)*da*1.24+bend*(1.-t**1.62)-.096*sin(pi*t)
        p=sample(u,th)
        normal=unit(p-[0,-35.,-12.])
        visible=soft(.0,.63,t)
        # Width scales with distance to the part. The width-to-height
        # ratio keeps the triangular lobes swept along the skull.
        width=w0*min(1.,np.hypot(p[0]+5.,p[2]+4.)/86.)*(.16+.87*soft(.0,.46,t))
        depth=width*(.093+.076*visible)+.348*d0*t*t
        lift=(-3.75 if not second else -6.22)*(1.-soft(0.,.42,t))
        h=(.887+.84*phase)*(t+.2)-.3
        if second:h-=3.1*(1.-.45*t)
        p=p+normal*(lift+h)
        head.append([*p,width,depth,0])
    return head+knots[hit:],len(head)-1
def hair(name,knots,c,guide=(0,0,1),group=FRINGE,pen=.436,seg=14,k=5):
    guide=unit(guide)
    knots=[list(a)+([0.] if len(a)==5 else []) for a in knots]
    knots,high=comb(knots,name,group)
    if high is not None:k=min(k,4)
    path=spline(knots,k)
    # Fair long splines over the crown. Keep temple tips and taper angles.
    if high is not None:
        t=np.arange(len(path))[:,None]
        fade=soft(len(path)-3.,len(path)*.57,t)
        for _ in range(6):
            path[1:-1]+=fade[1:-1]*(path[2:]+path[:-2]-2*path[1:-1])*.35
    tangent=norm(np.gradient(path[:,:3],axis=0))
    joint=high*k if high is not None else 0
    u,v=axes(tangent[joint:],guide)
    if joint:
        v1=norm(path[:joint+1,:3]-[0,-35,-12])
        origins=norm(np.cross(tangent[:joint+1],v1))
        # Parallel transport the orientation of the final crown section.
        ii,jj=axes(tangent[joint:],norm(np.cross(origins[-1],tangent[joint])))
        u=np.concatenate([origins[:-1],ii[:,0]])
        v=np.concatenate([np.cross(origins[:-1],tangent[:joint]),jj[:,0]])
        u=u[:,None,:];v=v[:,None,:]
    w,d,b=path[:,3:4],path[:,4:5],path[:,5:6,None]
    u,v=u*np.cos(b)-v*np.sin(b),v*np.cos(b)+u*np.sin(b)
    w=np.maximum(w,.035);d=np.maximum(d,.028)
    t=np.linspace(0,1,len(path))[:,None]
    a=np.arange(seg)[None,:]*2*pi/seg
    a=a-.113+.18*t+.12*np.sin(t*4.92)
    # Gently convex front and a tucked, flattened underside.
    X=w*np.sin(a)
    crest=np.exp(-((np.sin(a)-.142-.184*np.cos(4.*t))/.43)**2)
    Z=d*np.cos(a)*(1.-.053*np.sin(3*a))*(1.-.265*soft(.16,-.49,np.cos(a)))*(.962+.093*crest)
    pos=path[:,None,:3]+X[...,None]*u+Z[...,None]*v
    shade=(.848+.146*soft(-.24,1.,np.cos(a)))*(.873+.13*soft(.042,.42,t))+.017*np.sin(a*4+2*t)
    shade+=.032*crest-.055*np.exp(-((np.sin(a)-.51-.128*np.cos(4*t))/.21)**2)
    paint=color(c,shade)
    if joint:
        ground=col('e0cc6f' if col(c)[0]>160 else '402c24')
        paint=mix(ground,paint,soft(0.,.91,np.arange(len(pos))[:,None,None]/joint))
    uv=np.stack([.5+.5*np.sin(a),t+np.zeros_like(a)],-1)
    o=grid(name,pos,paint,45 if col(c)[0]>160 else 46,pen,group,loop=True,uv=uv)
    return o
def crown(H):
    g=H.g
    global rootNet
    n=128;M=41
    a=np.arange(n)[None,:]*2*pi/n
    t=np.linspace(0,1,M)[:,None]
    front=np.cos(a);A=np.abs(np.arctan2(np.sin(a),front))
    # Side hairline is cut away at the helix. The rear wraps under the skull.
    ends=((-98 if not g else -84)+52*soft(.24,1.19,A)+(32. if g else 43.)*soft(.835,1.491,A)
        +54*soft(1.498,2.336,A)+6.49*np.cos(5*a)*soft(1.95,3,A))
    ends+=5.4*np.sin(a*4)*soft(.04,.59,front)
    phi=t*(pi*.5)
    y=H.table[0,0]+(ends-H.table[0,0])*(1.-np.cos(phi))
    w,c,f,b,e=H.sections(y)
    add=8.86+3.4*soft(.4,-.61,front)
    if not g:add+=5.4*soft(-.68,-.98,front)
    add=add*soft(0.,.172,t)
    x=(w+add)*np.sin(a)
    z=c+front*np.where(front>=0,(f-c)*(1.+e*np.sin(a)**2)+add,(c-b)+add)
    y=y-9.05*(1.-t)**1.84
    def pos(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
    p=pos(x,y,z)
    twist=a+.213*(1.-t)**1.5+.113*np.sin(3*a-.422)*t
    combed=(.5+.5*np.sin(twist*19.-.97*np.sin(twist*6.+t*1.26)))**.5
    bands=.34*np.cos(7*twist+1.43)+.5*np.sin(15*twist-.95)+1.05*combed
    lean=soft(1.,.32,t)*(1.-t)
    p[:,:,0]-=5.7*lean
    p[:,:,2]+=8.42*lean
    p+=norm(p-[0,-17,-9])*(bands*soft(0.,.38,t))[...,None]
    rootNet=p.copy()
    p=np.concatenate([p,pos(w[-1]*np.sin(a)*.925,ends+1.47,z[-1]*.86),
                       pos(w[-1]*np.sin(a)*.702,ends-8,z[-1]*.62)])
    sh=col("402c24" if g else "e1cd71")
    C=(.955+.047*combed+.017*np.sin(twist*6+2.)+.018*np.sin(twist*23-t*1.34))[:,:,None]*sh
    grid('Parting • crown wrap',p,np.concatenate([C,C[-2:]*.843]),46 if g else 45,.312,BACK,loop=True)
    # The front and back crown layers meet below the hat, so the head is
    # also readable uncovered. Arc on the crown, very fine front incisions.
    for j in range(25):
        a=2*pi*(j-.3)/25
        if cos(a)>.44:continue
        u=abs(sin(a));z=cos(a);x=sin(a)
        ray=np.array([x,0,z])
        if g:
            if cos(a)>-.14:continue
            length=62.2+13*sin(5.7*j)+7.3*cos(2.67*j)
            pts=[
              (x*86,-108,-10+96*z,16,5),
              (x*106,-62,-11+123*z,20,8),
              (x*108,-20,-7+131*z,21.58,11),
              (x*104+4*sin(j),13,-3+122*z,18.39,9.34),
              (x*95+5*sin(j),35,-6+104*z,12.8,7.4),
              (x*84+4*sin(j),length*.81+4.,-6+93*z,6.47,4.8),
              (x*78-6*cos(j),length+6.6,-6+86*z,.06,.05)]
            hair('Nape • first cut',pts,[G0,G1,G2,G2][j%4],ray,BACK,.557,14,4)
        else:
            if z>-.16:continue
            s=1 if x>0 else -1
            pos=(67+12*x*s)*s
            coords=[(x*72,-124,-14+76*z,13,4),(x*102,-65,-14+123*z,16.85,6.4),(x*104,-22,-10+134*z,20.7,7.7),
                    (x*96+5*s,16,-8+122*z,19.86,10.4),(x*71+30*s,44,-24+91*z,16.51,9.2),(pos,67,-83,10.78,7.57),
                    (75*s,81,-80,.2,.2)]
            hair('Sleek • behind the ear',coords,[R2,R1,R0,R2][j%4],ray,BACK,.273,14,4)
    if g:
        for j in range(12):
            a=1.932+j*.2185;x,z=sin(a),cos(a)
            h=61+12*sin(4*j)+(-8. if j in (0,11) else 0.)
            tx=3*sin(j+.31);tz=7*cos(j*8)
            pts=[(x*97,-83,-6+121*z,10,3),
                 (x*105,-31,-13+133*z,15,6.8),
                 (x*109+tx,3.,-6+133*z,13.7,6.1),
                 (x*105+tx,26,-4+124*z,11.6,5.5),
                 (x*95+tx,45,-2+113*z+tz*.36,6.4,4.1),
                 (x*87+tx,h,-2+102*z+tz,.06,.05)]
            hair('Nape • flyaway',pts,[G2,G3,G1][j%3],[x,0,z],BACK,.439,12,4)
def reg_fringe():
    # Under the lens the left curtain flicks out. The forehead triangle
    # above the visible brow is kept clear of both central spikes.
    for c,pts in [
      (G2,[(-44,-123,58,17,5),(-69,-91,78,25,10),(-83,-60,72,21,11),(-95,-31,59,14,8),(-107,1,35,.08,.06)]),
      (G1,[(-33,-114,72,11,5),(-57,-86,96,17,9),(-72,-54,99,15,9),(-78,-27,89,10,7),(-88,2,77,.06,.04)]),
      (G2,[(24,-124,55,20,8),(55,-89,83,21,11),(71,-58,90,17,11),(78,-38,88,13,7),(76,-19,84,.06,.03)]),
      (G1,[(51,-117,53,12,6),(73,-90,76,23,10),(85,-52,77,19,10),(94,-26,53,16,6),(108,2,39,.18,.06)]),
      (G1,[(-22,-128,65,13,5),(-31,-90,103,21,10),(-28,-53,112,17,11),(-30,-31,111,11,8),(-22,-6,112,.06,.04)]),
      (G2,[(17,-136,50,13,8),(27,-102,93,20,11),(28,-69,112,15,10),(27,-42,117,11,7),(16,-13,114,.1,.06)]),
      (G3,[(-8,-121,77,9,4),(-11,-92,106,22,10),(-12,-59,118,21,12),(-6,-30,121,15,10),(-1,-9,119,8.3,6.3),(1,10.4,115,.048,.05)]),
      (G1,[(12,-121,74,14,6),(13,-93,108,18,9),(16,-62,121,15.3,8),(14,-36,123,10,6),(9.8,-12,121,.1,.06)]),
      (G2,[(-19,-95,108,8,5),(-16,-54,119.8,8.95,4.8),(-18,-28,122.2,7.1,3.18),(-13,-1,119,.08,.05)])]:
        hair('Fringe • burnished',pts,c,guide=(pts[2][0]*.008,0,1),pen=.538)
    for s in [-1,1]:
        for c,ls in [
          (G2,[(82,-96,45,16,7),(100,-64,45,21,10),(108,-37,35,17,10),(112,-9,22,7.5,6),(107,5,17,.1,.07)]),
          (G1,[(70,-105,55,15,6),(88,-72,66,19,11),(98,-36,61,17.3,10),(100,-7,51,10.3,7.5),(95,15,47,4.8,5),(89,24.,44,.06,.05)]),
          (G3,[(67,-88,82,9,4),(78,-63,92,12,5.6),(85,-39,85,11.,6.4),(88,-12,73,9,6),(82,13.7,66,.06,.04)]),
          (G1,[(97,-85,0,11,5),(108,-49,4,16,8),(113,-27,-1,16,9),(108,-10,-19,10,8),(101,7,-32,.04,.05)]),
          (G2,[(98,-55,-21,10,5),(109,-21,-37,19,7),(110,15,-44,12,8),(102,39,-53,9,7),(99,59.,-58,.05,.04)])]:
            hair('Temple • layered',[(s*x,y+2*sin(s*x),z,w,d) for x,y,z,w,d in ls],c,[s,0,.448 if ls[2][2]>0 else -.2],pen=.502)
        # Short return behind the pinna. Keep it clear of the outer fold
        # and follow the ramus toward the nape instead of exposing a bulb.
        hair('Nape • flyaway under ear',[(s*96,-56,-27,11,4),
          (s*101,-19,-26,15.15,8.31),(s*100,6,-27,12.86,6.86),
          (s*93,28,-24,9.73,5.93),(s*88,41,-26,6.28,3.95),
          (s*86,50+s*2,-32,.07,.08)],G2,[s,0,-.22],BACK,.434,12,5)
    # Two subordinate slivers pick up lamp light on rotation.
    hair('Parted • wisp',[(3,-83,116,1.3,1),(-2,-49,131,2.5,1.83),(-3,-27,130,2.,1.3),(-4,1,120,.04,.03)],G3,pen=.15,seg=9)
    hair('Parted • wisp',[(-73,-66,87,4.4,2.5),(-76,-44,101,4.5,2),(-68,-29,103,2,1.3),(-64,-25,102,.04,.03)],G1,[-.5,0,1],pen=.24,seg=9)
def riko_fringe():
    # Parting over the lamp side. A clean wedge of forehead and one thin
    # centre wisp. Curvature and tip direction differ between the curtains.
    cuts=[
    (R0,[(-8,-147,15,13,6),(-37,-109,72,29,16),(-67,-72,85,20,10),(-84,-43,72,17,9),(-87,-13,67,6,4),(-94,-3,60,.05,.08)]),
    (R2,[(-7,-139,46,12,5),(-25,-102,91,20,13),(-40,-71,103,19,9),(-60,-52,104,10,7),(-71,-32,95,.08,.09)]),
    (R1,[(-9,-136,56,11,6),(-17,-107,94,18,10),(-22,-81,112,15,10),(-29,-58,117,11.24,7),(-44,-46,112,4.6,4.5),(-55,-28,104,.065,.04)]),
    (R2,[(-14,-120,82,14,9),(-41,-87,100,17,9),(-62,-62,101,16,8),(-73,-40,93,10,6),(-78,-20,85,.064,.044)]),
    (R1,[(-9,-144,34,10.,6),(22,-114,79,24,14),(56,-83,86,22,14),(80,-54,72,20,11),(92,-34,61,9,6),(95,-13,52,.075,.054)]),
    (R2,[(0,-135,56,18,5),(22,-95,101,22,12),(44,-66,105,14,8),(59,-45,105,7.55,5.82),(67,-25,99,.03,.04)]),
    (R1,[(-2,-128,68,14,9),(20,-100,99,17,13),(29,-75,115,14.5,11.8),(42,-57,117,8.35,6.47),(48,-36.,109,3.94,3.),(52,-25.,104.4,.074,.06)]),
    (R3,[(9,-135,57,8,4),(36,-101,96,19,10),(56,-76,104,14.18,8.29),(72,-56,97,11.58,7.21),(84,-37,86,6.2,4.7),(89,-24,73,.05,.04)]),
    (R1,[(-7,-139,56,4,2),(-5,-114,94,9,6),(2,-92,109,10,8),(9,-76,115,6.16,5),(11,-55,115,3,2.2),(16,-31.,108,.045,.05)]),
    (R3,[(-9,-132,64,8,4),(-11,-99,110,6,4),(-16,-72,122,5.24,3.24),(-19,-46,118,2.8,1.95),(-24,-28,109,.05,.04)]),
    (R3,[(-7,-128,83,7,6),(-34,-88,113,6,4.3),(-44,-66,114,3.34,3),(-61,-37,101,.05,.03)]),
    (R2,[(9,-108,98,5.32,3),(20,-85,114,5,3.7),(25,-63,121,4.07,3),(28,-49,117,1.54,1.32),(35,-38,109,.03,.04)])]
    # Fine strokes cross the larger locks without following the brow.
    for sw,kn in [
       (R3, [(-16,-100,101,3.8,2.1),(-19,-72,120,3.6,2.2),(-24,-54,121,2.57,1.45),(-35,-41,116,1.4,1.05),(-38,-32,110,.055,.046)]),
       (R0, [(16,-97,97,3.,2.1),(30,-73,117,2.8,1.72),(42,-58,121,2.27,1.71),(45,-43,115,1.05,.72),(51,-33,110,.05,.05)]),
       (R2, [(-32,-84,97,3.4,2.13),(-57,-60,107,2.9,2.),(-69,-47,102,2.08,1.45),(-81,-35,91,1.35,.86),(-84,-23,85,.052,.05)])]:
        hair('Fine • split forelock',kn,sw,[kn[2][0]*.006,0.,1.],pen=.192,seg=9,k=4)
    for c,pts in cuts:
        hair('Fringe • flax',pts,c,guide=(pts[2][0]*.007,0,1),pen=.387)
    for s in [1,-1]:
        for c,ls in [
          (R2,[(78,-107,43,13,6),(102,-68,45,21,10),(109,-43,32,21,10),(108,-17,19,11.3,9.3),(105,-8.36,18.6,.05,.04)]),
          (R1,[(69,-110,50,14,6),(90,-78,64,19,11),(99,-43,53,18,10),(104,-17,42,11.72,7.8),(107,8.9,43,5.67,4.1),(104,18.4,43,.045,.05)]),
          (R2,[(58,-104,64,17,6),(74,-75,89,18.,9),(85,-51,84,15,9),(91,-25.,75,8.,6.56),(94,0.,66,.054,.076)]),
          (R3,[(83,-92,74,6.8,6),(92,-70,84,6.1,5.7),(100,-44,73,5.3,3.72),(99,-19,61,.08,.04)]),
          (R0,[(94,-88,-16,12,6),(105,-61,-13,17,9),(106,-31,-19,17,8),(106,-9,-19,10,8),(99,12,-33,.05,.03)])]:
            hair('Parting • at hinge',[(s*x,y+2.38*sin(s*x),z,w,d) for x,y,z,w,d in ls],c,[s,0,.78 if ls[2][2]>0 else -.17],pen=.375)
        if s>0:
            p=[(47,-91,83,1.7,1.1),(65,-66,99.3,4.5,2.28),(78,-48,94,3.63,2.05),
               (93,-33,84.3,1.9,1.23),(102,-25.4,69.2,.041,.052)]
            hair('Fine • out flick',p,R3,[.89,0,1],pen=.223,seg=10)
def tails():
    for s in [1,-1]:
        for a in range(2):
            part=[
             [(91,-52,-51,13,7),(104,-8,-48,17,7.5),(103,20,-58,17,9.1),(94,41,-70,16.2,11.4),(82,62,-80,12.4,10.2),(76.,79,-78,8,10)],
             [(55,-33,-100,13,7),(61,4,-110,19,10),(68,36,-91,19,13.67),(74,61,-85,17.2,11.3),(75.,83,-79,10,11)]][a]
            hair('Gather • swept over ear',[(s*x,y,z,w,d) for x,y,z,w,d in part],R2,(s,0,-.67),BACK,.228)
        j0=len(data)
        seg=[(76.,69.,-80.,13,15),(75.,82.,-80.,14,15),(79.,105.,-87.,20,16),(92.,141.,-99.,25,17),
           (117,196,-118,27,15.5),(142.,263.,-132.,24,12.6),(151.,316.,-136,19.8,11.5),
           (146.,360.,-131.,14.6,9.31),(128.,408.,-110.,5.,3.3),(119.,424.,-106.,.05,.03)]
        for j in [0,1,2,3,4]:
            path=[]
            for i,(x,y,z,w,b) in enumerate(seg):
                end=soft(4,9,i)
                power=soft(1,5,i)
                waviness=sin(i*.873+j+.73*s)
                offsetx=(j-2)*(.14*w+5.7*power)+end*waviness*7
                offsetz=([-.72,.88,-.13,.69,-.52][j]-.05)*b
                u=(.61 if j==2 else .4 if j in (1,3) else .27)
                e=(.977 if j==2 else .423)
                if i==0 or i==1:offsetz*=.49
                if i>0 and i<9:x+=power*(7*sin(i*.737+.5*s)-1.452*s)
                path.append((s*(x+offsetx),y+end*([3,-17,10,-7,-31][j]+s*7.31),z+offsetz+(s*8+5.23*waviness)*power,
                        w*u,b*e,.34*s*(i/9-.38)))
            hair('Silk • long fall',path,[R0,R1,R2,R3,R2][j],[0,0,1],TAIL,.32,14,4)
        layer(j0,24 if s<0 else 30)
        for j in range(3):
            y=68.+j*6.4
            o=loft('Woven tie',[(y,16.,-79,15.5,76*s),(y+1.3,19.6,-79.,17.82,75.8*s),(y+4.6,19.91,-79,18.5,75.37*s),(y+6.84,17.5,-79,16.,75.68*s)],['623520','8a4b2c','63341c'][j],5,.56,TAIL,seg=28,k=3)
def make(H):
    j=len(data)
    crown(H)
    if H.g:reg_fringe()
    else:
        riko_fringe()
        tails()
    if '--hat' in sys.argv:
        import Helm
        Helm.make(H)
    layer(j,4)
