using System;
using UnityEngine;
using static UnityEngine.Mathf;

// The bind table is authored in Blender and serialized once on the shared prefab.
// Model axes are aligned at rest. No hidden second model for the studio.
[DisallowMultipleComponent,RequireComponent(typeof(TravelerDetail))]
public sealed partial class Wayfarer:MonoBehaviour {
    public const int Count=41, Head=4, Minus=9, Plus=23;
    public Transform[] joints;
    public int[] parents;
    public Vector3[] bind;
    public MeshRenderer body,contour;
    public TextAsset ground;
    readonly Quaternion[] rotation=new Quaternion[Count];
    readonly Vector3[] position=new Vector3[Count];
    readonly Matrix4x4[] palette=new Matrix4x4[Count];
    static readonly int Posed=Shader.PropertyToID("_Posed"),Matrices=Shader.PropertyToID("_Wayfarer"),Features=Shader.PropertyToID("_Features");
    public MaterialPropertyBlock Properties{get;private set;}
    static readonly int Blush=Shader.PropertyToID("_PawBlush");
    public float blush{get;private set;}
    public Vector4 expression{get;private set;}
    public Vector3 Local(int j)=>position[j];
    public Matrix4x4 Joint(int j)=>palette[j];
    public bool performing{get;private set;}
    public float highestMiss{get;private set;}
    public bool Ready=>joints!=null&&joints.Length==Count&&joints[Head]&&bind.Length==Count&&parents.Length==Count&&body&&contour;
    public Vector3 Absolute(int i)=>transform.TransformPoint(position[i]);
    public Vector3 At(int i,Vector3 rest)=>palette[i].MultiplyPoint3x4(rest);
    void Set(int i,Quaternion local,Vector3 offset=default){
        // World-space targets are converted back into parent space as we
        // solve. Keep both the joint and the skin palette on unit rotations.
        local=local.normalized;
        int parent=parents[i];
        Vector3 pos,link=bind[i]-(parent>=0?bind[parent]:Vector3.zero)+offset;
        if(parent<0){rotation[i]=local;pos=link;}
        else{
            rotation[i]=(rotation[parent]*local).normalized;
            pos=position[parent]+rotation[parent]*link;
        }
        position[i]=pos;
        joints[i].SetLocalPositionAndRotation(link,local);
        palette[i]=Matrix4x4.TRS(pos-rotation[i]*bind[i],rotation[i],Vector3.one);
    }
    void Aim(int k, Quaternion q){
        Set(k,Quaternion.Inverse(rotation[parents[k]])*q);
    }
    public void Unpose(){
        if(!Ready)return;
        for(int k=0;k<Count;k++)Set(k,Quaternion.identity);
        body.SetPropertyBlock(null);contour.SetPropertyBlock(null);
        performing=false;expression=Vector4.zero;blush=0;
    }
    void Send(Vector4 face,float warmth=0f){
        performing=true;
        expression=face;
        Properties??=new MaterialPropertyBlock();
        Properties.SetFloat(Blush,blush=Clamp01(warmth));
        Properties.SetMatrixArray(Matrices,palette);
        Properties.SetVector(Features,face);Properties.SetFloat(Posed,1);
        body.SetPropertyBlock(Properties);contour.SetPropertyBlock(Properties);
    }
    void OnDisable(){if(performing)Unpose();}
    public void Idle(float t,bool atEnd=false){
        if(!Ready)return;
        float w=Ease(0,.761f,t);
        float b=.00214f*Sin(t*2.165f)*w, turn=1.43f*Sin(t*1.21f)*w;
        float ear=.84f*Sin(t*2.581f+.31f)*w;
        footL=footR=default;
        highestMiss=0;
        if(atEnd){
            footL=Plan(-1,8);footR=Plan(1,8);
            Seat(Vector3.zero,0,0);
            Seat(Vector3.down*Max(Reach(Minus,footL),Reach(Plus,footR)),0,0);
        }else Set(0,Quaternion.identity);
        Set(1,Quaternion.Euler(167*b,0,0));
        Set(2,Quaternion.Euler(209*b,turn*.28f,0),Vector3.up*b);
        Set(3,Quaternion.Euler(-85*b,turn*.27f,0));
        Set(4,Quaternion.Euler(-357*b,turn*.65f,.46f*ear));
        Set(5,Quaternion.Euler(0,0,.71f*ear));Set(6,Quaternion.Euler(0,0,-102*b));
        Set(7,Quaternion.Euler(0,-2.38f*ear,432*b));Set(8,Quaternion.Euler(0,1.38f*ear,1.451f*turn));
        float k=Repeat(t,8.91f);
        float eyelids=Max(Pulse(k,2.283f,.081f,.126f,.046f),Pulse(k,6.107f,.086f,.163f,.023f));
        float twitch=Pulse(k,4.21f,.18f,.275f)-.496f*Pulse(k,4.546f,.211f,.156f);
        for(int s=-1;s<=1;s+=2){
            int a=s<0?Minus:Plus;
            for(int j=0;j<3;j++)Set(a+j,Quaternion.identity);
            float drift=w*Sin(t*1.374f+.477f*s);
            Set(a+3,Quaternion.Euler(0,0,s*83*b));
            Set(a+4,Quaternion.Euler(217*b+.35f*drift,0,s*(.31f*drift+.5f*w)));
            Set(a+5,Quaternion.Euler(-124*b+.42f*drift,0,-s*.14f*drift));
            Set(a+6,Quaternion.Euler(.61f*drift,-s*.88f*drift,0));
            TurnPadIn(a,s,1);
            Set(a+7,Quaternion.Euler(.8f*ear,0,s<0?3.813f*twitch:0));
            Set(a+8,Quaternion.Euler(1.018f*ear,.63f*turn,s<0?4.237f*twitch:0));
            Fall(a,s,1,0,0,
                new Vector3(b*39+1.56f*w,-turn*.51f,s*1.072f*w),
                new Vector3(.34f*turn,0,.6f*ear),
                new Vector3(0,.636f*ear,95*b),
                new Vector3(2.331f*ear,0,-.8f*turn));
            Set(a+13,Quaternion.identity);
        }
        for(int j=37;j<Count;j++)Set(j,Quaternion.identity);
        if(atEnd){
            // Keep the end footprint while the action blends into breathing.
            Leg(Minus,footL,-1);Leg(Plus,footR,1);
            Dressing(Minus,37,footL);Dressing(Plus,39,footR);
        }
        Send(new Vector4(eyelids,1f,
                -.128f*Range(3.661f,3.973f,4.878f,5.432f,k),-.038f*Range(1.11f,1.47f,2.02f,2.431f,k)));
    }
    public void FeatureTest(float close,float lips,float x=0,float y=0){
        if(!Ready)return;
        for(int k=0;k<Count;k++)Set(k,Quaternion.identity);
        Send(new Vector4(close,lips,x,y));
    }
    // Constant-time, deterministic secondary animation. The offline camera can
    // seek to any instant and reproduce the same inertial lag as a live run.
    public const float Start=2.22f,Step=.394f,Stride=.134f,Length=7*Stride,Finish=Start+Step*8,Duration=8.34f;
    static float Ease(float a,float b,float t){
        float x=Clamp01((t-a)/(b-a));return x*x*(3f-2f*x);
    }
    static float Range(float a,float b,float c,float d,float t)=>Ease(a,b,t)*(1f-Ease(c,d,t));
    static float Pulse(float t,float center,float a,float b,float hold=0f)=>Range(center-a,center,center+hold,center+hold+b,t);
    public static float Path(float phase){
        float p=Clamp(phase,0,8);
        if(p<1)return .5f*p*p*Stride;
        if(p>7)return (7f-.5f*(8-p)*(8-p))*Stride;
        return (p-.5f)*Stride;
    }
    public static float Distance(float time)=>Path((time-Start)/Step);
    public static float Root(float time)=>Distance(time)-Length*.5f;
    public static Vector3 Along(float d)=>Vector3.back*d;
    public static Vector3 Front=>Quaternion.Euler(0,-17,0)*Vector3.back;
    // The same one-metre strip of real terrain is the motion test in both sets.
    public static Vector3 TrackHome=>new Vector3(-1.25f,.492f,-.05f);
    public float Terrain(float x,float z){
        if(!ground)return 0;
        var a=ground.GetData<float>();
        Vector3 p=TrackHome+Quaternion.Euler(0,-17,0)*new Vector3(x,0,z);
        float u=p.x*8+256,v=p.z*8+256;
        int i=FloorToInt(u),j=FloorToInt(v),k=256*256+j*513+i;
        if((uint)i>=512||(uint)j>=512||k+514>=a.Length)return 0;
        float h=Lerp(Lerp(a[k],a[k+1],u-i),Lerp(a[k+513],a[k+514],u-i),v-j);
        return h-TrackHome.y;
    }
    public struct Sole{
        public float advance,lift,pitch;
        public Vector3 goal;
        public float station;
    }
    public Sole footL{get;private set;}
    public Sole footR{get;private set;}
    public Sole Plan(int side,float phase){
        float at=0,rise=0,pitch=0;
        for(int j=side<0?0:1;j<8;j+=2){
            float s=Clamp01((phase-j-.088f)/.826f);
            float roll=sinpi(s);
            float reach=sinpi(Sqrt(s));
            float stride=(j==0||j==7)?.772f:1;
            at=Lerp(at,Min(7,j+1)*Stride,Ease(0,1,s));
            if(s>0&&s<1){
                rise=stride*(.0304f*roll*roll+.0088f*roll+.0038f*reach);
                pitch=stride*(-22.56f*roll*roll*Cos(PI*s)-1.25f*roll);
            }
        }
        float x=bind[(side>0?Plus:Minus)+2].x;
        float pad=Terrain(x,Length*.5f-at);
        float shift=at-Path(phase);
        float y=.06012f+pad+rise;
        return new Sole{lift=rise,advance=shift,station=at,pitch=pitch,goal=new Vector3(x,y,-shift)};
    }
    static float sinpi(float t)=>Sin(PI*t);
    float Reach(int k,Sole foot){
        Vector3 hip=position[k],d=foot.goal-hip;
        float a=(bind[k+1]-bind[k]).magnitude,b=(bind[k+2]-bind[k+1]).magnitude;
        return Max(0,-d.y-Sqrt(Max(.001f,(a+b-.00035f)*(a+b-.00035f)-d.x*d.x-d.z*d.z)));
    }
    void Leg(int k,Sole foot,int s){
        // Two-link analytic IK. Pole is parallel to travel and never points
        // across the other foot. The planted ankle is independent of pelvis roll.
        Vector3 a=bind[k+1]-bind[k],b=bind[k+2]-bind[k+1];
        Vector3 start=position[k],dir=foot.goal-start;
        float d=Min(dir.magnitude,a.magnitude+b.magnitude-.0001f);
        dir.Normalize();
        Vector3 front=Vector3.ProjectOnPlane(new Vector3(s*.079f,0,-1),dir).normalized;
        float along=(a.sqrMagnitude-b.sqrMagnitude+d*d)/(2*d);
        Vector3 knee=dir*along+front*Sqrt(Max(0,a.sqrMagnitude-along*along));
        Aim(k,Quaternion.FromToRotation(a,knee));
        Set(k+1,Quaternion.identity);
        Aim(k+1,Quaternion.FromToRotation(b,foot.goal-position[k+1]));
        Aim(k+2,Quaternion.Euler(foot.pitch,0,0));
        highestMiss=Max(highestMiss,(foot.goal-position[k+2]).magnitude);
    }
    void Dressing(int k,int b,Sole foot){
        Vector3 q=At(0,bind[b]);
        var loose=Quaternion.Slerp(rotation[0],rotation[k],.073f);
        void Soft(int id,Vector3 p,Quaternion orient){
            int j=parents[id];
            Vector3 extra=Quaternion.Inverse(rotation[j])*(p-position[j])-(bind[id]-bind[j]);
            Set(id,Quaternion.Inverse(rotation[j])*orient,extra);
        }
        Vector3 shift=foot.goal-bind[k+2];
        float floatUp=foot.lift*.228f;
        q.x=Lerp(q.x,bind[b].x,.226f);
        q.y+=floatUp;
        q.z+=shift.z*.191f-.005f*foot.lift/.054f;
        Soft(b,q,loose);
        var fold=Vector3.Lerp(At(b,bind[b+1]),bind[b+1]+shift,.629f);
        fold.y=Lerp(At(b,bind[b+1]).y,bind[b+1].y+shift.y,.691f);
        Soft(b+1,fold,Quaternion.Slerp(rotation[k+2],rotation[k+1],.218f));
    }
    static float TravelWeight(float t,int s)=>Range(.447f+.076f*s,1.677f+.119f*s,6.745f-.099f*s,8.003f-.126f*s,t);
    static float Turning(float t)=>-14.1f*Range(.329f,.996f,1.667f,2.599f,t)
                           +12.74f*Range(3.686f,4.701f,5.611f,6.571f,t)
                           -5.87f*Range(5.825f,6.629f,7.389f,8.246f,t);
    static float Nod(float t)=>-4.36f*Pulse(t,.906f,.607f,1.241f,.148f)
                           +5.23f*Pulse(t,2.36f,.686f,.771f)
                           -6.26f*Range(4.101f,5.18f,5.922f,6.783f,t)
                           +4.73f*Pulse(t,6.949f,.455f,.823f);
    static float Tilt(float t)=>3.7f*Range(.436f,1.116f,1.57f,2.288f,t)
                           -6.14f*Range(4.413f,5.595f,6.38f,7.332f,t);
    static float Pace(float t)=>Range(Start-.242f,Start+.248f,Finish-.313f,Finish+.253f,t);
    static float Blink(float t)=>Max(Max(Pulse(t,.528f,.084f,.143f,.032f),Pulse(t,2.047f,.071f,.108f,.017f)),
                                  Max(Pulse(t,4.48f,.067f,.153f,.017f),Pulse(t,6.568f,.095f,.142f,.045f)));
    static Vector4 FaceAt(float t){
        float blink=Blink(t);
        float lip=1f-.579f*Range(5.604f,6.45f,7.15f,8.12f,t);
        float lookX=.24f*Range(.17f,.366f,.889f,1.516f,t)-.124f*Range(1.526f,1.797f,2.067f,2.353f,t)
            -.208f*Range(3.493f,3.769f,4.656f,5.4f,t)+.137f*Range(5.651f,5.918f,6.653f,7.066f,t);
        float lookY=-.086f*Range(.176f,.445f,1.419f,1.871f,t)+.113f*Range(1.888f,2.184f,2.477f,3.123f,t)
            -.122f*Range(3.752f,4.072f,5.245f,6.452f,t);
        return new Vector4(blink,lip,lookX,lookY);
    }
    // Rotate around the real long axis of the mitt, not the character's Y
    // axis. Share the roll with the forearm without shifting the paw centre.
    void TurnPadIn(int k,int side,float weight){
        if(weight<=0)return;
        int elbow=k+5,paw=k+6;
        var q=rotation[paw];
        var axis=q*new Vector3(.032f*side,-.0791f,-.03855f).normalized;
        var normal=q*new Vector3(-.588f*side,.147f,-.795f);
        var inside=Vector3.ProjectOnPlane(Vector3.left*side,axis);
        float angle=Vector3.SignedAngle(Vector3.ProjectOnPlane(normal,axis),inside,axis);
        float roll=Clamp(angle,-83,83)*weight;
        var point=position[paw];
        var lower=Quaternion.AngleAxis(.43f*roll,point-position[elbow])*rotation[elbow];
        Set(elbow,Quaternion.Inverse(rotation[k+4])*lower,joints[elbow].localPosition-(bind[elbow]-bind[k+4]));
        var inv=Quaternion.Inverse(rotation[elbow]);
        Set(paw,inv*Quaternion.AngleAxis(roll,axis)*q,inv*(point-position[elbow])-(bind[paw]-bind[elbow]));
    }

    void Arm(float t,int k,int s,float pace,float wave){
        // A walking swing, counter to the step. Both shoulders stay low.
        float swing=-wave*s;
        float lag=-s*Cos(PI*(t-Start-.067f)/Step)*pace;
        float rest=TravelWeight(t,s)-pace;
        Set(k+3,Quaternion.Euler(.62f*swing,0,.65f*pace*s));
        Set(k+4,Quaternion.Euler(4.22f*swing+3.87f*pace+2.17f*rest,.74f*s*lag,s*2.85f*pace));
        Set(k+5,Quaternion.Euler(1.97f*lag+5.97f*pace+2.71f*rest,0,s*.84f*pace));
        Set(k+6,Quaternion.Euler(1.44f*lag,-2.55f*s*pace,-s*.282f*pace));
        TurnPadIn(k,s,1);
    }
    void Seat(Vector3 offset,float roll,float yaw){
        Set(0,Quaternion.Euler(0,yaw,roll),offset);
        Set(Minus,Quaternion.identity);Set(Plus,Quaternion.identity);
    }
    public void Sample(float t,bool secondary=true){
        if(!Ready)throw new InvalidOperationException("Incomplete bind");
        t=Clamp(t,0,Duration);
        highestMiss=0;
        float phase=(t-Start)/Step;
        float pace=Pace(t);
        float wave=Cos(PI*phase)*pace;
        float lean=Sin(PI*phase)*pace;
        float moving=Range(.0f,.518f,Duration-.64f,Duration,t);
        float breath=moving*Sin(t*2.97f);
        float lower=TravelWeight(t,0);
        float yaw=Turning(t),nod=Nod(t),tilt=Tilt(t);
        float roll=lean*1.98f+Pulse(t,1.532f,.572f,1.246f)*1.58f-1.26f*Pulse(t,6.133f,.571f,1.218f,.199f);
        float twist=-wave*3.318f;
        footL=Plan(-1,phase);footR=Plan(1,phase);
        float shift=.0234f*lean+.009f*Range(1.111f,1.814f,Start-.04f,Start+.24f,t)-.013f*Range(Finish-.081f,Finish+.313f,6.474f,7.312f,t);
        float rise=-pace*(.0077f+.00945f*wave*wave)-.0067f*Pulse(t,5.421f,.187f,.283f);
        Vector3 hips=new Vector3(shift,rise+.00138f*breath-.003f*lower,0);
        Seat(hips,roll,twist);
        hips.y-=Max(Reach(Minus,footL),Reach(Plus,footR));
        Seat(hips,roll,twist);
        Leg(Minus,footL,-1);Leg(Plus,footR,1);
        Set(1,Quaternion.Euler(-3.44f*pace+.437f*breath,.213f*yaw-twist*.721f,-roll*.818f-1.929f*shift));
        Set(2,Quaternion.Euler(.904f*breath-1.75f*pace-.913f*lower,.188f*yaw-twist*1.147f,tilt*.131f-roll*.448f),
            Vector3.up*(.00226f*breath));
        Set(3,Quaternion.Euler(.374f*nod,.226f*yaw,.277f*tilt));
        Set(Head,Quaternion.Euler(.626f*nod+3.83f*pace,.373f*yaw,.592f*tilt));
        Arm(t,Minus,-1,pace,wave);Arm(t,Plus,1,pace,wave);
        Dressing(Minus,37,footL);Dressing(Plus,39,footR);
        Feathers(t,secondary);
        Send(FaceAt(t));
    }
}

