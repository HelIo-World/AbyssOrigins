using UnityEngine;
using static UnityEngine.Mathf;

// Stateful locomotion only. M, G and the preset camera paths remain seekable
// and do not read this state. All horizontal foot targets live in world space.
public sealed partial class Wayfarer {
    struct TrackFoot {
        public Vector3 point;
        public float yaw, elapsed, span, lift, pitch;
        public bool swinging,touchdown;
        public float Remaining => swinging ? span-elapsed : 0;
    }
    struct RambleState {
        public bool valid;
        public Vector3 root;
        public float yaw, clock, due, pace, run, turn, brake, lastSpeed, grade, roll, tail, beat;
        public int next;
        public TrackFoot left, right;
        public Vector4 drive, speed, follow, followSpeed, tips, tipSpeed;
    }
    RambleState ramble;
    public bool LeftPlanted => ramble.valid && !ramble.left.swinging && !ramble.left.touchdown;
    public bool RightPlanted => ramble.valid && !ramble.right.swinging && !ramble.right.touchdown;
    public void ResetRoam(){ ramble=default; }

    static Vector3 Horizontal(Vector3 v){v.y=0;return v;}
    static Quaternion Around(float angle)=>Quaternion.Euler(0,angle,0);
    static Vector3 HomeFoot(Vector3 root,float yaw,int sign)
        =>Horizontal(root)+Around(yaw)*new Vector3(.089f*sign,0,0);

    static void Spring(ref Vector4 p,ref Vector4 v,Vector4 desire,float f,float damping,float dt){
        v+=((desire-p)*(f*f)-v*(2*f*damping))*dt;
        p+=v*dt;
    }

    // The hock folds behind the body before the paw swings through.
    // Advance along this curve incrementally so steering still re-targets the landing.
    static float PawTravel(float u,float gallop){
        float fold=Ease(.18f,.94f,u)-.056f*Ease(0,.17f,u)*(1-Ease(.21f,.48f,u));
        return Lerp(Ease(0,1,u),fold,gallop);
    }
    static void Swing(ref TrackFoot leg,int side,Vector3 here,float yaw,Vector3 velocity,float turn,
                      float dt,float period,float run,bool moving,float grade){
        if(!leg.swinging)return;
        var prior=leg.point;
        float before=leg.elapsed/leg.span;
        float pivot=Ease(120,340,Abs(turn));
        float response=Lerp(.35f,Lerp(.066f,.10f,Ease(.09f,.62f,velocity.magnitude)),pivot);
        if(leg.Remaining>response){
            leg.span=response/(1-before);
            leg.elapsed=leg.span*before;
        }
        // 'here' is the end of the simulation slice. Keep the signed time to
        // touchdown before clipping the animation, otherwise a partial last
        // slice moves the landing point forward by up to one simulation tick.
        float timeToContact=leg.Remaining-dt;
        leg.elapsed=Min(leg.elapsed+dt,leg.span);
        float u=leg.elapsed/leg.span;
        float halfContact=.5f*period*Lerp(1.01f,.543f,run)*(1-.26f*grade-.33f*pivot);
        // Re-plan only during flight. The contact target leads the moving hip
        // by half the load interval; at constant speed it is fixed in space.
        float lead=moving?timeToContact+halfContact:0;
        float az=Clamp(turn*lead,-27,27);
        var drift=Around(az*.5f)*(velocity*lead);
        float gallop=run*(1-grade*.74f)*(1-pivot);
        if(moving)drift+=velocity*(.006f*gallop);
        var target=HomeFoot(here,yaw+az,side)+drift;
        float old=PawTravel(before,gallop);
        float factor=(PawTravel(u,gallop)-old)/Max(.000001f,1-old);
        if(u>=1)factor=1;
        leg.point=Vector3.LerpUnclamped(leg.point,target,factor);
        leg.yaw+=DeltaAngle(leg.yaw,yaw+az*.90f)*Max(0,factor);
        // Follow a narrow arc outside the planted cuff during a pivot.
        var cross=Around(-yaw)*(leg.point-Horizontal(here));
        float swing=Ease(0,.33f,u);
        cross.x=side*Lerp(side*cross.x,Clamp(side*cross.x,.085f+.01f*pivot,.101f),swing);
        // Let the ankle decelerate above the landing point instead of
        // dragging it forward with the range limit in the last few ms.
        float range=.143f+.034f*gallop-.057f*grade-.033f*pivot;
        if(cross.z<0)range+=Lerp(.011f,.029f,gallop)*(1-grade)*Ease(.73f,.93f,u);
        // Let a released ankle roll forward as the leg unfolds.
        // At a sudden change of speed the rear paw can already be near
        // full extension at lift-off, well before the normal swing arc.
        float release=Ease(range-.018f,range+.025f,cross.z);
        cross.z=Lerp(cross.z,Clamp(cross.z,-range,range),Max(swing,release));
        // A sudden reversal late in flight must not snap a landing paw
        // backward across the ground as the predicted heading changes.
        float fromZ=(Around(-yaw)*(prior-Horizontal(here))).z;
        float limit=dt*Lerp(5.2f,2.82f,Ease(.57f,.94f,u)*pivot);
        if(fromZ<-.016f){
            // If a bank ends a run just before contact, keep the leading paw
            // forward. Any remaining offset belongs to the next short step.
            float settle=Ease(.76f,.94f,u)*(1-Ease(.25f,.68f,velocity.magnitude))*(1-pivot)*Ease(.012f,.033f,-fromZ);
            cross.z=Min(fromZ+Lerp(limit,.83f*dt,settle),cross.z);
        }
        leg.point=Horizontal(here)+Around(yaw)*cross;
        float roll=sinpi(u);
        float weight=moving?1:.72f;
        float vault=Ease(0,.41f,u)*(1-Ease(.47f,1,u));
        leg.lift=weight*Lerp(roll*(.015f+.031f*roll)*(1+.15f*Cos(PI*u)),.105f*vault+.007f*roll+.009f*Ease(.75f,.90f,u)*(1-Ease(.90f,1,u)),gallop);
        leg.pitch=weight*Lerp(-roll*roll*19f*Cos(PI*u),
            -39f*Ease(0,.23f,u)*(1-Ease(.28f,.69f,u))+12f*Ease(.59f,.81f,u)*(1-Ease(.82f,1,u)),gallop);
        if(u>=1){
            leg.swinging=false;
            leg.lift=leg.pitch=0;
            leg.yaw=Repeat(leg.yaw,360);
        }
    }

    static float Offset(TrackFoot foot,Vector3 home,float yaw){
        return Max(Vector3.Distance(foot.point,home),Abs(DeltaAngle(foot.yaw,yaw))*.00115f);
    }
    void AdvanceRoam(Vector3 here,float yaw,Vector3 velocity,float turn,float dt){
        ref var r=ref ramble;
        r.clock+=dt;
        float speed=velocity.magnitude;
        float drive=Max(speed,Abs(turn)*.00146f);
        bool moving=drive>.012f;
        float run=Ease(TrailMotor.WalkSpeed*1.02f,TrailMotor.RunSpeed*.966f,speed);
        // One arm swing per opposing stride. Spend the extra time on
        // the free paw so the slower shoulder rhythm stays in step at
        // full travel speed. Keep the short recovery on slopes and turns.
        float walkPeriod=Lerp(.34f,.274f,Clamp01(drive/TrailMotor.WalkSpeed));
        float period=Min(Lerp(walkPeriod,.226f,run)-r.grade*Lerp(.082f,.064f,run),49f/Max(1,Abs(turn)));
        r.due-=dt;
        // A new walk starts with both paws under the hips. Its first step
        // and the first step out of a pivot must be shorter than a stride.
        // A quick reversal can leave the last landing toe aimed across
        // the other paw. Transfer that foot first while both are down.
        if(Abs(turn)>285&&!r.left.swinging&&!r.right.swinging){
            float Room(TrackFoot f,int side){
                var toe=f.point+Around(f.yaw)*(Vector3.back*.103f);
                return side*(Around(-yaw)*(toe-Horizontal(here))).x;
            }
            float left=Room(r.left,-1),right=Room(r.right,1);
            if(left<.021f&&right>.056f)r.next=-1;
            if(right<.021f&&left>.056f)r.next=1;
        }
        ref TrackFoot leg=ref (r.next<0?ref r.left:ref r.right);
        ref TrackFoot opposite=ref (r.next<0?ref r.right:ref r.left);
        float error=Offset(leg,HomeFoot(here,yaw,r.next),yaw);
        var local=Around(-yaw)*(leg.point-Horizontal(here));
        bool crossing=r.next*local.x<.080f || r.next*local.x>.113f || Abs(DeltaAngle(leg.yaw,yaw))>25;
        // A fast change of direction can strand the supporting paw on
        // the low side of a slope. Unload it as the other paw approaches,
        // before the pelvis has to drop to keep the rear leg planted.
        float reachLimit=.139f-.011f*run-.052f*r.grade;
        bool early=crossing && opposite.Remaining<=.113f ||
                   local.z>reachLimit && opposite.Remaining<=Lerp(.093f,.181f,run);
        // Turn on the supporting foot before transferring the load.
        bool handoff=!opposite.swinging || speed>.16f;
        if(!leg.swinging && handoff && (r.due<=0 || early)){
            if(!moving && !opposite.swinging && error<.010f){
                float otherError=Offset(opposite,HomeFoot(here,yaw,-r.next),yaw);
                if(otherError>=.010f)r.next=-r.next;
            }else if(moving || !opposite.swinging){
                bool first=r.due<-.01f || r.pace<.15f;
                float interval=!moving?.192f:first?Min(.152f,period*.77f):period;
                if(moving && !opposite.swinging && speed>.28f){
                    float rear=(Around(-yaw)*(opposite.point-Horizontal(here))).z;
                    interval=Min(interval,Max(.114f,(.144f-.066f*r.grade-rear)/speed));
                }
                leg.swinging=true;
                leg.elapsed=0;
                leg.span=interval*(first || !moving?.93f:Lerp(.99f,1.49f,run));
                r.beat=0;
                r.due=interval+Clamp(r.due,-dt,0);
                r.next=-r.next;
            }
        }
        r.beat=Min(1,r.beat+dt/period);
        Swing(ref r.left,-1,here,yaw,velocity,turn,dt,period,run,moving,r.grade);
        Swing(ref r.right,1,here,yaw,velocity,turn,dt,period,run,moving,r.grade);
        float response=1-Exp(-dt*14);
        r.pace=Lerp(r.pace,Max(Clamp01(speed/(TrailMotor.WalkSpeed*.915f)),Clamp01(Abs(turn)/465f)*.63f),response);
        r.turn=Lerp(r.turn,Clamp(turn/245f,-1,1),1-Exp(-dt*11));
        r.run=Lerp(r.run,run,response);
        r.brake=Lerp(r.brake,0,1-Exp(-dt*8))+Clamp(speed-r.lastSpeed,-.75f,.75f);
        r.lastSpeed=speed;
        var split=Around(-yaw)*(r.left.point-r.right.point);
        float wave=Clamp(-split.z/Lerp(.268f,.331f,run),-1,1);
        float sway=Clamp((r.left.lift-r.right.lift)/Lerp(.047f,.12f,run),-1,1);
        float bounce=Lerp(Clamp01((r.left.lift+r.right.lift)/.047f),.5f+.5f*Cos(2*PI*(r.beat-.08f)),run);
        Spring(ref r.drive,ref r.speed,new Vector4(wave,sway,bounce,r.turn),38,.92f,dt);
        Spring(ref r.follow,ref r.followSpeed,r.drive,22,.74f,dt);
        Spring(ref r.tips,ref r.tipSpeed,r.follow,16,.73f,dt);
    }

    // The pad extends 109 mm in front of the ankle and 58 mm behind it.
    // Fit the loaded portion, then seat the oriented sole on the highest
    // terrain contact. The small offsets below are measured pad and toe
    // heights in the shared Traveler mesh, in metres.
    static Sole Fit(TrackFoot foot,Vector3 origin,Quaternion inverse,TrailGround ground,out Quaternion boot){
        var axis=Around(foot.yaw);
        Vector3 p=foot.point;
        float H(Vector3 point)=>ground==null?origin.y:ground.Height(point.x,point.z);
        var cross=axis*new Vector3(.033f,0,0);
        var along=axis*Vector3.forward;
        float l=H(p-cross),r=H(p+cross),a=H(p-.085f*along),b=H(p+.027f*along);
        var slope=Vector3.ClampMagnitude(new Vector3((r-l)/.066f,0,(b-a)/.112f),.25f);
        float lift=foot.lift*(1-.46f*Ease(.001f,.049f,H(p)-origin.y)-.078f*Ease(.2f,.4f,slope.magnitude));
        var normal=(Vector3.up-slope).normalized;
        var tilt=Quaternion.FromToRotation(Vector3.up,normal);
        float swing=Ease(0,.029f,foot.lift);
        var shoe=Quaternion.Slerp(tilt,Quaternion.identity,swing*.21f)*Quaternion.Euler(foot.pitch*(1-1.32f*slope.magnitude),0,0);
        var support=axis*shoe;
        boot=inverse*support;
        lift*=1-.24f*swing;
        float sole=float.NegativeInfinity;
        void Touch(float x,float z,float h){
            var v=support*new Vector3(x,h-.06f,z);
            sole=Max(sole,H(p+v)-v.y);
        }
        Touch(0,-.086f,.001f);
        Touch(0,-.055f,-.00025f);
        Touch(0,-.021f,-.00025f);
        Touch(0,.021f,0);
        for(int side=-1;side<=1;side+=2){
            Touch(.027f*side,-.078f,.0021f);
            Touch(.038f*side,-.0845f,.0031f);
            Touch(.032f*side,-.025f,.001f);
            Touch(.025f*side,-.049f,.0006f);
            Touch(.031f*side,-.012f,.0014f);
            Touch(.020f*side,.017f,.0012f);
        }
        p.y=sole+.00042f+lift;
        var goal=inverse*(p-origin);
        return new Sole{goal=goal,advance=-goal.z,lift=lift,pitch=foot.pitch};
    }

    // The fastest pivot can lift and land in less than one long display
    // frame. Show the roll onto the toe once, without slowing the gait clock
    // or moving the actual support point on the following frame.
    static TrackFoot Landing(TrackFoot before,ref TrackFoot now,bool otherUp){
        now.touchdown=!before.swinging&&!now.swinging&&(now.point-before.point).sqrMagnitude>.0004f;
        var sample=now;
        if(now.touchdown){
            sample.pitch=-9f;
            sample.lift=otherUp?0:.009f;
        }
        return sample;
    }

    public void Roam(float dt,Vector3 velocity,float turnRate,TrailGround ground){
        if(!Ready)return;
        ref var r=ref ramble;
        var origin=transform.position;
        float yaw=transform.eulerAngles.y;
        var inverse=Quaternion.Inverse(transform.rotation);
        velocity.y=0;
        if(!r.valid || Horizontal(origin-r.root).sqrMagnitude>.09f || Abs(DeltaAngle(r.yaw,yaw))>86){
            r=new RambleState{valid=true,root=origin,yaw=yaw,next=-1};
            r.left=new TrackFoot{point=HomeFoot(origin,yaw,-1),yaw=yaw};
            r.right=new TrackFoot{point=HomeFoot(origin,yaw,1),yaw=yaw};
        }
        if(ground!=null){
            float dx=ground.Height(origin.x+.102f,origin.z)-ground.Height(origin.x-.102f,origin.z);
            float dz=ground.Height(origin.x,origin.z+.102f)-ground.Height(origin.x,origin.z-.102f);
            r.grade=Ease(.016f,.081f,Sqrt(dx*dx+dz*dz));
        }else r.grade=0;
        dt=Clamp(dt,0,.1f);
        var oldL=r.left;var oldR=r.right;
        int n=CeilToInt(dt*120);
        for(int i=1;i<=n;i++){
            float w=(float)i/n;
            AdvanceRoam(Vector3.Lerp(r.root,origin,w),LerpAngle(r.yaw,yaw,w),velocity,turnRate,dt/n);
        }
        r.root=origin;r.yaw=yaw;
        footL=Fit(Landing(oldL,ref r.left,r.right.swinging),origin,inverse,ground,out var left);
        footR=Fit(Landing(oldR,ref r.right,r.left.swinging),origin,inverse,ground,out var right);
        highestMiss=0;
        float pace=r.pace,run=r.run,wave=r.drive.x,sway=r.drive.y;
        // Read the bank under the hips. The underside of a rolling paw
        // rises even on a flat floor and must not tip the whole spine.
        var across=transform.right*.089f;
        float bank=ground==null?0:ground.Height(origin.x+across.x,origin.z+across.z)-ground.Height(origin.x-across.x,origin.z-across.z);
        float slopeRoll=Clamp(Atan2(bank,.178f)*Rad2Deg,-13.4f,13.4f);
        r.roll=Lerp(r.roll,slopeRoll,1-Exp(-dt*18));
        float ease=(1-pace)*(1-r.grade), rest=Sin(1.39f*r.clock)*ease;
        float roll=sway*(1.69f-.74f*run)*(1-.9f*r.grade)+r.roll+rest*1.62f;
        float twist=-wave*(5.8f+2.4f*run)-2.6f*rest;
        // Settle into the receiving leg *before* full ankle extension.
        // A soft arc spans both contacts instead of copying toe height.
        float contact=.5f-.5f*Cos(2*PI*(r.beat-.015f));
        float air=.5f+.5f*Cos(2*PI*(r.beat+.042f));
        float rise=Lerp((-.033f+.019f*contact)*pace,-.046f+.026f*air,run)-.007f*r.grade*pace;
        rise+=Max(0,Min(.003f,Max(footL.goal.y,footR.goal.y)-.129f)-rise)*r.grade;
        rise-=.007f*ease+.0025f*rest*rest;
        var hips=new Vector3((.015f-.005f*run)*sway+.012f*rest,rise,-.004f*run);
        Land(hips,roll,twist,pace+6.9f*run);
        // Spend airborne clearance before lowering the hips. Never move a
        // support point or scale either leg to solve a reach constraint.
        Sole Lift(int k,Sole foot,bool free){
            float reach=Reach(k,foot);
            float released=free?Ease(.045f,.115f,-foot.advance):0;
            float extra=Min(.032f,reach)*Max(released,Ease(0,.006f,foot.lift));
            foot.goal.y+=extra;
            foot.lift+=extra;
            return foot;
        }
        footL=Lift(Minus,footL,r.left.swinging);footR=Lift(Plus,footR,r.right.swinging);
        hips.y-=Max(Reach(Minus,footL),Reach(Plus,footR));
        Land(hips,roll,twist,pace+6.9f*run);
        // On a steep cross-slope leave room for the high-side cuff.
        float freeFold=.058f+.064f*run*(1-r.grade);
        Sole Fold(int k,Sole foot){
            float compression=foot.goal.y-position[k].y+.281f;
            float relax=Min(Max(0,compression-freeFold),.49f*foot.lift);
            foot.goal.y-=relax;
            foot.lift-=relax;
            return foot;
        }
        footL=Fold(Minus,footL);footR=Fold(Plus,footR);
        Leg(Minus,footL,-1);Aim(Minus+2,left);
        Leg(Plus,footR,1);Aim(Plus+2,right);
        RoamFold(Minus,37);RoamFold(Plus,39);
        r.tail=Lerp(r.tail,Ease(.03f,-.075f,footL.advance),1-Exp(-dt*17));
        WalkBody(roll,twist,ground);
    }

    // Tilt from the hips as well as the chest, then solve each leg against
    // its planted paw. This carries the back fur and tail with the pelvis.
    void Land(Vector3 hips,float roll,float twist,float pitch){
        Set(0,Quaternion.Euler(-pitch,twist,roll),hips);
        Set(Minus,Quaternion.identity);Set(Plus,Quaternion.identity);
    }

    // Transfer the ankle rotation through the two existing volume drivers.
    // The high-side cuff opens away from the sewn centre, with less torsion
    // in the upper fabric than the turning paw. The mesh remains unchanged.
    void RoamFold(int k,int b){
        float crush=position[k+2].y-position[k].y+.281f;
        int side=k==Minus?-1:1;
        float open=Ease(.025f,.065f,crush);
        float hill=Ease(.012f,.11f,side*(rotation[0]*Vector3.right).y);
        float angle=side*(rotation[k+2]*Vector3.forward).x;
        float pivot=Ease(.021f,.342f,angle);
        float tucked=Ease(.11f,.41f,-angle)*Ease(.01f,.037f,crush)*hill;
        float fold=Ease(.026f,.049f,crush)*hill*(1-Ease(.051f,.061f,crush));
        float behind=position[k+2].z-position[k].z;
        float travel=Clamp(behind/.078f,-1,1)*open*hill;
        // On the uphill leg the front pleat is compressed at heel strike.
        // After the hip passes over the ankle, let that pleat roll back with
        // the heel. A toe-out step also needs room on the inside of the cuff.
        float flare=fold*Ease(.34f,.46f,angle)*Ease(.02f,.045f,-behind);
        float trailing=hill*Ease(.026f,.05f,crush)*Ease(.006f,.043f,behind);
        float drag=trailing*Ease(-.02f,.175f,angle);
        float heel=trailing*Ease(.035f,.06f,behind)*Ease(-.13f,-.32f,angle);
        // On a cross-slope, a raised ankle also tips the trailing pleat.
        // Let the lower fold roll as the paw reaches forward; when the knee
        // passes over the foot, settle its inner edge away from the seam.
        float bank=side*(rotation[k+2]*Vector3.right).y;
        float lead=hill*Ease(.115f,.182f,bank)*Ease(.021f,.036f,crush)*Ease(.013f,.059f,-behind)*(1-Ease(.04f,.26f,angle));
        float under=hill*Ease(.125f,.18f,bank)*Ease(.045f,.055f,crush)*(1-Ease(.16f,.28f,Abs(angle)))*(1-Ease(.014f,.035f,Abs(behind)));
        void Span(int j,float part){
            var p=Vector3.Lerp(At(0,bind[j]),At(k+2,bind[j]),part);
            var orient=Quaternion.Slerp(rotation[0],rotation[k+2],part);
            if(j==b){
                p.y+=(.009f+.003f*hill)*open;
                orient=Quaternion.Euler(0,-side*(3.6f*pivot+.69f*travel),(-1.8f*open+1.6f*pivot)*side)*orient;
            }else{
                p.x+=side*(open*(.009f+hill*.0075f)+Max(0,.083f-side*position[k+2].x)*.35f);
                p.x+=side*(.0019f*fold+.00047f*open*hill);
                p.y-=open*.001f+.0019f*fold;
                orient=Quaternion.Euler(-1.32f*fold-.58f*travel,-side*(4.4f*pivot+.87f*fold+2.01f*travel+2.5f*flare),side*2.33f*fold)*orient;
            }
            // Keep the back of the cuff out of the tail attachment when
            // the uphill paw turns in and the hip compresses the fabric.
            float unwind=j==b?4.5f:9.5f;
            p.z-=(j==b?.003f:.006f)*tucked;
            orient=Quaternion.Euler(0,side*unwind*tucked,0)*orient;
            if(drag>0||heel>0){
                float flex=j==b?drag:2*drag+5.25f*heel;
                orient=Quaternion.Euler(-flex,-side*(j==b?drag:3*drag),0)*orient;
            }
            if(j!=b&&(lead>0||under>0)){
                orient=Quaternion.Euler(3*lead,5.6f*side*lead,1.15f*side*under)*orient;
                p+=new Vector3(.0025f*side,-.0021f,.00085f)*under;
            }
            int parent=parents[j];
            var inv=Quaternion.Inverse(rotation[parent]);
            Set(j,inv*orient,inv*(p-position[parent])-(bind[j]-bind[parent]));
        }
        Span(b,.394f);
        Span(b+1,.785f);
    }

    // The soft arm's weights overlap on both sides of the elbow. Orient
    // that control along the bend bisector and carry the paw along the
    // second span. A rigid rotation of the whole elbow folds the biceps.
    void SwingPaw(int a,int s,float beat,float delay,float high,float drift,float breath,float turn,float pace,float run){
        float swing=Lerp(beat,delay,.16f+.12f*pace);
        float rear=Max(0,-swing);
        float front=Max(0,swing);
        float arc=(13f+20.2f*run)*swing-6.1f*pace-.6f*run+1.9f*drift+.43f*high;
        float bend=8.6f*pace+60f*run+13f*run*front+6.4f*delay+2.7f*(delay-beat)+1.37f*breath+.18f*high;
        var slide=Quaternion.Euler(0,s*(3.8f+2.4f*run)*swing,s*(.44f*breath+1.2f*rear));
        var top=Quaternion.Euler(arc,-s*(6*front+3*run*front+6*rear)-3*turn,
            s*(3.3f*pace+2f*run+5*rear+.84f*drift+.25f*high));
        var collar=slide*Quaternion.Slerp(Quaternion.identity,top,.09f);
        var upper=slide*top;
        var fore=upper*Quaternion.Euler(bend,s*(1.6f*pace+2.6f*run),-s*(1.4f*pace+4*run));
        var paw=fore*Quaternion.Euler(1.3f*drift+3.8f*(delay-beat)+2.5f*run,0,-s*run);
        // The welded shoulder rolls about the junction of the chest and
        // sleeve, slightly outboard and below the clavicle articulation.
        var socket=new Vector3(.079f*s,.633f,-.025f);
        var cap=new Vector3(.084f*s,.628f,-.027f);
        var seat=socket+new Vector3(.0018f*s*Abs(swing),.002f*rear,-.006f*swing);
        var hinge=seat+collar*(cap-socket)+new Vector3(0,0,-.005f*front);
        var elbow=hinge+upper*(bind[a+5]-cap);
        var wrist=elbow+fore*(bind[a+6]-bind[a+5]);
        void Drive(int i,Vector3 point,Quaternion local){
            int p=parents[i];
            var inv=Quaternion.Inverse(rotation[p]);
            Set(i,inv*rotation[2]*local,inv*(At(2,point)-position[p])-(bind[i]-bind[p]));
        }
        Drive(a+3,seat+collar*(bind[a+3]-socket),collar);
        Drive(a+4,hinge+upper*(bind[a+4]-cap),upper);
        Drive(a+5,elbow,Quaternion.Slerp(upper,fore,.40f));
        Drive(a+6,wrist,paw);
        TurnPadIn(a,s,1);
    }

    void WalkBody(float roll,float twist,TrailGround ground){
        ref var r=ref ramble;
        float t=r.clock,pace=r.pace,run=r.run,turn=r.turn;
        float wave=r.drive.x,lag=r.follow.x;
        float b=Sin(t*2.361f),gust=Sin(t*3.06f+.83f),slow=Sin(t*1.42f);
        float ease=1-pace, glance=ease*Range(.6f,1.24f,1.95f,2.7f,Repeat(t,8.91f));
        float lean=7.1f*pace+23.3f*run+Clamp(r.brake,-.85f,.85f)*4f+1.45f*pace*(1-r.drive.z)+1.5f*ease;
        float h=turn*10f+slow*(2-.99f*pace)+glance*6.3f;
        float nod=(r.drive.z-r.follow.z)*2.97f+.88f*b+glance*2.4f;
        float tilt=turn*(1.7f+run*1.08f)+.71f*gust+2.8f*glance;
        Set(1,Quaternion.Euler(-lean*.63f+2.3f*run+.32f*b,-twist*.97f+h*.141f,-roll*.79f+.4f*tilt));
        Set(2,Quaternion.Euler(-lean*.37f+4.3f*run+.41f*b,-twist*.78f+h*.183f,-roll*.46f+.28f*tilt),
            Vector3.up*(.00188f*b));
        Set(3,Quaternion.Euler(.38f*nod+.23f*lean,.263f*h,.071f*tilt));
        Set(4,Quaternion.Euler(.62f*nod+.49f*lean+3.5f*run,.413f*h+.54f*twist,.249f*tilt));
        // Keep the face level while the shoulders swing below it. Leave
        // enough bank for intentional turns, idle glances and uneven ground.
        var axis=rotation[4]*Vector3.up;
        float steady=pace*(1-.65f*Abs(turn))*(1-.76f*r.grade);
        Aim(4,Quaternion.AngleAxis(Atan2(axis.x,axis.y)*Rad2Deg*.61f*steady,Vector3.forward)*rotation[4]);
        Set(5,Quaternion.Euler(2.9f*pace+5.9f*run-2.7f*r.follow.z,-2.67f*r.tips.y,-1.03f*r.tips.x));
        Set(6,Quaternion.Euler(1.8f*pace+2.9f*(r.follow.z-r.tips.z),-3.4f*r.tips.y,1.25f*gust));
        float clear=Max(r.tail,.72f*Ease(.001f,-.107f,Min(footL.advance,footR.advance)));
        Set(7,Quaternion.Euler(0,5.4f+12.1f*pace+8.4f*clear-3.33f*slow+5.2f*r.tips.y+4.5f*r.tips.x-9f*turn,
           2.5f*gust-3.12f*clear-8.5f*run-3.5f*r.follow.z),Vector3.forward*(.027f+.034f*pace+.035f*clear));
        Set(8,Quaternion.Euler(0,-4.12f*slow+5.87f*r.tips.y,3.24f*gust-9f*r.tips.z-6f*run));
        // Keep the underside of the tail clear of a rising bank behind us.
        if(ground!=null){
            float raise=0;
            for(int i=0;i<4;i++){
                float u=i/3f;
                var v=transform.TransformPoint(At(i<2?7:8,new Vector3(-.106f-.185f*u,.068f,.159f)));
                raise=Max(raise,ground.Height(v.x,v.z)+.018f-v.y);
            }
            if(raise>0){
                var q7=Quaternion.Inverse(rotation[0])*rotation[7];
                var q8=Quaternion.Inverse(rotation[7])*rotation[8];
                var lift=Quaternion.Inverse(rotation[0])*(position[7]-position[0])-(bind[7]-bind[0]);
                Set(7,Quaternion.Euler(0,0,-136f*raise)*q7,lift+Vector3.up*(.72f*raise));
                Set(8,q8);
            }
        }
        float k=Repeat(t,8.91f);
        for(int s=-1;s<=1;s+=2){
            int a=s<0?Minus:Plus;
            float swing=s*wave, trail=s*lag;
            float high=Max(0,s*roll-.65f);
            float drift=Sin(t*1.37f+.47f*s);
            SwingPaw(a,s,swing,trail,high,drift,b,turn,pace,run);
            float flick=Pulse(k,4.13f+s*1.48f,.174f,.274f)-.52f*Pulse(k,4.47f+s*1.48f,.18f,.24f);
            float bend=r.follow.z-r.drive.z;
            float drag=r.follow.w-turn;
            Set(a+7,Quaternion.Euler(6.5f*bend-2.2f*pace+12.5f*run+4.5f*flick+.83f*gust,0,2.7f*drag-4.33f*s*flick+1.17f*r.follow.y));
            Set(a+8,Quaternion.Euler(9.4f*(r.tips.z-r.follow.z)+5.4f*run+4.2f*flick,-1.24f*slow,
                2.23f*(r.tips.w-r.follow.w)-3.63f*s*flick+1.19f*r.tips.y));
            float turnAway=Max(0,-s*h);
            float inside=Max(0,-s*tilt);
            float arc=Max(0,swing);
            float outward=s*(.51f+.52f*pace+1.64f*arc);
            float plumb=-.69f*tilt+r.follow.y*.91f;
            float guard=s*Max(0,s*(.52f*h+plumb))*.64f;
            Fall(a,s,1,1.61f+1.53f*pace+5.5f*arc+.52f*turnAway+1.5f*run+.31f*high,0,
                 new Vector3(-.65f*nod,-.601f*h+s*2.2f*arc,plumb-outward-guard+.96f*drag-s*.11f*turnAway),
                 new Vector3(.57f*inside+.49f*slow,-.15f*h,.51f*r.tips.y-1.6f*s*arc+.47f*gust+.55f*outward-.88f*drag+s*.38f*inside),
                 new Vector3(.42f*b+pace*.72f,-.143f*h,1.17f*slow+r.tips.y*1.21f),
                 new Vector3(1.98f*gust+2.36f*bend,-h*.277f,1.81f*r.tips.y));
            Set(a+13,Quaternion.Euler(-4.62f*s*r.follow.y,0,-r.tips.y*2.22f));
        }
        float close=Max(Pulse(k,2.283f,.081f,.126f,.046f),Pulse(k,6.107f,.086f,.163f,.023f));
        Send(new Vector4(close,1f,-.168f*turn-.113f*glance-.078f*Range(3.61f,3.96f,4.85f,5.19f,k),-.023f*pace));
    }
}
