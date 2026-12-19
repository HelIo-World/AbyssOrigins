using UnityEngine;
using static UnityEngine.Mathf;

// Both travellers share a time code. The inside hand stays on the opposite
// shoulder. The outside arm follows gravity and the changes in descent speed.
internal readonly struct FaultBeat {
    public const float Duration=22.8f, Cast=8.24f, Release=9.58f, Contact=18.6f;
    public readonly float t,close,lift,reach,line,air,brace,wind,catching,push,hit,look,glance,settled,peer,answer;
    public static float E(float a,float b,float t)=>SmoothStep(0,1,InverseLerp(a,b,t));
    public static float Pulse(float a,float b,float c,float t)=>E(a,b,t)*(1-E(b,c,t));
    public FaultBeat(float seconds){
        t=seconds;
        close=E(5.86f,7.23f,t)*(1-E(18.99f,19.77f,t));
        lift=E(9.08f,9.57f,t)*(1-E(19.12f,19.53f,t));
        reach=E(7.54f,8.23f,t)*(1-E(19.38f,20.20f,t));
        line=Clamp01((t-Cast)/.25f)*(1-E(18.68f,19.39f,t));
        air=E(Release-.06f,10.12f,t)*(1-E(Contact-.59f,Contact,t));
        wind=E(9.8f,12.66f,t)*(1-E(16.25f,18.77f,t));
        catching=Pulse(16.20f,17.78f,18.68f,t);
        push=Pulse(8.65f,9.21f,9.56f,t);
        hit=Pulse(Contact-.035f,Contact+.142f,Contact+.69f,t);
        brace=push*.71f+hit;
        // Riko leans over first. Reg checks on her, waits, and nods.
        peer=E(.48f,1.69f,t)*(1-E(3.28f,3.84f,t));
        look=E(1.22f,2.38f,t)*(1-E(2.94f,3.59f,t));
        glance=E(2.93f,3.60f,t)*(1-E(4.32f,4.98f,t));
        answer=E(3.36f,3.98f,t)*(1-E(4.49f,5.09f,t));
        settled=E(19.57f,21.32f,t);
    }
}

// Same joints, material properties and contour pass as the walk cycle.
// The pose is evaluated from bind space so a retake never depends on fps.
public sealed partial class ExpeditionActor {
    Vector3 Mark(int b)=>pose[b].MultiplyPoint3x4(joints[b]);
    internal Vector3 FaultPoint(int b,Vector3 offset=default)=>
        transform.TransformPoint(pose[b].MultiplyPoint3x4(joints[b]+offset));

    // Solve from the shoulder with a chosen elbow plane. Rotate the existing
    // frames in place to preserve the rolled glove and the forearm rings.
    void FaultArm(int i,Vector3 world,Vector3 pole,float weight){
        if(weight<=0)return;
        var a=Mark(i);var b=Mark(i+1);var c=Mark(i+2);
        var dir=transform.InverseTransformPoint(world)-a;
        float l=(b-a).magnitude,r=(c-b).magnitude;
        float d=Clamp(dir.magnitude,Abs(l-r)+.008f,l+r-.00035f);
        dir.Normalize();
        var outwards=Vector3.ProjectOnPlane(pole,dir).normalized;
        float along=(l*l-r*r+d*d)*.5f/d;
        var bend=dir*along+outwards*Sqrt(Max(0,l*l-along*along));
        var qa=Quaternion.FromToRotation(b-a,bend);
        var qb=Quaternion.FromToRotation(c-b,dir*d-bend);
        var upper=Quaternion.Slerp(Quaternion.identity,qa,weight);
        pose[i]=Around(a,upper)*pose[i];
        var lower=Carry(b,a+upper*(b-a),Quaternion.Slerp(Quaternion.identity,qb,weight));
        pose[i+1]=lower*pose[i+1];
        pose[i+2]=lower*pose[i+2];
    }
    void FaultLeg(int s,FaultBeat b){
        int i=13+s*4;
        float side=s*2-1;
        float carried=mantle?b.air:b.lift;
        float shift=Sin(b.t*2.02f+side*.9f)*b.wind;
        // Grounded feet use the same ankle targets as locomotion. Only
        // switch to free knees when the body is off the ledge or held.
        if(carried<=0){
            footGoal[s]=joints[i+2];footAngle[s]=0;
            Leg(s);
            return;
        }
        float spring=mantle?Bell(b.t,9.82f+.12f*s,.40f)*carried:0;
        float fold=mantle?b.brace:.64f*Bell(b.t,19.61f,.29f);
        float thigh=(mantle?(s==0?33:9):(s==0?41:54))*carried+6*shift+24*spring+
                    32*fold+(s==0?8:26)*b.catching;
        float shin=-(mantle?(s==0?52:39):(s==0?62:55))*carried-12*shift-34*spring-
                   66*fold-(s==0?12:31)*b.catching;
        Spin(i,thigh,side*carried*3,side*(3*fold+(mantle?5:3)*carried));
        Spin(i+1,shin);
        Spin(i+2,-thigh-shin-(mantle?16:21)*carried-6*spring);
        Spin(i+3);
    }
    internal void FaultBody(FaultBeat b){
        float t=b.t,breath=Sin(2.66f*t+(mantle?0:.61f));
        float cast=FaultBeat.Pulse(7.37f,8.18f,9.44f,t);
        float crouch=mantle?b.brace:.64f*Bell(t,19.61f,.29f);
        float peer=mantle?b.look:b.peer,meet=mantle?b.glance:b.answer;
        float nod=mantle?FaultBeat.Pulse(3.91f,4.14f,4.46f,t):0;
        float shift=(mantle?-.013f:.019f)*peer+(mantle?.012f:-.009f)*meet;
        float flex=(mantle?-.054f:-.048f)*crouch-.006f*meet-(mantle?.004f:.010f)*peer;
        pose[0]=Matrix4x4.identity;
        pose[1]=Matrix4x4.Translate(new Vector3(shift,flex,.011f*peer));
        float dip=(mantle?6:12)*peer+10*crouch+3*b.catching+2*nod;
        Spin(2,.78f*breath-dip+(mantle?3:-6)*b.air,(mantle?-4:5)*b.close+(mantle?-7:9)*meet,
             (mantle?6:-4)*b.close+1.4f*Sin(2*t)*b.air+(mantle?2:-2)*peer);
        Spin(3,breath*.5f,0,.41f*breath+(mantle?-1:2)*meet);
        float watch=FaultBeat.Pulse(13.06f,14.27f,15.35f,t);
        float alert=FaultBeat.Pulse(16.42f,17.7f,19.3f,t);
        float down=16*peer+6*b.settled+11*alert+4*Bell(t,4.98f,.63f)+8*nod;
        float turn=(mantle?-1:1)*(34*meet+14*watch);
        float nose=mantle?21*cast-11*b.air:10*cast-9*b.air;
        Spin(4,1.5f*breath-down+nose+dip*.52f-7*b.air,
            turn+(mantle?15:5)*cast+(mantle?2:-22)*b.close+2.2f*Sin(t*1.7f),
            (mantle?-3:5)*b.close+(mantle?2:-5)*meet+1.7f*breath);
        for(int s=0;s<2;s++){
            int j=5+4*s;
            float sign=s*2-1;
            bool loose=!mantle&&s==1;
            Spin(j,0,0,sign*(mantle&&s==0?22*b.reach:(loose?-2:12)*b.close));
            if(mantle&&s==1)pose[j]=Matrix4x4.Translate(new Vector3(.043f,-.009f,-.017f)*b.close)*pose[j];
            float balance=(mantle?.44f:1)*peer;
            float counter=Sin(2.8f*t+.71f*sign)*(.55f+1.8f*balance);
            float swing=-3+1.1f*breath+counter+sign*balance*6;
            float flexion=9+2*breath+balance*(s==0?11:4)+3*meet;
            if(loose){
                // Let the shoulder drop. Air resistance trails the elbow, the
                // wrist lags the lift and settles after her boots touch down.
                float start=FaultBeat.Pulse(9.03f,9.54f,10.44f,t);
                float trail=FaultBeat.Pulse(9.46f,12.1f,18.42f,t);
                float sway=Sin(2.29f*t-.57f)*b.air;
                float settle=FaultBeat.Pulse(18.58f,18.93f,19.61f,t);
                float land=FaultBeat.Pulse(19.26f,19.62f,20.26f,t);
                swing+=6*b.air-7*trail+3.7f*sway-5*start+10*b.catching+7*settle+9*land;
                flexion+=-2*b.close+4*trail-2*sway+6*settle+4*land;
                Spin(j+1,swing,3*b.close,2+10*balance+5*trail+4*start+3*b.catching);
                Spin(j+2,flexion,0,-2*b.close);
                Spin(j+3,-3*balance-11*b.close+3*Sin(2.29f*t-1.15f)*b.air+3*settle,6+4*balance+4*b.close,-4*b.close);
            }else{
                Spin(j+1,swing,0,sign*(2+10*balance));
                Spin(j+2,flexion);
                Spin(j+3,-3*balance,sign*(6+4*balance));
            }
            FaultLeg(s,b);
            for(int r=0;r<4;r++){
                float draft=FaultBeat.Pulse(9.54f,12.48f,19.41f+.082f*r,t);
                float flutter=Sin(t*11.8f-r*1.14f+sign)*b.wind;
                int i=21+4*s+r;
                if(mantle){
                    Spin(i,-(r==0?19:6)*draft-2.3f*flutter-3*b.hit,-sign*3*draft,sign*(3*draft+flutter));
                    // Open the front split so the steel arm can pass below
                    // the passenger, leaving the back of the cape attached.
                    pose[i]=Matrix4x4.Translate(new Vector3(0,.015f,.054f)*b.close*(s==0?b.reach:.9f))*pose[i];
                }else{
                    Spin(i,-(r==0?36:11)*draft-4.4f*flutter-5*b.hit,
                        sign*4*draft,sign*(draft*4+flutter)+1.5f*breath);
                }
            }
        }
        for(int i=29;i<=37;i++){
            float f=Sin(12*t-.85f*((i-29)%3)+i*.08f);
            Spin(i,-(mantle?((i-29)%3==0?32:9):6)*b.wind-b.wind*3*f-7*b.hit,
                 2*f*b.wind,f*2*b.wind);
        }
        Spin(38,4*b.wind);
        Spin(39,15*b.air+7*b.catching,0,-7*b.air);
        Spin(40,16*b.air+7*b.catching,0,6*b.air);
        FootLeft=Sole(15);FootRight=Sole(19);
    }
    internal Vector3 FaultHold(ExpeditionActor other,FaultBeat b,Vector3 rock,out Vector3 palm){
        float t=b.t;
        var cuff=Vector3.zero;
        if(mantle){
            // Pull the near elbow under her weight, close the hand past
            // the far side of her belt. Right arm pays out from the wrist.
            var waist=other.FaultPoint(1,new Vector3(-.012f,.071f,.145f));
            FaultArm(10,waist,new(.21f,-.40f,1),b.close);
            // The gauntlet curls around the coat rather than travelling
            // along the axis of the forearm into her hip.
            var bend=Quaternion.FromToRotation(pose[12].MultiplyVector(new(.24f,-1,-.12f)),
                    transform.InverseTransformDirection(other.transform.right+Vector3.down*.27f));
            pose[12]=Around(Mark(12),Quaternion.Slerp(Quaternion.identity,bend,b.close))*pose[12];
            var shoulder=FaultPoint(6);
            float lead=FaultBeat.Pulse(7.58f,7.98f,8.24f,t)+FaultBeat.Pulse(19.36f,19.69f,20.22f,t);
            // Make room for the horn with the upper arm. The forearm is
            // a straight barrel, aimed from the outside elbow to the rock.
            var upper=Vector3.Distance(shoulder,FaultPoint(7));
            var barrel=Vector3.Distance(FaultPoint(7),FaultPoint(8));
            var pole=new Vector3(-1,.53f-.41f*lead,-.27f-.48f*lead);
            var hinge=shoulder+transform.TransformDirection(pole.normalized)*upper;
            var goal=hinge+(rock-hinge).normalized*barrel;
            FaultArm(6,goal,pole,b.reach);
            cuff=FaultPoint(8);
            palm=Vector3.Lerp(cuff,rock,b.line);
            if(b.line>0){
                pose[8]=Matrix4x4.Translate(transform.InverseTransformVector(palm-cuff))*pose[8];
                // Seat the first metal ring inside the rolled rim.
                cuff-=.009f*(rock-cuff).normalized;
            }
            grip=Max(.50f*b.close,FaultBeat.E(8.435f,8.54f,t)*(1-FaultBeat.E(18.51f,18.72f,t)));
        }else{
            palm=Vector3.zero;
            // Drape the wrist over the shoulder and turn the fingers down
            // along the cape. Keep this hand independent of her hanging arm.
            var shoulder=other.FaultPoint(3,new Vector3(.101f,-.019f,.088f));
            var outside=other.transform.TransformDirection(new Vector3(1,-.2f,.23f));
            FaultArm(6,shoulder,transform.InverseTransformDirection(outside),b.close);
            var down=other.FaultPoint(3,new Vector3(.059f,-.077f,.108f))-shoulder;
            var drape=Quaternion.FromToRotation(pose[8].MultiplyVector(new Vector3(-.13f,-1,-.15f)),
                transform.InverseTransformDirection(down));
            pose[8]=Around(Mark(8),Quaternion.Slerp(Quaternion.identity,drape,.86f*b.close))*pose[8];
            grip=.46f*b.close;
        }
        float blink=Max(Bell(t,mantle?3.02f:3.46f,.112f),Bell(t,mantle?8.6f:9.65f,.12f));
        blink=Max(blink,Bell(t,mantle?13.44f:14.19f,.126f));
        blink=Max(blink,Bell(t,mantle?18.69f:18.74f,mantle?.16f:.23f));
        float watch=FaultBeat.Pulse(7.49f,8.20f,9.17f,t);
        float peer=mantle?b.look:b.peer,meet=mantle?b.glance:b.answer;
        response=new Vector4(mantle?-1:1,.54f*peer-.4f*b.air+.22f*b.settled,.57f*meet-.38f*b.air+.62f*b.settled,.19f);
        var gaze=new Vector2((mantle?1:-1)*.29f*meet-.24f*watch,.19f*watch-.24f*peer-.15f*b.catching-.18f*b.air);
        Send(blink,0,gaze,mantle?0:.82f*b.close);
        return cuff;
    }
}
