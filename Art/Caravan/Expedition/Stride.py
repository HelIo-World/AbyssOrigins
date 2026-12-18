"""Reg / three editable movement actions. Build once from the signed rest pose.
For later edits use the active master, then run with -- sample to bake its curves.
The engine retains the 41-joint palette, terrain contact and moving gaze.
"""
from pathlib import Path
import hashlib,struct,sys
import bpy
from math import radians
from mathutils import Vector, Matrix, Quaternion
src=Path(__file__).resolve().parent
root=src.parents[2]
stage=root/'Proof/Expedition/Reach'
archive=root/'Baselines/Caravan10-Reach/Art/Caravan/Reg.blend'
C=Matrix(((1,0,0),(0,0,1),(0,1,0)))
I=Quaternion()
def euler(x=0,y=0,z=0):
    return Quaternion((0,1,0),radians(y))@Quaternion((1,0,0),radians(x))@Quaternion((0,0,1),radians(z))
def keyq(v):return (C@v.to_matrix()@C).to_quaternion()
def turn(q,delta):return (q@delta@q.inverted()).normalized()
def mm(p):return Vector(p)*.001
def open_master(path):
    global sc,rig,pb,R,P
    assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text().strip()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    pb=sorted(rig.pose.bones,key=lambda p:p.bone['index'])
    R=[b.bone.matrix_local.to_quaternion() for b in pb]
    P=[C@b.bone.head_local for b in pb]
    rig.hide_set(False)
    assert len(P)==41


# A key specifies the lateral/vertical/forward offset, pelvis, chest and
# head (absolute angles), then arm arcs and delayed forearm and wrist beats.
# The first contact is the right heel. Left arm data is half a cycle later.
#             hip mm       hip x/y/z      chest x/y/z       head x/y/z    shoulder x,y,z   elbow wrist
walk=[
 ((-6,-25,0), (-1,-9,1),    (-6,10,1),      (-1,2,-1),    (-32, 3,1),   13,  4),
 ((-15,-36,-4),(-2,-8,-2),  (-8,11,3),      (-3,3,0),     (-35, 3,1),   10,  6),
 ((-23,-31,-4),(-2,-5,-4),  (-7,8,5),       (-3,3,1.8),   (-30, 2,1),    9,  4),
 ((-25,-20,-1),(-1,-2,-4),  (-5,4,5),       (-2,2,2),     (-21, 0,1),   10,  0),
 ((-25,-11,3), (0,2,-3),    (-4,-1,4),      (-1,1,2),     (-10,-2,0),   13, -5),
 ((-22,-6,4),  (1,5,-2),    (-3,-6,2),      (0,-1,1),     (  1,-3,0),   16, -9),
 ((-18,-9,4),  (1,7,0),     (-4,-8,1),      (0,-2,0),     (  9,-4,1),   19,-10),
 ((-12,-16,2), (0,9,1),     (-5,-10,0),     (0,-2,0),     ( 15,-4,2),   22, -9),
 ((6,-25,0),   (-1,9,-1),   (-6,-10,-1),    (-1,-2,1),    ( 18,-4,2),   23, -7)]
# Rear leg opens through the toe-off. Carry the pelvis forward with the
# chest, while the neck keeps the helmet and eyes high.
run=[
 ((-3,-44,-26), (-17,-13,1),  (-31,16,0),   (-9,3,-1),   (-73,5,3),  52, 4),
 ((-9,-51,-28), (-20,-12,-3), (-35,17,4),   (-11,4,0),  (-76,5,3),  49, 5),
 ((-14,-54,-36),(-21,-8,-5),  (-36,14,7),   (-12,4,2),  (-66,4,2),  52, 0),
 ((-17,-43,-38),(-19,-3,-6),  (-33,9,7),    (-11,3,3),  (-47,2,2),  58,-5),
 ((-16,-25,-36),(-17,2,-4),   (-30,0,5),    (-9,0,3),   (-21,0,1),  66,-8),
 ((-13,-12,-31),(-15,8,-2),   (-28,-9,2),   (-8,-2,2),  (  2,-2,1), 73,-8),
 ((-10,-11,-25), (-14,12,0),   (-27,-14,0),  (-7,-3,1),  ( 18,-4,1), 77,-6),
 ((-6,-24,-25),  (-15,13,1),   (-28,-16,0),  (-7,-4,0),  ( 25,-6,2), 77,-4),
 ((3,-44,-26),  (-17,13,-1),  (-31,-16,0),  (-9,-3,1),  ( 24,-6,3), 76,-2)]
# Heel strike, weight over the sole, push from the forefoot, fold, pass, reach.
# u, boot angle, space under the boot in mm, swing progress
shoeW=[(0,13,0,0),(.08,0,0,0),(.20,0,0,0),(.39,0,0,0),(.455,-3,0,0),(.54,-13,0,0),(.60,-24,0,0),(.68,-32,15,.06),(.76,-21,29,.32),(.83,-3,31,.64),(.924,13,14,.94),(1,13,0,1)]
# Flight starts by sweeping past the last planted toe. Travel is a signed
# fraction of the stride, so the boot can keep moving back before it folds.
# Reach a little ahead of the knee late in flight. The heel stays put as
# the boot rolls onto the sole and the pelvis moves through the stride.
landing=-.095
shoeR=[(0,10,0,0),(.035,6,0,0),(.09,0,0,0),(.18,0,0,0),(.22,-3,0,0),
 (.28,-12,0,0),(.338,-22,0,0),(.373,-28,8,-.04),(.412,-34,18,-.143),(.455,-42,31,-.242),(.496,-51,56,-.285),
 (.56,-64,100,-.242),(.624,-66,137,-.078),(.69,-54,148,.168),
 (.758,-34,140,.451),(.826,-15,113,.728),(.89,4,72,.934),(.935,12,32,.986),
 (.975,12,9,.998),(1,10,0,1)]
# Separate forward and return timing. A heavy forearm stays up through impact.
reachW=[(19,-5,2,24,-3),(17,-4,1,24,1),(12,-3,0,21,4),(4,-2,0,18,7),(-7,0,0,15,9),(-17,1,1,13,9),(-25,2,1,12,7)]
reachR=[(21,-6,3,78,0),(9,-5,3,79,4),(-9,-3,2,78,7),(-29,-1,1,73,9),(-47,1,1,65,7),(-61,3,2,59,5),(-69,4,3,54,4)]
def pose(i,q,t,loc=None):
    b=pb[i]
    a=turn(R[i].inverted(),keyq(q))
    if a.w<0:a.negate()
    b.rotation_quaternion=a
    b.keyframe_insert('rotation_quaternion',frame=t,group=b.name)
    if loc is not None:
        b.location=R[i].inverted()@(C@loc)
        b.keyframe_insert('location',frame=t,group=b.name)
def curve(b,k,v,t):
    b[k]=float(v)
    b.keyframe_insert('["'+k+'"]',frame=t,group=b.name)
def interp(data,u):
    for a,b in zip(data,data[1:]):
        if u<=b[0]:
            f=(u-a[0])/(b[0]-a[0])
            return tuple(v+(w-v)*f for v,w in zip(a[1:],b[1:]))
    return data[-1][1:]
def leg(s,offset,pelvis,ft,rot,t):
    i=13+4*s
    hip=P[1]+offset+pelvis@(P[i]-P[1])
    th=P[i+1]-P[i];shin=P[i+2]-P[i+1]
    delta=ft-hip
    d=min(delta.length,th.length+shin.length-.00003)
    a=(d*d+th.length_squared-shin.length_squared)/(2*d)
    pole=Vector((.11*(2*s-1),0,-1))
    axis=delta.normalized()
    knee=axis*a+(pole-axis*axis.dot(pole)).normalized()*max(0.,th.length_squared-a*a)**.5
    thigh=th.rotation_difference(knee)
    cal=shin.rotation_difference(delta-knee)
    pose(i,pelvis.inverted()@thigh,t)
    pose(i+1,thigh.inverted()@cal,t)
    pose(i+2,cal.inverted()@rot,t)
def body(t,x,hip,ribs,head):
    pose(1,hip,t,x)
    pose(2,hip.inverted()@ribs,t)
    q=ribs.inverted()@head
    pose(3,I.slerp(q,.36),t)
    pose(4,I.slerp(q,.64),t)
def cycle(fast,n):
    table=run if fast else walk
    shoes=shoeR if fast else shoeW
    reach=reachR if fast else reachW
    def arm(j):
        x,y,z,b,w=reach[j-9] if j>8 else (*table[j][4],*table[j][5:])
        if not fast:
            x=-8.+.76*(x+8.)
            b=14.+.74*(b-16.)
            w*=.75
        return x,y,z,b,w
    hold=.338 if fast else .6
    span=(1.1625 if fast else .615)*n/48.*hold
    for j in range(17):
        i=j%8;f=-1 if j%16>=8 else 1
        off,h,c,a=table[i][:4]
        t=1+n*j/16
        loc=mm((off[0]*f-8.,off[1],off[2]))
        pelvis=euler(h[0],h[1]*f,h[2]*f)
        chest=euler(c[0],c[1]*f,c[2]*f)
        head=euler(a[0],a[1]*f-1,a[2]*f-1)
        body(t,loc,pelvis,chest,head)
        curve(rig,'Grip',(.94-.061*abs(i-2)/6 if fast else .025+.042*abs(i-3)/5),t)
        for s in [0,1]:
            k=(j+8*s)%16;sg=s*2-1
            z=5+s*4
            ax,ay,az,b,w=arm(k)
            shoulder=arm((k+1)%16)[0]
            lift=(1.8+abs(shoulder)*.042 if fast else .26+abs(shoulder)*.023)
            pose(z,euler(-.65 if fast else 0,-sg*shoulder*.115,sg*lift),t)
            pose(z+1,euler(ax-c[0],sg*ay,sg*az-.53*(c[2]*f)),t)
            pose(z+2,euler(b,sg*(-4 if fast else -1),sg*(1.2 if fast else -.35)),t)
            pose(z+3,euler(w-4 if fast else w,sg*(-6 if fast else 2),sg*1.1),t)
            u=k/16
            tilt,y,progress=interp(shoes,u)
            dist=span*(u/hold-.5) if u<hold else span*((u-hold)/hold+.5-progress/hold)
            base=Vector((.074*sg,0.,dist-.003+(landing if fast else 0.)))
            piv=Vector((0.,-P[15+s*4].y,.048 if tilt>=0 else -.094))
            q=euler(tilt)
            leg(s,loc,pelvis,base+piv-q@piv+Vector((0,P[15+s*4].y+y*.001,0)),q,t)
    for u,angle,height,fraction in shoes:
        for name,value in zip(('Roll','Lift','Travel'),(angle,height,fraction)):
            curve(pb[15],name,value,1+n*u)
def reset():
    rig.animation_data.action=None
    rig['Grip']=0.
    for b in pb:
        b.matrix_basis=Matrix.Identity(4)
    sc.frame_set(1)
    bpy.context.view_layer.update()
def create():
    open_master(archive)
    # Retain the approved idle and walk, grip drivers and geometry.
    assert rig.animation_data and sc.render.fps==48
    reset()
    for name,n in clips[2:]:
        old=bpy.data.actions[name]
        assert old.users==1 and old.use_fake_user
        bpy.data.actions.remove(old)
        a=bpy.data.actions.new(name)
        a.use_fake_user=True
        rig.animation_data.action=a
        cycle(n==30,n)
        for f in a.fcurves:
            for point in f.keyframe_points:
                point.interpolation='BEZIER'
                point.handle_left_type=point.handle_right_type='AUTO_CLAMPED'
            f.update()
        print(name,len(a.fcurves),a.frame_range[:])
        reset()
    for a in ('Roll','Lift','Travel'):pb[15][a]=0.
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    sc['motion_revision']='Reg 10 / reach and absorb'
    out=stage/'Reg.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'\n')
# Bake the evaluated action channels, so hand edits in the Dope Sheet survive.
clips=[('Reg • Watch',480),('Reg • Walk',40),('Reg • Run',30)]
def sample(out):
    with open(out,'wb') as target:
        target.write(b'RGS1')
        for name,n in clips:
            a=bpy.data.actions[name]
            curves={(f.data_path,f.array_index):f for f in a.fcurves}
            def val(path,j=0):return curves[path,j].evaluate(frame)
            def vec(i,k,size):
                path=pb[i].path_from_id(k)
                return [val(path,j) for j in range(size)]
            count=300 if n>100 else 120
            target.write(struct.pack('<if',count,n/48))
            for j in range(count+1):
                frame=1.+n*j/count
                xyz=C@(R[1]@Vector(vec(1,'location',3)))
                data=[*xyz,val('["Grip"]')]
                for i in range(1,13):
                    q=keyq(turn(R[i],Quaternion(vec(i,'rotation_quaternion',4)).normalized()))
                    if q.w<0:q.negate()
                    data.extend([q.x,q.y,q.z,q.w])
                if n>100:data.extend([0.]*3)
                else:data.extend([val(pb[15].path_from_id()+'["'+k+'"]') for k in ('Roll','Lift','Travel')])
                target.write(struct.pack('<55f',*data))
            print('Samples',name,count)
if __name__=='__main__':
    if 'sample' in sys.argv:
        open_master(root/'Art/Caravan/Reg.blend')
        sample(root/'Assets/Moss/Caravan/Mesh/RegStride.bytes')
    else:
        create()
        sample(stage/'RegStride.bytes')
