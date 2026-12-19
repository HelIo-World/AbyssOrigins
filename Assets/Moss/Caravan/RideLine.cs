using UnityEngine;
using static UnityEngine.Mathf;

// Add the climb to the same posed skeleton and cape used for locomotion.
// Only Hand.R telescopes. The other hand braces on the lip at close range.
public sealed partial class ExpeditionActor {
    internal void ReachPalm(Vector3 cuff,Vector3 palm,float extend){
        if(extend<=0)return;
        pose[8]=Matrix4x4.Translate(transform.InverseTransformVector(palm-cuff))*pose[8];
        grip=Ease(.71f,.995f,extend);
        Send(0,0);
    }
    // Analytic arm with an outside elbow pole. ReachPalm separates the
    // steel hand from the cuff only for the extendible arm.
    void GripLip(int i,Vector3 contact,float weight,float fold){
        if(weight<=0)return;
        Vector3 At(int b)=>pose[b].MultiplyPoint3x4(joints[b]);
        var shoulder=At(i);
        var elbow=At(i+1);
        var wrist=At(i+2);
        float upper=(elbow-shoulder).magnitude,lower=(wrist-elbow).magnitude;
        var dir=(contact-shoulder).normalized;
        float d=Clamp((contact-shoulder).magnitude,Abs(upper-lower)+.01f,upper+lower-.001f-.014f*fold);
        var pole=Vector3.ProjectOnPlane(new Vector3(i==6?-.67f:.67f,-1,.55f),dir).normalized;
        float x=(upper*upper-lower*lower+d*d)/(2*d);
        var bend=shoulder+dir*x+pole*Sqrt(Max(0,upper*upper-x*x));
        var u=Quaternion.FromToRotation(elbow-shoulder,bend-shoulder);
        var q=Around(shoulder,Quaternion.Slerp(Quaternion.identity,u,weight));
        for(int j=i;j<=i+2;j++)pose[j]=q*pose[j];
        var f=Quaternion.FromToRotation(u*(wrist-elbow),shoulder+dir*d-bend);
        q=Around(At(i+1),Quaternion.Slerp(Quaternion.identity,f,weight));
        for(int j=i+1;j<=i+2;j++)pose[j]=q*pose[j];
    }
    // Clear the lip with the toe, plant the whole sole, then push off.
    // We keep the segment lengths of the existing two-bone rig intact.
    void VaultBoot(Vector3 ledge,float time){
        float mix=Ease(-.238f,.045f,time)*(1-Ease(1.125f,1.30f,time));
        if(mix<=0)return;
        var h=joints[13];var k=joints[14];var f=joints[15];
        var hip=pose[13].MultiplyPoint3x4(h);
        var ankle=pose[15].MultiplyPoint3x4(f);
        var goal=transform.InverseTransformPoint(ledge);
        goal.x=f.x-.028f;
        goal.z+=Lerp(.126f,.187f,Ease(.224f,.503f,time))-.362f*Ease(.625f,.91f,time);
        goal.y+=Lerp(-.631f,-.366f,Ease(.21f,.52f,time))+.525f*Ease(.471f,.751f,time)
                 +(f.y-.159f)*Ease(.797f,.975f,time);
        var delta=Vector3.Lerp(ankle,goal,mix)-hip;
        float a=(k-h).magnitude,b=(f-k).magnitude;
        float d=Clamp(delta.magnitude,.046f,a+b-.0001f);
        Vector3 v=delta.normalized;
        var pole=Vector3.ProjectOnPlane(new Vector3(-.19f,0,-1),v).normalized;
        var old=Vector3.ProjectOnPlane(pose[14].MultiplyPoint3x4(k)-hip,v).normalized;
        pole=Vector3.Slerp(old,pole,mix).normalized;
        float x=(a*a-b*b+d*d)/(2*d);
        var knee=hip+x*v+pole*Sqrt(Max(0,a*a-x*x));
        var dest=hip+v*d;
        void Place(int i,Vector3 start,Vector3 offset){
            var q=Quaternion.FromToRotation(pose[i].MultiplyVector(joints[i+1]-joints[i]),offset);
            pose[i]=Carry(joints[i],start,q*pose[i].rotation);
        }
        Place(13,hip,knee-hip);
        Place(14,knee,dest-knee);
        var boot=Quaternion.Euler(-13*(1-Ease(.244f,.452f,time))+10*Bell(time,.683f,.18f)-12*Ease(1.1f,1.25f,time),0,0);
        var fix=Carry(ankle,dest,Quaternion.Slerp(Quaternion.identity,boot*Quaternion.Inverse(pose[15].rotation),mix));
        pose[15]=fix*pose[15];pose[16]=fix*pose[16];
    }
    internal Vector3 Haul(Vector3 target,Vector3 ledge,float point,float brace,float draw,float loadUp,
                          float t,float flight,float time,Vector3 step,float dt){
        Perform(dt,step,0,null,-1,0);
        Vector3 At(int i)=>pose[i].MultiplyPoint3x4(joints[i]);
        if(flight<0&&point<=0&&draw<=0||time>1.59f)return transform.TransformPoint(At(8));

        float launch=Ease(-.032f,.28f,flight);
        float fly=launch*(1-Ease(.544f,.94f,t));
        float stream=Ease(.035f,.44f,flight)*(1-Ease(.64f,1,t));
        float catchUp=Ease(-.71f,-.024f,time)*(1-Ease(.04f,.50f,time));
        float settle=Bell(time,.146f,.297f);
        float swing=Bell(time,.099f,.446f);
        float pull=Ease(.09f,.59f,time)*(1-Ease(.64f,1.36f,time));
        float knee=Ease(.27f,.745f,time)*(1-Ease(.76f,1.108f,time));
        float push=Ease(.68f,1.036f,time)*(1-Ease(1.07f,1.44f,time));
        float impact=Bell(time,1.125f,.21f);
        float tension=draw+.94f*loadUp;
        float held=launch*(1-Ease(.42f,.99f,time));
        float tilt=10*tension+37*fly+9*Sin(PI*t)*(1-catchUp)+4*settle-12*catchUp+28*pull+10*push+9*impact;
        float twist=12*draw-13*point-7*fly+15*knee;
        float lean=5*fly-4*catchUp+4*settle-6*knee+3*impact;
        var pelvis=Around(At(1),Quaternion.Euler(-tilt*.42f,-twist*.38f,lean*.65f));
        for(int i=1;i<=40;i++)pose[i]=pelvis*pose[i];
        var chest=Around(At(1),Quaternion.Euler(-tilt*.58f,twist*1.38f,lean*.35f));
        for(int i=2;i<=12;i++)pose[i]=chest*pose[i];
        var sight=target-transform.TransformPoint(At(4));
        float aim=Atan2(sight.y,Max(.45f,Vector3.ProjectOnPlane(sight,Vector3.up).magnitude))*Rad2Deg;
        float gaze=Clamp(aim*.58f,-13,15)*point*(1-Ease(-.42f,.16f,time));
        var eyes=Around(At(4),Quaternion.Euler(tilt*.66f+6*catchUp+5*point-7*knee+gaze,-twist*.76f,-lean*.74f));
        pose[4]=eyes*pose[4];

        // Let the hem lag the change in direction. The last row settles
        // after the shoulders, and the front leather clears the lead knee.
        for(int i=21;i<=37;i++){
            int row=i<29?(i-21)%4:(i-29)%3;
            float flutter=Sin(12*flight-.88f*row+.3f*i)*stream;
            float drag=Ease(.10f,.51f+.064f*row,flight)*(1-Ease(-.47f,-.02f+.085f*row,time));
            var cloth=Around(At(2),Quaternion.Euler(-25*drag-12*Bell(time,.108f+row*.037f,.27f)-9*pull-5*push+flutter*3.8f,-twist*.48f,flutter*1.84f));
            pose[i]=cloth*chest*pose[i];
        }
        for(int i=39;i<=40;i++)
            pose[i]=Around(At(2),Quaternion.Euler(tilt*.60f+(i==39?36:9)*knee,0,(i==39?-1:1)*6*pull))*chest*pose[i];

        for(int s=0;s<2;s++){
            int i=13+s*4;
            float beat=Sin(PI*2.2f*t+.23f)*fly;
            float thigh=31*tension+24*impact+(s==0?
                22*held+20*beat-16*stream+6*catchUp+84*knee+19*push:
                -8*held-14*beat-10*stream-10*catchUp+39*swing-10*pull-12*push);
            float calf=-60*tension-45*impact+(s==0?
                -43*held-14*beat-58*knee-20*push:
                -47*held+12*beat-17*stream+17*catchUp+8*swing-18*pull-49*push);
            var lift=Around(At(i),Quaternion.Euler(thigh,0,(s==0?-1:1)*(held*6+9*knee+4*tension)));
            for(int k=i;k<=i+3;k++)pose[k]=lift*pose[k];
            var fold=Around(At(i+1),Quaternion.Euler(calf,0,0));
            for(int k=i+1;k<=i+3;k++)pose[k]=fold*pose[k];
            var foot=Around(At(i+2),Quaternion.Euler(-(thigh+calf)*(s==0?.85f:.49f)+tilt*.18f-21*fly,0,0));
            for(int k=i+2;k<=i+3;k++)pose[k]=foot*pose[k];
        }

        VaultBoot(ledge,time);
        var back=Around(At(6),Quaternion.Euler(-31*draw-18*push,0,-14*draw-5*push));
        for(int k=6;k<=8;k++)pose[k]=back*pose[k];
        var crook=Around(At(7),Quaternion.Euler(67*draw+37*push,0,0));
        for(int k=7;k<=8;k++)pose[k]=crook*pose[k];
        var counter=Around(At(10),Quaternion.Euler(33*draw-14*loadUp-25*fly+32*push,0,24*held+14*draw+9*push));
        for(int k=10;k<=12;k++)pose[k]=counter*pose[k];
        var free=Around(At(11),Quaternion.Euler(16*fly+24*held+25*push,0,0));
        for(int k=11;k<=12;k++)pose[k]=free*pose[k];
        var contact=transform.InverseTransformPoint(target);
        GripLip(6,contact,point,pull);
        GripLip(10,contact+Vector3.right*.166f,brace,pull);
        Send(0,0);
        return transform.TransformPoint(At(8));
    }
}
