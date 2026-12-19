using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Fixed scenic checks through the same world and camera used in Dawn.
// No editor controls, scene saves, navigation aids or quality overrides.
public static partial class LayerReview {
    public static void Scarp(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Run in batch mode.");
        Studio.Begin();
        if(Studio.flag("MOUTH","0")=="1")LayerSkyBuild.BakeNarrows();
        if(Studio.flag("GEODE","0")=="1")LayerSkyBuild.DeadCrystal();
        if(Studio.flag("COLUMNS","0")=="1")Columns();
        if(Studio.flag("MEADOW","0")=="1")LayersFloraBuild.RefreshMeadow();
        if(Studio.flag("PAINT","0")=="1")TerraceBake.Build();
        if(Studio.flag("WASH","0")=="1")GobletBuild.UpdateWash();
        if(Studio.flag("LANDMARKS","")!="")GobletBuild.RefreshBounds();
        var shots=new HashSet<string>(Studio.flag("SHOTS","all").Split(','));
        bool Want(string key)=>shots.Contains("all")||shots.Contains(key);
        int width=Clamp(int.Parse(Studio.flag("SIZE","1152")),640,2560);
        bool measure=Studio.flag("CLOCK","0")=="1";
        var game=Opening.Check(false);
        var camera=game.GetComponent<Camera>();
        game.Tick(.015f);
        int current=-1;
        void Set(int place){
            if(current==place)return;
            current=place;
            Land(game,place,1);
        }
        void See(string key,int n,float x,float y,float z,float tx,float ty,float tz,float fov=51){
            if(!Want(key))return;
            Set(n);
            var centre=game.Traveler.Position;
            float s=Book[n].s;
            Vector3 P(float a,float b,float c)=>centre+Out(s)*a+Vector3.up*b+Along(s)*c;
            var from=P(x,y,z);
            camera.transform.SetPositionAndRotation(from,Quaternion.LookRotation(P(tx,ty,tz)-from));
            camera.fieldOfView=fov;
            game.Landscape.View(centre,6);
            Plate.Print(camera,key,width,width*9/16,1,1,_=>{});
            if(Studio.flag("LOCATE","0")=="1")LocateBank(camera,key);
            if(measure&&(key=="combe"||key=="rise"||key=="ford"||key=="flowers"||key=="scree"||key=="rime"||key=="glade"))
                SampleBank(game,camera,key);
        }
        try{
            See("ledge",7,0,1.7f,4,8,3.2f,-4,60);
            See("combe",7,-3.6f,1.6f,0,5,2.41f,0,58);
            See("rise",7,1.3f,1.54f,0,0,3.37f,-9,59);
            See("sky",7,-1.3f,1.21f,0,5,8.6f,-8,62);
            See("dew",7,1.2f,.65f,-.8f,2.5f,.085f,-2.5f,42);
            See("edge",7,2.1f,1.21f,-.9f,2.6f,.56f,-8,49);
            See("strand",7,1.8f,3.6f,-3,0,0,1,41);
            See("cap",6,0,1.4f,-3.7f,3.5f,2.2f,5,55);
            See("slab",6,0,1.6f,-.8f,8,4,1,54);
            See("fern",6,1.53f,.57f,-.85f,3.3f,.14f,.2f,47);
            See("gate",1,0,1.28f,-2.8f,-8,2.8f,4,57);
            See("roof",1,-2,1.69f,1,3,9,6,60);
            See("pools",2,0,1.5f,-3,3,3.1f,7,62);
            See("spore",3,0,1.3f,-3.9f,0,.55f,3,56);
            See("pools2",3,3,1.2f,-2.5f,-2,4,3,65);
            See("rain",5,2,1.3f,-3,-4,2.25f,5,63);
            See("falls",5,3.7f,1.9f,.5f,-5,.37f,-1,57);
            See("hut",8,-4.1f,1.4f,0,4,2.42f,0,53);
            See("hutpath",8,.6f,1.64f,-2.73f,4.3f,.35f,-4,55);
            See("waves",9,0,1.91f,-3.64f,6.3f,3.58f,3.1f,62);
            See("ford",10,0,1.24f,-4,.38f,.95f,5,51);
            See("minnow",10,1.4f,3.82f,1,-2,.49f,3.75f,51);
            See("shoal",10,-2.73f,1.16f,-2.84f,-4,.12f,2,47);
            See("reed",10,.6f,.97f,-2,5,.14f,1,47);
            See("wet",10,.1f,1.13f,-2.68f,0,.29f,0,59);
            See("oar",10,2,1.43f,2,0,.28f,0,53);
            See("stepin",10,-3.91f,.71f,-.8f,0,.12f,0,51);
            See("pool",10,2.58f,1.67f,-4.71f,0,.16f,0,51);
            See("tarn",11,1.4f,1.4f,3,7,4.7f,-6,61);
            See("ammonite",13,0,1.55f,-3.41f,7,3,2,57);
            See("cave",14,0,1.6f,-3.8f,0,.79f,3,56);
            See("quartz",14,2.3f,.72f,2,2,.27f,4.67f,49);
            See("bluecrust",14,-2,1.47f,-6,.22f,5.41f,24,57);
            See("ridge",14,2,1.36f,17,-6,6.7f,31,60);
            See("cove",14,-2.76f,1.6f,-5,16,3.8f,28,61);
            See("tusk",14,0,1.4f,36,-14,4,25,63);
            See("straw",14,1,1.7f,2,-5,5.3f,-24,55);
            See("glint",14,-2.3f,1.46f,2,-8.15f,.54f,4,39);
            See("powder",14,.9f,.45f,1.76f,2,.046f,3.69f,46);
            See("spar",14,-.71f,.55f,2.65f,-3.67f,.19f,1.43f,44);
            See("stalactite",14,1.93f,1.46f,21,2.6f,8.65f,32,44);
            See("beam",14,1,1.46f,5,-4,.413f,13,53);
            See("cavepath",14,-1,1.2f,-21,-.3f,.6f,-12,56);
            See("veins",14,9,1.59f,2,13,1.83f,1,51);
            See("rooflight",14,.62f,1.56f,-2,-9,12.57f,2,67);
            See("ice",15,2,1.7f,-3,-4,3.14f,5,57);
            See("arch",16,4,.98f,.45f,-4,3,-.54f,60);
            See("flowers",17,3.64f,1.61f,-1,-4,1.07f,.54f,54);
            See("petals",17,1.5f,.56f,1,3,.09f,1.51f,39);
            See("cloud",17,-1,1.73f,-1,6,5.2f,-4,49);
            See("glade",17,-34.92f,5.71f,-3,-44,1.4f,6,47);
            See("dry",17,2.8f,1.44f,.67f,-9,3.4f,6.76f,43);
            See("lily",17,-8.3f,2.7f,-4.6f,-14,2.93f,-15,52);
            See("skein",17,1,1.53f,-1,-16,6.57f,6.35f,21);
            See("branch",17,-36.3f,2.3f,4,-45.41f,3.24f,.4f,41);
            See("peak",17,-9,7.43f,7,-19,3.01f,13,63);
            See("cradle",17,-16,6.1f,7.4f,-34,2.7f,-3.6f,58);
            See("bowl",17,-17,9.38f,12,-3,.6f,1.4f,61);
            See("roam",17,-37.6f,3.62f,-1,-41.2f,1.3f,-9.71f,50);
            See("glade2",17,-36.3f,2.3f,4,-45.41f,.94f,.4f,49);
            See("vale",17,-33.87f,2.4f,-9,-35.67f,.36f,3.77f,53);
            See("fork",17,-1.7f,1.49f,-1,-48,11.7f,5,49);
            See("veil",17,-2.66f,1.49f,3.1f,-52,24.7f,7.7f,64);
            See("hills",17,1.79f,1.68f,-15,-38,4,-1,54);
            See("hills2",17,.54f,1.47f,16.9f,-43,6,-2,54);
            See("hills3",17,12,3.1f,-2,-53,3,-4,54);
            See("springboard",17,-3.6f,1.49f,27,-46,21,4,52);
            See("leafroof",17,-12,4.26f,1.2f,-34,35,9,61);
            See("halo",17,-36.3f,2.3f,4,-35.1f,29,-1,64);
            See("peat",17,-5,1.45f,-4.51f,3,.51f,.5f,46);
            See("path",18,2.5f,1.65f,-2.4f,-2,3,6.71f,53);
            See("vine",19,0,1.43f,-3.6f,2,2.97f,4,53);
            See("shard",20,0,1.45f,-3.6f,4.8f,2.57f,6,58);
            See("scree",21,0,1.46f,-3.6f,4.81f,2.57f,6,58);
            See("basalt",21,0,1.87f,-2.1f,8,8,1,60);
            See("shale",22,0,1.33f,-3,-3,2,6,56);
            See("salt",22,-.24f,.49f,1.25f,-1.1f,.13f,2.6f,47);
            See("steam",23,-3.52f,1.77f,-1.4f,5,1.73f,2,57);
            See("rime",24,0,1.56f,-3.46f,-3.3f,2.23f,2,59);
            See("glacier",25,3.8f,1.82f,-.6f,-3,.98f,3,57);
            See("awning",7,2,2,-3,2,10.6f,-3.43f,61);
            See("buttress",7,7,2,-10,48,20,-28,58);
            See("tip",6,7,1.4f,-7,32,12,-2,42);
            See("crest",21,4,2.2f,-3,18,13,-1,56);
            See("well",7,3.37f,2.22f,-1.46f,10.31f,1.23f,-.46f,54);
            See("mist",7,8.4f,1.53f,-1.22f,13.27f,1.22f,-.45f,46);
            See("droplet",7,5.34f,.61f,-1.91f,6.74f,.314f,-3.11f,39);
            See("fiddle",7,6.44f,1.14f,5.42f,7.95f,.99f,4.12f,46);
            See("crook",7,6.35f,.64f,2.81f,7.3f,.391f,4.28f,39);
            See("lowcrown",7,7.18f,1.99f,2.68f,12.69f,6.22f,4.88f,61);
            See("willow",7,10.22f,3.73f,7.4f,17.12f,6.3f,9.71f,51);
            See("oak",7,7.6f,1.48f,6,13,4.36f,11,47);
            See("wood",8,-1.25f,1.63f,-.44f,2.98f,3.27f,-6.2f,45);
            See("chute",18,4.4f,1.69f,5.4f,-6.16f,6.97f,-3.45f,64);
            See("east",18,4.28f,1.44f,2.12f,-3.4f,3.27f,1.05f,61);
            See("seep",7,2.14f,1.49f,-2.15f,9.12f,1.47f,5.6f,44);
            See("poolrock",7,3,2.25f,5,8,1.16f,4.1f,44);
            See("farstone",7,5,1.87f,-4,11,.57f,-9.18f,56);
            See("grain",6,3.3f,1.68f,1.1f,12,1.61f,2.1f,41);
            See("vein",22,-2.1f,1,-3,-5,.9f,1,58);
            See("foot",22,-2.1f,1.01f,-2,2.4f,1.7f,2.7f,58);
            See("seafoam",26,-1.86f,1.48f,.07f,-10,1.86f,0,36);
            See("shore",26,0,1.34f,3,-6,.86f,0,51);
            See("precipice",26,-4.56f,1.44f,0,-27,22,0,56);
            See("cresting",26,3.2f,10.6f,4,-29,1,-3,49);
            See("brash",26,-1.67f,2.14f,-4.13f,-8,1.01f,3,52);
            See("edgefall",25,-4,1.65f,-4,-32,8,2,47);
            See("abyss",25,1.26f,5.93f,3,-29,2,7,65);
            See("sea",26,3.8f,1.82f,.6f,-3,1.98f,-1,57);
            See("under",7,1,.92f,0,5,3.51f,5,63);
            See("corner",7,3,1.76f,3,2,3.99f,-6,59);
            See("over",7,-1.7f,1.31f,1,4.1f,7,2,69);
            See("tooth",7,1,1.7f,1,2,5.1f,-5,36);
            See("twig",8,.74f,2.06f,-2,2,4.7f,-8,55);
            See("spur",4,2,1.71f,0,4,7.53f,5,55);
            See("shelter",6,.4f,1.71f,1,2,6.67f,-4,59);
            See("fissure",22,-1.55f,1.38f,-3,-8,2.2f,3,59);
            See("curtain",22,.9f,1.43f,2,7.13f,3.28f,1,54);
            See("agate",22,-1.8f,1.3f,1,-8,3.3f,-3,54);
            See("flint",24,-1.89f,1.4f,2,-9,2.7f,1,53);
            See("blue",24,.1f,1.49f,.34f,6.05f,3.1f,-3,66);
            See("water",10,1.7f,1.89f,1,-6,.516f,3,58);
            See("quay",10,2.74f,1.04f,2,6.5f,.086f,.3f,52);
            See("glow",15,1.74f,1.72f,2,5.4f,2.32f,-6,59);
            Debug.Log("SCARP complete "+Studio.proof);
        }finally{game.ReturnToGarden();}
    }

    // Report the surveyed bed and separation at a few fixed screen samples.
    // Takes the same streamed mesh as the player. Requires no colliders or
    // debug pass and never changes the materials being inspected.
    static void LocateBank(Camera cam,string key){
        var ridges=Resources.FindObjectsOfTypeAll<MeshRenderer>();
        Vector2[] pts={new(.14f,.76f),new(.33f,.7f),new(.5f,.82f),new(.78f,.75f),new(.16f,.5f),new(.43f,.5f),new(.61f,.57f),new(.87f,.49f)};
        var rays=new Ray[pts.Length];
        var view=new string[pts.Length];
        var limit=new float[pts.Length];
        cam.aspect=16f/9;
        for(int k=0;k<pts.Length;k++){
            rays[k]=cam.ViewportPointToRay(pts[k]);limit[k]=cam.farClipPlane;
        }
        foreach(var f in ridges){
            if(!f.gameObject.scene.IsValid()||!f.gameObject.activeInHierarchy||!f.enabled||!f.sharedMaterial||f.sharedMaterial.shader.name!="Moss/Reach/Bank")continue;
            var m=f.GetComponent<MeshFilter>().sharedMesh;
            Vector3[] p=null;
            int[] tri=null;
            var uv=new List<Vector4>();
            for(int k=0;k<rays.Length;k++){
                var r=rays[k];
                if(!f.bounds.IntersectRay(r,out float enter)||enter>limit[k])continue;
                if(p==null){p=m.vertices;tri=m.triangles;m.GetUVs(0,uv);}
                for(int j=0;j<tri.Length;j+=3){
                    int a=tri[j],b=tri[j+1],c=tri[j+2];
                    Vector3 e=p[b]-p[a],d=p[c]-p[a],s=r.origin-p[a];
                    Vector3 q=Vector3.Cross(r.direction,d);
                    float det=Vector3.Dot(q,e);
                    if(Abs(det)<1e-8f)continue;
                    float u=Vector3.Dot(s,q)/det;
                    if(u<0||u>1)continue;
                    q=Vector3.Cross(s,e);
                    float v=Vector3.Dot(r.direction,q)/det;
                    if(v<0||u+v>1)continue;
                    float t=Vector3.Dot(d,q)/det;
                    if(t<0||t>limit[k])continue;
                    var x=uv[a]*(1-u-v)+uv[b]*u+uv[c]*v;
                    limit[k]=t;
                    Vector3 at=r.GetPoint(t);
                    float grade=Abs(Vector3.Cross(e,d).normalized.y);
                    view[k]=$"{x.x:F0}/{x.y:F0} {at.x+133:F1},{at.y:F1},{at.z:F1} g{grade:F2}";
                }
            }
        }
        cam.ResetAspect();
        Debug.Log("BED "+key+" | "+string.Join(" | ",view));
    }
    // Measure render+flush via a synchronous one-pixel read on hardware D3D.
    // Includes CPU/GPU synchronization. This is a comparison, not game FPS.
    static void SampleBank(GalleryWalk g,Camera cam,string key){
        const int w=1440,h=810;
        var rt=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var tex=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
        var before=cam.targetTexture;
        var active=RenderTexture.active;
        double[] stats=new double[45];
        double ms=1000d/System.Diagnostics.Stopwatch.Frequency;
        var corner=new Rect(w/2,h/2,1,1);
        try{
            cam.targetTexture=rt;
            cam.aspect=(float)w/h;
            for(int k=-10;k<stats.Length;k++){
                long start=System.Diagnostics.Stopwatch.GetTimestamp();
                cam.Render();
                RenderTexture.active=rt;
                tex.ReadPixels(corner,0,0,false);
                RenderTexture.active=active;
                if(k>=0)stats[k]=(System.Diagnostics.Stopwatch.GetTimestamp()-start)*ms;
            }
            Array.Sort(stats);
            Debug.Log(FormattableString.Invariant($"SCARP draw {key} median {stats[22]:F3} p90 {stats[40]:F3} ms, resident {g.Landscape.Triangles} triangles"));
        }finally{
            cam.targetTexture=before;cam.ResetAspect();RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(rt);UnityEngine.Object.DestroyImmediate(tex);
        }
    }
}
