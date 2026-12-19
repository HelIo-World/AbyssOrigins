using System.IO;
using UnityEngine;
using static RimRoute;

public static partial class LayerReview {
    const int PW=1440,PH=810;
    static void FaceRim(GalleryWalk g,int k)=>RimOrbitProof.Face(g,g.GetComponent<Camera>(),k);
    public static void Climb(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        var trip=g.Trip;
        Need(trip[0].Body==150&&trip[1].Body==500&&trip[2].Body==100&&trip[0].Ward==120&&trip[1].Ward==null&&trip[2].Ward==100,"Start");
        Need(trip[0].Food==110&&trip[1].Food==120&&trip[2].Food==100,"Provision");
        Need(global::Journey.Load(4,6,1.4f)>=120&&global::Journey.Load(4,12,.7f)>=120,"Upper pair");
        Need(!trip.Running,"Walk");trip.TogglePace();Need(trip.Running,"Run");trip.TogglePace();
        var spare=new Journey();
        spare[1].Hurt(170);spare[0].Hurt(1000);spare[2].Hurt(-10);
        Need(spare[1].Body==330&&spare[0].Body==0&&spare[2].Body==100,"Physical");
        Land(g,5,1);
        void Wait(int frames){
            for(int i=0;i<frames;i++)g.Drive(default,trip.Running,default,0,1f/60);
        }
        void Shot(string name,int id=-1){
            if(id>=0)FaceRim(g,id);
            Fill(g);
            Plate.Print(cam,name,PW,PH,1,1,_=>g.PaintStatus(new Vector2(-1,-1),PW,PH));
        }
        void HudShot(string name,int w,int h,int hover){
            float aspect=cam.aspect;
            cam.aspect=(float)w/h;
            var s=Mathf.Clamp(h/837f,.74f,2.7f);
            var mouse=new Vector2((89+135*hover)*s,h-90*s);
            Plate.Print(cam,name,w,h,1,1,_=>g.PaintStatus(mouse,w,h));
            cam.aspect=aspect;
        }
        // All three bands should read at distinct speeds, even where
        // successive cups differ by very little in absolute density.
        var low=Link(4,5);var medium=Link(9,11);var high=Link(4,6);
        int count=0;
        foreach(var e in Edges){
            Need(Link(e.to,e.from).Valid,"Missing reverse");
            Need((e.Target-e.A).magnitude+(Shore(e.from)?4.7f:WalkRadius(e.from))<=Reach,"Range on "+e.from+" / "+e.to);
            count++;
        }
        Need(count==44&&RimRoute.Seat(0).y-RimRoute.Seat(RimRoute.Return).y>19,"Height");
        // The optional route and the walking path share the lower bank.
        var road=new FourthGround(Start);
        float steepest=0;
        Vector3 last=Descent.Surface(Start);
        for(float s=Start+.25f;s<=1336;s+=.25f){
            var p=Descent.Surface(s);
            steepest=Mathf.Max(steepest,Mathf.Abs(p.y-last.y)/Vector3.ProjectOnPlane(p-last,Vector3.up).magnitude);
            last=p;
        }
        Debug.Log($"LOOM profile {count} edges, net {RimRoute.Seat(0).y-RimRoute.Seat(RimRoute.Return).y:F2} grade {steepest:F2} entry {road.Clearance(RimRoute.Seat(0).x,RimRoute.Seat(0).z):F2}");
        Need(low.FieldBand==0&&medium.FieldBand==1&&high.FieldBand==2&&
            low.LoadBand==0&&medium.LoadBand==1&&high.LoadBand==2,"Field legend");
        Need(low.Frequency*1.45f<medium.Frequency&&medium.Frequency*1.45f<high.Frequency,"Wave cadence");
        Debug.Log($"LOOM wave {low.Frequency:F3}/{medium.Frequency:F3}/{high.Frequency:F3}");
        void Key(int k){
            FaceRim(g,k);
            Need(g.InteractWithRim(),$"Miss on {g.RimNode} to {k}");
        }
        void Fly(int k,string tag){
            Need(g.Hero==1&&!g.Observing,"Reg");
            var before=trip[2].Ward;
            var nanachi=g.Member(0).position;
            var riko=g.Member(2).position;
            int recalls=g.Team.Recalls;
            void Hold(){
                Need(g.Member(0).position==nanachi&&g.Member(2).position==riko&&
                     g.Team[0].Position==nanachi&&g.Team[2].Position==riko&&g.Team.Recalls==recalls,
                     "Follower left before Reg landed");
                Need(trip[2].Ward==before,"Charged too early");
            }
            var path=Link(g.RimNode,k);
            Key(k);
            Need(!g.SelectHero(0)&&g.Pulling&&!g.InteractWithRim(),"Locks");
            int phase=0,frames=0,air=0,launch=0;
            float[] moment={0,.145f,.49f,.72f,.91f,1.155f,1.49f,2.095f};
            float[] momentsAir={-1.5f,-1.05f,-.70f,-.50f,-.35f,-.225f,-.10f};
            float[] launchTimes={-.18f,.17f,.37f,.60f};
            var block=new MaterialPropertyBlock();
            var actor=g.Member(1).GetComponent<ExpeditionActor>();
            Vector3 ray=default;
            float worstMiss=0,peakDelta=0,peakSpeed=0;
            Vector3 previousVelocity=default;
            var grip=path.Target+.024f*Vector3.up+.079f*Vector3.Cross(Vector3.up,path.Inward);
            float Arrival(Renderer r){
                r.GetPropertyBlock(block);
                return block.GetVector("_HomeLight").w;
            }
            void CheckLight(bool on){
                Need((Arrival(g.Member(0).GetComponent<Wayfarer>().body)>0)==on,"Nanachi recall");
                Need((Arrival(g.Member(2).GetComponent<ExpeditionActor>().paint[0])>0)==on,"Riko recall");
                Need(Arrival(actor.paint[0])==0,"Reg should not warp");
            }
            while(frames++<780&&g.Pulling){
                Hold();
                if(g.CastTime>0&&g.ClimbTime<=1.1f){
                    actor.paint[0].GetPropertyBlock(block);
                    var bones=block.GetMatrixArray("_Wayfarer");
                    Vector3 Point(int n)=>actor.transform.TransformPoint(bones[n].MultiplyPoint3x4(actor.joints[n]));
                    var d=grip-Point(8);
                    if(ray==default)ray=d.normalized;
                    if(g.CastTime<.36f)worstMiss=Mathf.Max(worstMiss,Vector3.Cross(d,ray).magnitude);
                    else if(g.ClimbTime<.715f)Need(d.magnitude<.002f,"Grip slid "+tag);
                    if(g.ClimbTime>.41f){
                        var toe=Point(16)-path.Target;
                        Need(toe.y>=-.008f||Vector3.Dot(toe,path.Inward)<-.014f,"Toe crossing "+tag);
                    }
                }
                if(launch<launchTimes.Length&&g.CastTime>=launchTimes[launch]){
                    if(tag=="first"||tag=="rise"||tag=="fork")Shot("fire-"+tag+launch);
                    launch++;
                }
                if(air<momentsAir.Length&&g.ClimbTime>=momentsAir[air]){
                    if(tag=="first"||tag=="rise"||air==1&&tag.StartsWith("go"))Shot("air-"+tag+air);
                    air++;
                }
                if(phase<moment.Length&&g.ClimbTime>=moment[phase]){
                    if(phase==0)Need((g.Member(1).position-path.Target).sqrMagnitude<.82f&&
                        g.Member(1).position.y<path.Target.y-.7f,"Missed rim");
                    if((tag=="rise"||tag=="return")||phase==0&&(tag=="back0"||tag=="first"))
                        Shot("climb-"+tag+phase);
                    phase++;
                }
                var lastFeet=g.Member(1).position;
                Wait(1);
                if(Mathf.Abs(g.ClimbTime)<.09f){
                    Vector3 velocity=(g.Member(1).position-lastFeet)*60;
                    if(previousVelocity!=default)
                        peakDelta=Mathf.Max(peakDelta,(velocity-previousVelocity).magnitude);
                    peakSpeed=Mathf.Max(peakSpeed,velocity.magnitude);
                    previousVelocity=velocity;
                }
            }
            Need(peakSpeed>.7f&&peakSpeed<1.75f&&peakDelta<.35f,"Snap at "+tag);
            Debug.Log($"LOOM contact {tag} speed {peakSpeed:F3} delta {peakDelta:F3}");
            Need(phase==moment.Length&&g.Team.Recalls==recalls+2,"Missing landing recalls");
            Need(!g.Pulling&&g.RimNode==k&&g.Cup==(Shore(k)?0:k),"Stalled "+k);
            Need(worstMiss<.002f,"Bent cast "+tag);
            Debug.Log($"LOOM timing {tag} {frames-1} ticks max deviation {worstMiss:F5} m");
            CheckLight(true);
            if(tag=="rise"||tag=="first"){
                Wait(9);Shot("recall-"+tag+"0");
                Wait(9);Shot("recall-"+tag+"1");
                Wait(10);Shot("recall-"+tag+"2");
                Wait(18);
            }else Wait(46);
            CheckLight(false);
            for(int i=0;i<3;i++)Need((g.Member(i).position-path.B).magnitude<3.06f,"Landing "+k);
            Need(Mathf.Abs(trip[2].Ward.Value-Mathf.Max(0,before.Value-path.Cost))<.01f,"Settlement "+tag);
            Debug.Log($"LOOM seat {k} / ward {trip[0].Ward:F1}, {trip[2].Ward:F1} / at {g.Traveler.Position}");
        }
        Wait(20);Shot("door",1);
        g.Drive(default,false,new Vector2(16,0),0,1f/30);
        Need(!Link(0,2).Valid&&!g.InteractWithRim(),"Skip");
        void Sense(int a,int b,string tag){
            g.SelectHero(2);Wait(24);Need(!g.InteractWithRim(),"Riko cast");
            if(a==5)HudShot("party",1920,1080,2);
            g.SelectHero(0);Wait(28);Need(!g.Observing,"Passive sensing");
            Shot(tag+"-still",a);
            Key(a);Wait(30);Shot(tag+"-thin",a);
            Need(g.Observing&&Mathf.Abs(g.ObservedLoad-Link(g.RimNode,a).Cost)<.01f,"Thin");
            Key(b);Wait(24);Shot(tag+"-deep",b);
            Need(g.Observing&&Mathf.Abs(g.ObservedLoad-Link(g.RimNode,b).Cost)<.01f,"Thick");
            if(a==5){HudShot("small",960,540,-1);HudShot("narrow",832,832,0);}
            Key(b);Need(!g.Observing,"Toggle");Key(a);
            g.SelectHero(1);Wait(26);Need(!g.Observing,"Reg sight");
        }
        for(int i=1;i<=RimRoute.Return;i++){
            if(i==5)Sense(5,6,"fork");
            if(i==10)Sense(10,11,"low");
            Shot("gate"+i,i);
            Fly(i,i==1?"first":i==5?"rise":i==RimRoute.Return?"return":"go"+i);
        }
        Need(trip.Shell&&trip[2].Ward>0&&trip[0].Ward>0&&Mathf.Abs(g.Station-RimRoute.End)<.3f,"Safe path");
        Shot("home");
        // Both sides of the fork, including turning back up to the entry.
        for(int i=RimRoute.Return-1;i>=0;i--){
            FaceRim(g,i);
            if(i==14||i==0||i==5)Shot("reverse"+i,i);
            if(i==0){
                g.SelectHero(0);Wait(21);Key(i);Wait(23);
                Need(g.Observing&&g.ObservedLoad>0,"Sense the original cliff");
                Shot("read-entry",i);g.SelectHero(1);Wait(24);
            }
            Fly(i,"back"+i);
        }
        Need(Mathf.Abs(g.Station-Start)<.3f,"No way back");
        Shot("start-again");
        foreach(int i in new[]{1,2,3,4,6,4,6,7,8,9,11,9,11,12,13,14,15}){
            Fly(i,"short"+i);
            if(i==6&&g.Trip[2].Ward==0)Shot("depleted");
        }
        Need(g.Cup==0&&trip[2].Ward==0&&trip[0].Ward==0&&trip[1].Ward==null&&trip[2].Food==100,"Home");
        Need(g.VisitSite(RimRoute.Site)&&g.RimNode==High,"Fault landing");
        Fill(g);
        for(int i=High;i<=LastStep;i++)Fly(Next(i),"fault"+i);
        for(int i=LastStep;i>=High;i--)Fly(i,"up"+i);
        Debug.Log("LOOM BOTH PASS / 44 directions");
    }

    // Record the actual opening, including the first free choice at the pool.
    // No assist, cursor input, camera path or extra props for the reel.
    public static void CrownRun(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        Need(g.SelectHero(1)&&g.VisitSite(RimRoute.Site),"Wall landing");
        Fill(g);
        const int w=1280,h=720,fps=30;
        string file=Path.GetFullPath(Path.Combine(Studio.proof,"HighCups.mp4"));
        int rest=fps*2,shots=0;
        bool done=false;
        LookStudy.Record(cam,Studio.flag("ENCODER"),file,w,h,60*fps,frame=>{
            if(!g.Pulling&&--rest==0){
                if(g.Cup==Pool)done=true;
                else{
                    Need(g.Cup==High+shots&&g.InteractWithRim(),"Missing onward halo");
                    Debug.Log($"CREST cast {g.Cup}, frame={frame}");
                    shots++;
                    rest=shots==LastStep-High+1?fps*2:fps;
                }
            }
            g.StepSun(1.0/fps);
            g.Drive(default,false,default,0,1f/fps);
            g.PaintStatus(new Vector2(-1,-1),w,h);
        },"",fps,()=>done);
        Need(done&&shots==LastStep-High+1,"Incomplete upper route");
        Debug.Log("CREST reel "+file);
    }

    // Rehearse a retreat at the first lip, then descend via both relays.
    // Use only gameplay inputs, including moving the view to face the bank.
    public static void EchoRun(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        Land(g,5,1);
        Fill(g);
        const int w=1600,h=900,rate=30;
        string file=Path.GetFullPath(Path.Combine(Studio.proof,"Echo.mp4"));
        int frame=0;
        void Tap(int k){
            Debug.Log($"LOOM take {frame} from {g.RimNode} to {k} leader {g.Hero}");
            Need(g.InteractWithRim(),"Unreachable "+g.RimNode+" -> "+k);
        }
        int Step(int k=-1,Vector2 turn=default){
            if(k>=0)turn=Vector2.ClampMagnitude(RimOrbitProof.Turn(cam,Link(g.RimNode,k).Target),5);
            g.Drive(default,false,turn,0,1f/rate);
            g.PaintStatus(new Vector2(-1,-1),w,h);
            return ++frame;
        }
        System.Collections.Generic.IEnumerable<int> Shots(){
            foreach(int k in new[]{1,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15}){
                if(k==0||k==1&&frame>0){
                    var sight=Link(g.RimNode,k).Target-g.Traveler.Position;
                    var turn=new Vector2(Mathf.DeltaAngle(g.Bearing,YawOf(sight)),
                         ViewPitch(sight.normalized)-Mathf.DeltaAngle(0,cam.transform.eulerAngles.x)-5);
                    const int pan=42;
                    float last=0;
                    for(int i=1;i<=pan;i++){
                        float t=Mathf.SmoothStep(0,1,i/(float)pan);
                        yield return Step(-1,(t-last)*turn);
                        last=t;
                    }
                    for(int i=0;i<9;i++)yield return Step();
                }
                if(k==0||k==5||k==10){
                    g.SelectHero(0);
                    for(int i=0;i<20;i++)yield return Step(k);
                    Tap(k);
                    for(int i=0;i<42;i++)yield return Step(k);
                    if(k!=0){
                        for(int i=0;i<22;i++)yield return Step(k+1);
                        Tap(k+1);
                        for(int i=0;i<47;i++)yield return Step(k+1);
                    }
                    g.SelectHero(1);
                }
                int dwell=k<=1||k==5||k==10?26:20;
                for(int i=0;i<dwell;i++)yield return Step(k);
                Tap(k);
                while(g.Pulling)yield return Step();
                Need(g.RimNode==k,"Wrong shore");
                Debug.Log($"LOOM landed {frame} at {k}");
                for(int i=0;i<(k==RimRoute.Return?69:23);i++)yield return Step();
            }
        }
        using var shots=Shots().GetEnumerator();
        bool done=false;
        LookStudy.Record(cam,Studio.flag("ENCODER"),file,w,h,rate*200,
            _=>done=!shots.MoveNext(),"",rate,()=>done);
        Need(done&&g.RimNode==RimRoute.Return&&g.Trip.Shell,"Incomplete reel");
        Debug.Log("LOOM Reel "+file+" frames="+frame);
    }
}
