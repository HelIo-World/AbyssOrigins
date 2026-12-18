// Batch-only, explicit profiling. Every variant at a given sample sees the
// very same pose, projection and animation time. Never save scene changes.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using static Studio;
using Clock=System.Diagnostics.Stopwatch;
using Object=UnityEngine.Object;
using Mode=HerbLoad.Mode;

public static class HerbLoadReview {
    static readonly CultureInfo CI=CultureInfo.InvariantCulture;
    static int Number(string key,int value,int lo,int hi){
        int n=int.Parse(flag("HERB_"+key,value.ToString(CI)),CI);
        if(n<lo||n>hi)throw new ArgumentOutOfRangeException(key);
        return n;
    }
    static string[] List(string key,string fallback)=>flag("HERB_"+key,fallback)
        .Split(new[]{' '},StringSplitOptions.RemoveEmptyEntries);
    static string Row(FormattableString text)=>text.ToString(CI);
    static StreamWriter FileLog(string file,string header){
        var output=new StreamWriter(Path.Combine(proof,file+".csv"));
        output.WriteLine(header);return output;
    }
    sealed class Target : IDisposable {
        readonly GalleryWalk nav;
        public readonly Camera camera;
        readonly GameObject actor;
        readonly Focus focus;
        readonly Sunwell pond;
        readonly bool wasActive;
        readonly float clock;
        readonly int width,height;
        readonly RenderTexture old,prior,hdr,srgb;
        readonly Texture2D pixel,image;
        readonly Rect rect;
        int orbit,turn;
        string shot;
        public bool Reflected=>pond.Mirror;
        public float Time=>focus.time;
        public Target(GalleryWalk gallery,int w,int h){
            width=w;height=h;
            nav=gallery;camera=nav.GetComponent<Camera>();focus=nav.GetComponent<Focus>();
            pond=nav.GetComponent<Sunwell>();clock=focus.time;
            actor=focus.subject.gameObject;wasActive=actor.activeSelf;
            old=camera.targetTexture;prior=RenderTexture.active;
            hdr=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
            srgb=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB,4);
            if(hdr.format!=RenderTextureFormat.RGB111110Float||hdr.antiAliasing!=4||srgb.antiAliasing!=4)
                throw new InvalidOperationException("Expected packed HDR / sRGB with 4x MSAA");
            camera.targetTexture=hdr;camera.aspect=(float)width/height;
            pixel=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
            image=new Texture2D(width,height,TextureFormat.RGBA32,false);
            rect=new Rect(width/2,height/2,1,1);
        }
        public void Begin(string name,bool visual){
            camera.targetTexture=visual?srgb:hdr;
            camera.aspect=(float)width/height;
            actor.SetActive(true);nav.Choose(0);
            focus.time=7.55f;focus.Apply();
            shot=name;turn=0;
            orbit=Array.FindIndex(OrbitSurvey.Paths,p=>p.name==shot);
            if(orbit>=0)actor.SetActive(false);
            else if(shot=="M")nav.BeginAction();
            else if(shot=="C")nav.BeginGlide();
            else if(shot=="walk"){
                nav.Explore(-20f);
                for(int i=0;i<120;i++)nav.Drive(Vector2.up,true,Vector2.zero,0,1f/60f);
            }else throw new ArgumentException("Unknown test shot "+name);
            At(0);
        }
        public void At(float phase){
            if(orbit>=0){
                var path=OrbitSurvey.Paths[orbit];
                path.At(phase,out var eye,out var forward);
                camera.orthographic=false;
                camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(forward));
                camera.fieldOfView=path.vertical;
                focus.time=7.55f+OrbitSurvey.Seconds*phase;focus.Apply();
            }else if(shot=="walk"){
                int target=Mathf.RoundToInt(phase*120f);
                if(target<turn)throw new InvalidOperationException("Need monotonic walk samples");
                for(;turn<target;turn++){
                    float degrees=turn<90?2f:0f;
                    nav.Drive(Vector2.zero,false,new Vector2(degrees,0),0,1f/60f);
                }
            }else nav.Seek(phase*(shot=="M"?Wayfarer.Duration:CurrentRun.Seconds));
            if((shot=="walk")!=(Shader.GetGlobalFloat("_TrailView")>.5f))
                throw new InvalidOperationException("Trail foreground mask is not in the expected state");
        }
        public double Draw(){
            long start=Clock.GetTimestamp();
            camera.Render();
            RenderTexture.active=hdr;
            pixel.ReadPixels(rect,0,0,false);
            RenderTexture.active=prior;
            return (Clock.GetTimestamp()-start)*(1000d/Clock.Frequency);
        }
        public void Capture(string label){
            camera.Render();camera.Render();
            RenderTexture.active=srgb;
            image.ReadPixels(new Rect(0,0,width,height),0,0,false);
            RenderTexture.active=prior;
            File.WriteAllBytes(Path.Combine(proof,label+".png"),image.EncodeToPNG());
        }
        public void Dispose(){
            actor.SetActive(wasActive);
            nav.Choose(0);focus.time=clock;focus.Apply();
            camera.targetTexture=old;camera.ResetAspect();RenderTexture.active=prior;
            RenderTexture.ReleaseTemporary(hdr);RenderTexture.ReleaseTemporary(srgb);
            Object.DestroyImmediate(image);Object.DestroyImmediate(pixel);
        }
    }
    // Read back indirect commands only after visual checks, never in timings.
    static void Count(Planting bank,HerbLoad test,bool mirror,string pose,string label,StreamWriter output){
        var cmd=new uint[15];
        var second=new uint[15];
        foreach(var pool in bank.groups){
            if(!bank.Enabled(pool.spec.group))continue;
            for(int view=0;view<=(mirror?1:0);view++){
                var args=view==1&&test.Separate?test.Mirror(pool).args:pool.args;
                args.GetData(cmd);
                if(test.Solid)test.Mirror(pool).args.GetData(second);
                for(int j=0;j<3;j++){
                    uint fast=test.Solid&&view==0?cmd[j*5+1]:0;
                    uint n=cmd[j*5+1]+(test.Solid?second[j*5+1]:0);
                    if(n>pool.count||cmd[5*j]!=pool.spec.meshes[j].GetIndexCount(0))
                        throw new InvalidDataException("Invalid indirect arguments "+pool.spec.title);
                    long triangles=test.mode==Mode.noLeaves?0:(long)n*cmd[5*j]/3;
                    long z=test.Reserve(pool,j,view==1)?triangles:0;
                    output.WriteLine(Row($"{pose},{label},{view},{pool.spec.title},{j},{n},{triangles},{z},{fast},{(test.Occlude?test.TileCount:0)}"));
                }
            }
        }
    }
    // Scan the actual immutable mesh stream, not a name-to-material table.
    // A mixed mesh keeps its per-vertex part ID in the fragment shader.
    static Dictionary<Mesh,int> Kinds(Planting bank){
        var result=new Dictionary<Mesh,int>();
        using var output=FileLog("species","bed,lod,vertices,part_id");
        bank.Allocate();
        foreach(var pool in bank.groups)for(int j=0;j<3;j++){
            string path="Models/"+pool.spec.title+j+".meshbin";
            Mesh mesh=pool.spec.meshes[j];
            if(Read<Mesh>(path)!=mesh)throw new InvalidDataException(path);
            byte[] b=File.ReadAllBytes(baseDir+path);
            int n=BitConverter.ToInt32(b,4);
            if(n!=mesh.vertexCount||BitConverter.ToInt32(b,12)!=40||
               mesh.GetIndexCount(0)!=BitConverter.ToUInt32(b,8)*3)throw new InvalidDataException(path);
            int kind=-1;
            for(int i=0;i<n;i++){
                float part=Mathf.HalfToFloat(BitConverter.ToUInt16(b,16+40*i+32));
                if(part<51||part>60||part!=Mathf.Round(part))throw new InvalidDataException(path);
                if(i==0)kind=(int)part;
                else if(part!=kind)kind=0;
            }
            if(kind==52)kind=0;
            if(kind==54)kind=0;
            result[mesh]=kind;
            output.WriteLine(Row($"{pool.spec.title},{j},{n},{kind}"));
        }
        return result;
    }
    static Mode[] Modes(){
        var result=new List<Mode>();
        foreach(string s in List("MODES","original split near depth both front")){
            if(!Enum.TryParse(s,false,out Mode mode)||!Enum.IsDefined(typeof(Mode),mode)||result.Contains(mode))
                throw new ArgumentException("Unknown or repeated mode "+s);
            result.Add(mode);
        }
        if(!result.Contains(Mode.original))throw new ArgumentException("Include original");
        return result.ToArray();
    }
    static void Trial(Target view,HerbLoad test,Mode[] modes,string shot,int n,int loops,StreamWriter data,StreamWriter settle){
        view.Begin(shot,false);
        foreach(var mode in modes){
            test.mode=mode;
            for(int j=0;j<4;j++)view.Draw();
        }
        for(int sample=0;sample<n;sample++){
            float u=n==1?.5f:sample/(float)(n-1);
            view.At(u);
            // A pose change can invalidate scene state. Save the first render
            // separately, then compare every mode on a settled pose.
            if(settle!=null){
                test.mode=modes[sample%modes.Length];
                double first=view.Draw();
                settle.WriteLine(Row($"{shot},{sample},{u:F8},{view.Time:F6},{test.mode},{first:F6},{(view.Reflected?1:0)}"));
            }
            for(int round=0;round<loops;round++){
                for(int slot=0;slot<modes.Length;slot++){
                    int index=((round&1)==0?slot:modes.Length-1-slot);
                    test.mode=modes[(index+sample)%modes.Length];
                    double ms=view.Draw();
                    data.WriteLine(Row($"{shot},{sample},{u:F8},{view.Time:F6},{round},{slot},{test.mode},{ms:F6},{(view.Reflected?1:0)},{(test.Occlude?test.TileCount:0)}"));
                }
            }
        }
        data.Flush();
        Debug.Log("ORIGIN HerbLoad timing "+shot+" finished");
    }
    static void Photos(Target view,Planting bank,HerbLoad test,Mode[] modes,string shot,int n,StreamWriter ledger,StreamWriter commands){
        view.Begin(shot,true);
        for(int i=0;i<n;i++){
            float u=n==1?(shot=="walk"?1f:.5f):i/(float)(n-1);
            view.At(u);
            string pose=shot+"-"+i;
            var m=view.camera.worldToCameraMatrix;
            float t=view.Time,fov=view.camera.fieldOfView;
            for(int j=0;j<=modes.Length;j++){
                bool control=j==modes.Length;
                test.mode=control?Mode.original:modes[j];
                string label=control?"repeat":test.mode.ToString();
                view.Capture(pose+"-"+label);
                if(m!=view.camera.worldToCameraMatrix||t!=view.Time||view.camera.fieldOfView!=fov)
                    throw new InvalidDataException("Different camera or time in "+pose);
                ledger.WriteLine(Row($"{pose},{label},{u:F8},{t:F6},{fov:F5},{(view.Reflected?1:0)},{Shader.GetGlobalFloat("_TrailView"):F0}"));
                Count(bank,test,view.Reflected,pose,label,commands);
            }
        }
        ledger.Flush();commands.Flush();
    }

    public static void Run(){
        if(!Application.isBatchMode||Application.isPlaying||HerbLoad.Active!=null)
            throw new InvalidOperationException("Use a fresh hidden editor batch");
        string prior=Environment.GetEnvironmentVariable("MOSS_TAG");
        string tag=string.IsNullOrEmpty(prior)?"HerbLoad-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fff"):prior;
        if(!tag.StartsWith("HerbLoad",StringComparison.Ordinal)||Path.GetFileName(tag)!=tag)
            throw new ArgumentException("Use a HerbLoad* folder name");
        Environment.SetEnvironmentVariable("MOSS_TAG",tag);
        try{
            Begin();
            int width=Number("WIDTH",1920,320,3840),height=Number("HEIGHT",1080,180,2160);
            int n=Number("SAMPLES",18,0,480),loops=Number("ROUNDS",2,1,10),photos=Number("PHOTOS",1,0,9);
            string[] shots=List("SHOTS","spray shrine return M C walk");
            Mode[] modes=Modes();
            bool prepare=Number("SETTLE",Array.IndexOf(modes,Mode.live)>=0?1:0,0,1)>0;
            var nav=Opening.Check(false);
            var bank=Planting.active;
            if(!bank||!bank.isActiveAndEnabled||!bank.visible||!bank.culling||!bank.material)
                throw new InvalidOperationException("Planting must be active");
            using var view=new Target(nav,width,height);
            using var timing=FileLog("timing","shot,sample,phase,time,round,slot,mode,ms,mirror,tiles");
            using var settle=prepare?FileLog("settle","shot,sample,phase,time,mode,ms,mirror"):null;
            using var ledger=FileLog("images","pose,mode,phase,time,fov,mirror,trail");
            using var counts=FileLog("commands","pose,mode,reflection,bed,lod,instances,triangles,reserved,solid_instances,tiles");
            using var meta=new StreamWriter(Path.Combine(proof,"setup.txt"));
            meta.WriteLine($"Unity {Application.unityVersion}, {SystemInfo.graphicsDeviceType} on {SystemInfo.graphicsDeviceName}.");
            meta.WriteLine($"{width}x{height} 4x MSAA. Timing HDR RGB111110Float linear with one synchronous pixel read per render. Pictures ARGB32 sRGB.");
            meta.WriteLine($"{n} samples, {loops} rounds in rotated, alternating order. Four untimed warmups per mode. Times exclude posing, photos and argument reads.");
            meta.WriteLine($"Record initial render after posing separately {prepare}.");
            meta.WriteLine("Orbit shots hide the subject. M and C use the active controls. Walk runs for two seconds, orbits 180 degrees, then holds for half a second.");
            bool initialDepth=bank.earlyDepth;
            meta.WriteLine($"Default plant depth setting {initialDepth}. Active {bank.UseEarlyDepth}.");
            using(var test=new HerbLoad(view.camera,bank,Read<ComputeShader>("HerbLoadSplit.compute"),Read<Shader>("HerbLoadDepth.shader"),
                              Read<Shader>("HerbLoadSpecies.shader"),Kinds(bank),
                              Read<ComputeShader>("HerbLoadOpaque.compute"),Read<Shader>("HerbLoadHard.shader"),
                              Read<ComputeShader>("HerbLoadReduce.compute"),Read<ComputeShader>("HerbLoadCull.compute"))){
                meta.WriteLine($"Optional mirror lists and indirect buffers {test.extraBytes} bytes, shared seed data excluded.");
                if(n>0)foreach(string shot in shots)Trial(view,test,modes,shot,n,loops,timing,settle);
                if(photos>0)foreach(string shot in shots)Photos(view,bank,test,modes,shot,photos,ledger,counts);
            }
            if(HerbLoad.Active!=null||bank.earlyDepth!=initialDepth)throw new InvalidOperationException("HerbLoad scope not released");
            meta.WriteLine("Experiment scope released.");
            Debug.Log("ORIGIN HerbLoad complete "+proof);
        }finally{
            Environment.SetEnvironmentVariable("MOSS_TAG",prior);
        }
    }
}
