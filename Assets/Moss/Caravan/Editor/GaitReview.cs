using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;

// Exact same steering and speed schedule for all three actors. Keep the IK
// simulation on its own world path when turning the cast towards the camera.
public static partial class StrideReview {
    // Same steering code and spring arm as play. No cursor or keyboard.
    public static void Hike(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        var g=Opening.Check(false);g.Tick(tick);
        var camera=g.GetComponent<Camera>();
        string file=Path.GetFullPath(Path.Combine(proof,"Garden.mp4"));
        const int cut=60*7;
        var field=new TrailGround();
        // Find a clear bend for the fastest member. Use that input for
        // everyone, including the run-up, braking and turn of the camera.
        float yaw=0,metres=0,top=float.NegativeInfinity;
        for(int a=0;a<360;a+=5){
            var test=Motor(field,a,0);
            float length=0,buffer=.6f;
            for(int j=12;j<cut;j++){
                float t=j*tick;
                test.Step(Stick(t+5f,a),t>=2.15f,tick);
                length+=test.Velocity.magnitude*tick;
                buffer=Min(buffer,field.Clearance(test.Position.x,test.Position.z));
            }
            float score=length+buffer;
            if(score>top){top=score;yaw=a;}
        }
        LookStudy.Record(camera,flag("ENCODER"),file,1280,720,cut*3,i=>{
            int j=i%cut;
            if(j==0){
                int id=(i/cut+1)%3;
                if(!g.SelectHero(id))throw new InvalidDataException("No hero "+id);
                metres=0;g.Explore(yaw);
            }
            float t=j*tick;
            // Let the camera see a little of the turn before following.
            float pan=SmoothStep(0,1,InverseLerp(3.86f,5.62f,t));
            float look=SmoothStep(0,1,InverseLerp(2.28f,3.76f,t));
            var orbit=new Vector2(DeltaAngle(g.Bearing,yaw+74*pan+16*look),0);
            var move=j<12?Vector2.zero:Stick(t+5f,yaw-g.Bearing-orbit.x);
            g.Drive(move,t>=2.15f,orbit,j==0?2.15f:0,tick);
            metres+=g.Traveler.Velocity.magnitude*tick;
            if(j==cut-1)Debug.Log($"GAIT {g.Explorer} yaw={yaw:F0} travelled={metres:F2} m end speed={g.Traveler.Velocity.magnitude:F3}");
        },"",60);
    }
    public static void Settle(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        var g=Opening.Check(true);g.Tick(.01f);
        var f=g.GetComponent<Focus>();var cam=g.GetComponent<Camera>();
        var floor=new Floor();
        var actors=new Transform[3];var motors=new TrailMotor[3];
        var people=new ExpeditionActor[3];Wayfarer paw=null;
        var block=new MaterialPropertyBlock();
        for(int i=0;i<3;i++){
            if(!g.SelectHero(i))throw new InvalidDataException("Missing actor "+i);
            var actor=actors[i]=g.CurrentActor;
            if(i==0){paw=actor.GetComponent<Wayfarer>();paw.ResetRoam();}
            else{people[i]=actor.GetComponent<ExpeditionActor>();people[i].ResetPose();}
            motors[i]=Motor(floor,180,i);
        }
        foreach(var actor in actors)actor.gameObject.SetActive(true);
        using var trace=new StreamWriter(Path.Combine(proof,"sample.csv"));
        trace.WriteLine("n,id,speed,hipX,hipY,neckX,headX,headY,roll,yaw,pitch,x0,y0,z0,x1,y1,z1,handZ");
        int hz=int.Parse(flag("HZ","60"));
        float dt=1f/hz;
        void Step(int n){
            float t=n*dt;
            bool run=t>=3.5f && t<8f;
            var dir=t>=.25f&&t<9.4f?Vector2.down:Vector2.zero;
            for(int i=0;i<3;i++){
                var m=motors[i];var actor=actors[i];var a=people[i];
                m.Step(dir,run,dt);
                actor.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
                if(a){a.Perform(dt,m.Velocity,0,floor,-1,0);a.paint[0].GetPropertyBlock(block);}
                else paw.Roam(dt,m.Velocity,0,floor);
                var bones=a?block.GetMatrixArray("_Wayfarer"):null;
                Vector3 Joint(int j)=>a?bones[j].MultiplyPoint3x4(a.joints[j]):paw.Local(j);
                var hip=Joint(a?1:0);var neck=Joint(3);
                var headBone=a?bones[4]:paw.Joint(4);
                var head=Joint(4)+headBone.MultiplyVector(Vector3.up*.079f);
                var up=headBone.MultiplyVector(Vector3.up);
                var front=headBone.MultiplyVector(Vector3.forward);
                float roll=Atan2(-up.x,up.y)*Rad2Deg,yaw=Atan2(front.x,front.z)*Rad2Deg;
                float pitch=Atan2(hip.z-neck.z,neck.y-hip.y)*Rad2Deg;
                var x=actor.TransformPoint(a?a.FootLeft:paw.At(11,new Vector3(-.089f,0,0)));
                var y=actor.TransformPoint(a?a.FootRight:paw.At(25,new Vector3(.089f,0,0)));
                var hand=Joint(a?8:15);
                trace.WriteLine(FormattableString.Invariant($"{n},{i},{m.Velocity.magnitude},{hip.x},{hip.y},{neck.x},{head.x},{head.y},{roll},{yaw},{pitch},{x.x},{x.y},{x.z},{y.x},{y.y},{y.z},{hand.z}"));
            }
        }
        int frames=hz*11;
        if(flag("FILM","1")=="0"){
            for(int n=0;n<frames;n++)Step(n);
        }else{
            int every=hz/60;
            if(hz%60!=0)throw new InvalidOperationException("Film requires steps at 60 Hz or a multiple");
            LookStudy.Record(cam,flag("ENCODER"),Path.GetFullPath(Path.Combine(proof,"Trio.mp4")),1120,580,frames/every,j=>{
                for(int k=0;k<every;k++)Step(j*every+k);
                float t=j/60f;
                float angle=t<2?180:t<4.7f?16:t<6.4f?87:t<8.8f?180:22;
                for(int i=0;i<3;i++)
                    actors[i].SetPositionAndRotation(new Vector3((i-1)*.82f,0,0),Quaternion.Euler(0,angle,0));
                f.Apply();Aim(cam,0,0,.611f,1.39f);
            },"",60);
        }
        Debug.Log($"GAIT {proof} ticks={frames} hz={hz}");
    }
}
