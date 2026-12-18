"""Two complete mechanical hands. All dimensions in mm.
A separate half-shell, three palm plates and an inset violet glass cabochon
seat directly against each cuff. No extension between cuff and hand.
"""
from Cut import *
from Foundry import spindle,turn,metal,detail,groove
def centres(b):
    return (np.array([b*62.,-5.,675.+b*2]),np.array([b*118.,-10.-b*5.,563.-b*2]),
            np.array([b*(153.-b*2.1),24.-b*9.3,451.-b*2.15]))
def arm(b):
    shoulder,elbow,wrist=centres(b)
    A.use('50 • Shoulder','shoulder'+str(b))
    tube('Upper arm  /  shoulder',[(41*b,-5.,683.,14.,18.,.881),(54*b,-5.,681.+2*b,20.2,23.,.94),
         (65*b,-5.3,675.+2*b,22.,25.,1.),(70*b,-5.,664.,20.6,22.,1.),
         (*((elbow-shoulder)*.247+shoulder),18.25,18.56,1.),(*((elbow-shoulder)*.331+shoulder),17.85,17.92,1.),
         (*((elbow-shoulder)*.42+shoulder),16.3,16.41,.85)],'Amber',k=24,s=2,ink=.45)
    A.use('51 • Upper arm','arm'+str(b))
    axis,u,d,v=spindle(shoulder,elbow)
    length=np.linalg.norm(shoulder-elbow)
    turn(axis,'Upper arm  /  inner sleeve',[(42.52,17.18),(44.9,18.72),(68,18.63),(98,19.26),(107,18.)],'Oxide',24,.39)
    for j in range(4):
        first=42.76+j*15.1
        r=19.93+j*.63
        rows=[(first,r-1.57,r-1.3,.76),(first+.37,r-.31,r-.2,1.09),
            (first+1.87,r,r,1.08),(first+4,r,r,1.),
            (first+12.38,r+.49,r+.49,.913),(first+13.99,r+.32,r+.32,.74),(first+14.16,r-1,r-1,.65)]
        turn(axis,'Segment  /  %s'%(j+1),rows,'Shell',26,.331,channel=55)
    turn(axis,'Elbow  /  fork base',[(102.,18.),(104.,20.15),(111.,20.36),(114.,18.)],'Lead',22,.29,channel=55)
    metal(sphere('Elbow  /  swivel',elbow,[20.86,21.35,19.86],'Slate',k=20,l=14,ink=.309))
    for s in [-1,1]:
        p=axis(length-4.6,16.45*s,0.)
        fork=tablet('Elbow  /  clevis',p-v*6.,(d,v,u*s),(11.63,16.49,4.24),9.26,'Fog',.34)
        metal(fork,55)
        detail(p+u*3.65*s,u*s,'Elbow  /  pivot',9.63,3.76,'Tungsten')
        detail(p+u*6.*s,u*s,'Elbow  /  bearing',7.67,2.37,'Silver',.23,55)
    A.use('52 • Forearm','forearm'+str(b))
    axis,u,d,v=spindle(elbow,wrist)
    end=np.linalg.norm(wrist-elbow)
    turn(axis,'Socket  /  throat',[(-3,13),(6,19),(8.7,26),(13,29),(18,27)],'Grey',28,.33)
    turn(axis,'Socket  /  rim',[(9.,25,25,.79),(10.,29.2,29.2,.991),(10.6,31.65,31.65,.97),
        (12.,32.17,32.17,1.12),(16.,32.62,32.62,.992),(17.,32.62,32.62,.932),(18.,31.,31.,.86)],'Tin',30,.347,channel=55)
    turn(axis,'Socket  /  dark seal',[(16.4,31.8),(17.6,33.52),(21.,33.62),(22.,32.)],'Oxide',28,.252)
    turn(axis,'Forearm  /  polished steel',[(19,32.1,32.1,.76),(19.9,34.5,34.5,1.38),(22.,35.27,35.27,1.04),
        (26.,36.12,36.12,1.),(54,38.37,38.37,.987),(83.,39.42,39.42,1.026),
        (end-17.,39.48,39.48,1.),(end-15.,39.02,39.02,.96),(end-14.,37.46,37.46,.77)],'Midnight',36,.551)
    # Several fine bevels with a dark groove between them. No protruding studs.
    turn(axis,'Cuff  /  stepped lining',[(end-16.7,37),(end-14,38.65),(end-2.2,37.),(end-1.4,36.),(end,33.),(end+1.3,25.51),(end+1.8,18.868)],'Oxide',28,.346)
    turn(axis,'Cuff  /  top trim',[(end-14,37.),(end-13.7,39.),(end-12.9,39.43),(end-8.89,39.53),(end-8.3,38.7),(end-8,36.)],'Tin',32,.236,channel=55)
    turn(axis,'Cuff  /  chrome',[(end-7.4,37.17),(end-6.95,39.61),(end-4.89,39.63),(end-2.8,39.25),
        (end-1.1,37.8),(end+.25,34.),(end+.54,32.85),(end+.7,32.3),(end+.73,30.)],'Shell',32,.347,channel=55)
    turn(axis,'Cuff  /  inset rim',[(end-.89,30.5),(end-.2,32.),(end+.66,32.),(end+2.17,30.),(end+2.9,26.5),(end+3.1,16.)],'Grey',28,.32)
def frame(b):
    shoulder,elbow,wrist=centres(b)
    travel=norm(wrist-elbow)
    up=norm(travel*.71+.29*np.array([-.214*b,.052,-1.]))
    a=radians(-24.+b*5.)
    normal=np.array([-b*cos(a),sin(a),0.])
    # 'width' runs to the thumb, 'normal' points out of the palm.
    width=norm(np.cross(normal,up))*-b
    if width[1]<0:width=-width
    normal=norm(normal-np.dot(normal,up)*up)
    def local(x,y,z):
        x,y,z=np.broadcast_arrays(x,y,z)
        return wrist+x[...,None]*width+y[...,None]*normal+z[...,None]*up
    return local,width,normal,up
def palm(b):
    A.use('53 • Palm','hand'+str(b))
    f,w,d,v=frame(b)
    def dome(q,a,h):pass
    # Hemisphere sliced flat where it meets the palm. The first row
    # deliberately overlaps the lower rim of the sleeve by four mm.
    a=np.arange(36)[None,:]*pi/18.
    Z,R,DEP,C,TONE=np.array([
        [-6.,19.,14.,-2.,.731],[-3.,24.51,18.,-2.27,.84],[1.9,26.47,19.68,-2.45,.886],
        [8.71,28.54,21.4,-3.16,1.],[18.72,30.4,21.75,-3.98,.972],
        [27.87,30.86,20.21,-3.1,1.033],[35.66,29.52,17.92,-2.18,1.],
        [43.,25.8,13.41,-1.51,.96],[47.8,17.2,8.41,-1.7,.86],[49.,9.54,5.,-1.86,.74]
    ]).T[:,:,None]
    q=f(R*ss(a,.976),C+DEP*cc(a,.954),Z)
    metal(grid('Hand  /  domed back',q,'Blueing',1,TONE,.425,hint=True,caps=True))
    # Outline rim and triangular root cut-outs between finger bases
    zc=23.
    a,r=np.meshgrid(np.linspace(0,2*pi,40,endpoint=False),[.01,.36,.74,.97,1.])
    def at(a,r,h):
        x=np.sin(a)*29.9*r
        z=cc(a,.87)*26.4*r
        y=19.55-6.29*r*r+h
        return f(x,y,z+zc)
    metal(grid('Palm  /  ebon recess',at(a,r,0.),'Oxide',1,1.,.16,flip=b>0,th=2.83))
    # Viewed with fingers up: an inverted T, exactly horizontal and
    # straight to the wrist. No fourth channel on the finger side.
    for i,(start,end,count) in enumerate([(pi*.5,pi,13),(pi,pi*1.5,13),(-pi*.5,pi*.5,25)]):
        s,r=np.meshgrid(np.linspace(0.,1.,count),[.285,.35,.44,.63,.82,.921,.974,.984])
        a=start+(end-start)*s+(1.-2.*s)*1.18/(28.7*r)
        q=at(a,r,2.07-.576*smooth(.91,.98,r))
        base=grid('Palm  /  plate '+str(1+i),q,'Fog',1,.915+.126*np.sin(pi*r),.215,closed=False,hint=d,th=2.04,bevel=.31)
        metal(base,55)
    center=f(0.,19.,zc)
    detail(center,d,'Cabochon  /  socket',10.,3.32,'Oxide',.247)
    detail(center+2.12*d,d,'Cabochon  /  silver bezel',9.13,1.28,'Lead',.185,55)
    detail(center+2.46*d,d,'Cabochon  /  gasket',8.18,1.28,'Violet',.12)
    a,r=np.meshgrid(np.arange(28)*pi/14.,np.linspace(.009,pi*.559,13))
    s=7.44*np.sin(r)
    q=f(s*np.sin(a),22.24+4.04*np.cos(r),zc+s*np.cos(a))
    pigment=.71+.75*smooth(1.,-.24,np.cos(a)*np.sin(r))-.33*smooth(.66,1.,np.sin(r))
    bead=grid('Cabochon  /  lavender glass',q,'Iris',1,pigment,0.,flip=b>0)
    bead['channel']=56
    for x,z,r in [(-2.87*b,2.36,1.56),(-4.31*b,.31,.49)]:
        button('Cabochon  /  glint',f(x,25.98,zc+z),norm(d*2+(x*w+z*v)/7.),r,'Ice',ink=.0)

def fingers(b):
    f,w,d,v=frame(b)
    for j,(x,y,z,spread,r,length,curl) in enumerate([
        (-21.58,4.01,40.41,-.164,5.69,34.74,1.14),
        (-8.39,4.36,45.02,-.056,6.48,43.68,1.05),
        (6.45,4.63,46.31,.065,6.61,47.35,.94),
        (20.09,4.71,42.05,.178,6.27,44.19,.71),
        (23.33,7.47,18.65,.658,7.66,38.59,.275)]):
        root=f(x,y,z)
        thumb=j==4
        path=[root]
        for i in range(3):
            a=[.02,.31,.672][i]*curl + .037*b
            direction=d*sin(a)+v*cos(a)+spread*w
            if thumb:
                direction=[.91*w+.31*d+.58*v,.55*w+.42*d+.93*v,.13*w+.48*d+v][i]
            path.append(path[-1]+norm(direction)*length*[.393,.306,.301][i])
        # Root has an open square dark socket before the first silver link.
        orient=d
        socket=norm(path[1]-path[0])
        ax,u,front,_=spindle(root,root+socket,d)
        turn(ax,'Digit  /  root slot',[(-7.21,r*.882),(-1.,r*.916),(.9,r*.935),(4.48,r*.872),(5.1,r*.697)],
             'Oxide',10,.171,channel=48,power=.564)
        for i in range(3):
            a=path[i];c=path[i+1];l=np.linalg.norm(c-a)
            axis,u,front,n=spindle(a,c,d)
            width=r*[1.,.943,.894][i]
            if i:metal(sphere('Digit  /  hinge',a,[width*.823]*3,'Tungsten',ink=.157,k=10,l=6))
            if i==0:
                link=[(3.35,width*.85),(3.72,width*.94),(4.95,width),(l*.63,width),
                    (l-.91,width*.933),(l-.54,width*.847),(l-.49,width*.678)]
            elif i==1:
                link=[(.52,width*.742),(.71,width*.957),(2.,width),(l-2.3,width*.979),(l-.72,width*.894),(l-.51,width*.79)]
            else:
                link=[(.48,width*.81),(.76,width*.961),(1.68,width),(l*.53,width*.908),
                    (l*.763,width*.786),(l*.917,width*.612),(l*.964,width*.491),(l*.987,width*.314)]
            tone='Shell' if i!=1 else 'Silver'
            turn(axis,'Digit  /  '+('thumb' if thumb else str(j+1))+' . '+str(i+1),
                link,tone,12,.238,channel=55,power=.689 if i!=2 else .805)
            if i==0:
                s=axis(.617*l,0,width*.976)
                detail(s,front,'Knuckle  /  ring',.515*width,.364,'Tungsten',.069,55)
                detail(s+front*.29,front,'Knuckle  /  bearing',.363*width,.47,'Fog',.058,55)
                if thumb or j==0 or j==3:
                    out=norm(w-n*np.dot(n,w))*(-1. if j==0 else 1.)
                    ctr=axis(l*.618,0,0)+out*width*.965
                    detail(ctr,out,'Pin  /  sink',.443*width,.551,'Tungsten',.08,55)
                    detail(ctr+out*.193,out,'Pin  /  pivot',.29*width,.58,'Shell',.072,55)
def make(side):
    arm(side)
    palm(side)
    fingers(side)
