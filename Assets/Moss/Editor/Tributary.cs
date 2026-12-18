using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
using static Studio;

public static partial class LayerReview {
    public static void Tributary(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        OrbitBackdrop.Attach(cam);
        const float dt=1f/60;
        string encoder=flag("ENCODER");
        bool film=!string.IsNullOrEmpty(encoder);
        var ground=new FourthGround(Field);
        try{
            for(int hero=0;hero<(film?1:3);hero++){
                Land(g,Meadow,hero);
                float bottom=20,maximum=0,arm=99;
                var pilot=new WalkTheCreek();
                using var log=new StreamWriter(proof+"/cross-"+hero+".tsv");
                log.WriteLine("frame\tx\ty\tz\troom\tstation\tyaw\tdistance");
                int i=0;
                void Tick(bool back=false){
                    var p=g.Traveler.Position;
                    if(back)pilot.Exit(g,dt);
                    else if(i<42)g.Drive(default,false,default,0,dt);
                    else pilot.Enter(g,dt);
                    var q=g.Traveler.Position;
                    float clearance=ground.Clearance(q.x,q.z);
                    float range=Vector3.Distance(q+Vector3.up*.71f,cam.transform.position);
                    if(i%6==0)log.WriteLine($"{i}\t{q.x-BrookField.X:F3}\t{q.y:F3}\t{q.z:F3}\t{clearance:F3}\t{g.Station:F2}\t{g.Bearing:F1}\t{range:F2}");
                    Need(clearance>=-.001f&&Abs(g.Station-Field)<34&&g.OnLayer&&g.Exploring,"Unwalkable crossover at "+q);
                    Need((q-p).magnitude<.063f,"Gap in bank at "+q);
                    maximum=Max(maximum,Abs(q.y-p.y));
                    bottom=Min(bottom,clearance);
                    arm=Min(arm,range);
                    i++;
                }
                if(film){
                    int width=int.Parse(flag("WIDTH","1536"));
                    int fps=int.Parse(flag("FPS","30"));
                    LookStudy.Record(cam,encoder,Path.GetFullPath(proof+"/Headwater.mp4"),width,width*9/16,23*fps,frame=>{
                        for(int j=0;j<60/fps;j++)Tick();
                    },"",fps);
                }else while(i<1480&&WalkTheCreek.ToFalls(g)>.17f)Tick();
                Debug.Log($"CREEK in {hero} frames {i} position {WalkTheCreek.Where(g):F2} gap={bottom:F2} step={maximum:F3} arm={arm:F2}");
                Need(WalkTheCreek.ToFalls(g)<.2f,"Missed falls "+g.Traveler.Position);
                for(int k=0;k<1800&&!WalkTheCreek.BackOnTrail(g);k++)Tick(true);
                Debug.Log($"CREEK out {hero} frames {i} position {WalkTheCreek.Where(g):F2} gap={bottom:F2} step={maximum:F3} arm={arm:F2}");
                Need(WalkTheCreek.BackOnTrail(g),"Compass return stalled");
            }
        }finally{g.ReturnToGarden();}
    }
}
