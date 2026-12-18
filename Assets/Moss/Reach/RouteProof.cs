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
                Vector3 p=g.Traveler.Position;
                float yaw=g.Bearing;
                g.FreezeMotion(true);
                for(int room=1;room<=2;room++){
                    g.SwitchRooms();
                    yield return null;yield return null;
                    g=Camera.main.GetComponent<GalleryWalk>();
                    Check(RimMusic.Bound&&music&&Object.FindObjectsByType<RimMusic>().Length==1,"duplicate score on transfer");
                    Check(g.studio==(room==1)&&g.Hero==hero&&g.Exploring&&g.held,"preserve held step");
                }
                Check(g.OnLayer&&g.LastLanding==i&&(g.Traveler.Position-p).sqrMagnitude<.00001f&&
                      Mathf.Abs(Mathf.DeltaAngle(yaw,g.Bearing))<.01f,"restore station and camera");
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
        Debug.Log($"TRAVERSE built landmarks={Book.Length} studio trips={transfers} allocated peak={peak}MiB errors={errors}");
        Application.Quit(errors==0?0:3);
    }
}
#endif
