#if !UNITY_EDITOR
using System.Collections;
using System.IO;
using UnityEngine;
using static Descent;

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
    IEnumerator Tour(){
        stage="atlas";
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Wildlife","Player"));
        Directory.CreateDirectory(folder);
        yield return null;
        foreach(string key in new[]{"Dial","Strata","Ledger","Ink"})
            Check(Resources.Load<Texture2D>("FieldBook/"+key),"missing plate "+key);
        Check(Resources.Load<TextAsset>("FieldBook/Index"),"missing page data");
        var g=Camera.main.GetComponent<GalleryWalk>();
        Check(!g.studio&&!g.OnLayer,"start at Dawn");
        Check(RimMusic.Bound,"Rain on the Rim music source");
        Check(RimMusic.Toggle()&&!RimMusic.Toggle(),"Music toggle");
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
                var positions=new[]{g.Member(0).position,g.Member(1).position,g.Member(2).position};
                Vector3 p=g.Traveler.Position;
                float yaw=g.Bearing;
                g.FreezeMotion(true);
                for(int room=1;room<=2;room++){
                    g.SwitchRooms();
                    yield return null;yield return null;
                    g=Camera.main.GetComponent<GalleryWalk>();
                    Check(RimMusic.Bound&&music&&Object.FindObjectsByType<RimMusic>().Length==1,"duplicate score on transfer");
                    Check(g.studio==(room==1)&&g.Hero==hero&&g.Exploring&&g.held,"preserve held step");
                    if(room==1)Check(g.Team==null&&Object.FindObjectsByType<PartyActor>().Length==(hero==0?0:1),"solo study");
                }
                Check(g.OnLayer&&g.LastLanding==i&&(g.Traveler.Position-p).sqrMagnitude<.00001f&&
                      Mathf.Abs(Mathf.DeltaAngle(yaw,g.Bearing))<.01f,"restore station and camera");
                PartyPresent(g);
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
        g.ReturnToGarden();
        yield return null;
        Debug.Log($"TRAVERSE built landmarks={Book.Length} studio trips={transfers} allocated peak={peak}MiB errors={errors}");
        Application.Quit(errors==0?0:3);
    }
}
#endif
