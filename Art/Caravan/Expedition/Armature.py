"""Art space to an editable Blender armature. Shared ordering for the two guest
actors. Source mesh stays editable. The animation renderer reads final vertex
groups, never a control mesh or a second reduced reference character."""
from Cut import *
import json
def side(b):return '.L' if b==1 else '.R'
def point(p):return Vector(cold(p))
def fromworld(ob):
    M=np.array(ob.matrix_world)
    return ((positions(ob)*[.001,-.001,.001])@M[:3,:3].T+M[:3,3])*[1.e3,-1.e3,1.e3]
def walkup(zone,q):
    p=np.array(q,float).reshape(-1,3)
    x,d,z=p.T
    # Contrapposto: one hip carries more weight, shoulders softly opposing
    # the pelvis. Both boot soles stay level.
    base=smooth(195,403,z)
    top=smooth(506,697,z)
    v=base*(.045-.078*top)
    a=base*(-.026+.086*top)
    xx=x+a*d+(11.7-9.4*top)*base
    dd=d-a*x+base*(3.8*top-1.9)
    zz=z+v*x-base*top*4.7
    r=cols(xx,dd,zz)
    if zone.startswith(('leg','foot')):
        b=1 if zone[-2:]!='-1' else -1
        u=smooth(398,175,z)
        r[:,1]-=b*u*14
        r[:,0]+=b*3.8*u
        # The forward knee bends a little more.
        k=np.exp(-((z-296)/55.)**2)
        r[:,0]+=(3 if b<0 else 1.6)*k
        r[:,1]+=(4.1 if b<0 else .7)*k
    if zone.startswith(('glove','hand','sleeve')):
        b=1 if zone[-2:]!='-1' else -1
        reach=smooth(708,565,z)
        curl=smooth(572,450,z)
        r[:,0]=x+2.3+.06*d+b*reach*(4.8-2.*curl)
        r[:,1]=d+1.9-.060*x+reach*(9*b-14)+curl*(5.3*b+2.7)
        r[:,2]=z-.033*x-4.7+reach*2*b
    if zone=='pouch':r[:,0]+=2.9
    if zone in ('head','hair','spine'):
        M=np.array(head_shift())
        src=cold(p)
        h=(src@M[:3,:3].T+M[:3,3])*[1.e3,-1.e3,1.e3]
        f=np.ones_like(z) if zone=='head' else smooth(735,797,z) if zone=='spine' else smooth(493,804,z)
        r+=(h-r)*f[:,None]
    return r
def head_shift():
    k=Vector((0,0,.793))
    return Matrix.Translation(k+Vector((.003,-.003,-.009))) @ Matrix.Rotation(.038,4,'Z') @ Matrix.Rotation(-.042,4,'Y') @ Matrix.Rotation(.020,4,'X') @ Matrix.Translation(-k)
def position(ob):
    zone=ob['layer']
    if zone=='head':
        ob.matrix_world=head_shift()@ob.matrix_world
        return
    M=np.array(ob.matrix_world)
    inv=np.linalg.inv(M[:3,:3])
    me=ob.data
    for data in [me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []):
        src=np.empty((len(data),3),'f')
        data.foreach_get('co',src.ravel())
        p=(src@M[:3,:3].T+M[:3,3])*[1.e3,-1.e3,1.e3]
        q=(cold(walkup(zone,p))-M[:3,3])@inv.T
        data.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
    me.update()
def rig_riko():
    joints=[]
    def joint(name,p,parent,zone):
        joints.append((name,walkup(zone,[p])[0] if zone else p,parent))
    joint('Root',(0,0,0),-1,None)
    joint('Pelvis',(0,-3,462),0,'hips')
    joint('Ribcage',(0,-2,544),1,'spine')
    joint('Neck',(0,0,727),2,'spine')
    joint('Head',(0,2,787),3,'head')
    for b in (-1,1):
        s=side(b);z='sleeve'+str(b)
        joint('Clavicle'+s,(b*24,0,702),2,z)
        joint('UpperArm'+s,(b*74,-3,693),len(joints)-1,z)
        joint('Forearm'+s,(b*122,6,558),len(joints)-1,z)
        joint('Hand'+s,(b*148,41,461+b*4),len(joints)-1,z)
    for b in (-1,1):
        s=side(b);z='leg'+str(b)
        joint('Thigh'+s,(b*44,-4,439),1,z)
        joint('Shin'+s,(b*52,6-6*b,289),len(joints)-1,z)
        joint('Foot'+s,(b*61,-6-13*b,122),len(joints)-1,z)
        joint('Toe'+s,(b*68,85-13*b,38),len(joints)-1,z)
    for b in (-1,1):
        for k,(rad,d,h) in enumerate([(91,-75,786),(112,-78,708),(116,-101,625),(105,-130,544)]):
            joint('Ribbon'+str(k+1)+side(b),(b*rad,d,h),4 if k==0 else len(joints)-1,'hair')
    for b in (-1,1,0):
        for k,(rad,d,h) in enumerate([(82,0,587),(100,-4,523),(110,-5,469)]):
            joint('Jacket'+str(k+1)+(side(b) if b else '.Back'),(b*rad,d if b else -rad*.79,h),2 if k==0 else len(joints)-1,'coat')
    joint('RedWhistle',(0,67,682),2,'pendant')
    joint('Satchel',(-84,50,508),1,'pouch')
    joint('Tag',(49,60,499),1,'hips')
    return joints
def weights(zone,p,n):
    x,d,z=p.T
    b=1 if zone[-2:]!='-1' else -1
    out=np.zeros((len(x),41))
    def one(i):
        out[:,i]=1
    def joint(i,t):
        out[:,:]*=(1-t[:,None]);out[:,i]+=t
    def trunk():
        one(1);joint(2,smooth(492,592,z))
    if zone=='head':one(4)
    elif zone=='hair':
        a=21 if x.mean()<0 else 25
        one(4)
        for i,h in enumerate([782,708,625,544]):joint(a+i,smooth(h+30,h-37,z))
    elif zone=='spine':
        trunk()
        if n.startswith('Throat'):
            joint(3,smooth(702,760,z));joint(4,smooth(755,795,z))
    elif zone=='hips':
        one(40 if n.startswith(('Belt • fob','Belt • hanging','Belt • eyelet','Belt • grommet')) else 1)
    elif zone=='pouch':one(39)
    elif zone.startswith('hip'):
        one(1);joint(13 if b<0 else 17,smooth(466,416,z))
    elif zone.startswith(('leg','foot')):
        a=13 if b<0 else 17
        if zone.startswith('foot'):
            one(a+2);joint(a+3,.41*smooth(88,129,d+27*b)*smooth(98,53,z))
        else:
            one(a);joint(a+1,smooth(318,258,z))
            joint(a+2,smooth(179,124,z))
    elif zone.startswith(('hand','sleeve','glove')):
        a=5 if b<0 else 9
        if zone.startswith('hand'):one(a+3)
        elif zone.startswith('glove'):
            one(a+2);joint(a+3,smooth(483,444,z))
        else:
            one(2)
            joint(a,smooth(36,64,abs(x)))
            joint(a+1,smooth(728,630,z)+smooth(630,730,z)*smooth(66,119,abs(x)))
            joint(a+2,smooth(584,529,z))
    elif zone=='pendant':one(38)
    elif zone=='coat':
        trunk()
        t=smooth(589,490,z);q=smooth(531,470,z);l=smooth(480,426,z)
        back=smooth(-15,-85,d)
        out*=1.-t[:,None]
        for a,f in ((29,1-smooth(-20,20,x)),(32,smooth(-20,20,x)),(35,back)):
            fac=f if a==35 else f*(1-back)
            out[:,a]=fac*t*(1-q)
            out[:,a+1]=fac*t*q*(1-l)
            out[:,a+2]=fac*t*q*l
    else:raise ValueError(zone)
    return out
def make(name):
    objs=[ob for ob in A.root.all_objects if ob.type=='MESH' and ob.get('layer')]
    bpy.context.view_layer.update()
    if name=='Riko':
        for ob in objs:position(ob)
        joints=rig_riko();weigh=weights
    else:
        import Gear
        joints=Gear.rig(objs);weigh=Gear.weights
    assert len(joints)==41
    bpy.context.view_layer.update()
    col=bpy.data.collections.new('90 • Motion')
    A.root.children.link(col)
    data=bpy.data.armatures.new(name+' / journey')
    actor=bpy.data.objects.new(name+' / motion',data);col.objects.link(actor)
    actor.show_in_front=True;data.display_type='OCTAHEDRAL'
    bpy.context.view_layer.objects.active=actor;actor.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    nodes=[]
    for i,(key,p,parent) in enumerate(joints):
        b=data.edit_bones.new(key)
        b.head=point(p)
        if parent>=0:b.parent=nodes[parent]
        child=next((j for j,k in enumerate(joints) if k[2]==i),None)
        if i==0:b.tail=(0,.08,0)
        elif i==4:b.tail=(0,0,.95)
        elif child is not None:b.tail=point(joints[child][1])
        else:
            off=point((0,0,-44) if parent<=4 else (np.array(p)-joints[parent][1])*.53)
            b.tail=point(p)+off
        nodes.append(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    for i,(nm,p,parent) in enumerate(joints):
        data.bones[nm]['index']=i
    actor.hide_set(True)
    for ob in objs:
        p=fromworld(ob);z=ob['layer']
        w=weigh(z,p,ob.name)
        if not np.allclose(w.sum(1),1.,atol=.001):raise ValueError(ob.name)
        # Up to four influences. Bucket tiny weights into common values.
        ind=np.argsort(-w,axis=1)[:,:4]
        ids=np.arange(len(p))[:,None]
        wp=w[ids,ind]
        w[:]=0;w[ids,ind]=wp/np.maximum(1.e-7,wp.sum(1,keepdims=True))
        w=np.round(w*256).astype(int)
        ob.vertex_groups.clear()
        for j in np.where(w.max(axis=0)>0)[0]:
            g=ob.vertex_groups.new(name=joints[j][0])
            for val in np.unique(w[:,j]):
                if val>0:g.add(np.where(w[:,j]==val)[0].tolist(),int(val)/256.,'REPLACE')
        mod=ob.modifiers.new('Performance','ARMATURE');mod.object=actor
        mod.use_deform_preserve_volume=False
    print('Skinned',name,len(objs),'editable shapes,',len(joints),'joints',flush=True)
