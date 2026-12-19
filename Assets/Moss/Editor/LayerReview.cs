using System;
using System.IO;
using System.Threading;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

// All stills use the Dawn player. Only the optional location scouting
// camera may leave the orbit. The survey does not touch desktop input.
public static partial class LayerReview {
    static void Need(bool ok,string why){if(!ok)throw new InvalidDataException(why);}
    static void Fill(GalleryWalk g){
        var watch=System.Diagnostics.Stopwatch.StartNew();
        while(!g.Landscape.Ready){
            if(watch.Elapsed.TotalSeconds>20)throw new TimeoutException("Surface "+g.Station+" queue "+g.Landscape.Waiting);
            Thread.Sleep(1);
            g.Landscape.View(g.Traveler.Position,g.GetComponent<Focus>().time);
        }
    }
    static void Land(GalleryWalk g,int i,int hero){
        if(!g.SelectHero(hero)||!g.TravelTo(i))throw new InvalidDataException("Landing "+i+" / "+hero);
        Need((g.Traveler.Position-Stop(i)).magnitude<.03f,"Landing moved "+i);
        Need(Vector3.Distance(g.CurrentActor.position,g.Traveler.Position)<.001f,"Actor drift "+i);
        Fill(g);
        Need(g.Landscape.Sectors>0&&g.Landscape.Triangles>0,"Empty floor at "+i);
    }
    static void Inspect(GalleryWalk g,int i){
        var w=g.Landscape;
        Debug.Log($"TRAVERSE {i:00} {g.Explorer} depth={Depth(g.Station):F1}, eye {g.transform.position} yaw={g.Bearing:F1} banks={w.Sectors}/{w.Triangles}, crowns={w.Crowns}, plots={w.Plants}");
    }
    // Terrain edits change seeded pillar locations. Refresh only their bindings,
    // keeping the approved meshes, pigment, and canopy library intact.
    public static void Seat(){
        RefreshBanks();
        Check();
    }
    // World-space meshes and contact patches must agree with the current
    // route before looking at the first frame. Rebuild them in one session.
    public static void RebuildRoute(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        BrookField.Load();
        LayerSkyBuild.DeadCrystal();
        LayersFloraBuild.RefreshForest();
        CarveBanks();
        RefreshBanks();
        Check();
    }
    static void RefreshBanks(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        var banks=UnityEditor.AssetDatabase.LoadAssetAtPath<FourthPlants>("Assets/Resources/LayersFlora/Meadow.asset");
        Need(banks&&banks.rimePaint,"Unprepared ice library");
        // Preserve the exact baked transforms. A portable yaw reconstruction
        // can round differently near a borderline seat on an irregular slope.
        const string folder="Proof/LayersFlora/";
        Directory.CreateDirectory(folder);
        byte[] seats;
        using(var recorder=new StreamWriter(folder+"LiveHosts.tsv",false,new System.Text.UTF8Encoding(false))){
            seats=FrostLayout.Make("Art/LayersFlora/Saddles.tsv",(h,m,index)=>
                recorder.WriteLine(FormattableString.Invariant($"{index}\t{h.name}\t{m.m00:R}\t{m.m01:R}\t{m.m02:R}\t{m.m03:R}\t{m.m10:R}\t{m.m11:R}\t{m.m12:R}\t{m.m13:R}\t{m.m20:R}\t{m.m21:R}\t{m.m22:R}\t{m.m23:R}")));
        }
        File.WriteAllBytes(folder+"LiveLayout.bin",seats);
        Need(seats.Length>20000,"Empty ice contacts");
        banks.frost=seats;
        UnityEditor.EditorUtility.SetDirty(banks);
        UnityEditor.AssetDatabase.SaveAssetIfDirty(banks);
        Debug.Log($"TRAVERSE bank contacts refreshed {seats.Length}");
    }
    public static void Native(){ WalkSurvey.Run(); Check(); }
    public static void Check(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        try{
            int hero=int.Parse(Studio.flag("HERO","-1"));
            var token=Studio.flag("STOPS","all");
            if(token=="all"){
                for(int page=0;page<3;page++){
                    Plate.Print(cam,"district-"+page,800,450,3,3,n=>{
                        int k=9*page+n;
                        Land(g,k,hero<0?k%3:hero);
                        g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);
                    });
                    Inspect(g,page*9+8);
                }
            }else{
                int width=int.Parse(Studio.flag("WIDTH","1408"));
                foreach(string line in token.Split(',')){
                    int k=int.Parse(line);
                    Plate.Print(cam,"arrival-"+k.ToString("D2"),width,width*9/16,1,1,n=>{
                        Land(g,k,hero<0?k%3:hero);
                        g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);
                    });
                    Inspect(g,k);
                }
            }
            g.ReturnToGarden();
            g.Tick(.03f);
            Need(!g.OnLayer&&!g.Exploring&&Planting.active&&Sunwell.active&&cam.farClipPlane<200,"Garden state");
            Plate.Print(cam,"return",1024,576,1,1,i=>g.Tick(0));
            Debug.Log("TRAVERSE complete");
        }finally{g.ReturnToGarden();}
    }
}
