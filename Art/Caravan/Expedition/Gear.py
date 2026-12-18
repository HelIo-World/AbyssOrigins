"""Reg's 41-joint palette for ExpeditionActor. Hinges turn about a rigid
mechanical hub. The fabric has independent edge and centre chains."""
from Cut import *
from Gauntlet import centres
from Armature import side,fromworld
def head_pose():
    anchor=Vector((0,-.005,.782))
    return (Matrix.Translation(anchor+Vector((.0032,-.0023,-.0095)))@
        Matrix.Rotation(.037,4,'Z')@Matrix.Rotation(-.036,4,'Y')@
        Matrix.Rotation(-.012,4,'X')@Matrix.Translation(-anchor))
def settled(z,p):
    w=np.asarray(p).reshape(-1,3)
    x,y,h=w.T
    # pelvis moves over left heel. Arms left and right have a slightly
    # different weight. The existing skull and face move as one rigid piece.
    a=smooth(84.,377.,h)
    upper=smooth(490.,687.,h)
    ww=a*(.043-.083*upper)
    yaw=a*(-.039+.093*upper)
    X=x+a*(12.7-8.55*upper)+yaw*y
    D=y-yaw*x+a*(.86*upper-2.)
    Z=h+x*ww-2.3*a*upper
    M=np.array(head_pose())
    if z=='head':return (cold(w)@M[:3,:3].T+M[:3,3])*[1.e3,-1.e3,1.e3]
    if z=='ring':
        Z-=y*.078-3.39
    if z.startswith(('shin','boot','knee','trouser')):
        b=1 if z[-2:]!='-1' else -1
        if z.startswith(('shin','boot')):
            X+=(b*8.73-6.93)*(1-a)
            D+=b*14.7*(1-a)
        bend=np.exp(-((h-265.)/68.)**2)
        X+=bend*(-1.33 if b>0 else -5.76)*smooth(6.,41.,abs(x))
        D+=bend*(1.8 if b>0 else 5.81)*smooth(7.,48.,abs(x))
    if z.startswith(('shoulder','arm','forearm','hand')):
        b=1 if z[-2:]!='-1' else -1
        reach=smooth(686.,561.,h)
        t=smooth(586.,450.,h)
        X=x+3.2+.054*y+b*(2.4+.31*b)*reach-1.72*t
        Z=h-.04*x-2.3+b*reach*.81
        D=y-.054*x-1.14+reach*(3.32*b+5.26)-t*3.42
    if z.startswith('tie'):
        # a short bend at the attachment, gravity below.
        t=smooth(682.,467.,h)
        X=(1.-t)*X+t*(x+4.)
        Z-=3.8*upper
    if z=='cape':
        top=smooth(660.,713.,h)
        edge=smooth(108.,168.,abs(x))
        Z+=top*(3.39-y*.078)
        D+=edge*9.17*smooth(530.,410.,h)
        X+=edge*3.67*np.sign(x)
        # The elbow axle sits above the barrel. Keep a soft clearance at
        # both sides throughout the forward-facing end of the cut.
        b=np.sign(x)
        edge=smooth(-84.,-26.,y)*smooth(75.,119.,abs(x))
        hcap=np.interp(h,[352.,435.,488.,525.,552.,564.,578.,603.,640.,665.,701.],
               [190.,198.,190.,180.,170.,164.,151.,137.,120.,107.,89.])
        gap=hcap+3.3*b-X*b
        X+=edge*b*(gap+np.sqrt(gap*gap+40.))*.426

    b=cols(X,D,Z)
    if z=='torso':
        f=smooth(728.,786.,h)
        b+=(settled('head',w)-b)*f[:,None]
    return b
def rig(objs):
    for ob in objs:
        z=ob['layer']
        if z=='head':
            ob.matrix_world=head_pose()@ob.matrix_world
        else:
            p=settled(z,fromworld(ob))
            ob.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel())
            ob.data.update()
    # Reform the thickness after the elbow accommodation above. Taking a
    # maximum of the two faces independently can pinch the inner face out.
    outer=next(o for o in objs if o.name.startswith('Mantle  /  outer'))
    inside=next(o for o in objs if o.name.startswith('Mantle  /  inner'))
    hem=next(o for o in objs if o.name.startswith('Mantle  /  cut edge'))
    q=positions(outer).reshape(-1,225,3)
    nm=-norm(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    p=q-2.5*nm
    for o,verts in [(inside,p),(hem,np.stack((q[-1],.5*(p[-1]+q[-1]),p[-1])))]:
        o.data.vertices.foreach_set('co',np.ascontiguousarray(cold(verts),'f').ravel())
        o.data.update()
    joints=[]
    def node(name,p,j,z='torso'):
        joints.append((name,settled(z,p)[0],j))
    node('Root',[0,0,0],-1)
    node('Hips',[0,-4,495],0)
    node('Ribs',[0,-4,587],1)
    node('Neck',[0,0,721],2)
    node('Head',[0,4,779],3,'head')
    for b in [-1,1]:
        s=side(b);a='arm'+str(b)
        node('Clavicle'+s,[b*28,-5.,684],2,a)
        for n,p in zip(['Humerus','Elbow','Hand'],centres(b)):node(n+s,p,len(joints)-1,a)
    for b in [-1,1]:
        s=side(b);a='shin'+str(b)
        node('Thigh'+s,[b*49,-5,461.],1,a)
        node('Shin'+s,[b*64.,5.5+6*b,269.6],len(joints)-1,a)
        node('Foot'+s,[b*(69.+b),b*13.2-6.5,88.],len(joints)-1,a)
        node('Toe'+s,[b*76.,b*13.2+43.,26.],len(joints)-1,a)
    for b in [-1,1]:
        for i,(r,d,z) in enumerate([(73,3,687),(139,1,588),(181,9,487),(195,13,365)]):
            node('Mantle edge '+str(i+1)+side(b),[r*b,d,z],2 if not i else len(joints)-1,'cape')
    for b in [-1,1,0]:
        for i,(r,d,z) in enumerate([(88,-68,649),(130,-78,527),(141,-98,393)]):
            node('Drape '+str(i+1)+(side(b) if b else '.Back'),[r*b,d if b else d-28,z],2 if not i else len(joints)-1,'cape')
    node('Amethyst',[66.,66.,319.],17,'trouser1')
    for b in [-1,1]:
        node('Streamer'+side(b),[44*b,72.,694.],2,'tie'+str(b))
    return joints
def weights(zone,p,n):
    x,y,z=p.T
    out=np.zeros((len(p),41))
    def id(j):out[:,j]=1.
    def add(j,v):
        out[:]*=1.-v[:,None]
        out[:,j]+=v
    b=1 if zone[-2:]!='-1' else -1
    if zone=='head':id(4)
    elif zone=='torso':
        id(1)
        add(2,smooth(516,619,z));add(3,smooth(704.,741.,z));add(4,smooth(731,770,z))
    elif zone=='ring':id(2)
    elif zone=='waist':id(1)
    elif zone.startswith(('shoulder','arm','forearm','hand')):
        a=5 if b<0 else 9
        if zone.startswith('shoulder'):
            id(2);add(a,smooth(33.,71.,abs(x)))
            add(a+1,np.maximum(smooth(677.,637.,z),smooth(60,92,abs(x))))
        elif zone.startswith('arm'):id(a+1)
        elif zone.startswith('fore'):id(a+2)
        else:id(a+3)
    elif zone=='fob':id(38)
    elif zone.startswith(('trouser','knee','boot','shin','fly')):
        k=13 if b<0 else 17
        if zone.startswith(('trouser','fly')):
            id(1)
            free=smooth(491.,338.,z)
            lateral=smooth(-41.,41.,x-12.6)
            out[:]*=1.-free[:,None]
            out[:,13]+=free*(1-lateral);out[:,17]+=free*lateral
            # Fold the lower lip over the moving knee without bending
            # the jewel mounting or rotating the whole trouser leg.
            if zone!='fly':add(k+1,.48*smooth(308.,253.,z))
        elif zone.startswith('knee'):
            id(k)
            add(k+1,.48*smooth(308.,253.,z))
        elif zone.startswith('shin'):id(k+1)
        else:id(k+2)
    elif zone.startswith('tie'):
        id(2)
        add(39 if b<0 else 40,smooth(698.,634.,z))
    elif zone=='cape':
        edge=smooth(-85.,-16.,y)*smooth(84.,172.,abs(x))
        center=1.-smooth(22.,137.,abs(x))
        side=smooth(-12.,27.,x)
        drop=smooth(692.,562.,z)
        turn=smooth(698.,628.,z)
        out[:,2]=(1.-drop)*(1.-edge)+(1.-turn)*edge
        for a,f in [(21,(1.-side)),(25,side)]:
            wt=edge*f*turn
            for j,v in enumerate([smooth(649.,515.,z),smooth(517.,408.,z),smooth(418.,291.,z)]):
                out[:,a+j]=wt*(1.-v)
                wt=wt*v
            out[:,a+3]=wt
        for a,f in [(29,(1.-side)*(1.-center)),(32,side*(1.-center)),(35,center)]:
            wt=(1.-edge)*f*drop
            for j,v in enumerate([smooth(583.,463.,z),smooth(455.,311.,z)]):
                out[:,a+j]=wt*(1.-v)
                wt=wt*v
            out[:,a+2]=wt
    else:raise ValueError(zone)
    return out
