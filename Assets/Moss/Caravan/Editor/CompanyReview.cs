using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;
using Object=UnityEngine.Object;

// Move the actual actors on the floor, then show two angles of the same
// already-evaluated pose. Never use the presentation rotation for foot IK.
public static partial class StrideReview {
    static void Companion(int id,string name,bool full,bool verify){
        var g=Opening.Check(true);g.Tick(.01f);
        if(!g.SelectHero(id))throw new InvalidDataException(name);
        var f=g.GetComponent<Focus>();var camera=g.GetComponent<Camera>();
        var actor=g.CurrentActor;
        var girl=actor.GetComponent<ExpeditionActor>();
        var paw=actor.GetComponent<Wayfarer>();
        var render=girl?girl.paint:new Renderer[]{paw.body,paw.contour};
        var copy=Object.Instantiate(actor);
        var twin=girl?copy.GetComponent<ExpeditionActor>().paint:
            new Renderer[]{copy.GetComponent<Wayfarer>().body,copy.GetComponent<Wayfarer>().contour};
        var block=new MaterialPropertyBlock();
        var floor=new Floor();var m=Motor(floor,180,id);
        float bearing=180, gap=1;
        int hip=girl?1:0,head=4,neck=3,leg=girl?13:9,other=girl?17:23;
        void Reset(){
            if(girl)girl.ResetPose();else paw.ResetRoam();
            m.Reset(TrailGround.Spawn,180);bearing=180;
        }
        void StepActor(Vector2 dir,bool fast){
            m.Step(dir,fast,tick);
            actor.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
            float turn=DeltaAngle(bearing,m.Yaw)/tick;
            if(girl)girl.Perform(tick,m.Velocity,turn,floor,-1,0);
            else paw.Roam(tick,m.Velocity,turn,floor);
            bearing=m.Yaw;
        }
        Vector3 Point(int j)=>girl?block.GetMatrixArray("_Wayfarer")[j].MultiplyPoint3x4(girl.joints[j]):paw.Local(j);
        float Gap()=>girl?(girl.FootRight-girl.FootLeft).x:paw.footR.goal.x-paw.footL.goal.x;
        if(verify){
            foreach(bool run in new[]{false,true}){
                gap=1;
                foreach(float arc in new[]{-179f,-90f,90f,179f})
                    for(int start=65;start<116;start+=4){
                        Reset();
                        for(int j=0;j<start+66;j++){
                            float theta=Deg2Rad*(180+(j>=start?arc:0));
                            StepActor(new Vector2(Sin(theta),Cos(theta)),run);
                            float x=Gap();
                            if(!float.IsFinite(x))throw new InvalidDataException("Bad step "+name);
                            gap=Min(gap,x);
                        }
                    }
                Debug.Log($"MOTION turns {name} run={run} minX={gap:F4}");
            }
        }
        Reset();
        using var trace=new StreamWriter(Path.Combine(proof,name+".csv"));
        trace.WriteLine("t,speed,yaw,hipX,hipY,headY,lean,handX,handY,handZ,knee,shin,kneeY,bootR,bootL,x0,y0,z0,x1,y1,z1,gap,reach,clearance,padMinus,padPlus");
        // Closest palm-to-lock distance along the two long chains.
        // The pad normal should point toward the torso through the free swing.
        float Inward(int side){
            if (!paw)return 0;
            int k=side<0?Wayfarer.Minus:Wayfarer.Plus;
            var n=paw.Joint(k+6).MultiplyVector(new Vector3(-.588f*side,.147f,-.795f));
            return -side*n.normalized.x;
        }
        float Clearance(){
            if(!paw)return 0;
            float keep=1;
            for(int a=Wayfarer.Minus;a<=Wayfarer.Plus;a+=14){
                Vector3 hand=Point(a+6);
                for(int k=9;k<12;k++){
                    Vector3 root=Point(a+k),delta=Point(a+k+1)-root;
                    float u=Clamp01(Vector3.Dot(hand-root,delta)/delta.sqrMagnitude);
                    keep=Min(keep,(hand-root-delta*u).magnitude);
                }
            }
            return keep;
        }
        void Frame(int j){
            float t=j*tick;
            StepActor(Stick(t,180),Run(t));
            render[0].GetPropertyBlock(block);
            var h=Point(hip);var c=Point(neck);var k=Point(leg+1);var b=Point(leg+2);var l=Point(other+2);
            var w=Point(girl?8:15);
            float pitch=Atan2(h.z-c.z,c.y-h.y)*Rad2Deg;
            float knee=Atan2(Point(leg).z-k.z,Point(leg).y-k.y)*Rad2Deg;
            float shin=Atan2(k.z-b.z,k.y-b.y)*Rad2Deg;
            var x=actor.TransformPoint(girl?girl.FootLeft:paw.At(leg+2,new Vector3(-.089f,0,0)));
            var y=actor.TransformPoint(girl?girl.FootRight:paw.At(other+2,new Vector3(.089f,0,0)));
            trace.WriteLine(FormattableString.Invariant($"{t:F4},{m.Velocity.magnitude},{bearing},{h.x},{h.y},{Point(head).y},{pitch},{w.x},{w.y},{w.z},{knee},{shin},{k.y},{h.z-b.z},{h.z-l.z},{x.x},{x.y},{x.z},{y.x},{y.y},{y.z},{Gap()},{(girl?0:paw.highestMiss)},{Clearance()},{Inward(-1)},{Inward(1)}"));
        }
        float size=girl?1.19f:1.418f,offset=.425f*size;
        int height=full?990:600;
        LookStudy.Record(camera,flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,name+".mp4")),height*5/3,height,seconds*30,i=>{
            Frame(i*2);Frame(i*2+1);
            var p=m.Position;
            float turn=bearing-180;
            actor.SetPositionAndRotation(p+Vector3.left*offset,Quaternion.Euler(0,17+turn,0));
            copy.SetPositionAndRotation(p+Vector3.right*offset,Quaternion.Euler(0,89+turn,0));
            foreach(var a in twin)a.SetPropertyBlock(block);
            f.Apply();Aim(camera,0,0,size*.449f,size,0,p.x,p.z);
        },Titles());
        Object.DestroyImmediate(copy.gameObject);
        Debug.Log("MOTION studio complete "+name);
    }
    public static void Company(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        if(flag("INSTALL","0")=="1"){Expedition.Build("Riko");UnityEditor.AssetDatabase.SaveAssets();}
        bool full=flag("FULL","0")=="1",check=flag("CHECK","0")=="1";
        foreach(int id in new[]{2,0}){
            string name=id==0?"Nanachi":"Riko";
            if(flag("SUBJECT","Pair")!="Pair"&&flag("SUBJECT","Pair")!=name)continue;
            if(flag("FIELD","0")!="2")Companion(id,name,full,check);
            if(flag("FIELD","0")=="0")continue;
            float yaw=Route(id);
            var g=Opening.Check(false);g.Tick(.01f);
            if(!g.SelectHero(id))throw new InvalidDataException(name);
            g.Explore(yaw);
            LookStudy.Record(g.GetComponent<Camera>(),flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,name+"Field.mp4")),1440,810,seconds*30,i=>{
                for(int j=i*2;j<i*2+2;j++){
                    float t=j*tick;
                    g.Drive(Stick(t,yaw-g.Bearing),Run(t),j==0?new Vector2(19,0):Vector2.zero,j==0?2.78f:0,tick);
                }
            },"");
            Debug.Log($"MOTION field {name} heading {yaw} end {g.Traveler.Position}");
        }
    }
}
