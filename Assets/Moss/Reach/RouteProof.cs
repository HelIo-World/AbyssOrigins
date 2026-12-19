using System.Collections;
using System.IO;
using UnityEngine;
using static Descent;

// Test input only. Approach a marker by turning the normal orbit camera,
// so an unreachable elevation cannot pass by injecting a cursor position.
public static class RimOrbitProof {
    public static Vector2 Turn(Camera cam,Vector3 target){
        Vector3 d=(target-cam.transform.position).normalized;
        var e=cam.transform.eulerAngles;
        return new Vector2(Mathf.DeltaAngle(e.y,RimRoute.YawOf(d)),
            Mathf.DeltaAngle(e.x,-Mathf.Asin(Mathf.Clamp(d.y,-1,1))*Mathf.Rad2Deg));
    }
    public static void Face(GalleryWalk g,Camera cam,int n){
        var link=RimRoute.Link(g.RimNode,n);
        if(!link.Valid)throw new InvalidDataException("Non-neighbour "+g.RimNode+" -> "+n);
        for(int i=0;i<28;i++){
            var turn=Turn(cam,link.Target);
            if(turn.sqrMagnitude<.01f)break;
            g.Drive(default,false,Vector2.ClampMagnitude(turn,18),0,1f/30);
        }
    }
}

#if !UNITY_EDITOR
// An opt-in, no-window test for the shipping atlas, player and camera.
// Unlike moving a camera in the editor this exercises the built resource set,
// including the transfer between the exploration and study scenes.
public sealed partial class PlayerProof {
    IEnumerator WaitForGround(GalleryWalk g){
        double end=Time.realtimeSinceStartupAsDouble+10;
        while(!g.Landscape.Ready){
            if(Time.realtimeSinceStartupAsDouble>end)throw new System.TimeoutException("Terrain queue "+g.Landscape.Waiting);
            g.Landscape.View(g.Traveler.Position,g.GetComponent<Focus>().time);
            yield return null;
        }
        Check(g.Landscape.Sectors>0&&g.Landscape.Triangles>0,"terrain active");
    }

    void PartyPresent(GalleryWalk g){
        Check(g.Team!=null&&g.Team.Leader==g.Hero&&g.Traveler==g.Team[g.Hero],"party control");
        for(int k=0;k<GalleryWalk.Members;k++){
            var member=g.Member(k);
            Check(member&&member.gameObject.activeInHierarchy&&
                Vector3.Distance(member.position,g.Team[k].Position)<.002f,"party body "+k);
            Check(Vector3.Distance(g.Traveler.Position,g.Team[k].Position)<=PartyTrail.RecallRange+.01f,"party distance "+k);
        }
    }
    // Run the same time inputs as the main loop. The hidden player has
    // no focused keyboard and does not advance time on its own.
    void ClockPass(GalleryWalk g){
        var clock=g.Trip.Clock;
        Check(clock.Day==1&&clock.Minute==480,"Opening time");
        g.StepSun(120);
        Check(clock.Minute==540,"120 seconds per hour");
        g.FreezeMotion(true);
        g.StepSun(2880);g.StepSun(0,true);
        Check(clock.Day==1&&clock.Minute==540,"Frozen time");
        g.FreezeMotion(false);
        g.StepSun(0,true);
        Check(clock.Minute==720,"Noon");
        g.StepSun(1320);
        Check(clock.Minute==1380,"Night");
        Check(Shader.GetGlobalVector("_DayCycle").x>.99f,"Night lighting in player");
        g.StepSun(120);
        Check(clock.Minute==0&&clock.Day==2,"Midnight");
        g.StepSun(960);
        Check(clock.Minute==480&&clock.Day==2,"Day two");
        Debug.Log("DIURNAL player time, pause, sunset and rollover OK");
    }
    void CheckRim(GalleryWalk g){
        stage="cup crossing";
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","FaultFilm","Player"));
        Directory.CreateDirectory(folder);
        var cam=Camera.main;
        var trip=g.Trip;
        const int w=1440,h=810;
        void Step(int n){for(int i=0;i<n;i++)g.Drive(default,trip.Running,default,0,1f/30);}
        void Aim(int n){
            cam.aspect=(float)w/h;
            RimOrbitProof.Face(g,cam,n);
        }
        // Keep the pointer well away from the halo while aiming.
        void CheckRimLook(int n){
            Aim(n);
            var p=new Vector2(85,75);
            var moved=p+new Vector2(12,6);
            Vector2 Look(Vector2 at)=>g.MouseLook(at,w,h,0,out _);
            Check(Look(new Vector2(-1,0))==Vector2.zero&&Look(p)==Vector2.zero,"window return must not pan");
            float start=g.Bearing;
            var turn=Look(moved);
            Check(turn.x>0&&turn.y<0,"mouse blocked on rim "+g.RimNode+" -> "+n);
            g.Drive(default,false,turn,0,1f/30);
            Check(Mathf.Abs(Mathf.DeltaAngle(start,g.Bearing)-turn.x)<.01f,"rim camera yaw");
            g.Drive(default,false,Look(p),0,1f/30);
            Check(!g.Pulling&&Mathf.Abs(Mathf.DeltaAngle(start,g.Bearing))<.01f,"aim without cast");
            Check(Look(moved)==turn,"consistent sensitivity");
        }
        void Tap(int n){
            Aim(n);
            var at=cam.WorldToViewportPoint(RimRoute.Link(g.RimNode,n).Target);
            if(!g.InteractWithRim())throw new InvalidDataException($"E blocked at {g.RimNode} -> {n}, viewport {at:F3}, pitch {cam.transform.eulerAngles.x}");
        }
        void Capture(string file,int n){
            Aim(n);
            g.PaintStatus(new Vector2(85,75),w,h);
            Packed(cam,"cup-"+file,w,h,true);
        }
        void Swing(int n,bool framed=false){
            Check(g.Hero==1&&!g.Observing,"Reg only");
            var edge=RimRoute.Link(g.RimNode,n);
            float ward=trip[2].Ward.Value;
            if(!framed)Tap(n);
            else if(!g.InteractWithRim())throw new InvalidDataException($"Landing view missed {g.Cup} -> {n}");
            var n0=g.Member(0).position;
            var n2=g.Member(2).position;
            int recalled=g.Team.Recalls;
            for(int f=0;f<412&&g.Pulling;f++){
                Check(n0==g.Member(0).position&&n2==g.Member(2).position&&recalled==g.Team.Recalls,"waiting followers");
                Step(1);
            }
            Check(g.Team.Recalls==recalled+2,"recall both at the lip");
            Check(!g.Pulling&&g.RimNode==n&&g.Cup==(RimRoute.Shore(n)?0:n),"end of swing");
            Check(Mathf.Abs(trip[2].Ward.Value-Mathf.Max(0,ward-edge.Cost))<.01f,"landing only");
            Step(25);PartyPresent(g);
        }
        // Start with the default leader and change characters in place.
        Check(g.Hero==0&&g.Cup==0,"Arrival with Nanachi");
        Aim(1);
        Check(!g.InteractWithRim(),"Cannot sense a descent");
        g.SelectHero(1);Step(16);
        CheckRimLook(1);
        g.Drive(default,false,new Vector2(16,0),0,1f/30);
        Check(!g.InteractWithRim(),"off-centre marker must not cast");
        Capture("entry",1);
        // The live start and atlas restart should both offer E without
        // moving the pointer or nudging the camera over the edge.
        Check(g.VisitSite(RimRoute.Site)&&g.Cup==RimRoute.High,"restart at the fault");
        Step(14);
        for(int i=RimRoute.High;i<=RimRoute.LastStep;i++){
            int next=RimRoute.Next(i);
            var path=RimRoute.Link(i,next);
            var at=cam.WorldToViewportPoint(path.Target);
            Check(path.B.y<path.A.y&&path.Cost==0&&g.Cup==i,"crest falls");
            Debug.Log($"CREST step {i}->{next} y={path.A.y:F1} projection={at:F3} heading={g.DescentHeading():F2}");
            g.PaintStatus(new Vector2(-1,-1),w,h);
            Packed(cam,"fault-"+i,w,h,true);
            Swing(next,true);
        }
        Check(trip[2].Ward==100&&trip[0].Ward==120,"downhill entry cost");
        // Head out along the two lower-cost relays, then use every
        // connection in reverse, all the way back to the first cliff.
        for(int i=2;i<=RimRoute.Return;i++){
            if(i==5||i==10){
                g.SelectHero(2);Step(14);
                Aim(i+1);
                Check(!g.InteractWithRim(),"Riko cannot cast");
                g.SelectHero(0);Step(14);
                Check(!g.Observing,"no passive sight");
                var before=trip[2].Ward;
                Tap(i);Step(17);Capture(i==5?"low":"shallows",i);
                Check(g.Observing&&Mathf.Abs(g.ObservedLoad-RimRoute.Link(i-1,i).Cost)<.01f,"weak anchor");
                Tap(i+1);Step(16);Capture(i==5?"high":"medium",i+1);
                Check(g.Observing&&g.ObservedLoad>RimRoute.Link(i-1,i).Cost,"dense anchor");
                g.SelectHero(1);Step(15);
                Check(!g.Observing&&trip[2].Ward==before,"no reading cost");
                Capture(i==5?"reg":"gorge",i);
            }
            if(i==RimRoute.Return)Capture("merge",i);
            Swing(i);
        }
        Check(Mathf.Abs(g.Station-RimRoute.End)<.3f&&trip.Shell&&trip[2].Ward>0&&trip[0].Ward>0,"lower bank");
        Capture("exit",RimRoute.Return-1);
        for(int i=RimRoute.Return-1;i>=0;i--){
            if(i==0){
                g.SelectHero(0);Step(15);Tap(i);Step(13);Capture("reverse",i);
                Check(g.Observing&&g.ObservedLoad>0,"entry now uphill");
                CheckRimLook(i);
                Check(g.Observing,"looking around should not cancel sensing");
                g.SelectHero(1);Step(15);CheckRimLook(i);Capture("back",i);
            }
            Swing(i);
        }
        Check(Mathf.Abs(g.Station-RimRoute.Start)<.3f&&trip[1].Ward==null,"return to entry");
        // From the side slope return to the head of the descent.
        Swing(RimRoute.Pool);
        for(int i=RimRoute.LastStep;i>=RimRoute.High;i--)Swing(i);
        Check(g.Cup==RimRoute.High,"back to fault");
        for(int i=RimRoute.High;i<=RimRoute.LastStep;i++)Swing(RimRoute.Next(i));
        // Both shortcut directions must work without visiting the relay.
        foreach(int i in new[]{2,3,4,6,4,6,7,8,9,11,9,11,12,13,14,15})Swing(i);
        Check(Mathf.Abs(g.Station-RimRoute.End)<.3f&&trip[2].Food==100&&trip[2].Ward==0&&trip[0].Ward==0,"exit");
        cam.ResetAspect();
        Debug.Log("RIMCENTER centre aim, off-axis miss, both forks, return ascent and 44 directions OK");
        Debug.Log("RIMLOOK player checked Reg outbound and reverse, Nanachi sensing, yaw and full-speed pointer");
        Debug.Log("LOOM player checked both banks, 44 directions, E targeting, observation, recall and depletion");
    }
    IEnumerator Tour(){
        stage="atlas";
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Wildlife","Player"));
        Directory.CreateDirectory(folder);
        yield return null;
        foreach(string key in new[]{"Dial","Strata","Ledger","Ink"})
            Check(Resources.Load<Texture2D>("FieldBook/"+key),"missing plate "+key);
        Check(Resources.Load<TextAsset>("FieldBook/Index"),"missing page data");
        var g=Camera.main.GetComponent<GalleryWalk>();
        Check(!g.studio&&g.OnLayer&&g.Exploring&&g.Cup==RimRoute.High&&g.Hero==1,"start at the fault");
        var opening=WaitForGround(g);
        while(opening.MoveNext())yield return opening.Current;
        stage="fault film";
        string saved=folder;
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","FaultFilm","Player"));
        Directory.CreateDirectory(folder);
        Check(g.InPrologue&&!g.Member(0).gameObject.activeInHierarchy,"Only Reg and Riko leave the cave");
        var foley=Resources.Load<AudioClip>("Score/FaultFoley");
        Check(foley&&Mathf.Abs(foley.length-GalleryWalk.PrologueLength)<.02f,"Rappel sound timing");
        var heights=new float[]{8.86f,11.47f,14.56f,18.74f,21.73f};
        float top=g.Member(1).position.y;
        Camera.main.aspect=16f/9;
        foreach(float t in heights){
            g.SamplePrologue(t);
            Check(g.InPrologue&&!g.Member(0).gameObject.activeInHierarchy&&
                g.Member(1).gameObject.activeInHierarchy&&g.Member(2).gameObject.activeInHierarchy,"Duo "+t);
            Check((g.Member(2).position-g.Member(1).position).magnitude<.77f,"Carry "+t);
            Packed(Camera.main,"film-"+Mathf.RoundToInt(t*100),1600,900,true);
        }
        float fall=top-g.Member(1).position.y;
        Check(fall>150&&fall<156,"Fault height");
        g.SamplePrologue(GalleryWalk.PrologueLength);
        PartyPresent(g);
        Check(g.BeginPrologue(),"Replay");
        g.SamplePrologue(14.4f);
        g.EndPrologue();
        PartyPresent(g);
        Debug.Log($"ABSEIL built {fall:F2}m duo, audio, landing and replay OK");
        folder=saved;
        stage="atlas";
        var spawn=g.Traveler.Position;
        Check(Vector3.Distance(spawn,RimRoute.FaultLanding)<.01f,"spawn on the high cup");
        var openingCamera=Camera.main;
        var originalFolder=folder;
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","FaultFilm","Player"));
        Directory.CreateDirectory(folder);
        void OpeningShot(string file){
            openingCamera.aspect=16f/9;
            g.PaintStatus(new Vector2(-20,-20),1600,900);
            Packed(openingCamera,file,1600,900,true);
        }
        OpeningShot("start");
        Debug.Log($"CREST boot {spawn:F3}, above road {spawn.y-Stop(RimRoute.Site).y:F1}, heading {g.Bearing:F2}");
        float wall=RimRoute.YawOf(Vector3.ProjectOnPlane(spawn,Vector3.up));
        g.Drive(default,false,new Vector2(Mathf.DeltaAngle(g.Bearing,wall),-55),0,1f/30);
        for(int f=0;f<20;f++)g.Drive(default,false,default,0,1f/30);
        OpeningShot("wall");
        openingCamera.ResetAspect();
        folder=originalFolder;
        Check(RimMusic.Bound,"Rain on the Rim music source");
        Check(RimMusic.Toggle()&&!RimMusic.Toggle(),"Music toggle");
        ClockPass(g);
        var music=Object.FindAnyObjectByType<RimMusic>();
        uint seed=WildSeed.Value;
        int observed=0;
        int maxSubmissions=0;
        long peak=0;
        int transfers=0;
        for(int i=0;i<Book.Length;i++){
            stage="landmark "+i;
            int hero=i%3;
            if(!g.SelectHero(hero)||!g.TravelTo(i))throw new InvalidDataException("Failed landing "+i);
            yield return null;
            var wait=WaitForGround(g);
            while(wait.MoveNext())yield return wait.Current;
            g.Drive(default,false,default,0,1f/60);
            Check(g.OnLayer&&g.Exploring&&g.LastLanding==i&&g.Hero==hero,"travel");
            Check((g.Traveler.Position-Stop(i)).magnitude<.03f,"arrival floor");
            Check((g.CurrentActor.position-g.Traveler.Position).magnitude<.003f,"hero follows");
            Check(float.IsFinite(g.DescentHeading()),"compass");
            PartyPresent(g);
            Packed(Camera.main,i.ToString("D2"),1600,900,true);
            var visitors=g.Landscape.Fauna;
            Check(visitors.Seed==seed,"seed across landings");
            for(int k=0;k<8;k++)if(visitors.Population((FaunaKind)k)>0)observed|=1<<k;
            maxSubmissions=Mathf.Max(maxSubmissions,visitors.DrawCalls);
            Debug.Log($"WILD at {i} in range={visitors.Count}+{visitors.SquidCount} in frustum={visitors.Visible} submissions={visitors.DrawCalls} geometry={visitors.Triangles}");
            if(i==Meadow){
                var stand=g.Traveler.Position;
                int n=visitors.Population(FaunaKind.Mimic);
                Check(n>0,"no mimics in garden");
                float key=visitors.Animal(0).initial;
                g.Redistribute();
                Check(visitors.Seed!=seed&&visitors.Population(FaunaKind.Mimic)>0&&
                    (visitors.Population(FaunaKind.Mimic)!=n||Mathf.Abs(key-visitors.Animal(0).initial)>.000001f)&&
                    g.Traveler.Position==stand,"reroll in place");
                seed=visitors.Seed;
            }
            long used=UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong()/1048576;
            peak=System.Math.Max(peak,used);
            Debug.Log($"TRAVERSE {i:D2} {g.Explorer} depth={Depth(g.Station):F1} banks={g.Landscape.Sectors} allocated={used}MiB");
            if(i==Home||i==Meadow||i==25){
                stage="return "+i;
                for(int n=0;n<18;n++)g.Drive(Vector2.up,true,default,0,1f/60);
                var party=g.Team;
                var record=g.Trip;
                record.TogglePace();
                g.PaintStatus(new Vector2(-1,-1),1280,720);
                var positions=new[]{g.Member(0).position,g.Member(1).position,g.Member(2).position};
                Vector3 p=g.Traveler.Position;
                float yaw=g.Bearing;
                g.FreezeMotion(true);
                for(int room=1;room<=2;room++){
                    g.SwitchRooms();
                    yield return null;yield return null;
                    g=Camera.main.GetComponent<GalleryWalk>();
                    Check(RimMusic.Bound&&music&&Object.FindObjectsByType<RimMusic>().Length==1,"duplicate score on transfer");
                    g.StepSun(120);
                    Check(g.Trip.Clock.Minute==480&&g.Trip.Clock.Day==2,"Held room clock");
                    if(room==1)Check(Shader.GetGlobalVector("_DayCycle")==Vector4.zero,"Neutral studio");
                    Check(g.studio==(room==1)&&g.Hero==hero&&g.Exploring&&g.held,"preserve held step");
                    if(room==1)Check(g.Team==null&&Object.FindObjectsByType<PartyActor>().Length==(hero==0?0:1),"solo study");
                }
                Check(g.OnLayer&&g.LastLanding==i&&(g.Traveler.Position-p).sqrMagnitude<.00001f&&
                      Mathf.Abs(Mathf.DeltaAngle(yaw,g.Bearing))<.01f,"restore station and camera");
                PartyPresent(g);
                Check(g.Trip==record&&g.Trip.Running,"party status and gait across rooms");
                record.TogglePace();
                Check(g.Team==party&&Object.FindObjectsByType<PartyActor>().Length==2,"one guest pair");
                for(int k=0;k<3;k++)Check((positions[k]-g.Member(k).position).sqrMagnitude<.00001f,"preserve party "+k);
                var again=WaitForGround(g);
                while(again.MoveNext())yield return again.Current;
                Packed(Camera.main,"back-"+i,960,540,false);
                g.FreezeMotion(false);
                transfers++;
            }
            yield return null;
        }
        Check(observed==255&&maxSubmissions>0,"not all species or rendering active");
        Debug.Log($"WILD eight habitat populations, seed recall, shuffle and persistent soundtrack OK. Max submissions {maxSubmissions}");
        stage="garden";
        g.ReturnToGarden();
        yield return null;yield return null;
        Check(!g.Exploring&&!g.OnLayer&&Planting.active&&Sunwell.active&&Camera.main.farClipPlane<200,"garden lighting and room");
        Packed(Camera.main,"garden",1280,720,true);
        stage="creek to descent";
        Check(g.WalkFromBrook()&&g.OnLayer&&g.LastLanding<0&&WalkTheCreek.ToFalls(g)<.03f,"walk from Dawn");
        var ready=WaitForGround(g);
        while(ready.MoveNext())yield return ready.Current;
        yield return null;
        Check(g.Landscape.Fauna.Population(FaunaKind.Demon)>=4,"missing creek shoals");
        Packed(Camera.main,"headwater",1600,900,true);
        var pilot=new WalkTheCreek();
        for(int tick=0;tick<1800&&!WalkTheCreek.BackOnTrail(g);tick++){
            pilot.Exit(g,1f/60);
            if(tick%40==39)yield return null;
        }
        Check(WalkTheCreek.BackOnTrail(g),"blocked creek exit");
        PartyPresent(g);
        Debug.Log($"TRAVERSE creek joined station={g.Station:F2} recalls={g.Team.Recalls}");
        for(int k=0;k<3;k++){
            int next=(g.Hero+1)%3;
            var p=g.Member(next).position;
            Check(g.SelectHero(next)&&g.CurrentActor.position==p&&g.Traveler.Position==p,"handoff in place");
            for(int j=0;j<26;j++)g.Drive(Vector2.up,true,default,0,1f/60);
            PartyPresent(g);
        }
        Debug.Log("SQUAD runtime checked party at 27 landings, 3 study roundtrips, 3 moving switches");
        Check(g.WalkFromBrook()&&WalkTheCreek.ToFalls(g)<.03f,"reset to creek");
        stage="rim approach";
        Check(g.SelectHero(0)&&g.TravelTo(5),"cliff");
        var shore=WaitForGround(g);
        while(shore.MoveNext())yield return shore.Current;
        var dial=g.Trip.Clock;
        Check(dial.Minute==480&&dial.Day==2,"Travel retained time");
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Daybreak","Player"));
        Directory.CreateDirectory(folder);
        foreach(int minute in new[]{720,990,1170,1380,345,480}){
            g.StepSun(0,true);
            Check(dial.Minute==minute,"Preview hotkey");
            g.Drive(default,false,default,0,0);
            g.PaintStatus(new Vector2(-5,-5),1440,810);
            Packed(Camera.main,"time-"+(minute/60).ToString("00")+(minute%60).ToString("00"),1440,810,true);
        }
        Debug.Log("DIURNAL player kept time across 27 landings and 3 studio visits");
        CheckRim(g);
        g.ReturnToGarden();
        yield return null;
        Debug.Log($"TRAVERSE built landmarks={Book.Length} studio trips={transfers} allocated peak={peak}MiB errors={errors}");
        Application.Quit(errors==0?0:3);
    }
}
#endif
