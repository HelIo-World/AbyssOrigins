using System;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

// One world cache per active field camera. It owns the stream, never the party.
// The motor and its floor survive a trip to Study, but the GPU cache does not.
public sealed partial class FourthWorld : IDisposable {
    readonly Camera lens;
    readonly Sunwell brook;
    readonly Skyfield canopy;
    readonly GameObject garden;
    readonly GameObject root;
    readonly Color clear;
    readonly CameraClearFlags flags;
    readonly float far;
    readonly bool spring,shafts,green;
    readonly Vector3 home;
    readonly OrbitBackdrop surround;
    bool joined;
    MeshFilter upper;
    MeshFilter[] glade,extended;
    readonly LayerSky sky;
    readonly FaultWall walls;
    readonly Hollow hollow;
    readonly Ornaments landmarks;
    readonly LayersFlora herbs;
    readonly GobletForest forest;
    readonly Wayside wayside;
    public Wildlife Fauna {get;private set;}
    readonly Terraces terraces;
    readonly FourthGround ground;
    bool disposed;
    public int Sectors=>terraces.Cells;
    public int Waiting=>terraces.Waiting;
    public bool Ready=>terraces.Settled&&herbs.Ground.Settled;
    public int Crowns=>forest.LastCrowns;
    public int Triangles=>terraces.ResidentTriangles;
    public int Plants=>herbs.ActiveTiles;
    public FourthWorld(Camera camera,FourthGround surface){
        lens=camera;
        ground=surface;
        far=lens.farClipPlane;
        flags=lens.clearFlags;clear=lens.backgroundColor;
        brook=camera.GetComponent<Sunwell>();
        canopy=camera.GetComponent<Skyfield>();
        spring=brook&&brook.enabled;
        shafts=canopy&&canopy.enabled;
        if(brook&&brook.reflected?.Length>0&&brook.reflected[0])
            garden=brook.reflected[0].transform.root.gameObject;
        green=garden&&garden.activeSelf;
        if(green){
            home=garden.transform.position;
            surround=garden.GetComponentInChildren<OrbitBackdrop>(true);
        }
        root=new GameObject("Fourth Layer • 6920 – 12020 m"){hideFlags=HideFlags.DontSave};
        try{
            if(shafts)canopy.enabled=false;
            if(spring)brook.enabled=false;
            if(green)garden.SetActive(false);
            lens.farClipPlane=544;
            Shader.SetGlobalTexture("_ReachSilk",Resources.Load<Texture2D>("LayerSky/Silk"));
            lens.clearFlags=CameraClearFlags.SolidColor;
            var t=root.transform;
            terraces=new Terraces(t,lens);
            sky=new LayerSky(t,lens);
            sky.Landmark(0,Square(Acid,21),-Out(Acid));
            sky.Landmark(1,Square(Cloud,-35,6),Out(Cloud));
            sky.Landmark(2,Square(Jets,20),-Out(Jets));
            walls=new FaultWall(t,lens);
            hollow=new Hollow(t,lens);
            landmarks=new Ornaments(t,lens,ground);
            forest=new GobletForest(t,lens);
            herbs=new LayersFlora(t,lens,(plate,eye)=>{
                landmarks?.Footprints(plate,eye);
                terraces?.Footprints(plate,eye);
            });
            wayside=new Wayside(lens,ground);
            Fauna=new Wildlife(lens,ground);
        }catch{Dispose();throw;}
    }
    // Smooth transitions keep a single step from changing weather at a band edge.
    static Vector4 Weather(float s,float h,float cave){
        var air=Vector4.Lerp(new(.216f,.328f,.386f,.0074f),new(.133f,.315f,.354f,.0058f),Fade(93,503,s));
        air=Vector4.Lerp(air,new(.174f,.340f,.458f,.0066f),Fade(Cave+128,Blue-123,s));
        air=Vector4.Lerp(air,new(.314f,.547f,.584f,.0063f),Fade(Blue-75,PetalGate+112,s));
        air=Vector4.Lerp(air,new(.102f,.155f,.221f,.0068f),Fade(-55,-596,h));
        air=Vector4.Lerp(air,new(.064f,.104f,.174f,.0056f),Fade(-1630,-2500,h));
        air=Vector4.Lerp(air,new(.163f,.384f,.398f,.0046f),Near(s,376,18,115));
        air=Vector4.Lerp(air,new(.081f,.089f,.162f,.00465f),Fade(SeaLip-238,SeaLip-83,s));
        return Vector4.Lerp(air,new(.034f,.099f,.13f,.023f),cave);
    }
    // The cloud shadows and bright shafts move through the same openings.
    // Each small pool comes from a visible roof gap, pool, mineral or spray.
    static void Daylight(float s,float y,float time,float cave){
        float turn=Sin(.000765f*y);
        var day=new Vector4((.283f+.119f*turn)/.944f,(-.218f+.045f*turn)/.944f,time,
            (1-.82f*cave)*Lerp(.93f,.68f,Fade(SlateGorge-352,FrostRib-62,s)));
        Shader.SetGlobalVector("_ReachDay",day);
        Vector4 hue=default,spot=default;
        void Pool(Vector3 p, float radius,float strength,float red,float green,float blue){
            spot=new(p.x,p.y,p.z,1/radius);
            hue=new(red,green,blue,strength);
        }
        if(Abs(s-Hut)<43)Pool(Door+Vector3.up*1.1f,8.1f,Near(s,Hut,18,43)*0.53f,1,.78f,.54f);
        else if(Abs(s-Bath)<32)Pool(BathOrigin,6.6f,Near(s,Bath,15,32)*.728f,.693f,1,.816f);
        else if(Abs(s-376)<55)Pool(Square(376,-6,1),11,Near(s,376,22,55),1,.89f,.53f);
        else if(Abs(s-Ford)<30)Pool(Square(Ford,1),8,Near(s,Ford,16,30)*.38f,.36f,.951f,.962f);
        else if(cave>.01f)Pool(Square(Cave+7,-1,1.5f),10,cave,.18f,.91f,1);
        else if(Abs(s-Blue)<83)Pool(Square(Blue,-9,3),15,Near(s,Blue,27,83)*.407f,.596f,.84f,1);
        else if(Abs(s-Glass)<66)Pool(Square(Glass+10,-8,4),13,Near(s,Glass,26,66),1,.86f,.54f);
        else if(Abs(s-Jets)<44)Pool(Square(Jets,14,2),14,Near(s,Jets,16,44)*1.82f,1,.54f,.19f);
        else if(s>SeaLip-87)Pool(Square(Length-9,-4,1),17,Fade(SeaLip-87,SeaLip-8,s),.35f,.81f,.97f);
        Shader.SetGlobalVector("_ReachHalo",spot);
        Shader.SetGlobalVector("_ReachHue",hue);
    }
    void Treetops(bool on){
        if(on&&!upper){
            var obj=new GameObject("Garden / sunlit crown forks"){hideFlags=HideFlags.DontSave};
            obj.transform.SetParent(root.transform,false);
            obj.transform.localPosition=Vector3.right*BrookField.X;
            upper=obj.AddComponent<MeshFilter>();
            upper.sharedMesh=Resources.Load<Mesh>("Reach/HighCanopy");
            var oak=Resources.Load<GameObject>("Goblet/Elder");
            if(!upper.sharedMesh||!oak)throw new InvalidOperationException("Missing creek overstory");
            var renderer=obj.AddComponent<MeshRenderer>();
            renderer.sharedMaterial=oak.GetComponentInChildren<MeshRenderer>(true).sharedMaterial;
            // Keep the existing baked sky windows and sun shafts readable.
            // These high, distant leaf masses receive light without blocking the floor.
            renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
            renderer.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
        }
        if(upper)upper.gameObject.SetActive(on);
        if(on){
            glade=brook.reflected;
            extended=new MeshFilter[glade.Length+1];
            Array.Copy(glade,extended,glade.Length);
            extended[glade.Length]=upper;
            brook.reflected=extended;
        }else if(brook&&ReferenceEquals(brook.reflected,extended)){
            brook.reflected=glade;
            glade=extended=null;
        }
    }
    // Move the actual Dawn scene root, including its GPU plants, water and
    // reflection pass. The outer test panorama is replaced by real cliffs.
    void Headwater(bool on){
        if(!green||!garden||joined==on)return;
        joined=on;
        if(!on){
            if(shafts&&canopy)canopy.enabled=false;
            if(spring&&brook)brook.enabled=false;
            garden.SetActive(false);
        }
        Vector3 shift=on?new Vector3(BrookField.X,0,0):Vector3.zero;
        garden.transform.position=home+shift;
        if(brook)brook.origin=shift;
        Shader.SetGlobalVector("_BrookOffset",new Vector4(shift.x,0,0,on?1:0));
        if(surround)surround.Show(!on);
        Treetops(on);
        if(on){
            garden.SetActive(true);
            if(spring&&brook)brook.enabled=true;
            if(shafts&&canopy)canopy.enabled=true;
        }
    }
    public void BeforeOrbit(Vector3 feet,float time){
        ground.Follow(feet);
        // Install the sight mesh before the very first camera sweep.
        landmarks.Tick(feet,time);
    }
    public void View(Vector3 feet,float time){
        if(disposed||!lens)return;
        float s=ground.Station;
        Headwater(Abs(s-Field)<(joined?191:169));
        float cave=Near(s,Cave,92,152);
        Daylight(s,feet.y,time,cave);
        Vector4 fog=Weather(s,feet.y,cave);
        Vector4 tint=Vector4.Lerp(new(1.01f,.99f,.875f,.22f),new(.84f,.943f,1,.29f),Fade(360,688,s));
        tint=Vector4.Lerp(new(.883f,.953f,1,.32f),tint,Fade(159,414,s));
        tint=Vector4.Lerp(tint,new(.786f,.89f,1,.41f),Max(cave,Fade(Glass+128,Curtain-192,s)));
        lens.backgroundColor=new Color(fog.x,fog.y,fog.z);
        Shader.SetGlobalVector("_ReachFog",fog);
        Shader.SetGlobalVector("_ReachTint",tint);
        terraces.Tick(feet,s,time);
        wayside.Track(s);
        // The spray receivers have to be collected before the weather flush.
        if(Abs(s-Bath)<61){
            float warmth=Near(s,Bath,24,61);
            sky.Mist(Local(BathOrigin,Bath,.46f,2.137f,.079f),.906f,warmth*.896f);
            sky.Mist(Local(BathOrigin,Bath,-.01f,2.264f,.072f),.469f,warmth*.487f);
            sky.Mist(Local(BathOrigin,Bath,.61f,.09f,.051f),1.644f,warmth*.135f);
        }
        forest.Tick(feet,s,time,sky);
        // Humidity is continuous over both banks, every cup link and the
        // return slope. It falls away on the trails toward the hot spring.
        float basin=Max(Near(s,1194,166,247),Near(s,Ford,61,173));
        sky.Tick(feet,time,Near(s,Cave,94,133),basin);
        walls.Tick(feet,s,time);
        hollow.Tick(feet,s,time);
        herbs.Tick(feet,time,ground);
        Fauna.Survey(feet,s,time);
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        Headwater(false);
        terraces?.Dispose();
        wayside?.Dispose();
        Fauna?.Dispose();
        herbs?.Dispose();
        forest?.Dispose();
        landmarks?.Dispose();
        hollow?.Dispose();
        walls?.Dispose();
        sky?.Dispose();
        if(root){
            root.SetActive(false);
            if(Application.isPlaying)Object.Destroy(root);else Object.DestroyImmediate(root);
        }
        Shader.SetGlobalVector("_ReachDay",Vector4.zero);
        Shader.SetGlobalVector("_ReachHue",Vector4.zero);
        Shader.SetGlobalTexture("_ReachSilk",null);
        Shader.SetGlobalVector("_ReachFog",Vector4.zero);
        Shader.SetGlobalVector("_ReachTint",Vector4.zero);
        if(!lens)return;
        lens.clearFlags=flags;lens.backgroundColor=clear;lens.farClipPlane=far;
        if(green&&garden)garden.SetActive(true);
        if(spring&&brook)brook.enabled=true;
        if(shafts&&canopy)canopy.enabled=true;
    }
}