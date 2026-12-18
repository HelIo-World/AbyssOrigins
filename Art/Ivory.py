from Form import *
HA='04 • Locks';ACC='10 • Pendants'
def mottle(c,p,a,t):
    tone=.913+.087*soft(.17,.38,t)+.022*np.cos(7*a+3.7*t)+.012*np.cos(11*a+2*t)
    return color(c,tone)
def pencil(track,fat,cream='f2eeea',end=False):
    w=np.array([.1,.68,.998,.82,.34,.012])
    rows=[(*p,s*fat,max(.02,s*fat*.64)) for p,s in zip(track,w)]
    obj=sweep('Fringe • cut',rows,cream,8,.65,HA,k=4,seg=12,paint=mottle)
    if end:
        a=spline(rows,4)
        short=[]
        for i,(x,y,z,r,h) in enumerate(a[7:]):
            short.append((x-r*.82,y,z+h*.62,.034+.235*np.sin(pi*i/13.)))
        wire('Ivory border',short,'87796d',group=HA,k=1,seg=5)
    return obj
def fringe(depth):
    # Individual overlapping locks. Interior negative shapes under the crest are intentional.
    # root x, end x/y, thickness, lean, depth bias
    anchors=[
        (-96,-105,427,6.9,2.,-2),(-95,-97,416,8.8,-2.,-3),(-85,-91,421,10,1.,-4),
        (-81,-85,398,9.2,2.,-3),(-68,-78,423,9.54,-5.,-2),(-60,-66,405,9.2,-2.,-5),
        (-53,-57,418,10,3.,0),(-43,-51,409,8,-3.,-.5),(-38,-42,422,8.1,1.,-1),
        (-24,-32,426,11,3.4,1.6),(-13,-23,420,9.2,3.,-2.),(-6,-12,424,8.5,3.4,4.1),
        (8,-1,419,8.8,2.1,2.),(18,6,426,9.,1.9,-.5),(20,17,421,8,-.4,3.2),
        (30,21,424,8,4.,-2.),(38,33,426,10.75,2.,0),(46,40,417,8.5,2.,-1),
        (53,50,419,9.,1.,1.),(64,58,401,8.,-2.,-4.),(71,75,406,10.,2.,-5),
        (79,84,421,8.6,-1.,-4.),(86,93,421,10.,2.,-3.),(94,104,432,9.,-.5,-5.)
    ]
    for i,(start,x,y,w,b,off) in enumerate(anchors):
        nx=np.interp(abs(start),[0,54,99],[.0,.33,1.])
        y0=313+45*nx
        z2=depth(x,y)
        endz=max(z2+5.,57+(.12*(108-abs(x))))+off
        midz=max(depth(start,389),67.)+10.5+off
        track=[(start*.81,y0-10,99-37*nx),(start*.92,y0+16,112.-34*nx+off),
               (start,y0*.56+.44*y,midz-1.3),(mix(start,x,.4)+b,y-23.,midz+3.4),
               (mix(start,x,.78)+b*.54,y-7.,mix(endz,midz,.46)+2.7),(x,y,endz)]
        pencil(track,w,('f6f4ef','eeeae7','f2f0ed','eceae8')[i%4],i%3==0)
    # An inner hairline follows the skull, hidden behind the front blades.
    x=np.linspace(-100.,100.,57)[None,:];t=np.linspace(0,1,10)[:,None]
    y0=328.+(x/100.)**2*32.;y1=391.-7.1*np.cos(.064*x)+.00075*x*x
    y=mix(y0,y1,t)
    z=depth(x,y)+6.4
    grid('Hairline',np.stack((x+0*y,y,z),-1),'e3ded8',8,.28,HA)
def bob():
    lobes=loft('Under the sail',[(321,29,-24,36),(340,71,-30,71),(367,97,-35,95),
        (406,112,-42,99),(447,113,-57,83),(476,102,-58,79),(495,78,-66,60),(508,28,-57,35)],'eeeae5',8,.48,HA,seg=48,k=3)
    for j,a in enumerate(np.linspace(pi*.486,pi*1.514,23)):
        w=10.+2.1*np.cos(7.31*j)
        dy=7.*np.cos(j*2.99)+4.*np.sin(j*1.56)
        h=502.-19.*(np.cos(a)**2)+dy
        rows=[]
        for y,r,d,th,shift in [(366,86,70,.5,.03),(407,106,93,1.,-.035),(447,111,90,1.24,-.032),(h-20,107,81,1.09,-.01),(h-6,99,76,.71,.035),(h,92.,69,.01,.074)]:
            rows.append((r*np.sin(a+shift),y,-54+d*np.cos(a+shift),w*th*.72,w*th*1.45))
        sweep('Nape '+str(j+1),rows,'eee9dd',8,.49,HA,k=3,seg=10,guide=(np.cos(a),0,-np.sin(a)))
    mirror(sweep('Behind the temples',[(85,366,37,13,11),(98,402,50,17,21),(106,446,47,16,20),(97,486,40,12,16),(103,513,13,.22,.2)],'e6e1db',8,.45,HA,seg=13,k=4))
def locks():
    # The fall divides and twists slightly. A separate bright edge and two hairline joins
    # guard against the silhouette reading like a round cable.
    path=np.array([(91,371,72,6,8),(98,407,78,10,11),(102,453,81,9.9,10.4),
        (100,508,85,10.96,8.8),(111,566,101,11.6,9.3),(134,623,117,11.1,8.8),
        (161,679,126,12.44,8.68),(194,740,135,12.8,8.5),(221,792,138,10.54,7.5),
        (244,844,142,8.87,7.4),(256,885,144,7.4,6),(261,917,142,5.9,4.9)])
    for side in [-1,1]:
        a=path.copy();a[:,0]*=side
        a[:,2]+=side*np.sin(np.arange(len(a))*.62)*7.3
        a[:,0]+=np.sin(np.linspace(0,pi,len(a)))**2*4.9
        def crest(p,theta,t):
            p[:,:,2]+=(.27*np.sin(6.*theta+4.*t)+.42*np.cos(9*theta-3*t))
            return p
        sweep('Sidelock '+str(side),a,'f4f1ef',8,.73,HA,seg=22,k=4,fn=crest,paint=mottle)
        spine=spline(a,4)
        for j,(shift,amp,width,c) in enumerate([(-.64,.17,.533,'ab9f94'),(.5,.21,.351,'b1a9aa'),(.05,.244,1.07,'fbf8ef')]):
            rail=[]
            for m,(x,y,d,w,h) in enumerate(spine):
                f=m/(len(spine)-1.)
                pos=shift+amp*np.sin(f*pi*2.2+.71*j)
                r=width*(.26+.74*np.sin(f*pi)**.32)
                rail.append((x+w*pos*side,y,d+h*np.sqrt(1.-pos*pos)+.18,r))
            wire('Silk filament',rail,c,group=HA,k=1,seg=5,kind=8 if j==2 else 12)
        fly=a[2:10].copy()
        move=np.sin(np.linspace(0,pi,len(fly)))
        fly[:,0]-=side*move*14.75;fly[:,2]+=4.6*move
        fly[:,3:]*=.18
        sweep('Loose curl',fly,'e8e4e2',8,.39,HA,seg=7,k=3)
    # Two slanted, faceted open gold frames with a locking cross bar.
    boundary=[(252,911),(261,905),(278,916),(285,943),(277,967),(260,983),(242,977),(236,952),(242,924)]
    outer=np.array(boundary)
    center=np.array([260,943])
    rail=[]
    for r,z in [(.72,128),(.945,128),(1.,132.),(1.,144.),(.92,149.),(.7,149.),(.635,143.),(.635,131.),(.72,128)]:
        x=(outer-center)*[r,(1.-r)*.21+r]+center
        rail.append(np.column_stack([x,np.full(len(x),z)]))
    b=np.array(rail)
    # Flat normals by face on each segment.
    for i in range(len(b)-1):
        c=('8c641f','aa7e2c','b3882c','f4df78','dec963','fff1a2','a99232','cca449')[i]
        mirror(grid('Open ferrule '+str(i),b[i:i+2],c,10,.49,ACC,loop=True))
    for z,r,clr in [(136,6.3,'9d7521'),(144,4.2,'e0c35a')]:
        mirror(sweep('Pin • slot',[(241,961,z,r),(256,965,z+3,r),(277,968,z,r*.79)],clr,10,.54,ACC,k=2,seg=8))
    mirror(egg('Cord socket',(261.,913.7,141),(9,7,10),'c3a046',10,.54,ACC,seg=16,steps=9,power=.49))
def make(depth):
    bob();fringe(depth);locks()

