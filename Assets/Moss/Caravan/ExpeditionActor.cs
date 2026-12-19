using UnityEngine;
using static UnityEngine.Mathf;

// The body, ink and spectacles are driven by one palette and one expression.
// Bone numbers are serialized with the prefab by the Blender compiler.
[DisallowMultipleComponent]
public sealed partial class ExpeditionActor : PartyActor {
    public Vector3[] joints;
    public int[] parent;
    public Renderer[] paint;
    public bool mantle;
    readonly Matrix4x4[] pose=new Matrix4x4[Wayfarer.Count];
    MaterialPropertyBlock block;
    float clock,phase,pace,rush,lean;
    Vector4 response;
    static float Ease(float lo,float hi,float v){float u=InverseLerp(lo,hi,v);return u*u*(3-2*u);}
    static Matrix4x4 Around(Vector3 p,Quaternion q)=>Matrix4x4.TRS(p-q*p,q,Vector3.one);
    static Matrix4x4 Carry(Vector3 from,Vector3 to,Quaternion q)=>Matrix4x4.TRS(to-q*from,q,Vector3.one);
    static float Bell(float t,float center,float radius)=>Ease(radius,0,Abs(t-center));
    void Spin(int i,float x=0,float y=0,float z=0){
        pose[i]=pose[parent[i]]*Around(joints[i],Quaternion.Euler(x,y,z));
    }
    static readonly int OpenLeftId=Shader.PropertyToID("_OpenLeft");
    void Send(float blink,float speak,Vector2 gaze=default,float openLeft=0){
        block??=new MaterialPropertyBlock();
        block.SetFloat("_Posed",1);
        block.SetFloat(GripId,grip);
        block.SetFloat(OpenLeftId,openLeft);
        block.SetVector("_Listening",response);
        block.SetMatrixArray("_Wayfarer",pose);
        block.SetVector("_Features",new Vector4(Clamp01(blink),Clamp01(speak),gaze.x,gaze.y));
        foreach(var r in paint)if(r)r.SetPropertyBlock(block);
    }
    // A manual expression is useful for dialogue and for examining the
    // transition without replacing the animation or the skinned surface.
    public void Expression(float blink,float speak)=>Send(blink,speak);
    public override void ResetPose(){
        clock=phase=pace=rush=lean=0;
        if(StrideAsset)ResetStride();
        response=Vector4.zero;
        if(joints==null||joints.Length!=pose.Length)return;
        for(int j=0;j<pose.Length;j++)pose[j]=Matrix4x4.identity;
        FootLeft=Sole(15);FootRight=Sole(19);
        Send(0,0);
    }
    Vector3 Sole(int i)=>pose[i].MultiplyPoint3x4(new Vector3(joints[i].x,0,joints[i].z-.031f));
    readonly Vector3[] footGoal=new Vector3[2];
    readonly float[] footAngle=new float[2];
    float Step(int side,IPartyGround field){
        int sign=side*2-1,hip=13+side*4;
        Vector3 rest=joints[hip+2];
        float u=Repeat(phase+.5f*side,1);
        float hold=Lerp(.58f,.411f,rush),air=InverseLerp(hold,1,u);
        float travel=(u<=hold?Lerp(-1,1,u/hold):Cos(air*PI));
        float span=Lerp(.104f,.149f,rush);
        float flight=Sin(PI*air);
        float theta=pace*(Lerp(6,14,rush)*Bell(u,.008f,.11f)-Lerp(16,29,rush)*Bell(u,hold+.103f,.193f)+Lerp(9,16,rush)*Bell(u,1f,.106f));
        var goal=rest;
        // Separate tracks in the local forward axis. Feet do not move
        // through the centreline in the transition out of idle.
        goal.x+=sign*.006f*pace*flight;
        goal.z=Lerp(rest.z,span*travel,pace);
        goal.y+=flight*Lerp(.032f,.078f,rush)*pace;
        goal.y+=Abs(theta)*.00113f+Max(theta,0f)*.00121f;
        if(field!=null){
            var world=transform.TransformPoint(new Vector3(goal.x,0,goal.z-.017f));
            goal.y+=Clamp((field.Height(world)-transform.position.y)/Max(.1f,transform.lossyScale.y),-.067f,.076f);
        }
        footGoal[side]=goal;footAngle[side]=theta;
        var p=pose[1].MultiplyPoint3x4(joints[hip]);
        float length=Vector3.Distance(joints[hip],joints[hip+1])+Vector3.Distance(joints[hip+1],rest);
        Vector3 diff=goal-p;
        float vertical=Sqrt(Max(.0001f,length*length-diff.x*diff.x-diff.z*diff.z));
        return Max(0f,p.y-goal.y-vertical+.00054f);
    }
    void Leg(int side){
        int i=13+side*4;
        Vector3 h=joints[i],k=joints[i+1],a=joints[i+2];
        Vector3 root=pose[1].MultiplyPoint3x4(h);
        Vector3 target=footGoal[side];
        Vector3 dir=target-root;
        float thigh=(k-h).magnitude,tibia=(a-k).magnitude,d=Clamp(dir.magnitude,.001f,thigh+tibia-.00003f);
        dir.Normalize();
        float along=(thigh*thigh+d*d-tibia*tibia)/(2*d);
        float turnout=(!mantle && rikoStride) ? .031f : .075f;
        var pole=Vector3.ProjectOnPlane(Vector3.back+Vector3.right*((side*2-1)*turnout),dir).normalized;
        Vector3 knee=root+dir*along+pole*Sqrt(Max(0,thigh*thigh-along*along));
        float active=StrideAsset?1:Max(pace,Ease(.001f,.022f,Abs((target-a).y-(root-h).y)));
        knee=Vector3.Lerp(k+(root-h)*(1f-.5f),knee,active);
        var q=Quaternion.FromToRotation(k-h,knee-root);
        var s=Quaternion.FromToRotation(a-k,target-knee);
        pose[i]=Carry(h,root,q);
        pose[i+1]=Carry(k,knee,s);
        pose[i+2]=Carry(a,target,Quaternion.Euler(footAngle[side],0,0));
        Spin(i+3,-Min(0,footAngle[side])*.42f);
    }
    void Arms(int side,float walk,float wave,float hello,float breath,float shy) {
        int i=5+side*4;
        int sign=side*2-1;
        float swing=walk*(sign==1?1:-1);
        float reach=side==1?hello:0;
        float quiet=(1-pace)*(1-hello);
        float soften=(mantle?(side==0?4.6f:8.7f):(side==0?9.6f:5.3f))*quiet;
        float arc=mantle?Lerp(15.8f,27.3f,rush):Lerp(18,31,rush);
        float lift=reach*(mantle?42:50);
        // The elbow flexes about the front plane. Keep both hands outside
        // the equipment on the hips and in front of the coat on the return.
        Spin(i,breath*.6f,0,sign*(-.84f*quiet+.45f*breath+1.18f*pace+reach*(mantle?1.2f:6f)));
        Spin(i+1,-.405f*soften+arc*swing-pace*(mantle?1.41f+5.4f*rush:3+7*rush)+lift,sign*(shy*1.2f-8*reach),
             sign*(.2f+.95f*quiet+1.85f*pace+reach*(mantle?-6:31)));
        Spin(i+2,soften+pace*(11+31*rush)+swing*6+reach*(mantle?91:89)+.76f*breath,
             sign*(-5.4f*pace+reach*(mantle?-11:7)),sign*(.23f*breath+reach*((mantle?11f:7f)+wave*9f)));
        Spin(i+3,-.33f*soften-3*pace+1.83f*breath+6*reach,sign*(1.4f*soften+1.76f*breath-7*pace+48*reach),
             sign*(.5f+3*pace+reach*(11+wave*10)));
    }
    // The upper cape is carried back by each elbow independently. Measure
    // travel in the moving rib frame so that aiming doesn't cause a flap.
    void LiftCloth(int s,float wave){
        int joint=7+4*s,edge=21+4*s,fold=29+3*s;
        Vector3 Offset(int i)=>pose[i].MultiplyPoint3x4(joints[i])-pose[2].MultiplyPoint3x4(joints[i]);
        Vector3 arm=Offset(joint),wrist=Offset(joint+1);
        Vector3 rear=pose[2].MultiplyVector(Vector3.forward),side=pose[2].MultiplyVector(Vector3.right)*(s*2-1);
        Vector3 up=pose[2].MultiplyVector(Vector3.up);
        float retreat=Max(0,Vector3.Dot(arm,rear));
        float hand=Max(0,Vector3.Dot(wrist,rear));
        float lift=Max(0,Vector3.Dot(arm,up));
        float turn=Max(0,Vector3.Dot(arm,side));
        float load=Ease(.002f,.031f,retreat)+wave*.21f;
        // A hand raised in front slips out of the opening. The mantle
        // slides behind its shoulder and the weight of the hem stays low.
        Vector3 high=rear*(1.01f*retreat+.018f*load+.015f*wave)
                    +side*(.86f*turn+.012f*load+.024f*wave)+up*(.64f*lift+.0025f*load);
        Vector3 low=rear*(Max(.65f*hand,.54f*retreat)+.006f*wave)
                  +side*(.39f*turn+.009f*load)+up*(.18f*lift);
        for(int i=0;i<4;i++){
            Vector3 travel=Vector3.Lerp(high,low,i<1?0:i==1?.04f:i==2?.57f:1);
            pose[edge+i]=Matrix4x4.Translate(travel)*pose[edge+i];
        }
        for(int i=0;i<3;i++){
            var push=Vector3.Lerp(high,low,i*.5f)*.84f;
            pose[fold+i]=Matrix4x4.Translate(push)*pose[fold+i];
        }
    }
    void Follow(float t,float sweep,float b,float cue){
        for(int s=0;s<2;s++){
            float side=2*s-1;
            float heel=mantle&&regStride?rush*Ease(.105f,.232f,footGoal[s].z):0;
            for(int j=0;j<4;j++){
                int i=21+4*s+j;
                float w=Sin(t*.93f-.73f*j+side*.53f);
                float flow=Sin(2*PI*phase-.62f*j)*pace;
                float loose=mantle?-.32f:.44f;
                if(mantle&&regStride){
                    Spin(i,(-1.75f+1.05f*rush)*trail-.82f*flow-1.75f*heel+.24f*b,lean*j*.83f,
                         side*(.58f*w+.46f*b)+.66f*sweep-lean*(1.3f+.27f*j));
                    continue;
                }
                Spin(i,loose*w-(3.3f+3.6f*rush)*pace+.86f*flow,0,
                    side*(.71f*w+.52f*b)+.78f*sweep-.51f*lean);
            }
        }
        for(int s=0;s<3;s++){
            float side=s==0?-1:s==1?1:0;
            float heel=mantle&&regStride&&s<2?rush*Ease(.105f,.232f,footGoal[s].z):0;
            for(int j=0;j<3;j++){
                int i=29+s*3+j;
                float flow=Sin(2*PI*phase-.67f*j+.63f*s)*pace;
                float x=mantle&&regStride?(-2.64f+1.4f*rush)*trail-2.3f*heel:(mantle?-5.84f:-2.8f)*pace;
                Spin(i,x+.36f*b+flow*(mantle?2.3f:1.1f)-(mantle?1.25f:.55f)*cue,0,
                    side*(pace*(mantle?2f:.92f)+.29f*b)+sweep*.61f);
            }
        }
        // Hinge of the purple fob. Limit the return angle so that it
        // keeps a little clearance from the cloth during a high step.
        float returnAngle=mantle?Min(12f,Max(0f,pose[17].MultiplyVector(Vector3.down).z*-22f)):0f;
        Spin(38,.59f+.54f*b+1.84f*pace-returnAngle,0,1.3f*sweep+.43f*lean);
        if(mantle){
            for(int s=0;s<2;s++){
                LiftCloth(s,s==1?cue:0);
                var hand=8+4*s;
                float outwards=Max(0,Vector3.Dot(pose[2].MultiplyVector(Vector3.back),
                    pose[hand].MultiplyPoint3x4(joints[hand])-pose[2].MultiplyPoint3x4(joints[hand])));
                float cloth=regStride?ribbon[s]+.71f*(s*2-1)*sweep:pace*(7.5f+6f*rush+1.7f*sweep);
                Spin(39+s,cloth+.42f*b+(regStride?Min(1.85f,outwards*20f):Min(6.5f,outwards*46f)),
                     0,1.07f*sweep+.5f*b-(s*2-1)*Clamp(outwards*38,0,3.5f)-(s==1?4.4f*cue:0));
            }
        }else{
            Spin(39,Max(0,sweep)*13,0,1.53f*sweep);
            Spin(40,Max(0,-sweep)*24,.43f*b,3.66f*sweep+.55f*b);
        }
    }
    static float Window(float t,float a,float b,float c,float d){
        return Ease(a,b,t)*(1-Ease(c,d,t));
    }
    // Look, hold, and let the head catch up. The eyes settle first on the
    // way back. Separate beats suit Riko's curiosity and Reg's watchfulness.
    void Attention(float hello,out float close,out Vector2 eyes,out Vector3 head){
        float k=Repeat(clock,mantle?10.93f:9.34f);
        float still=(1f-pace)*(1f-hello);
        float side=mantle?-1f:1f;
        float t=mantle?k-.56f:k;
        float glance=Window(t,.89f,1.05f,2.26f,2.5f);
        float down=Window(t,4.74f,4.91f,5.77f,6.04f);
        float check=Window(t,6.44f,6.54f,7.11f,7.23f);
        float turn=Window(t,.986f,1.51f,2.39f,3.04f);
        float nod=Window(t,4.89f,5.37f,5.92f,6.47f);
        eyes=new Vector2(side*(.738f*glance-.432f*turn-.41f*down+.178f*nod+.19f*check),
            (mantle?-.19f:-.306f)*glance+.142f*turn+.396f*down-.21f*nod);
        eyes=eyes*still+new Vector2(-.32f*lean,.065f*pace-.21f*hello);
        head=new Vector3((mantle?.96f:2.05f)*turn-2.38f*nod,
            side*(-5.05f*turn+2.3f*nod),side*((mantle?1.25f:-3.32f)*turn+1.19f*nod))*still;
        float a=mantle?2.84f:2.32f,b=mantle?6.56f:4.8f;
        float blink=Max(Window(k,a-.071f,a,a+.028f,a+.161f),Window(k,b-.081f,b,b+.029f,b+.147f));
        if(!mantle)blink=Max(blink,Window(k,7.75f,7.82f,7.831f,7.94f));
        close=Lerp((mantle?.069f:.047f)+still*(.078f*nod-.037f*turn),1,blink);
        // Eyebrows and corners are linked to looking and reacting. A spoken
        // vowel or a greeting takes precedence over this closed-mouth cue.
        float interest=still*(.61f*glance+.39f*turn-.44f*nod);
        float pleased=still*(.21f+.94f*turn-.72f*nod);
        response=new Vector4(mantle?-1:1,interest,pleased,still*side);
    }
    public override void Perform(float dt,Vector3 velocity,float turn,IPartyGround ground,float greet,float weight){
        if(joints==null||joints.Length!=pose.Length)return;
        dt=Clamp(dt,0,.1f);
        if(StrideAsset){PerformStride(dt,velocity,turn,ground,greet,weight);return;}
        float speed=velocity.magnitude/Max(.1f,transform.lossyScale.x);
        clock+=dt;
        float t=clock*(mantle?2.13f:2.32f);
        pace=MoveTowards(pace,Ease(.021f,.557f,speed),dt*5.1f);
        rush=Lerp(rush,Ease(1f,1.65f,speed),1-Exp(-10*dt));
        lean=Lerp(lean,Clamp(turn/180,-1,1),1-Exp(-7*dt));
        phase=pace<=0?0:Repeat(phase+dt*Clamp(speed*Lerp(2.22f,1.48f,rush),.87f,2.72f),1);
        float w=phase*PI*2,sweep=Cos(w-.13f)*pace;
        float b=Sin(t)*(.92f-.62f*pace);
        float hello=greet<0?0:weight*Ease(.22f,1.04f,Min(greet,Wayfarer.GestureDuration-greet));
        Attention(hello,out float blink,out var eyes,out var look);
        float ease=(1-hello)*(1-pace);
        float settle=ease*(mantle?1f:-1f);
        float wave=greet<0?0:Sin((greet-.73f)*8.3f);
        pose[0]=Matrix4x4.identity;
        var displacement=new Vector3(-.0072f*Sin(w)*pace,pace*(-.005f-.006f*Cos(2*w)),0);
        pose[1]=Matrix4x4.Translate(displacement)*Around(joints[1],Quaternion.Euler(0,-5.21f*sweep,2.12f*Sin(w)*pace));
        float down=Max(Step(0,ground),Step(1,ground));
        pose[1]=Matrix4x4.Translate(Vector3.down*down)*pose[1];
        Spin(2,-pace*(3.8f+5*rush)-1.1f*b+hello*1.3f-ease*.86f,9.34f*sweep+.85f*b-hello*7+2.17f*settle,-.54f*b-2f*lean-hello*2.4f+1.87f*settle);
        Spin(3,.61f*b+pace*1.48f,-2.5f*sweep+2.4f*lean-1.13f*settle,hello*2-.63f*settle);
        Spin(4,look.x+.94f*Sin(.82f*t)-1.7f*b+pace*(1.8f+4*rush)-hello*(2.4f+wave),
            look.y-2.11f*settle+Sin(t*.53f)*1.41f-1.21f*sweep+lean*8.9f+hello*6,look.z-1.81f*settle+.84f*Sin(t*.69f)+1.02f*lean+hello*5);
        for(int s=0;s<2;s++){
            Arms(s,sweep,wave,hello,b,Sin(t));
            Leg(s);
        }
        Follow(t,sweep,b,hello);
        FootLeft=Sole(15);FootRight=Sole(19);
        float smile=hello*(.81f+.17f*Sin(greet*6));
        Send(Max(blink,.91f*hello*Bell(greet,1.15f,.35f)),smile,eyes);
    }
}
