// Batch only. Reopens Dawn, measures in-memory variants and restores the scene.
// Source is deliberately retained. No asset, pipeline or scene is saved.
using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using UnityEngine.Profiling;
using static Studio;
using Clock=System.Diagnostics.Stopwatch;
using Object=UnityEngine.Object;

public static class TerrainStreamReview {
    static readonly CultureInfo CI=CultureInfo.InvariantCulture;
    static int Number(string key,int def,int low,int high){
        int n=int.Parse(flag("STREAM_"+key,def.ToString(CI)),CI);
        if(n<low||n>high)throw new ArgumentOutOfRangeException(key);
        return n;
    }
    static double MS(long t)=>(Clock.GetTimestamp()-t)*(1000d/Clock.Frequency);
    static string Row(FormattableString s)=>s.ToString(CI);

    sealed class Target:IDisposable {
        public readonly Camera cam;
        public readonly Focus focus;
        public readonly Sunwell well;
        readonly int w,h;
        readonly Texture2D image,pixel;
        readonly RenderTexture saved,previous,rt;
        readonly Rect rect;
        public Target(Camera camera,int width,int height){
            cam=camera;focus=cam.GetComponent<Focus>();well=cam.GetComponent<Sunwell>();
            saved=cam.targetTexture;previous=RenderTexture.active;
            w=width;h=height;
            rt=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB,4);
            cam.targetTexture=rt;cam.aspect=(float)w/h;
            if(rt.antiAliasing!=4)throw new InvalidOperationException("Expected 4x MSAA");
            rect=new Rect(w/2,h/2,1,1);
            image=new Texture2D(w,h,TextureFormat.RGBA32,false);
            pixel=new Texture2D(1,1,TextureFormat.RGBA32,false);
        }
        public void At(string view){
            if(view=="bank")ForestStudy.Frame(cam,21);
            else {
                int key=Array.FindIndex(OrbitSurvey.Paths,t=>t.name==view);
                if(key<0)throw new ArgumentException("Unknown view "+view);
                var path=OrbitSurvey.Paths[key];
                path.At(.5f,out var eye,out var forward);
                cam.orthographic=false;
                cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(forward));
                cam.fieldOfView=path.vertical;
            }
            focus.time=7.55f;focus.Apply();
        }
        public void Travel(float u){
            float t=u*CurrentRun.Seconds;
            CurrentRun.View(cam,t);
            focus.time=7.55f+t;focus.Apply();
        }
        public void Render(){
            cam.Render();
            RenderTexture.active=rt;
            pixel.ReadPixels(rect,0,0,false);
            RenderTexture.active=previous;
        }
        public void Read(){
            cam.Render();
            RenderTexture.active=rt;
            image.ReadPixels(new Rect(0,0,w,h),0,0,false);
            RenderTexture.active=previous;
        }
        public void Save(string label){
            File.WriteAllBytes(Path.Combine(proof,label+".png"),image.EncodeToPNG());
        }
        public void Dispose(){
            cam.targetTexture=saved;cam.ResetAspect();RenderTexture.active=previous;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(image);Object.DestroyImmediate(pixel);
        }
    }

    public static void Run(){
        if(!Application.isBatchMode||Application.isPlaying)throw new InvalidOperationException("Batch only");
        string prior=Environment.GetEnvironmentVariable("MOSS_TAG");
        var oldCulture=CultureInfo.CurrentCulture;
        string tag=string.IsNullOrEmpty(prior)?"TerrainStream-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fff"):prior;
        if(Path.GetFileName(tag)!=tag||!tag.StartsWith("TerrainStream",StringComparison.Ordinal))
            throw new ArgumentException("MOSS_TAG must start with TerrainStream");
        Environment.SetEnvironmentVariable("MOSS_TAG",tag);
        CultureInfo.CurrentCulture=CI;
        try{
            Begin();
            int w=Number("WIDTH",960,320,3840),h=Number("HEIGHT",540,180,2160);
            int samples=Number("SAMPLES",5,1,61),steps=Number("STEPS",96,0,1800);
            int distance=Number("RANGE",9,4,55);
            bool trim=Number("TRIM",0,0,1)!=0;
            string[] views=flag("STREAM_VIEWS","bank bend west ford stairs spring canopy")
                .Split(new[]{' '},StringSplitOptions.RemoveEmptyEntries);
            if(views.Length==0)throw new ArgumentException("Need at least one view");
            var nav=Opening.Check(false);
            Camera cam=nav.GetComponent<Camera>();
            var well=cam.GetComponent<Sunwell>();
            var saved=well.reflected;
            var renderer=saved[0].GetComponent<MeshRenderer>();
            var original=saved[0].sharedMesh;
            int children=saved[0].transform.childCount;
            float oldTime=cam.GetComponent<Focus>().time;
            try{
                using var target=new Target(cam,w,h);
                using var fixedLog=Writer("views","mode,view,settle_ms,ticks,p50_ms,min_ms,max_ms,mirror,regions,resident,displayed,meshes,view_meshes,reflected_meshes,tris,view_tris,reflected_tris,detail_B,proxy_B,unity_mesh_B,original_held_B,original_unity_B,staging_limit_B,missing,critical,parents,awaiting_parent");
                using var motion=Writer("motion","mode,sample,seconds,ms,stream_ms,upload_ms,retire_ms,upload_B,inflight,mirrored,resident,displayed,missing,critical,tris,view_tris,reflected_tris,resident_B,staging_limit_B,switched,parents,awaiting_parent");
                using var loads=Writer("loads","mode,tick,region,operation,file_B,worker_ms,queue_to_drain_ms,main_ms");
                using var totals=Writer("totals","mode,submitted,finished,evicted,stale,io_B,peak_staging_limit_B,peak_payload_B,original_held_B,reserve_calls,main_ms,evicted_parents");
                using var info=new StreamWriter(Path.Combine(proof,"configuration.txt"));
                info.WriteLine($"Unity {Application.unityVersion}, {SystemInfo.graphicsDeviceType}, {SystemInfo.graphicsDeviceName}");
                info.WriteLine($"{w}x{h}, ARGB32 sRGB 4x MSAA. Three warmups per view, {samples} measured camera renders with one synchronous pixel read each.");
                info.WriteLine($"Near distance {distance}m. Fixed views wait for settled LOD. Moving view uses {steps} uniform samples of the {CurrentRun.Seconds}s camera path.");
                info.WriteLine(trim?"Hidden parents may unload 2m inside near range. They are prefetched 1m inside.":
                    "All HLOD parents remain resident.");
                info.WriteLine("The Dawn source mesh remains referenced throughout. original_held_B is its raw vertex/index buffer size.");
                info.WriteLine("Streaming payload columns count live vertex/index buffers separately. Unity mesh profiler bytes are not a GPU memory reading.");
                info.WriteLine("staging_limit_B bounds requested file payloads still pending, not managed heap use. Timing is editor batch, not player FPS.");
                target.At(views[0]);
                foreach(string mode in new[]{"source","exact","hlod"}){
                    bool baseline=mode=="source",moving=mode!="exact";
                    using var stream=baseline?null:new TerrainStream(cam,mode=="exact",distance,trim);
                    if(stream!=null){
                        stream.VerifySource();
                        info.WriteLine($"{mode} {stream.Digest} {stream.Regions} groups {stream.Children} children");
                    }
                    foreach(var view in views){
                        target.At(view);
                        FixedView(target,stream,mode,view,samples,fixedLog);
                    }
                    if(steps>=2&&moving)Moving(target,stream,mode,steps,motion);
                    if(stream!=null){
                        CheckTransfers(stream,mode,steps>=2&&moving);
                        foreach(var e in stream.History)
                            loads.WriteLine(Row($"{mode},{e.tick},{e.id},{e.operation},{e.bytes},{e.workerMS:F6},{e.waitMS:F6},{e.mainMS:F6}"));
                        totals.WriteLine(Row($"{mode},{stream.Submitted},{stream.Finished},{stream.Evicted},{stream.Cancelled},{stream.IncomingBytes},{stream.PeakStaging},{stream.PeakResident},{stream.OriginalPayload},{stream.ReserveCalls},{stream.ProcessingMS:F6},{stream.ProxyEvicted}"));
                    }
                }
                if(!renderer.enabled||well.reflected!=saved||original!=saved[0].sharedMesh||
                   children!=saved[0].transform.childCount||GardenDraw.StreamDepth!=null)
                    throw new InvalidDataException("Dawn references were not restored");
                target.At(views[0]);target.Read();target.Save("restored-"+views[0]);
                info.WriteLine("Dawn renderer, children, source mesh, mirror list and depth hook restored.");
                Debug.Log("ORIGIN Vale comparison complete "+proof);
            }finally{
                nav.Choose(0);
                var focus=cam.GetComponent<Focus>();
                focus.time=oldTime;focus.Apply();
            }
        }finally{
            CultureInfo.CurrentCulture=oldCulture;
            Environment.SetEnvironmentVariable("MOSS_TAG",prior);
        }
    }
    static StreamWriter Writer(string name,string columns){
        var result=new StreamWriter(Path.Combine(proof,name+".csv")){AutoFlush=true};
        result.WriteLine(columns);return result;
    }
    static void FixedView(Target target,TerrainStream stream,string mode,string view,int samples,StreamWriter output){
        long start=Clock.GetTimestamp();
        int ticks=stream?.Settle()??0;
        double settled=stream==null?0:MS(start);
        if(stream!=null&&(!stream.Ready||stream.Current.missing!=0))
            throw new InvalidDataException("Incomplete fixed pose "+view);
        for(int i=0;i<3;i++)target.Render();
        int calls=stream?.ReserveCalls??0;
        double[] ms=new double[samples];
        for(int i=0;i<samples;i++){
            start=Clock.GetTimestamp();
            // Include steady-state selection in every non-source sample.
            stream?.Tick();target.Render();
            ms[i]=MS(start);
        }
        if(stream!=null&&stream.ReserveCalls-calls<samples)
            throw new InvalidDataException("Missing terrain depth prepass "+mode+" "+view);
        Array.Sort(ms);
        double median=(ms[(samples-1)/2]+ms[samples/2])*.5;
        target.Read();target.Save(mode+"-"+view);
        bool mirror=target.well.Mirror;
        var state=stream?.Current??default;
        long held,native;
        if(stream==null){
            var m=target.well.reflected[0].sharedMesh;
            state.all=state.visible=state.mirror=(int)m.GetIndexCount(0)/3;
            state.meshes=state.draws=state.reflections=1;
            held=m.vertexCount*40L+state.all*12L;
            native=Profiler.GetRuntimeMemorySizeLong(m);
        }else{
            held=stream.OriginalPayload;native=stream.OriginalNative;
        }
        output.WriteLine(Row($"{mode},{view},{settled:F6},{ticks},{median:F6},{ms[0]:F6},{ms[samples-1]:F6},{(mirror?1:0)},{stream?.Regions??1},{state.resident},{state.showing},{state.meshes},{state.draws},{(mirror?state.reflections:0)},{state.all},{state.visible},{(mirror?state.mirror:0)},{state.live},{state.proxy},{state.native},{held},{native},{stream?.StagingCapacity??0},{state.missing},{state.critical},{state.parents},{state.waitingForParent}"));
        Debug.Log($"ORIGIN Vale {mode} / {view}: {state.visible} visible triangles, {median:F2} ms, {settled:F1} ms setup");
    }

    static void Moving(Target target,TerrainStream stream,string mode,int steps,StreamWriter output){
        target.Travel(0);
        stream?.Settle();
        for(int i=0;i<3;i++)target.Render();
        int written=0,limit=Number("PAIRS",8,0,128);
        for(int i=0;i<steps;i++){
            float u=i/(float)(steps-1);
            target.Travel(u);
            ulong previous=stream?.Stamp??0;
            bool probe=stream!=null&&written<limit&&stream.MaySwitch();
            if(probe){
                // Both sides of a handoff are captured with this exact pose,
                // clock, light and lens. Refresh culling without changing LOD.
                stream.Reframe();
                target.Read();
            }
            long start=Clock.GetTimestamp();
            stream?.Tick();
            target.Render();
            double ms=MS(start);
            bool changed=stream!=null&&stream.Stamp!=previous;
            bool mirror=target.well.Mirror;
            var s=stream?.Current??default;
            if(stream==null)s.all=s.visible=s.mirror=(int)target.well.reflected[0].sharedMesh.GetIndexCount(0)/3;
            output.WriteLine(Row($"{mode},{i},{u*CurrentRun.Seconds:F5},{ms:F6},{stream?.LastMS??0:F6},{stream?.UploadMS??0:F6},{stream?.ReleaseMS??0:F6},{stream?.UploadBytes??0},{stream?.Pending??0},{(mirror?1:0)},{s.resident},{s.showing},{s.missing},{s.critical},{s.all},{s.visible},{(mirror?s.mirror:0)},{s.live+s.proxy},{stream?.StagingCapacity??0},{(changed?1:0)},{s.parents},{s.waitingForParent}"));
            if(probe&&changed){
                string id="handoff-"+i.ToString("0000",CI);
                target.Save(id+"-from");
                target.Read();target.Save(id+"-to");
                written++;
            }
        }
        if(stream!=null){
            stream.Settle(false);
            // Exercise superseded requests separately from the motion timings.
            target.At("stairs");stream.Tick();
            target.At("west");stream.Tick();
            target.At("bank");stream.Settle();
        }
    }
    static void CheckTransfers(TerrainStream stream,string mode,bool travel){
        if(!stream.Complete||stream.Submitted!=stream.Finished||stream.Pending!=0||
           stream.StagingCapacity!=0||stream.Current.missing!=0||stream.Current.waitingForParent!=0||stream.ReserveCalls<=0)
            throw new InvalidDataException("Incomplete stream "+mode);
        if(mode=="exact"&&stream.Current.showing!=stream.Regions)
            throw new InvalidDataException("Not all exact regions resident");
        if(travel&&stream.Evicted==0)
            throw new InvalidDataException("No region was unloaded during the test");
    }
}
