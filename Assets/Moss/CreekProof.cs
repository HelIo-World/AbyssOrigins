#if UNITY_STANDALONE_WIN && !UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Stopwatch=System.Diagnostics.Stopwatch;
using static System.FormattableString;

// Exercise the shipping scene and its public controls with a sequence of
// stick values. No OS input, screen capture, foreground window or audio.
public sealed class CreekProof:MonoBehaviour {
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch(){
        if(!Application.isBatchMode||Array.IndexOf(Environment.GetCommandLineArgs(),"-creekProof")<0)return;
        var check=new GameObject("Creek control checks");
        DontDestroyOnLoad(check);
        check.AddComponent<CreekProof>();
    }
    const int W=1920,H=1080,Steps=FootpathTake.Frames;
    const float Wide=16f/9f;
    string output,stage="initialization";
    Camera cam;
    GalleryWalk nav;
    Focus focus;
    Wayfarer actor;
    RenderTexture hdr;
    int errors,checks,renders,roomCount;
    float maxDeviation;
    struct Point {
        public long ticks,drive;
        public long allocated,reserved;
        public int gc,frame;
        public Vector3 pos;
        public float yaw,margin,speed,blush;
    }
    readonly Point[] series=new Point[Steps*2];
    readonly Matrix4x4[] joints=new Matrix4x4[Wayfarer.Count];
    void Check(bool ok,string reason){
        if(!ok)throw new InvalidDataException(stage+" / "+reason);
        checks++;
    }
    static double Ms(long ticks)=>ticks*1000d/Stopwatch.Frequency;
    void OnEnable(){
        Application.logMessageReceived+=Log;
        RenderPipelineManager.endCameraRendering+=After;
    }
    void OnDisable(){
        Application.logMessageReceived-=Log;
        RenderPipelineManager.endCameraRendering-=After;
        if(cam&&cam.targetTexture==hdr)cam.targetTexture=null;
        if(hdr){hdr.Release();Destroy(hdr);}
    }
    void After(ScriptableRenderContext ctx,Camera camera){
        if(cam&&cam==camera&&cam.targetTexture==hdr)renders++;
    }
    void Log(string msg,string trace,LogType type){
        if(type==LogType.Error||type==LogType.Exception||type==LogType.Assert)errors++;
    }
    void Update(){
        if(Time.realtimeSinceStartup>225){Debug.LogError("ORIGIN creek timeout / "+stage);Application.Quit(13);}
    }
    IEnumerator Start(){
        var seq=Run();
        while(true){
            bool more;
            try{more=seq.MoveNext();}
            catch(Exception ex){
                Debug.LogError("ORIGIN creek failed / "+stage+" / "+ex);
                Application.Quit(3);yield break;
            }
            if(!more)yield break;
            yield return seq.Current;
        }
    }
    void BindRoom(bool studio){
        roomCount++;
        cam=Camera.main;
        Check(cam&&cam.enabled&&cam.allowHDR&&cam.allowMSAA,"camera");
        Check(cam.GetUniversalAdditionalCameraData().renderPostProcessing==!studio,"room post processing");
        nav=cam.GetComponent<GalleryWalk>();
        focus=cam.GetComponent<Focus>();
        actor=focus.subject.GetComponent<Wayfarer>();
        Check(SceneManager.GetActiveScene().buildIndex==(studio?1:0)&&nav.studio==studio&&focus.studio==studio,"active room");
        Check(actor&&actor.Ready&&actor.ground&&actor.performing,"traveler");
        if(studio)Check(!Planting.active&&!Sunwell.active&&!focus.exploring,"studio globals");
        else{
            Check(Planting.active&&Planting.active.UseEarlyDepth&&Planting.active.groups.Count==12,"early depth");
            Check(Sunwell.active&&Sunwell.active.reflected!=null,"missing reflection setup");
            var grove=Sunwell.active.reflected;
            // The temporary far meshes have DontSave flags. Verify the
            // actual render list and its parent, not a global object search.
            Check(grove.Length==4,"reflected mesh count "+grove.Length);
            Check(grove[2]&&grove[3]&&grove[2].sharedMesh&&grove[3].sharedMesh&&
                  grove[2].transform.parent==grove[3].transform.parent&&
                  grove[2].transform.parent.GetComponent<OrbitBackdrop>()&&
                  grove[2].gameObject.activeInHierarchy&&grove[3].gameObject.activeInHierarchy,"grove hierarchy");
        }
        cam.enabled=false;
        cam.targetTexture=hdr;
        cam.aspect=Wide;
    }
    void Still(string title){
        var prev=RenderTexture.active;
        var img=new Texture2D(W,H,TextureFormat.RGBAFloat,false,true);
        var png=new Texture2D(W,H,TextureFormat.RGBA32,false);
        try{
            focus.Apply();
            cam.Render();
            RenderTexture.active=hdr;
            img.ReadPixels(new Rect(0,0,W,H),0,0,false);
            var values=img.GetRawTextureData<Color>();
            var pixels=png.GetRawTextureData<Color32>();
            int clipped=0,missing=0;
            float peak=0;
            for(int i=0;i<values.Length;i++){
                Color p=values[i];
                if(!float.IsFinite(p.r+p.g+p.b))throw new InvalidDataException(title+" nonfinite");
                if(p.r>.99f&&p.g>.99f&&p.b>.99f)clipped++;
                if(p.r>.94f&&p.g<.006f&&p.b>.94f)missing++;
                pixels[i]=p.gamma;
                peak=Mathf.Max(peak,Mathf.Max(p.r,Mathf.Max(p.g,p.b)));
            }
            Check(peak>.12f&&peak<6&&clipped<W*H/20&&missing<64,title+" broken HDR or materials");
            png.Apply();
            File.WriteAllBytes(Path.Combine(output,title+".png"),png.EncodeToPNG());
            Debug.Log(Invariant($"ORIGIN creek still {title} / peak {peak:F3} / white {clipped} / magenta {missing}"));
        }finally{
            RenderTexture.active=prev;Destroy(img);Destroy(png);
        }
    }
    void ComparePose(Vector4 face,float blush){
        Check(actor.expression.Equals(face)&&actor.blush==blush,"expression changed across rooms");
        for(int j=0;j<joints.Length;j++){
            var m=actor.Joint(j);
            for(int k=0;k<16;k++)maxDeviation=Mathf.Max(maxDeviation,Mathf.Abs(m[k]-joints[j][k]));
        }
        Check(maxDeviation<.00001f,"joint deviation "+maxDeviation);
    }
    IEnumerator Run(){
        output=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","PlayCreek"));
        Directory.CreateDirectory(output);
        File.WriteAllText(Path.Combine(output,"Run.txt"),"INCOMPLETE");
        Check(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Direct3D11,"D3D11");
        Debug.Log("ORIGIN creek player "+Application.unityVersion+" / "+SystemInfo.graphicsDeviceName+" / "+SystemInfo.graphicsDeviceType);
        QualitySettings.vSyncCount=0;
        Application.runInBackground=true;
        hdr=new RenderTexture(W,H,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear){antiAliasing=4};
        Check(hdr.Create()&&hdr.format==RenderTextureFormat.RGB111110Float&&hdr.antiAliasing==4,"packed HDR x4");
        yield return null;
        BindRoom(false);
        Check(!nav.Exploring,"default view lost");
        var spawn=actor.transform.position;
        var facing=actor.transform.rotation;
        Application.targetFrameRate=60;
        for(int k=0;k<8;k++){cam.Render();yield return null;}
        long first=Stopwatch.GetTimestamp();
        FootpathTake.Begin(nav);
        double entry=Ms(Stopwatch.GetTimestamp()-first);
        Check(nav.Exploring&&!nav.held&&focus.exploring,"free mode");
        for(int k=0;k<76;k++){cam.Render();yield return null;}
        float distance=0,margin=1,topSpeed=0;
        int raised=0;
        for(int cycle=0;cycle<2;cycle++){
            stage="timed route "+cycle;
            FootpathTake.Begin(nav);
            Vector3 last=nav.Traveler.Position;
            for(int i=0;i<Steps;i++){
                int f=Time.frameCount;
                int before=renders;
                long t=Stopwatch.GetTimestamp();
                FootpathTake.Advance(nav,i);
                long drive=Stopwatch.GetTimestamp()-t;
                cam.Render();
                yield return null;
                var p=nav.Traveler.Position;
                float speed=nav.Traveler.Velocity.magnitude;
                float gap=Mathf.Min(cam.WorldToViewportPoint(p).y,1-cam.WorldToViewportPoint(p+Vector3.up*1.21f).y);
                Check(Time.frameCount==f+1&&renders==before+1&&errors==0,"frame progression");
                Check(nav.Exploring&&!nav.held&&actor.transform.position==p&&gap>.02f&&actor.highestMiss<.001f,"control, framing or support");
                Check(nav.Greeting||actor.blush==0,"idle blush");
                int j=i+cycle*Steps;
                series[j]=new Point{ticks=Stopwatch.GetTimestamp(),drive=drive,frame=f,
                    allocated=Profiler.GetTotalAllocatedMemoryLong(),reserved=Profiler.GetTotalReservedMemoryLong(),
                    gc=GC.CollectionCount(0),pos=p,yaw=nav.Traveler.Yaw,margin=gap,speed=speed,blush=actor.blush};
                if(cycle==0){
                    distance+=Vector3.Distance(last,p);last=p;
                    margin=Mathf.Min(margin,gap);
                    topSpeed=Mathf.Max(topSpeed,speed);
                    if(actor.blush>.01f)raised++;
                }else Check(series[i].pos==p&&series[i].yaw==nav.Traveler.Yaw&&series[i].blush==actor.blush,"playback repeatability");
            }
        }
        Check(distance>11&&topSpeed>1.54f&&raised>50,"motion coverage");
        Debug.Log(Invariant($"ORIGIN creek route {Steps*2} / {distance:F3} m / {topSpeed:F2} m/s / margin {margin:F4} / first F {entry:F2} ms"));
        stage="return home";
        nav.Choose(0);
        Check(!nav.Exploring&&!focus.exploring&&spawn==actor.transform.position&&facing==actor.transform.rotation,"Home");
        foreach(bool hold in new[]{false,true}){
            string title=hold?"greeting":"stride";
            stage=title+" / field";
            FootpathTake.Begin(nav);
            for(int i=0;i<(hold?433:183);i++)FootpathTake.Advance(nav,i);
            nav.FreezeMotion(hold);
            var point=actor.transform.position;
            var attitude=actor.transform.rotation;
            var clock=focus.time;
            var eye=cam.transform.position;
            var ray=cam.transform.rotation;
            var fov=cam.fieldOfView;
            var age=nav.elapsed;
            var face=actor.expression;
            var blush=actor.blush;
            for(int j=0;j<joints.Length;j++)joints[j]=actor.Joint(j);
            Check(hold?nav.Greeting&&blush>0:nav.Traveler.Velocity.magnitude>1.5f,"handoff conditions");
            if(hold){
                nav.Drive(Vector2.right,true,new Vector2(15,10),5,.1f);
                Check(point==actor.transform.position&&age==nav.elapsed&&eye==cam.transform.position,"paused input");
                cam.aspect=9f/21;
                yield return null;
                Check(cam.fieldOfView>fov+5&&nav.elapsed==age&&eye==cam.transform.position,"resize while held");
                cam.aspect=Wide;
                yield return null;
                Check(Mathf.Abs(fov-cam.fieldOfView)<.001f,"framing recovery");
                ComparePose(face,blush);
            }
            Still(title+"-field");
            stage=title+" / studio";
            nav.SwitchRooms();yield return null;yield return null;
            BindRoom(true);
            Check(nav.Exploring&&nav.held&&age==nav.elapsed&&clock==focus.time,"freeze");
            nav.Choose(0);
            Still(title+"-studio");
            ComparePose(face,blush);
            cam.aspect=9f/21;
            yield return null;
            Check(cam.orthographic&&cam.orthographicSize*cam.aspect>=.4899f,"studio horizontal crop");
            nav.Choose(2);nav.Turn(-37,33);
            Check(cam.orthographicSize*cam.aspect>=.4899f,"cropped preset");
            nav.Choose(6);
            Check(cam.orthographicSize==nav.views[6].halfHeight,"closeup changed");
            cam.aspect=Wide;
            nav.Choose(1);
            nav.Turn(-22,3);
            ComparePose(face,blush);
            stage=title+" / return";
            nav.SwitchRooms();yield return null;yield return null;
            BindRoom(false);
            yield return null;
            Check(nav.held==hold&&nav.Exploring&&focus.exploring&&clock==focus.time&&age==nav.elapsed,"playhead");
            Check(actor.transform.position==point&&actor.transform.rotation==attitude,"transform");
            Check(eye==cam.transform.position&&ray==cam.transform.rotation&&Mathf.Abs(fov-cam.fieldOfView)<.001f,"orbit");
            ComparePose(face,blush);
            Still(title+"-returned");
            nav.FreezeMotion(false);
            for(int k=0;k<36;k++)nav.Drive(Vector2.up,true,Vector2.zero,0,FootpathTake.Step);
            Check(nav.elapsed>age+.59f&&!nav.Greeting&&actor.blush==0&&Vector3.Distance(point,actor.transform.position)>.12f,"movement resume");
        }
        stage="presets and replay";
        nav.Explore();
        Check(nav.Traveler.Velocity.sqrMagnitude<1e-6&&actor.blush==0,"reset");
        nav.BeginAction();nav.Seek(2.75f);
        Check(!nav.Exploring&&actor.transform.rotation==facing&&nav.mode==GalleryWalk.Presentation.Action,"M");
        nav.Explore();nav.BeginGlide();nav.Seek(4.5f);
        Check(nav.mode==GalleryWalk.Presentation.Glide&&actor.transform.position==spawn,"C");
        nav.Choose(0);
        Check(errors==0&&roomCount==5,"reported errors or load count");
        Report(entry,distance,topSpeed,margin,raised);
        Debug.Log("ORIGIN creek PASS / 2400 frames / 5 rooms / 41 joints / "+checks+" checks / 0 errors");
        Application.Quit(0);
    }
    void Report(double entry,float distance,float topSpeed,float margin,int raised){
        using var file=new StreamWriter(Path.Combine(output,"Frames.csv"));
        file.WriteLine("cycle,step,frame,ms,drive_ms,allocated_bytes,reserved_bytes,gc,x,y,z,yaw,margin,speed,blush");
        var report=new System.Text.StringBuilder();
        report.AppendLine("Dawn / "+Application.unityVersion+" / "+SystemInfo.graphicsDeviceName+" / D3D11, packed 4x HDR, 1920x1080, target 60, offscreen");
        report.AppendLine(Invariant($"Initial control setup {entry:F2} ms. Route {distance:F3} m, peak {topSpeed:F3} m/s, minimum vertical margin {margin:P2}, greeting warmth {raised} frames."));
        report.AppendLine(Invariant($"5 loads, 2 round trips, largest joint matrix delta {maxDeviation:G5}. {checks} checks, {errors} errors."));
        report.AppendLine("Intervals include the player loop and waiting. Drive is CPU time in the control call. First sample per cycle has no interval.");
        for(int r=0;r<2;r++){
            int offset=r*Steps,slow=0,stall=0;
            var times=new double[Steps-1];var cpu=new double[Steps-1];
            double sum=0;
            for(int i=0;i<Steps;i++){
                Point s=series[offset+i];
                double ms=i>0?Ms(s.ticks-series[offset+i-1].ticks):0;
                double control=Ms(s.drive);
                file.WriteLine(Invariant($"{r+1},{i},{s.frame},{ms:F5},{control:F5},{s.allocated},{s.reserved},{s.gc},{s.pos.x:F5},{s.pos.y:F5},{s.pos.z:F5},{s.yaw:F4},{s.margin:F4},{s.speed:F4},{s.blush:F4}"));
                if(i==0)continue;
                times[i-1]=ms;cpu[i-1]=control;sum+=ms;
                if(ms>20)slow++;
                if(ms>1000d/30)stall++;
            }
            Array.Sort(times);Array.Sort(cpu);
            string line=Invariant($"Run {r+1}: {1000*times.Length/sum:F2} Hz, p50 {times[times.Length/2]:F2} ms, p95 {times[(int)(.95*times.Length)]:F2} ms, p99 {times[(int)(.99*times.Length)]:F2} ms, max {times[times.Length-1]:F2} ms, >20ms {slow}, >33.3ms {stall}, drive p95 {cpu[(int)(.95*cpu.Length)]:F3} ms, GC {series[offset+Steps-1].gc-series[offset].gc}.");
            Debug.Log("ORIGIN creek "+line);
            report.AppendLine(line);
        }
        File.WriteAllText(Path.Combine(output,"Run.txt"),report.ToString());
    }
}
#endif
