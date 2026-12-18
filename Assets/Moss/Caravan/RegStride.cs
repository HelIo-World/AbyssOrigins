using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// Reg and Riko. Blender owns the rhythm of the body, the planes of the shoulders,
// the arc of the hands and the profiles of the boots. The motor owns travel.
public sealed partial class ExpeditionActor {
    public TextAsset regStride, rikoStride;
    TextAsset StrideAsset=>mantle?regStride:rikoStride;
    struct Reading {
        public Vector3 offset;
        public float grip;
        public Quaternion[] rotation;
        public Vector3 boot;
        public Reading(BinaryReader b){
            offset=new Vector3(b.ReadSingle(),b.ReadSingle(),b.ReadSingle());
            grip=b.ReadSingle();
            rotation=new Quaternion[13];
            for(int i=1;i<=12;i++)
                rotation[i]=new Quaternion(b.ReadSingle(),b.ReadSingle(),b.ReadSingle(),b.ReadSingle());
            boot=new Vector3(b.ReadSingle(),b.ReadSingle(),b.ReadSingle());
        }
    }
    sealed class Take {
        readonly Reading[] frame;
        public readonly float seconds;
        public Take(BinaryReader b){
            int count=b.ReadInt32();
            seconds=b.ReadSingle();
            if(count<2||count>2000||seconds<=0)throw new InvalidDataException("Reg action samples");
            frame=new Reading[count+1];
            for(int n=0;n<=count;n++)frame[n]=new Reading(b);
        }
        // Filter around the loop seam once, never on the planted feet.
        // A game stride is faster than the authored take. Catch the weight
        // on the pelvis and let the spine absorb it on the way to the eyes.
        public void Balance(bool running){
            int n=frame.Length-1;
            var source=(Reading[])frame.Clone();
            Vector3 centre=default;
            for(int i=0;i<n;i++)centre+=source[i].offset/n;
            // Reduce lean in the travel plane, independently of shoulder
            // counter-rotation. With forward pitch, damping local roll alone
            // still sweeps the helmet across the screen on every step.
            Quaternion Upright(Quaternion q,float turn,float bank){
                var up=q*Vector3.up;
                var flat=Quaternion.AngleAxis((turn-1)*DeltaAngle(0,q.eulerAngles.y),Vector3.up)*q;
                var v=flat*Vector3.up;
                float correct=Atan2(v.x,v.y)-bank*Atan2(up.x,up.y);
                return Quaternion.AngleAxis(correct*Rad2Deg,Vector3.forward)*flat;
            }
            for(int i=0;i<n;i++){
                // Symmetric raised cosine in phase space, independent of FPS.
                var rot=new Quaternion[13];
                Vector3 offset=default;
                for(int j=1;j<=12;j++){
                    float span=j<=4?.161f:.082f;
                    int radius=Max(1,RoundToInt(n*span));
                    // Let the forearm and wrist follow the upper arm.
                    float lag=j<=4?0:Max(0,(j-5)%4-1)*.012f;
                    int mid=i-RoundToInt(lag*n);
                    var refQ=source[i].rotation[j];
                    Vector4 sum=default;
                    for(int k=1-radius;k<radius;k++){
                        var sample=source[(mid+k+n)%n];
                        float w=(1+Cos(k*PI/radius))/(2*radius);
                        if(j==1)offset+=w*sample.offset;
                        var q=sample.rotation[j];
                        if(Quaternion.Dot(refQ,q)<0)w=-w;
                        sum+=w*new Vector4(q.x,q.y,q.z,q.w);
                    }
                    rot[j]=new Quaternion(sum.x,sum.y,sum.z,sum.w).normalized;
                }
                Vector3 amplitude=running?new Vector3(.44f,.79f,.84f):new Vector3(.54f,.90f,.93f);
                frame[i].offset=centre+Vector3.Scale(offset-centre,amplitude);
                // Begin accepting weight before heel strike instead of
                // waiting for the ankle limit to force a one-frame dip.
                float catchWeight=.5f+.5f*Cos(4*PI*i/n+.36f);
                frame[i].offset.y-=(running?.0037f:.0056f)*catchWeight*catchWeight*catchWeight;
                var pelvis=rot[1];
                var chest=pelvis*rot[2];
                var neck=chest*rot[3];
                var head=neck*rot[4];
                var p=Upright(pelvis,.91f,.69f);
                var c=Upright(chest,running?.71f:.80f,running?.22f:.36f);
                var b=Upright(neck,.57f,.31f);
                var h=Upright(head,.39f,.26f);
                rot[1]=p;
                rot[2]=Quaternion.Inverse(p)*c;
                rot[3]=Quaternion.Inverse(c)*b;
                rot[4]=Quaternion.Inverse(b)*h;
                frame[i].rotation=rot;
            }
            // The last boot sample is the end of its flight, not the start.
            frame[n].rotation=frame[0].rotation;
            frame[n].offset=frame[0].offset;
        }
        public Cursor Read(float u){
            float q=Clamp01(u)*(frame.Length-1);
            int i=Min((int)q,frame.Length-2);
            return new Cursor{a=frame[i],b=frame[i+1],t=q-i};
        }
    }
    struct Cursor {
        public Reading a,b;
        public float t;
        public Vector3 Offset=>Vector3.Lerp(a.offset,b.offset,t);
        public Vector3 Boot=>Vector3.Lerp(a.boot,b.boot,t);
        public float Grip=>Lerp(a.grip,b.grip,t);
        public Quaternion At(int k)=>Quaternion.Lerp(a.rotation[k],b.rotation[k],t);
    }
    struct SoleState {
        public Vector3 point;
        public float yaw,roll,lift,travel;
        public bool swinging;
    }
    Take watch,stride,dash;
    readonly SoleState[] soles=new SoleState[2];
    readonly Quaternion[] shoeRotation=new Quaternion[2];
    readonly float[] ribbon=new float[2];
    float pivotStep,grip,load,previousSpeed,release,accel,coast,trail,trailSpeed,carry;
    bool moving;
    int gather;
    float recovery,duration,paceBlend,runBlend;
    // The extra distance comes mostly from flight. Keep the loaded part
    // of each step inside ankle reach at the faster travel speed.
    float ContactPhase=>Lerp(.553f,.313f,rush);
    static readonly int GripId=Shader.PropertyToID("_RegGrip");
    Vector3 AtRest(int side){
        var p=joints[15+side*4];p.y=0;
        // Keep Riko's stagger, but bring each heel 6 mm under its hip.
        if(!mantle)p.x-=(2*side-1)*.006f;
        return p;
    }
    void ResetStride(){
        if(watch==null){
            using var s=new BinaryReader(new MemoryStream(StrideAsset.bytes));
            if(s.ReadUInt32()!=0x31534752)throw new InvalidDataException("Stride action header");
            watch=new Take(s);stride=new Take(s);dash=new Take(s);
            stride.Balance(false);dash.Balance(true);
        }
        for(int i=0;i<2;i++)soles[i]=new SoleState{point=AtRest(i)};
        ribbon[0]=ribbon[1]=0;
        pivotStep=grip=load=previousSpeed=release=accel=coast=trail=trailSpeed=carry=0;
        moving=false;gather=-1;recovery=duration=paceBlend=runBlend=0;
    }
    static Quaternion Yaw(float angle)=>Quaternion.AngleAxis(angle,Vector3.up);
    static float FollowValue(float a,float b,float k,float dt)=>Lerp(a,b,1-Exp(-k*dt));
    // Keep support points in the frame of the travelling root. Subtract
    // exactly its measured displacement, including steering and braking.
    void MoveSoles(float dt,Vector3 travel,float rate,float speed,float turn,bool drive){
        pivotStep=Max(Ease(144,340,Abs(turn)),MoveTowards(pivotStep,0,dt*4.6f));
        float degrees=dt*turn;
        var inverse=Yaw(-degrees);
        for(int side=0;side<2;side++){
            ref var s=ref soles[side];
            s.point=inverse*s.point-travel;
            s.yaw=DeltaAngle(0,s.yaw-degrees);
        }
        if(!drive){Recover(dt);return;}
        float steer=Ease(80,330,Abs(turn));
        // Narrow tracks in a straight line. Restore the extra room before
        // the trailing boot swings through on a turn.
        float bend=Ease(20,130,Abs(turn));
        float track=mantle?.074f:Lerp(.064f-.002f*rush,.077f,bend);
        float inner=mantle?.068f:Lerp(.061f,.068f,bend);
        float hold=ContactPhase;
        for(int k=0;k<2;k++){
            ref var s=ref soles[k];
            int sign=2*k-1;
            float u=Repeat(phase+.5f*k,1);
            bool air=u>=hold;
            float v=air?InverseLerp(hold,1,u):u/hold;
            float TimeAt(float h)=>air?Lerp(h,1,v):v*h;
            var boot=Vector3.Lerp(stride.Read(TimeAt(.60f)).Boot,dash.Read(TimeAt(.338f)).Boot,rush);
            // Only the foot in flight can re-aim at the next foothold.
            if(air||s.swinging){
                // On the tick crossing heel strike, u already includes a
                // fraction of the support phase. Preserve that displacement.
                float remaining=(air?1-u:-u)/rate;
                float lead=remaining+hold*.5f/rate;
                float az=Clamp(turn*lead,-36,36);
                float span=Min(.172f,speed*hold*.5f/rate)*(1-.29f*pivotStep);
                // The heel arrives ahead of the knee. Switch the target only
                // in flight so the planted boot rolls without sliding back.
                // A longer support span already places the heel farther forward.
                float reach=Min(mantle?.095f:.073f,(mantle?.221f:.197f)-span)*rush*(1-pivotStep)*Ease(.37f,1.12f,speed);
                // On a bend, leave room for the hips to bank into the turn.
                float forward=span+speed*remaining+reach*(1-.43f*Abs(lean));
                Vector3 target=Yaw(az)*new Vector3(sign*track,0,-.003f)
                              +Yaw(az*.5f)*Vector3.back*forward;
                float x=Clamp(sign*target.x,inner,.107f);
                target.x=sign*x;
                // On a running stride the rear foot sweeps back on release.
                // A signed travel curve separates this from forward recovery.
                float progress=air?Clamp(boot.z,-.3f,1):1;
                float factor=Clamp((progress-s.travel)/Max(.00001f,1-s.travel),-.12f,1);
                if(!air)factor=1;
                Vector3 old=s.point;
                s.point=Vector3.LerpUnclamped(old,target,factor);
                // Curve the passing boot clear of the opposite greave.
                if(air){
                    float arc=Sin(v*PI);
                    float lane=inner+.001f+arc*((mantle?.008f:Lerp(.004f,.008f,bend))+.015f*steer);
                    s.point.x=sign*Lerp(sign*s.point.x,Max(lane,sign*s.point.x),Ease(0,.24f,v));
                    s.point.z=Min(s.point.z,.205f+.173f*rush);
                }
                s.yaw=LerpAngle(s.yaw,az*.76f,factor);
                s.travel=air?progress:0;
            }
            s.swinging=air;
            float action=Max(.48f*steer,Min(1,speed/.38f));
            float brake=Ease(.1f,.72f,-accel);
            // A hard reversal can rotate more than 90 degrees during a
            // single planted step. Unweight the heel and replant sideways
            // before the toe or heel sweeps through the opposite greave.
            float roll=boot.x*action;
            if(pivotStep>0){
                s.yaw=Clamp(s.yaw,-32,32);
                float angle=sign*Sin(s.yaw*Deg2Rad);
                float edge=mantle?.062f+Max(.087f*angle,-.042f*angle):.064f+Max(.111f*angle,-.06f*angle);
                float inside=sign*s.point.x-edge;
                float pivot=pivotStep*Ease(.018f,0,inside);
                if(!air)roll=Lerp(roll,angle>0?10f:-13f,pivot);
                s.point.x=sign*Max(edge,Min(.152f,sign*s.point.x));
                s.point.z=Clamp(s.point.z,-.195f,.193f+.03f*rush);
            }
            s.roll=MoveTowards(s.roll,roll,dt*Lerp(615,342,brake));
            s.lift=MoveTowards(s.lift,Max(0,boot.y)*.001f*action,dt*Lerp(1.34f,.86f,brake));
        }
    }
    void Recover(float dt){
        // Finish the airborne step first. Let the trailing boot take one
        // shorter step if still extended. No reset to a mirrored stance.
        if(gather<0){
            // A wide last plant used to fall inside the 31 mm dead zone,
            // so a stopped scout kept one boot on the running track.
            float best=mantle?.031f:.006f;
            for(int k=0;k<2;k++){
                var foot=soles[k];
                float need=Max(Vector3.Distance(foot.point,AtRest(k)),Abs(foot.yaw)*.0014f);
                float score=need+foot.lift*2+(foot.swinging?.12f:0);
                if(score>best){
                    gather=k;best=score;
                    duration=Clamp(.122f+need*.51f,.128f,.247f);
                    recovery=0;
                }
            }
        }
        for(int k=0;k<2;k++){
            ref var s=ref soles[k];
            s.swinging=false;s.travel=0;
            s.roll=MoveTowards(s.roll,0,dt*360);
            if(gather!=k){s.lift=MoveTowards(s.lift,0,dt*.75f);continue;}
            float last=Ease(0,duration,recovery);
            recovery+=dt;
            float v=Ease(0,duration,recovery);
            float f=v>=1?1:(v-last)/Max(1-last,.000001f);
            s.point=Vector3.Lerp(s.point,AtRest(k),f);
            s.yaw=LerpAngle(s.yaw,0,f);
            float gatherLift=mantle?1:Lerp(.32f,1,Ease(.128f,.154f,duration));
            s.lift=MoveTowards(s.lift,Sin(PI*v)*(.017f+.014f*coast)*gatherLift,dt*.87f);
            if(v>=1){gather=-1;s.lift=0;s.point=AtRest(k);s.yaw=0;}
        }
    }
    void AdvanceStride(float dt,Vector3 delta,float turn,float speed){
        int hero=mantle?1:2;
        float ratio=GalleryWalk.TravelScale(hero)/GalleryWalk.WorldScale(hero);
        float walking=TrailMotor.WalkSpeed*ratio,running=TrailMotor.RunSpeed*ratio;
        float pivot=Ease(46,300,Abs(turn));
        bool drive=speed>.023f||Abs(turn)>68;
        if(drive&&!moving){
            // Lift the trailing boot. On resuming mid-step prefer the free leg.
            int lead=gather>=0?gather:soles[0].point.z>soles[1].point.z?0:1;
            phase=Repeat(ContactPhase-lead*.5f,1);
            for(int k=0;k<2;k++){soles[k].swinging=false;soles[k].travel=0;}
            gather=-1;release=0;
        }
        if(!drive&&moving){coast=pace;release=0;}
        moving=drive;
        float prior=previousSpeed;
        previousSpeed=FollowValue(prior,speed,16,dt);
        accel=FollowValue(accel,Clamp((speed-prior)*3.35f,-1,1),13,dt);
        if(!moving)release+=dt;
        float strideMix=Ease(walking*1.06f,running*.966f,speed);
        runBlend=MoveTowards(runBlend,strideMix,dt*(moving?3.8f:3.5f));
        rush=SmoothStep(0,1,runBlend);
        float intensity=Max(.48f*pivot,Ease(.012f,walking*.73f,speed));
        paceBlend=MoveTowards(paceBlend,intensity,dt*(drive?4.5f:3.7f));
        pace=SmoothStep(0,1,paceBlend);
        lean=FollowValue(lean,Clamp(turn/222,-1,1),8.7f,dt);
        // Keep the closer steps through the first landing out of a pivot.
        float freq=Lerp(1/stride.seconds,1/dash.seconds,rush);
        freq*=Lerp(.55f,1,Clamp01(speed/walking));
        // Increase cadence once a full stride uses the available leg length.
        // Give both runners some extra reach in flight before speeding up
        // the cycle. The planted boot still follows measured displacement.
        float strideLength=mantle?Lerp(.616f,1.012f,rush):Lerp(.602f,.982f,rush);
        freq=Max(freq,Max(Min(2.5f,speed/strideLength),2.28f*Max(pivot,Sqrt(pivotStep))));
        if(drive)phase=Repeat(phase+dt*freq,1);
        MoveSoles(dt,delta,freq,speed,turn,drive);
        float sink=!drive?coast*Bell(release,.084f,.174f):0;
        load=FollowValue(load,sink,26,dt);
        carry=FollowValue(carry,pace*(.62f+.38f*rush),7.5f,dt);
        // Underdamped hem trailing the shoulder line. It settles after a stop.
        trailSpeed+=((carry-trail)*114f-13.3f*trailSpeed)*dt;
        trail+=trailSpeed*dt;
    }
    float PlantBoot(int k,IPartyGround ground){
        var s=soles[k];
        int hip=13+k*4;
        var rest=joints[hip+2];
        var facing=Yaw(s.yaw);
        // Hold a real heel/toe point while the thick rigid sole rocks.
        float fore=mantle?.094f:.111f,back=mantle?.048f:.060f,soleLength=mantle?.142f:.171f;
        var pivot=new Vector3(0,-rest.y,s.roll>=0?back:-fore);
        var groundPoint=s.point+facing*new Vector3(0,0,pivot.z);
        float pitch=0,height=0;
        if(ground!=null){
            float scale=Max(.1f,transform.lossyScale.y);
            float H(Vector3 p)=>(ground.Height(transform.TransformPoint(p))-transform.position.y)/scale;
            float toe=H(s.point+facing*(Vector3.back*fore));
            float heel=H(s.point+facing*(Vector3.forward*back));
            pitch=Clamp(Atan2(toe-heel,soleLength)*Rad2Deg,-17,17);
            height=Clamp(Lerp(heel,toe,(back-pivot.z)/soleLength),-.077f,.077f);
        }
        shoeRotation[k]=facing*Quaternion.Euler(pitch+s.roll,0,0);
        footAngle[k]=s.roll;
        var goal=groundPoint-shoeRotation[k]*pivot+Vector3.up*(s.lift+height);
        // Correct the baked toe-out around the ankle, after heel / toe
        // placement. Changing the support axis here would kick the boot
        // sideways when the contact point rolls past a flat sole.
        if(!mantle)shoeRotation[k]*=Yaw(k==0?-5f:4f);
        float reach=Vector3.Distance(joints[hip],joints[hip+1])+Vector3.Distance(joints[hip+1],rest);
        // Preserve a slight bend on the receiving leg near full extension.
        reach-=.0026f*rush;
        var socket=pose[1].MultiplyPoint3x4(joints[hip]);
        var d=socket-goal;
        // An airborne boot follows the leg's reach instead of pulling
        // the pelvis down. Give ground contact full authority at heel strike.
        if(s.swinging && s.lift>0){
            var arc=Vector3.ClampMagnitude(d,reach-.00038f);
            d=Vector3.Lerp(d,arc,Ease(0,.006f,s.lift));
            goal=socket-d;
        }
        footGoal[k]=goal;
        return Max(0,d.y-Sqrt(Max(.0324f,reach*reach-d.x*d.x-d.z*d.z))+.00038f);
    }
    void StrideBody(float hello,float wave,float breath,Vector3 look){
        Cursor rest=watch.Read(Repeat(clock/watch.seconds,1));
        var slow=stride.Read(phase);var quick=dash.Read(phase);
        float striding=pace*(1-hello);
        // Speed-dependent pitch is layered over the editable Run. Keep
        // the head looking ahead and let the arms swing clear of the chest.
        float drive=striding*rush;
        grip=Lerp(rest.Grip,Lerp(slow.Grip,quick.Grip,rush),striding)*(1-hello);
        Vector3 hip=Vector3.Lerp(rest.Offset,Vector3.Lerp(slow.Offset,quick.Offset,rush),striding);
        hip.x-=lean*(.008f+.006f*rush)*pace;
        hip.y-=load*.024f+.008f*Abs(accel)+Abs(lean)*.008f;
        hip.z-=.011f*accel+.004f*drive;
        if(gather>=0)hip.x+=(gather==0?1:-1)*.009f*Sin(PI*Clamp01(recovery/duration));
        pose[0]=Matrix4x4.identity;
        Quaternion Beat(int i)=>Quaternion.Slerp(rest.At(i),Quaternion.Slerp(slow.At(i),quick.At(i),rush),striding);
        var hips=Beat(1)*Quaternion.Euler(-2.8f*accel-1.8f*drive,lean*3,lean*1.35f);
        pose[1]=Matrix4x4.Translate(hip)*Around(joints[1],hips);
        float brake=Max(0,-accel);
        float quiet=1-striding;
        float shift=Clamp(rest.Offset.x*53,-1,1)*quiet;
        var chest=Beat(2)*Quaternion.Euler(-4.5f*accel-3.35f*drive-3.6f*load-.76f*breath+1.5f*hello,
            4.6f*lean-7*hello+.6f*breath+.49f*look.y,3.25f*lean-.44f*breath-2.4f*hello);
        var neck=Beat(3)*Quaternion.Euler(1.8f*accel+1.6f*drive-.67f*brake,3.5f*lean+.22f*look.y,1.8f*hello-1.6f*lean);
        var head=Beat(4)*Quaternion.Euler(look.x+.57f*Sin(clock*1.85f)-hello*(3+wave)+2.9f*accel+2.65f*drive,
            1.6f*look.y+lean*4.6f+Sin(clock*1.13f)*1.24f+hello*6,look.z-1.1f*lean+hello*5+.54f*Sin(clock*1.51f));
        pose[2]=pose[1]*Around(joints[2],chest);
        pose[3]=pose[2]*Around(joints[3],neck);
        pose[4]=pose[3]*Around(joints[4],head);
        for(int s=0;s<2;s++){
            int i=5+4*s,sign=2*s-1;
            if(hello>.0001f&&s==1){Arms(s,0,wave,hello,breath,Sin(clock));continue;}
            float turn=sign*lean;
            float follow=Sin(phase*2*PI-.9f)*striding*sign;
            float relax=sign*(3.1f*shift-.4f*look.y)+1.18f*quiet*Sin(clock*2.13f-.78f);
            var collar=Beat(i)*Quaternion.Euler(0,0,sign*.6f*breath-.66f*shift);
            var shoulder=Beat(i+1)*Quaternion.Euler(3*accel+4.2f*drive-5*turn+relax,turn*2,sign*(-.8f*striding+2*Abs(turn)));
            var elbow=Beat(i+2)*Quaternion.Euler(-2*accel+1.3f*follow+breath,0,0);
            var wrist=Beat(i+3)*Quaternion.Euler(-4.5f*accel+1.2f*breath,-1.5f*follow,0);
            pose[i]=pose[2]*Around(joints[i],collar);
            pose[i+1]=pose[i]*Around(joints[i+1],shoulder);
            pose[i+2]=pose[i+1]*Around(joints[i+2],elbow);
            pose[i+3]=pose[i+2]*Around(joints[i+3],wrist);
        }
    }
    // Front strips hang from the collar. Counter the chest tilt, then let
    // each strip clear its own rising knee and settle a little after it.
    void Ribbons(float dt){
        float bend=Asin(Clamp(pose[2].MultiplyVector(Vector3.up).z,-1,1))*Rad2Deg;
        for(int s=0;s<2;s++){
            int i=14+s*4;
            var knee=pose[i].MultiplyPoint3x4(joints[i]);
            float forward=Ease(.025f,.172f,-knee.z);
            float tilt=pace*(1.1f+forward*(7.4f-1.9f*rush)-bend*(1-.17f*rush))+1.55f*carry-1.65f*accel;
            ribbon[s]=FollowValue(ribbon[s],tilt,forward>.62f?31:16,dt);
        }
    }
    // Riko's braids follow the head; the coat is rooted in the chest.
    // Let the pouch and the belt loops react to the actual thigh on their side.
    void ScoutGear(float t,float breath,float hello){
        float u=phase*2*PI;
        float fast=rush*pace;
        float lag=Clamp(trailSpeed*.42f,-1,1);
        float fall=Sin(2*u-.64f)*pace;
        float rock=Sin(u-.46f)*pace;
        for(int s=0;s<2;s++){
            int sign=2*s-1;
            float shoulder=sign*Cos(u-.49f)*pace;
            for(int j=0;j<4;j++){
                float lift=Sin(2*u-.76f*j-.8f)*pace;
                float sway=Sin(u-.63f*j)*pace;
                float loose=Sin(t*.91f-.73f*j+sign*.54f);
                float arc=j==0?1:j==1?.76f:j==2?.48f:.23f;
                float clear=Max(0,-shoulder)*(2.55f+3.4f*rush);
                Spin(21+s*4+j,arc*(-7.6f*trail-5.8f*fast-2.2f*lag-clear)+(.68f+fast)*lift+.59f*loose,
                    j*.88f*lean-.63f*sway,sign*(.84f*loose+.6f*breath+.43f*trail)+1.95f*sway-lean*(1.5f+.47f*j));
            }
            int k=14+4*s;
            float knee=Ease(.045f,.218f,-pose[k].MultiplyPoint3x4(joints[k]).z);
            float swing=sign*rock;
            Spin(29+3*s,4.2f*pace+10.4f*fast+2*accel-1.6f*hello,-3.4f*rock,sign*(1.5f*trail+.5f*breath));
            Spin(30+3*s,3*pace+7.4f*fast+7*knee-1.5f*trail,-4*rock,sign*(3.1f*knee+1.8f*trail)-lean);
            Spin(31+3*s,7*knee-5.3f*trail-2*lag+1.6f*swing,1.5f*fall,sign*(1.5f*trail+.7f*breath)-1.6f*lean);
            Spin(39+s,(s==0?17:26)*knee+4.5f*fast+1.9f*fall,1.7f*swing,sign*(3*knee+.74f*breath)+2*rock);
        }
        Spin(35,2.8f*pace+9*fast,-3*rock,-lean);
        Spin(36,4*fast-1.6f*trail+1.5f*fall,-3*rock,-lean);
        Spin(37,-5.4f*trail-3*lag+1.8f*fall,0,1.6f*rock);
        Spin(38,3.4f*pace+13f*fast+2.6f*fall+2*accel,1.3f*rock,3.1f*rock+breath-4*lean);
    }
    void PerformStride(float dt,Vector3 velocity,float turn,IPartyGround ground,float greet,float weight){
        if(watch==null)ResetStride();
        float scale=Max(.1f,transform.lossyScale.x);
        float speed=velocity.magnitude/scale;
        var local=ground!=null?transform.InverseTransformDirection(velocity)/scale:Vector3.back*speed;
        int steps=Max(1,CeilToInt(dt*90));
        float h=dt/steps;
        for(int k=0;k<steps;k++){
            clock+=h;
            AdvanceStride(h,Yaw(turn*h*(steps-k-1))*local*h,turn,speed);
        }
        float t=clock*2.13f;
        float breath=Sin(t)*(.64f-.39f*pace);
        float hello=greet<0?0:weight*Ease(.22f,1.04f,Min(greet,Wayfarer.GestureDuration-greet));
        float wave=greet<0?0:Sin((greet-.73f)*8.3f);
        Attention(hello,out float blink,out var eyes,out var look);
        StrideBody(hello,wave,breath,look);
        float lower=Max(PlantBoot(0,ground),PlantBoot(1,ground));
        if(lower>0){
            var shift=Matrix4x4.Translate(Vector3.down*lower);
            for(int i=1;i<=12;i++)pose[i]=shift*pose[i];
        }
        for(int k=0;k<2;k++){
            Leg(k);
            int j=15+k*4;
            pose[j]=Carry(joints[j],footGoal[k],shoeRotation[k]);
            Spin(j+1,0);
        }
        if(mantle){
            Ribbons(dt);
            Follow(t,Cos(phase*PI*2-.54f)*pace,breath,hello);
        }else ScoutGear(t,breath,hello);
        FootLeft=Sole(15);FootRight=Sole(19);
        float smile=hello*(.81f+.17f*Sin(greet*6));
        Send(Max(blink,.91f*hello*Bell(greet,1.15f,.35f)),smile,eyes);
    }
}
