"""Riko / editable locomotion in the same rest space and clip format as Reg.
Build from rest or run -- upper to re-key only the running/walking upper body
on the approved motion master. For subsequent curve edits run -- sample.
"""
import sys,hashlib
from math import sin,cos,radians
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
from mathutils import Vector
import Stride as S
from Stride import body,pose,euler,curve,mm,leg,interp
root=S.root
stage=root/'Proof/Expedition/Company'
archive=root/'Baselines/Caravan12-Company/Art/Caravan/Riko.blend'
clips=[('Riko • Listen',448),('Riko • Walk',36),('Riko • Run',27)]

def close_glove(p,side,index):
    # Bend through the knuckle and curl the pad back onto the palm. Creases
    # share the same arc as their finger. The thumb folds across the index.
    x,y,z=p.T
    q=p.copy()
    left=side>0
    if index==1:
        f=np.clip(((.456+.003*left)-z)/.052,0,1)
        q[:,0]+=side*.009*f
        q[:,1]+=.012*f
        q[:,2]+=.008*f*f
        return q
    # Local palm normal points inward and a little towards the wrist.
    base=.426+.002*left
    inward=np.array([-.924*side,.383])
    centre=[.158 if left else -.153,-.062 if left else -.018]
    h=np.maximum(base-z,0)
    d=(p[:,:2]-centre)@inward
    k=46.+(index-2)*3.5
    a=k*h
    q[:,:2]+=np.outer((1-np.cos(a))*(1/k-d),inward)
    q[:,2]+=h-(1/k-d)*np.sin(a)
    return q

def gloves():
    count=0
    S.rig['Grip']=0.
    for o in S.sc.objects:
        if o.type!='MESH' or not o.name.startswith(('Glove • digit','Glove • crease','Glove • thumb')):continue
        p=np.array([o.matrix_world@v.co for v in o.data.vertices])
        side=1 if p[0,0]>0 else -1
        i=1 if 'thumb' in o.name else int(o.name.split('digit ')[1][0]) if 'digit' in o.name else (int(o.name.split('.')[-1]) if '.' in o.name else 0)%4+2
        o['grip_fold']=[side,i]
        if o.data.users>1:
            shared=[m for m in S.sc.objects if m!=o and m.type=='MESH' and m.data==o.data]
            if any(not m.name.startswith('Outline') for m in shared):o.data=o.data.copy()
        if not o.data.shape_keys:o.shape_key_add(name='Basis')
        assert not o.data.shape_keys.key_blocks.get('Grip')
        key=o.shape_key_add(name='Grip')
        inv=o.matrix_world.inverted()
        for v,val in zip(key.data,close_glove(p,side,i)):v.co=inv@Vector(val)
        d=key.driver_add('value').driver
        d.type='AVERAGE'
        var=d.variables.new()
        var.type='SINGLE_PROP'
        var.targets[0].id=S.rig
        var.targets[0].data_path='["Grip"]'
        count+=1
    assert count==18,count

# Listen to one side and inspect a spot on the path. The eyes lead these
# shifts in Attention. Both feet remain down throughout the clip.
def listen():
    # frame, lateral transfer, drop, pelvis yaw, ribs yaw, tip, turn, R arm, L arm
    keys=[(0,4,-7,-1,1,0,0,-1,1),(26,5,-6,-2,1,1,-1,0,1),
          (51,1,-10,0,0,1,-1,1,0),(72,-12,-9,4,-4,3,-4,4,-4),
          (99,-16,-7,5,-5,4,-5,6,-4),(119,-14,-8,4,-3,2,-3,5,-3),
          (149,-2,-11,1,1,0,1,-1,1),(185,11,-6,-3,3,0,2,-4,4),
          (225,11,-8,-4,3,-1,2,-3,3),(255,6,-13,-2,2,-6,3,2,5),
          (282,3,-14,-1,1,-5,4,3,4),(310,0,-9,1,-1,1,1,2,0),
          (342,-4,-6,2,-2,1,0,1,-2),(378,-4,-7,2,-2,0,0,0,-2),
          (415,3,-8,-1,1,-1,0,-2,1),(448,4,-7,-1,1,0,0,-1,1)]
    for f,x,y,yaw,twist,nod,turn,r,l in keys:
        t=f+1
        loc=mm((x-10,y+6.4,min(0,nod)))
        hip=euler(-1,yaw,.143*x)
        body(t,loc,hip,euler(-2+.41*nod,twist,-x*.162),euler(nod,turn,.076*x-1.4))
        curve(S.rig,'Grip',.136+.005*abs(x),t)
        for s,v in enumerate((r,l)):
            i=5+4*s;sign=s*2-1
            pose(i,euler(0,-.24*v,.05*x),t)
            pose(i+1,euler(v-2,-1*sign,sign*(-1+.19*v)+.10*x),t)
            pose(i+2,euler(7+.74*v,-2*sign,sign*.3),t)
            pose(i+3,euler(-4-.4*v,sign*2,sign*2),t)
            leg(s,loc,hip,S.P[15+4*s],S.I,t)

# Pelvis shift (mm) and absolute pelvis, chest, head angles per half stride.
walk=[
 ((-5,-27,0), (-2,-9,1),(-6,10,0),(-1,2,-1)),
 ((-15,-34,-3),(-3,-8,-2),(-8,11,3),(-2,3,0)),
 ((-22,-29,-4),(-3,-6,-4),(-7,8,4),(-3,3,2)),
 ((-25,-19,0),(-1,-3,-5),(-6,5,5),(-2,2,2)),
 ((-24,-11,3),(0,1,-3),(-4,-1,4),(0,1,2)),
 ((-21,-7,4),(0,5,-2),(-3,-5,2),(1,-1,1)),
 ((-17,-10,3),(1,7,0),(-3,-8,1),(1,-2,1)),
 ((-10,-18,1),(-1,9,1),(-5,-9,0),(0,-2,0))]
run=[
 ((-2,-40,-24),(-14,-12,1),(-22,11,0),(-3,3,-1)),
 ((-9,-51,-28),(-17,-11,-3),(-25,12,3),(-4,3,1)),
 ((-14,-53,-33),(-18,-8,-5),(-26,11,5),(-5,3,2)),
 ((-16,-40,-34),(-16,-4,-6),(-24,7,5),(-5,2,2)),
 ((-15,-22,-32),(-13,1,-4),(-21,1,4),(-4,1,2)),
 ((-12,-9,-28),(-12,7,-2),(-20,-6,2),(-2,-1,1)),
 ((-8,-8,-22),(-11,11,0),(-19,-10,0),(-1,-2,1)),
 ((-5,-20,-21),(-13,12,1),(-20,-11,0),(-2,-3,0))]
# Shoulder pitch, elbow bend and wrist run on separate beats. Lighter hands
# than Reg, a loose trailing wrist and a tighter arc coming up.
walkArm=[(-23,9,3),(-24,8,5),(-21,7,4),(-16,7,1),(-10,8,-4),(-3,10,-6),(3,12,-7),(9,14,-6),
         (11,16,-4),(10,17,-1),(7,17,3),(2,15,5),(-5,13,7),(-11,11,7),(-17,10,6),(-21,9,4)]
# World pitch of upper arm and forearm from vertical, then glove follow.
# The elbow leads on the backswing. Let the fist crest one beat later.
runArm=[(-57,8,10),(-62,3,12),(-60,2,14),(-50,9,14),(-34,24,12),(-13,52,11),(2,81,11),(13,103,13),
        (19,116,14),(16,119,15),(9,111,16),(-4,94,16),(-19,73,16),(-33,49,15),(-44,28,13),(-51,15,11)]
shoeW=[(0,11,0,0),(.08,0,0,0),(.25,0,0,0),(.40,0,0,0),(.48,-4,0,0),(.54,-12,0,0),(.60,-20,0,0),
       (.68,-27,15,.055),(.76,-19,34,.33),(.84,0,36,.69),(.93,12,14,.955),(1,11,0,1)]
shoeR=[(0,11,0,0),(.032,7,0,0),(.082,0,0,0),(.175,0,0,0),(.225,-3,0,0),(.28,-11,0,0),(.338,-21,0,0),
       (.381,-28,11,-.045),(.44,-38,34,-.161),(.49,-45,60,-.205),(.552,-56,96,-.154),(.621,-60,125,-.023),
       (.688,-49,136,.191),(.754,-31,124,.456),(.823,-13,98,.731),(.885,5,62,.913),(.937,14,30,.984),
       (.976,13,8,.999),(1,11,0,1)]

def swing(i,side,angle,out,roll):
    # Use each sleeve's actual bind direction. Preserve twist around the
    # long axis of the limb rather than carrying chest roll into the fist.
    x,z=radians(angle),radians(out)
    direction=Vector((side*sin(z),-cos(z)*cos(x),-cos(z)*sin(x)))
    rest=roll@(S.P[i+1]-S.P[i])
    return rest.rotation_difference(direction)@roll

def cycle(fast,n,upper_only=False):
    table,shoes,arm,hold,span=(run,shoeR,runArm,.338,.77) if fast else (walk,shoeW,walkArm,.6,.54)
    for j in range(17):
        i=j%8;f=1 if j%16<8 else -1
        off,h,c,a=table[i]
        t=1+n*j/16
        loc=mm((off[0]*f-11,off[1],off[2]))
        hip=euler(h[0],h[1]*f,h[2]*f)
        chest=euler(c[0],c[1]*f,c[2]*f)
        head=euler(a[0],a[1]*f,a[2]*f-.4)
        if upper_only:
            pose(2,hip.inverted()@chest,t)
            q=chest.inverted()@head
            pose(3,S.I.slerp(q,.36),t)
            pose(4,S.I.slerp(q,.64),t)
        else:
            body(t,loc,hip,chest,head)
            curve(S.rig,'Grip',(.94-.04*abs(i-2)/5 if fast else .16+.054*abs(i-3)/4),t)
        for s in (0,1):
            k=(j+8*s)%16;sg=s*2-1;z=5+s*4
            ax,b,w=arm[k];lead=arm[(k+1)%16][0]
            collar=euler(-.7 if fast else 0,-sg*lead*.116,sg*(.45+abs(lead)*.043))
            pose(z,collar,t)
            if fast:
                back=max(0,-ax)/62
                front=max(0,b)/119
                high=swing(z+1,sg,ax,18.5+6*back,euler(ax+(5 if not s else -3),sg*(-6+7*back)))
                low=swing(z+2,sg,b,5-13*front,euler(b-(16 if not s else 22),sg*5))
                pose(z+1,(chest@collar).inverted()@high,t)
                pose(z+2,high.inverted()@low,t)
                pose(z+3,euler(w,sg*(-5),sg),t)
            else:
                pose(z+1,euler(ax-c[0]+(3 if not s else -3),-sg*ax*.113,-.5*sg-.59*c[2]*f),t)
                pose(z+2,euler(b,sg*(-2),0),t)
                pose(z+3,euler(5+w*.68,-sg,sg*1.3),t)
            if upper_only:continue
            u=k/16
            tilt,y,prog=interp(shoes,u)
            dist=span*(u-hold*.5-prog)
            base=Vector((.077*sg,0.,dist-.003-(.067 if fast else 0.)))
            piv=Vector((0.,-S.P[15+s*4].y,.060 if tilt>=0 else -.111))
            q=euler(tilt)
            leg(s,loc,hip,base+piv-q@piv+Vector((0,S.P[15+s*4].y+y*.001,0)),q,t)
    if upper_only:return
    for u,angle,height,fraction in shoes:
        for name,value in zip(('Roll','Lift','Travel'),(angle,height,fraction)):
            curve(S.pb[15],name,value,1+n*u)

def create():
    S.open_master(archive)
    S.sc.render.fps=48
    S.rig.animation_data_create()
    S.reset()
    gloves()
    for name,n in clips:
        a=bpy.data.actions.new(name)
        a.use_fake_user=True
        S.rig.animation_data.action=a
        if n>100:listen()
        else:cycle(n==27,n)
        for f in a.fcurves:
            for point in f.keyframe_points:
                point.interpolation='BEZIER'
                point.handle_left_type=point.handle_right_type='AUTO_CLAMPED'
            f.update()
        print(name,len(a.fcurves),a.frame_range[:])
        S.reset()
    for k in ('Roll','Lift','Travel'):S.pb[15][k]=0.
    S.rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    S.sc['motion_revision']='Riko 12 / listen, walk, run'
    out=stage/'Riko.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'\n')

def refine():
    S.open_master(root/'Baselines/Caravan13-Upper/Art/Caravan/Riko.blend')
    S.reset()
    for name,n in clips[1:]:
        a=bpy.data.actions[name]
        S.rig.animation_data.action=a
        cycle(n==27,n,True)
        for f in a.fcurves:f.update()
        print(name,len(a.fcurves),a.frame_range[:])
        S.reset()
    S.rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    S.sc['motion_revision']='Riko 13 / running arm drive and wrist follow'
    out=root/'Proof/Expedition/Upper/Riko.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'\n')
    S.sample(out.with_name('RikoStride.bytes'))

if __name__=='__main__':
    S.clips=clips
    if 'upper' in sys.argv:refine()
    elif 'sample' in sys.argv:
        S.open_master(root/'Art/Caravan/Riko.blend')
        S.sample(root/'Assets/Moss/Caravan/Mesh/RikoStride.bytes')
    else:
        create()
        S.sample(stage/'RikoStride.bytes')
