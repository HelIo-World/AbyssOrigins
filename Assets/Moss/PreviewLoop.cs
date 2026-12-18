#if UNITY_STANDALONE_WIN && !UNITY_EDITOR
using System;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Stopwatch=System.Diagnostics.Stopwatch;
using static System.FormattableString;

// Windowless players don't run a presentation camera. Give the normal
// Update-driven character, route and lighting one render after LateUpdate.
// No seeking or synchronous pixel transfers during the measured interval.
[DefaultExecutionOrder(750)]
public sealed class PreviewLoop:MonoBehaviour{
    const int Cycles=2,Limit=16000;
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch(){
        if(!Application.isBatchMode)return;
        var args=Environment.GetCommandLineArgs();
        if(Array.IndexOf(args,"-dawnLoop")<0||Array.IndexOf(args,"-dawnProof")>=0||Array.IndexOf(args,"-dawnBench")>=0)return;
        new GameObject("Offscreen player timing").AddComponent<PreviewLoop>();
    }
    struct Point{
        public long tick,heap,total,reserved;
        public float clock;
        public int frame,gc,route;
    }
    readonly Point[] record=new Point[Limit];
    readonly Stopwatch wall=new Stopwatch();
    Camera cam;
    Focus lightRig;
    GalleryWalk nav;
    RenderTexture dst;
    string folder;
    int callbacks,route=-1,count,warm,frame,errors;
    bool stopped;
    long t0;
    void OnEnable(){
        Application.logMessageReceived+=Catch;
        RenderPipelineManager.endCameraRendering+=End;
    }
    void OnDisable(){
        Application.logMessageReceived-=Catch;
        RenderPipelineManager.endCameraRendering-=End;
    }
    void Catch(string s,string trace,LogType type){
        if(type==LogType.Error||type==LogType.Exception||type==LogType.Assert)errors++;
    }
    void End(ScriptableRenderContext ctx,Camera c){
        if(!stopped&&c==cam){
            callbacks++;
            if(c.targetTexture!=dst||c.pixelWidth!=1920||c.pixelHeight!=1080)errors++;
        }
    }
    void Setup(){
        wall.Start();
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Bench"));
        Directory.CreateDirectory(folder);
        File.WriteAllText(Path.Combine(folder,"Loop.txt"),"INCOMPLETE");
        cam=Camera.main;
        nav=cam.GetComponent<GalleryWalk>();
        lightRig=cam.GetComponent<Focus>();
        if(!cam.enabled||!cam.allowHDR||!cam.allowMSAA||nav.studio||!nav.enabled||!cam.GetUniversalAdditionalCameraData().renderPostProcessing)
            throw new InvalidDataException("Expected active Dawn camera");
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=60;
        dst=new RenderTexture(1920,1080,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear){name="Offscreen steady playback",antiAliasing=4};
        if(!dst.Create()||dst.graphicsFormat!=GraphicsFormat.B10G11R11_UFloatPack32||dst.antiAliasing!=4)
            throw new InvalidDataException("Expected packed 4x HDR target");
        cam.enabled=false;
        cam.targetTexture=dst;cam.aspect=16f/9f;
        frame=Time.frameCount;
        Debug.Log("ORIGIN loop warm / 1 render per LateUpdate / "+dst.graphicsFormat);
    }
    static string Title(int index)=>(index%2==0?"M":"C")+(index/2+1);
    void LateUpdate(){
        if(stopped||!dst)return;
        try{cam.Render();}
        catch(Exception ex){Debug.LogError("ORIGIN loop render failed "+ex);Stop(5);}
    }
    void Update(){
        if(stopped)return;
        try{
            if(!wall.IsRunning){Setup();return;}
            long now=Stopwatch.GetTimestamp();
            if(wall.Elapsed.TotalSeconds>150||count>=Limit)throw new TimeoutException("Playback test overrun");
            if(Time.frameCount!=frame+1||callbacks!=1||errors!=0)
                throw new InvalidDataException($"Unexpected frame {frame} to {Time.frameCount}, cameras {callbacks}, Unity errors {errors}");
            callbacks=0;frame=Time.frameCount;
            if(route>=0){
                bool walk=route%2==0;
                if(nav.held||nav.mode!=(walk?GalleryWalk.Presentation.Action:GalleryWalk.Presentation.Glide))
                    throw new InvalidDataException("Unexpected playback state");
                float clock=lightRig.time-7.55f;
                record[count++]=new Point{tick=now,route=route,clock=clock,frame=frame,
                    gc=GC.CollectionCount(0),heap=GC.GetTotalMemory(false),
                    total=Profiler.GetTotalAllocatedMemoryLong(),reserved=Profiler.GetTotalReservedMemoryLong()};
                if(clock<(walk?Wayfarer.Duration:CurrentRun.Seconds)+.55f)return;
            }else{
                if(++warm<90)return;
                t0=now;
            }
            if(++route>=Cycles*2){Save();Stop(0);return;}
            if(route%2==0)nav.BeginAction();else nav.BeginGlide();
        }catch(Exception ex){Debug.LogError("ORIGIN loop failed "+ex);Stop(4);}
    }
    static double Ms(long ticks)=>ticks*1000d/Stopwatch.Frequency;
    void Save(){
        var header=Invariant($"UTC {DateTime.UtcNow:O} / {SystemInfo.graphicsDeviceName} / {SystemInfo.graphicsDeviceType} / {Application.unityVersion}\n")+
            "Windowless player, one Camera.Render from LateUpdate per frame, 1920x1080 B10G11R11_UFloatPack32 4x MSAA, 60 Hz target and no VSync.\n"+
            "Update-to-Update wall times include scheduling and frame pacing, not screen presentation. One camera completion per frame.\n"+
            "Two consecutive M then C runs, 0.55 s idle tail each. 90 warm-up frames at the bank. First frame of each run includes the cut.\n"+
            "Unity allocator and managed heap counters sampled before CSV output. These are not total process or graphics memory.\n";
        var rows=new StringBuilder("route,frame,clock_s,interval_ms,gc0_count,managed_bytes,unity_used_bytes,unity_reserved_bytes\n");
        var summary=new StringBuilder("route,frames,elapsed_s,median_ms,p95_ms,p99_ms,max_ms,gt25ms,gt33ms,unity_min,unity_peak,unity_last,managed_last,gc0\n");
        long prev=t0;int start=0;
        for(int j=0;j<route;j++){
            int stop=start;
            while(stop<count&&record[stop].route==j)stop++;
            if(stop-start<140)throw new InvalidDataException("Missed route "+j);
            var intervals=new double[stop-start];
            string label=Title(j);
            double elapsed=0;
            long min=long.MaxValue,max=0;
            int over=0,longer=0;
            for(int i=start;i<stop;i++){
                var p=record[i];
                double ms=Ms(p.tick-prev);
                prev=p.tick;intervals[i-start]=ms;elapsed+=ms;
                if(ms>25)over++;
                if(ms>1000d/30)longer++;
                min=Math.Min(min,p.total);max=Math.Max(max,p.total);
                rows.AppendLine(Invariant($"{label},{p.frame},{p.clock:F6},{ms:F5},{p.gc},{p.heap},{p.total},{p.reserved}"));
            }
            Array.Sort(intervals);
            int n=intervals.Length;
            double med=.5*(intervals[(n-1)/2]+intervals[n/2]),q95=intervals[(int)Math.Ceiling(n*.95)-1],q99=intervals[(int)Math.Ceiling(n*.99)-1];
            var last=record[stop-1];
            summary.AppendLine(Invariant($"{label},{n},{elapsed*.001:F4},{med:F4},{q95:F4},{q99:F4},{intervals[n-1]:F4},{over},{longer},{min},{max},{last.total},{last.heap},{last.gc-record[start].gc}"));
            Debug.Log(Invariant($"ORIGIN loop {label} / {n} frames / median {med:F2} / p95 {q95:F2} / p99 {q99:F2} / over 25 ms {over}"));
            start=stop;
        }
        File.WriteAllText(Path.Combine(folder,"Playback.csv"),rows.ToString());
        File.WriteAllText(Path.Combine(folder,"Intervals.csv"),summary.ToString());
        File.WriteAllText(Path.Combine(folder,"Loop.txt"),"COMPLETE\n"+header);
    }
    void Stop(int code){
        stopped=true;
        if(cam&&cam.targetTexture==dst)cam.targetTexture=null;
        if(dst){dst.Release();Destroy(dst);}
        Debug.Log("ORIGIN loop exit "+code);
        Application.Quit(code);
    }
}
#endif
