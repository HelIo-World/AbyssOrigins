using System;
using UnityEngine;
using static UnityEngine.Mathf;

// Sample math and real travel. Never read or write an input device here.
public static partial class StrideReview {
    public static void Controls(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        void Need(bool ok,string label){if(!ok)throw new InvalidOperationException(label);}
        var mouse=new GalleryWalk.MouseOrbit();
        Vector2 Sample(float x,float y,bool free=false,bool fine=false,int w=1280)=>
            mouse.Sample(new Vector2(x,y),w,720,free,fine);
        Need(Sample(600,350)==default,"initial pointer");
        var turn=Sample(640,370);
        Need((turn-new Vector2(12,-6)).magnitude<.001f,"look axes");
        Need(Sample(640,370)==default,"stationary");
        Need(Sample(680,370,false,true).x<turn.x,"fine adjustment");
        Need(Sample(710,370,true)==default&&Sample(300,200)==default,"Alt clutch");
        Need(Sample(-1,300)==default&&Sample(1050,250)==default,"window return");
        Need(Sample(590,210,w:1024)==default,"resize");
        var g=Opening.Check(false);
        g.Tick(tick);
        g.Explore(-20);
        var start=g.Traveler.Position;
        g.Drive(default,false,turn,0,tick);
        Need(Abs(DeltaAngle(g.Bearing,-8))<.01f&&g.Traveler.Position==start,"orbit without movement");
        g.FreezeMotion(true);
        g.Drive(Vector2.up,true,turn,1,tick);
        Need(Abs(DeltaAngle(g.Bearing,-8))<.01f&&g.Traveler.Position==start,"pause");
        g.FreezeMotion(false);
        for(int i=0;i<30;i++)g.Drive(Vector2.up,false,default,0,tick);
        Need(Abs(DeltaAngle(g.Traveler.Yaw,g.Bearing))<.5f,"camera-relative forward");
        Debug.Log($"CONTROL mouse={turn} yaw={g.Bearing} resets, pause and camera-relative movement OK");
        var floor=new Floor();
        for(int k=0;k<GalleryWalk.Members;k++){
            Need(g.SelectHero(k),"hero "+k);
            // The default view faces a solid bank within one metre. Take the clear lane.
            g.Explore(180);
            for(int i=0;i<30;i++)g.Drive(Vector2.up,false,default,0,tick);
            float walk=g.Traveler.Velocity.magnitude;
            for(int i=0;i<30;i++)g.Drive(Vector2.up,true,default,0,tick);
            float run=g.Traveler.Velocity.magnitude;
            Vector3 last=g.Traveler.Position;
            for(int i=0;i<18;i++)g.Drive(default,false,default,0,tick);
            float coast=Vector3.Distance(last,g.Traveler.Position);
            Debug.Log($"CONTROL {g.Explorer} walk={walk:F4} run={run:F4} stop={coast:F3} m");
            Need(Abs(walk-TrailMotor.WalkSpeed*g.Traveler.Scale)<.003f,"walk speed");
            Need(Abs(run-TrailMotor.RunSpeed*g.Traveler.Scale)<.003f,"run speed");
            Need(coast<.16f&&g.Traveler.Velocity.sqrMagnitude<.00001f,"braking");
            foreach(int fps in new[]{15,30,60,120}){
                var m=Motor(floor,45,k);
                for(int i=0;i<fps;i++)m.Step(Vector2.one,true,1f/fps);
                Need(Abs(m.Velocity.magnitude-run)<.004f,"diagonal run "+fps);
            }
        }
        g.Choose(0);
        Pivots();
        WalkSurvey.Run();
    }
}
