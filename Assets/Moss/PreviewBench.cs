#if UNITY_STANDALONE_WIN && !UNITY_EDITOR
using System;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Stopwatch=System.Diagnostics.Stopwatch;
using Mode=GalleryWalk.Presentation;
using static System.FormattableString;

// Windows player only. Each Update runs one block of camera renders. The
// timestamps exclude the player loop, presentation and CSV formatting.
public sealed class PreviewBench : MonoBehaviour {
    const int W=1920,H=1080,AA=4,Warm=12,Frames=8,ActionBlocks=18,GlideBlocks=36,Timeout=90;
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch(){
        if(!Application.isBatchMode)return;
        string[] args=Environment.GetCommandLineArgs();
        if(Array.IndexOf(args,"-dawnBench")<0||Array.IndexOf(args,"-dawnProof")>=0)return;
        new GameObject("Offscreen route benchmark").AddComponent<PreviewBench>();
    }

    struct Block {
        public float start,end;
        public double ms;
        public Color center;
        public int mirrors,gc0;
        public long allocated,heap,unity,reserved,graphics;
    }
    readonly Block[] samples=new Block[ActionBlocks+GlideBlocks];
    readonly Stopwatch wall=new Stopwatch();
    Camera cam;
    GalleryWalk nav;
    Focus focus;
    Wayfarer actor;
    RenderTexture target;
    Texture2D pixel;
    string folder,config,stage="setup";
    int route,block=-1,errors;
    bool finished,threadCounter;
    int Blocks=>route==0?ActionBlocks:GlideBlocks;
    int Offset=>route==0?0:ActionBlocks;
    float Length=>route==0?Wayfarer.Duration:CurrentRun.Seconds;
    string Label=>route==0?"M":"C";

    void OnEnable()=>Application.logMessageReceived+=Message;
    void OnDisable()=>Application.logMessageReceived-=Message;
    void Message(string message,string trace,LogType type){
        if(type==LogType.Error||type==LogType.Assert||type==LogType.Exception)errors++;
    }
    static void Require(bool ok,string reason){
        if(!ok)throw new InvalidDataException(reason);
    }
    void Check(){
        if(wall.Elapsed.TotalSeconds>=Timeout)throw new TimeoutException("Route benchmark exceeded 90 seconds");
        Require(errors==0,"Unity reported errors during the run");
    }
    void Setup(){
        var scene=SceneManager.GetActiveScene();
        Require(scene.buildIndex==0&&scene.path=="Assets/Moss/Scenes/Dawn.unity","Expected Dawn at build index 0");
        Require(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Direct3D11,"Use -batchmode -force-d3d11 with a GPU");
        cam=Camera.main;
        Require(cam&&cam.allowHDR&&cam.allowMSAA&&cam.GetUniversalAdditionalCameraData().renderPostProcessing,"Dawn camera settings");
        nav=cam.GetComponent<GalleryWalk>();
        focus=cam.GetComponent<Focus>();
        Require(nav&&!nav.studio&&focus&&!focus.studio&&focus.subject,"Dawn gallery and subject");
        actor=focus.subject.GetComponent<Wayfarer>();
        var sky=cam.GetComponent<Skyfield>();
        var well=Sunwell.active;
        var plants=Planting.active;
        var pipeline=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        Require(pipeline&&pipeline.supportsHDR&&pipeline.msaaSampleCount==AA&&pipeline.renderScale==1f&&
                QualitySettings.activeColorSpace==ColorSpace.Linear,"Expected linear full-scale HDR URP with 4x MSAA");
        Require(actor&&actor.Ready&&sky&&well&&plants&&plants.visible&&plants.groups.Count==12,"Dawn rig, lighting and planting");
        // No implicit gallery ticks or automatic camera renders between blocks.
        nav.enabled=false;
        cam.enabled=false;
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=-1;
        target=new RenderTexture(W,H,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear){
            name="Dawn route benchmark",antiAliasing=AA,useMipMap=false
        };
        Require(target.Create(),"Could not create HDR target");
        cam.targetTexture=target;
        cam.aspect=(float)W/H;
        ValidateTarget();
        pixel=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
        // Some release Mono runtimes expose this API but return a
        // constant zero. A known allocation outside the timed blocks
        // distinguishes a missing counter from a zero-allocation result.
        try{
            long initial=GC.GetAllocatedBytesForCurrentThread();
            var test=new byte[2048];
            threadCounter=GC.GetAllocatedBytesForCurrentThread()-initial>=test.Length;
            GC.KeepAlive(test);
        }
        catch(NotSupportedException){threadCounter=false;}
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Bench"));
        Directory.CreateDirectory(folder);
        config=$"UTC {DateTime.UtcNow:O}\n{scene.path} / Unity {Application.unityVersion} / {SystemInfo.graphicsDeviceType} / {SystemInfo.graphicsDeviceName} / {SystemInfo.graphicsMemorySize} MiB VRAM\n"+
            $"{SystemInfo.processorType} / {SystemInfo.systemMemorySize} MiB RAM / {SystemInfo.operatingSystem}\n"+
            Invariant($"{W}x{H} {target.graphicsFormat} {AA}x MSAA / linear HDR / scale {pipeline.renderScale} / post on / quality {QualitySettings.GetQualityLevel()} / anisotropy {QualitySettings.anisotropicFiltering}\n")+
            Invariant($"Layers {focus.surfaces},{focus.portrait},{focus.atmosphere},{focus.wilds} / air {sky.columns}x{sky.intervals} / mirror {well.reflect} at {well.reflectionScale} / plants {plants.detail} / wash {well.softness}\n")+
            Invariant($"M {Wayfarer.Duration}s x {ActionBlocks} blocks / C {CurrentRun.Seconds}s x {GlideBlocks} blocks / {Frames} renders per block / {Warm} reverse warmups per route / timeout {Timeout}s\n")+
            "Uniform playhead samples include both endpoints. One block per Update, automatic camera and gallery ticks disabled.\n"+
            "Wall time covers Seek, Camera.Render and one synchronous 1x1 center readback per block. No presentation, frame pacing or full player loop.\n"+
            "Median and slowest values refer to block means in ms per render. Center RGB probes sample the output only.\n"+
            "Main-thread managed allocation delta and GC0 count span each timed block. -1 means allocation counter unavailable.\n"+
            "End-of-block byte estimates use GC.GetTotalMemory(false) and Unity Profiler counters. Zero profiler readings may be unavailable. Graphics is a driver estimate, not total VRAM.\n";
        File.WriteAllText(Path.Combine(folder,"Run.txt"),"INCOMPLETE\n"+config);
        Debug.Log("ORIGIN bench start / "+folder);
    }
    void ValidateTarget(){
        Require(target.IsCreated()&&cam.targetTexture==target&&cam.pixelWidth==W&&cam.pixelHeight==H&&
            target.width==W&&target.height==H&&target.antiAliasing==AA&&!target.sRGB&&
            target.graphicsFormat==GraphicsFormat.B10G11R11_UFloatPack32,"Unexpected camera dimensions or HDR target");
    }
    void Sync(){
        var previous=RenderTexture.active;
        try{
            RenderTexture.active=target;
            pixel.ReadPixels(new Rect(W/2,H/2,1,1),0,0,false);
        }finally{RenderTexture.active=previous;}
    }
    void Warmup(){
        stage=Label+" warmup";
        if(route==0)nav.BeginAction();else nav.BeginGlide();
        nav.FreezeMotion(true);
        Require(nav.mode==(route==0?Mode.Action:Mode.Glide),"Route did not start");
        for(int i=Warm-1;i>=0;i--){
            Check();
            nav.Seek(Length*i/(Warm-1));
            cam.Render();
        }
        Sync();
        ValidateTarget();
        block=0;
    }
    void Measure(){
        stage=Label+" block "+block;
        int first=block*Frames,last=Blocks*Frames-1;
        float duration=Length;
        Block result=default;
        result.start=duration*((float)first/last);
        result.end=duration*((float)(first+Frames-1)/last);
        int gc=GC.CollectionCount(0);
        long allocated=threadCounter?GC.GetAllocatedBytesForCurrentThread():0;
        long t0=Stopwatch.GetTimestamp();
        for(int i=first;i<first+Frames;i++){
            Check();
            nav.Seek(duration*((float)i/last));
            cam.Render();
            if(Sunwell.active.Mirror)result.mirrors++;
        }
        Sync();
        result.ms=(Stopwatch.GetTimestamp()-t0)*1000d/Stopwatch.Frequency/Frames;
        result.allocated=threadCounter?GC.GetAllocatedBytesForCurrentThread()-allocated:-1;
        result.gc0=GC.CollectionCount(0)-gc;
        result.heap=GC.GetTotalMemory(false);
        result.unity=Profiler.GetTotalAllocatedMemoryLong();
        result.reserved=Profiler.GetTotalReservedMemoryLong();
        result.graphics=Profiler.GetAllocatedMemoryForGraphicsDriver();
        result.center=pixel.GetPixel(0,0);
        Require(float.IsFinite(result.center.r+result.center.g+result.center.b)&&result.center.maxColorComponent<=6,"Invalid HDR probe");
        Require(nav.elapsed==result.end&&actor.performing&&Mathf.Approximately(focus.time,7.55f+result.end),"Motion clock drift");
        ValidateTarget();
        samples[Offset+block]=result;
        if(++block==Blocks){route++;block=-1;}
    }
    void Save(){
        stage="write report";
        var rows=new StringBuilder("route,block,t0_s,t1_s,renders,mean_ms_per_render,mirrored_renders,gc0,main_alloc_bytes,managed_end_bytes,unity_alloc_end_bytes,unity_reserved_end_bytes,driver_end_bytes,center_r,center_g,center_b\n");
        var summary=new StringBuilder("route,blocks,renders,median_block_mean_ms,slowest_block_mean_ms,slowest_block,slowest_start_s,slowest_end_s,gc0,main_alloc_bytes,managed_peak_sample_bytes,unity_alloc_peak_sample_bytes,driver_peak_sample_bytes\n");
        for(route=0;route<2;route++){
            var means=new double[Blocks];
            int slow=0,gc=0;
            long alloc=0,managed=0,unity=0,graphics=0;
            float peak=0;
            for(int i=0;i<Blocks;i++){
                var s=samples[Offset+i];
                means[i]=s.ms;
                if(means[i]>means[slow])slow=i;
                gc+=s.gc0;alloc+=s.allocated;
                managed=Math.Max(managed,s.heap);unity=Math.Max(unity,s.unity);graphics=Math.Max(graphics,s.graphics);
                peak=Math.Max(peak,s.center.maxColorComponent);
                rows.AppendLine(Invariant($"{Label},{i},{s.start:F6},{s.end:F6},{Frames},{s.ms:F4},{s.mirrors},{s.gc0},{s.allocated},{s.heap},{s.unity},{s.reserved},{s.graphics},{s.center.r:F6},{s.center.g:F6},{s.center.b:F6}"));
            }
            Require(peak>.01f,"Dark output throughout "+Label);
            Array.Sort(means);
            double median=(means[(Blocks-1)/2]+means[Blocks/2])*.5;
            var worst=samples[Offset+slow];
            summary.AppendLine(Invariant($"{Label},{Blocks},{Blocks*Frames},{median:F4},{worst.ms:F4},{slow},{worst.start:F6},{worst.end:F6},{gc},{(threadCounter?alloc:-1)},{managed},{unity},{graphics}"));
            Debug.Log(Invariant($"ORIGIN bench {Label} / {Blocks} blocks x {Frames} renders / median of block means {median:F3} ms / slowest block mean {worst.ms:F3} ms at {worst.start:F3}-{worst.end:F3}s"));
        }
        File.WriteAllText(Path.Combine(folder,"Blocks.csv"),rows.ToString());
        File.WriteAllText(Path.Combine(folder,"Routes.csv"),summary.ToString());
        Check();
        File.WriteAllText(Path.Combine(folder,"Run.txt"),"COMPLETE\n"+config);
    }
    void Finish(int status){
        finished=true;
        if(cam&&cam.targetTexture==target)cam.targetTexture=null;
        if(target){target.Release();Destroy(target);}
        if(pixel)Destroy(pixel);
        Debug.Log("ORIGIN bench exit "+status+" / "+stage);
        Application.Quit(status);
    }
    void Update(){
        if(finished)return;
        try{
            if(!wall.IsRunning){wall.Start();Setup();}
            Check();
            if(route==2){Save();Finish(0);}
            else if(block<0)Warmup();
            else Measure();
        }catch(Exception ex){
            Debug.LogError("ORIGIN bench failed / "+stage+" / "+ex);
            Finish(ex is TimeoutException?10:3);
        }
    }
}
#endif
