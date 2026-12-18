using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;
using Object=UnityEngine.Object;

// Editor-only. No desktop capture or input injection.
public static partial class StrideReview {
    const float tick=1f/60;
    const int seconds=14;
    sealed class Floor:TrailGround {
        public Floor():base(false){}
        public override float Height(float x,float z)=>0;
        public override float Clearance(float x,float z)=>100;
    }
    static Vector2 Stick(float time,float start,float turn=90){
        if(time<3||time>=11.25f)return Vector2.zero;
        float angle=(start+turn*SmoothStep(0,1,InverseLerp(8.98f,10.12f,time)))*Deg2Rad;
        return new Vector2(Sin(angle),Cos(angle));
    }
    static bool Run(float time)=>time>=6.25f;
    static string Beat(float t)=>t<3?"待机":t<6.25f?"步行":t<8.98f?"跑步":t<10.12f?"转弯":t<11.25f?"出弯":t<11.96f?"收步":"站定";
    static string Titles(){
        string s="";int last=0;
        for(int i=1;i<=seconds*30;i++){
            if(i<seconds*30&&Beat(i/30f)==Beat(last/30f))continue;
            s+=",drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':fontsize=24:fontcolor=0xfaf7e9:box=1:boxcolor=0x243932@0.9:boxborderw=12:"+
                $"text='{Beat(last/30f)}':x=36:y=34:enable='between(n,{last},{i-1})'";
            last=i;
        }
        return s;
    }
    static TrailMotor Motor(TrailGround ground,float yaw,int hero=1){
        var m=new TrailMotor(ground){Scale=GalleryWalk.TravelScale(hero)};
        m.Reset(TrailGround.Spawn,yaw);
        return m;
    }
    static float Route(int hero=1){
        var field=new TrailGround();float best=-100,bearing=0;
        for(int a=0;a<360;a+=15){
            var m=Motor(field,a,hero);
            float score=0,range=0,lo=10;
            for(int i=180;i<705;i++){
                float t=i*tick;
                m.Step(Stick(t,a),Run(t),tick);
                var p=m.Position;
                lo=Min(lo,field.Clearance(p.x,p.z));
                score+=tick*m.Velocity.magnitude;
                range=Max(range,Abs(p.y-TrailGround.Spawn.y));
            }
            float merit=score-2*range+.28f*Min(lo,.6f);
            if(merit>best){best=merit;bearing=a;}
            Debug.Log($"ROUTE {a} path {score:F2} rise {range:F3} buffer {lo:F2}");
        }
        return bearing;
    }
    static void StudioTake(bool final){
        var g=Opening.Check(true);g.Tick(.01f);
        var f=g.GetComponent<Focus>();var cam=g.GetComponent<Camera>();
        if(!g.SelectHero(1))throw new InvalidOperationException("Reg missing");
        var a=(ExpeditionActor)g.Alternate;
        var copy=Object.Instantiate(a);
        var field=new Floor();
        var m=Motor(field,180);
        var props=new MaterialPropertyBlock();
        float bearing=180;
        void Reset(){
            a.ResetPose();m.Reset(TrailGround.Spawn,180);
            a.transform.SetPositionAndRotation(m.Position,Quaternion.identity);
            a.Perform(0,Vector3.zero,0,field,-1,0);
            bearing=180;
        }
        void Step(int i){
            float t=i*tick;
            m.Step(Stick(t,180),Run(t),tick);
            a.transform.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
            a.Perform(tick,m.Velocity,DeltaAngle(bearing,m.Yaw)/tick,field,-1,0);
            bearing=m.Yaw;
        }
        void Present(float angle,float height=.53f,float scale=1.185f){
            var p=m.Position;f.Apply();
            a.transform.SetPositionAndRotation(p+Vector3.left*.48f,Quaternion.Euler(0,angle+bearing-180,0));
            copy.transform.SetPositionAndRotation(p+Vector3.right*.48f,Quaternion.Euler(0,angle+bearing-115,0));
            a.paint[0].GetPropertyBlock(props);
            foreach(var r in copy.paint)r.SetPropertyBlock(props);
            Aim(cam,0,0,height,scale,0,p.x,p.z);
        }
        Reset();
        using(var file=new StreamWriter(Path.Combine(proof,"Trace.csv"))){
            file.WriteLine("t,speed,yaw,hipX,hipY,headY,torsoX,torsoY,torsoZ,handRx,handRy,handRz,handLx,handLy,handLz,x0,y0,z0,x1,y1,z1,gap,grip");
            for(int i=0;i<seconds*60;i++){
                Step(i);
                a.paint[0].GetPropertyBlock(props);
                var bones=props.GetMatrixArray("_Wayfarer");
                Vector3 Joint(int j)=>bones[j].MultiplyPoint3x4(a.joints[j]);
                var hip=Joint(1);var r=Joint(8);var l=Joint(12);var head=Joint(4);
                var c=bones[2].rotation.eulerAngles;
                var b=a.transform.TransformPoint(a.FootLeft);var d=a.transform.TransformPoint(a.FootRight);
                file.WriteLine(FormattableString.Invariant($"{i*tick:F4},{m.Velocity.magnitude},{m.Yaw},{hip.x},{hip.y},{head.y},{DeltaAngle(0,c.x)},{DeltaAngle(0,c.y)},{DeltaAngle(0,c.z)},{r.x},{r.y},{r.z},{l.x},{l.y},{l.z},{b.x},{b.y},{b.z},{d.x},{d.y},{d.z},{(a.FootRight-a.FootLeft).x},{props.GetFloat("_RegGrip")}"));
            }
        }
        Reset();
        var marks=new[]{0,122,177,188,211,233,259,295,353,385,412,421,433,443,461,475,523,552,577,602,634,663,679,690,706,760,826};
        var j=0;
        for(int page=0;page<3;page++){
            Plate.Print(cam,"Range"+page,682,410,2,4,i=>{
                int n=marks[page*8+i];
                while(j<=n)Step(j++);
                Present(15);
            });
        }
        int[] instants={5,182,230,276,392,438,470,570,682,783};
        Reset();j=0;
        Plate.Print(cam,"Beats",776,490,2,5,i=>{
            while(j<=instants[i])Step(j++);
            Present(15);
        });
        Reset();
        int width=final?1728:960,height=final?1064:592;
        LookStudy.Record(cam,flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,"Reg.mp4")),width,height,seconds*30,i=>{
            Step(i*2);Step(i*2+1);
            Present(15);
        },Titles());
        Object.DestroyImmediate(copy.gameObject);
    }
    static void Garden(float yaw,bool full){
        var g=Opening.Check(false);g.Tick(.01f);
        if(!g.SelectHero(1))throw new InvalidOperationException();
        g.Explore(yaw);
        var cam=g.GetComponent<Camera>();
        void Step(int n){
            float t=n*tick;
            g.Drive(Stick(t,yaw-g.Bearing),Run(t),n==0?new Vector2(19,0):Vector2.zero,n==0?2.78f:0,tick);
        }
        if(full){
            LookStudy.Record(cam,flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,"Field.mp4")),1600,900,seconds*30,i=>{
                Step(i*2);Step(i*2+1);
            },"");
        }else{
            int j=0;
            Plate.Print(cam,"Path",600,338,2,4,i=>{
                int n=new[]{27,190,289,398,475,560,630,772}[i];
                while(j<=n)Step(j++);
            });
        }
        Debug.Log($"MOTION route {yaw} to {g.Traveler.Yaw} end {g.Traveler.Position}");
    }
    // Single-frame direction changes, at different points in the stride.
    public static void Pivots(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var a=Object.Instantiate(Resources.Load<GameObject>(GalleryWalk.PartyPath(1))).GetComponent<ExpeditionActor>();
        a.transform.localScale=Vector3.one*GalleryWalk.WorldScale(1);
        var f=new Floor();
        foreach(bool run in new[]{false,true}){
            float minGap=1,closest=1,high=0,front=0,back=0;
            int worst=0;
            foreach(float arc in new[]{-179f,-90f,90f,179f}){
                for(int start=65;start<116;start+=4){
                    var m=Motor(f,180);a.ResetPose();
                    float last=180;
                    for(int i=0;i<start+66;i++){
                        float angle=Deg2Rad*(180+(i>=start?arc:0));
                        m.Step(new Vector2(Sin(angle),Cos(angle)),run,tick);
                        a.transform.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
                        a.Perform(tick,m.Velocity,DeltaAngle(last,m.Yaw)/tick,f,-1,0);
                        last=m.Yaw;
                        var span=a.FootRight-a.FootLeft;
                        if(!float.IsFinite(span.sqrMagnitude))throw new InvalidDataException("Bad stride pose");
                        if(span.x<minGap){minGap=span.x;worst=start;}
                        closest=Min(closest,span.magnitude);
                        front=Min(front,Min(a.FootRight.z,a.FootLeft.z));back=Max(back,Max(a.FootRight.z,a.FootLeft.z));
                        high=Max(back,-front);
                    }
                }
            }
            Debug.Log($"MOTION pivot run={run} minX={minGap:F3} shortest={closest:F3} reach={high:F3} z={front:F3}..{back:F3} offset={worst}");
            if(minGap<.108f)throw new InvalidDataException("Boot crossover during reversal");
        }
        Object.DestroyImmediate(a.gameObject);
    }
    // Continuous stride, fixed camera height. Sample anatomical joint positions
    // separately from the framing rotation, including the thighs under the shorts.
    public static void Profile(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        var g=Opening.Check(true);g.Tick(.01f);
        if(!g.SelectHero(1))throw new InvalidOperationException("Reg missing");
        var a=(ExpeditionActor)g.Alternate;
        var f=g.GetComponent<Focus>();var cam=g.GetComponent<Camera>();
        var field=new Floor();var m=Motor(field,180);
        var props=new MaterialPropertyBlock();
        using var log=new StreamWriter(Path.Combine(proof,"Profile.csv"));
        log.WriteLine("frame,speed,body,pitch,hipY,handZ,R,L,Rkz,Lkz,Rky,Lky,bootR,bootL,step,ground");
        void Frame(int i){
            m.Step(Vector2.down,i>=180,tick);
            a.transform.SetPositionAndRotation(m.Position,Quaternion.identity);
            a.Perform(tick,m.Velocity,0,field,-1,0);
            if(i<0)return;
            a.paint[0].GetPropertyBlock(props);
            var bones=props.GetMatrixArray("_Wayfarer");
            Vector3 B(int k)=>bones[k].MultiplyPoint3x4(a.joints[k]);
            float Slope(Vector3 axis)=>Atan2(-axis.z,axis.y)*Rad2Deg;
            var hip=B(1);var rk=B(14);var lk=B(18);
            float legR=Slope(B(13)-rk),legL=Slope(B(17)-lk);
            log.WriteLine(FormattableString.Invariant($"{i},{m.Velocity.magnitude},{Slope(B(3)-hip)},{Slope(bones[2].MultiplyVector(Vector3.up))},{hip.y},{B(8).z-hip.z},{-legR},{-legL},{hip.z-rk.z},{hip.z-lk.z},{rk.y},{lk.y},{B(15).z-hip.z},{B(19).z-hip.z},{Abs(B(15).z-B(19).z)},{Min(a.FootLeft.y,a.FootRight.y)}"));
        }
        a.ResetPose();
        for(int n=-120;n<0;n++)Frame(n);
        f.Apply();
        int size=flag("FULL","0")=="1"?900:588;
        LookStudy.Record(cam,flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,"Profile.mp4")),size/5*4,size,270,i=>{
            Frame(2*i);Frame(2*i+1);
            var p=m.Position;
            a.transform.SetPositionAndRotation(p,Quaternion.Euler(0,i<90?30:i<210?89:19,0));
            Aim(cam,0,0,.526f,1.162f,0,p.x,p.z);
        },"");
        Debug.Log("MOTION profile complete");
    }
    public static void Record(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        bool full=flag("FULL","0")=="1";
        StudioTake(full);
        float yaw=Route();
        Debug.Log("MOTION heading "+yaw);
        Garden(yaw,full);
    }
}
