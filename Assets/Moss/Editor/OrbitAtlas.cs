using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static Studio;
using static OrbitSurvey;
using Clock=System.Diagnostics.Stopwatch;
using Object=UnityEngine.Object;

// Batch entry points for the existing Dawn renderer. No scene or asset writes.
// The survey excludes the actor to keep all 16 regions directly comparable.
public static class OrbitAtlas {
    public static void Views()=>Capture(false);
    public static void Run()=>Capture(true);

    static void Capture(bool measure){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        string old=Environment.GetEnvironmentVariable("MOSS_TAG");
        string tag=string.IsNullOrEmpty(old)?"OrbitAtlas-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fff"):old;
        if(Path.GetFileName(tag)!=tag)throw new ArgumentException("MOSS_TAG must be a folder name");
        if(!tag.StartsWith("Orbit",StringComparison.Ordinal))tag="Orbit-"+tag;
        Environment.SetEnvironmentVariable("MOSS_TAG",tag);
        try{
            Begin();
            var room=Opening.Check(false);
            var cam=room.GetComponent<Camera>();
            var focus=room.GetComponent<Focus>();
            var actor=focus.subject.gameObject;
            var ground=new TrailGround();
            foreach(var path in Paths){
                var delta=path.end-path.start;
                if(ground.CameraDistance(path.start,delta.normalized,delta.magnitude,.18f)<delta.magnitude-.0001f)
                    throw new InvalidDataException("Blocked survey rail "+path.name);
            }
            float clock=focus.time;
            bool present=actor.activeSelf;
            try{
                actor.SetActive(false);
                using(var manifest=new StreamWriter(Path.Combine(proof,"views.csv"))){
                    manifest.WriteLine("sheet,row,region,boundary_test,vertical_fov");
                    for(int i=0;i<Paths.Length;i+=ViewsPerSheet){
                        int first=i;
                        string name="regions-"+(i/ViewsPerSheet+1);
                        for(int j=0;j<ViewsPerSheet;j++)
                            manifest.WriteLine(FormattableString.Invariant($"{name},{j+1},{Paths[i+j].name},{(i+j>=EdgeStart?1:0)},{Paths[i+j].vertical}"));
                        Plate.Print(cam,name,640,360,3,ViewsPerSheet,j=>
                            Frame(cam,focus,Paths[first+j/3],j%3*.5f));
                    }
                }
                if(measure)TimePaths(cam,focus);
                Debug.Log($"ORIGIN Orbit atlas {Paths.Length} crossings / timed={measure} / {proof}");
            }finally{
                actor.SetActive(present);
                room.Choose(0);
                focus.time=clock;focus.Apply();
            }
        }finally{
            Environment.SetEnvironmentVariable("MOSS_TAG",old);
        }
    }

    static void Frame(Camera cam,Focus focus,Crossing path,float phase){
        path.At(phase,out var eye,out var forward);
        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(forward,Vector3.up));
        cam.orthographic=false;
        cam.fieldOfView=path.vertical;
        focus.time=7.55f+Seconds*phase;
        focus.Apply();
    }

    struct Sample {
        public double ms;
        public bool reflected;
    }
    static void TimePaths(Camera cam,Focus focus){
        const int width=1920,height=1080,warm=6;
        int count=int.Parse(flag("ATLAS_FRAMES","48"),CultureInfo.InvariantCulture);
        if(count<2||count>3600)throw new ArgumentOutOfRangeException("MOSS_ATLAS_FRAMES");
        var samples=new Sample[count];
        var sorted=new double[count];
        var well=cam.GetComponent<Sunwell>();
        var before=cam.targetTexture;
        var active=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(width,height,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var pixel=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
        try{
            if(rt.antiAliasing!=4||rt.format!=RenderTextureFormat.RGB111110Float)
                throw new InvalidOperationException("Packed HDR 4x MSAA required");
            cam.targetTexture=rt;
            cam.aspect=(float)width/height;
            var folder=proof;
            File.WriteAllText(Path.Combine(folder,"measure.txt"),
                "Dawn editor batch, terrain only. CPU + GPU + one synchronous 1px readback per view.\n"+
                "The shots sample scene time uniformly, independently of render time.\n"+
                $"Unity {Application.unityVersion}, {SystemInfo.graphicsDeviceName}, {SystemInfo.graphicsDeviceType}, {QualitySettings.activeColorSpace}\n"+
                $"{width}x{height}, {rt.format}, {rt.antiAliasing}x MSAA, {warm} warmups then {count} moving frames per region.\n");
            using var raw=new StreamWriter(Path.Combine(folder,"samples.csv"));
            using var summary=new StreamWriter(Path.Combine(folder,"timing.csv"));
            raw.WriteLine("region,frame,scene_second,ms,mirror");
            summary.WriteLine("region,frames,min_ms,p50_ms,p95_ms,max_ms,mirror_frames");
            var rect=new Rect(width/2,height/2,1,1);
            foreach(var path in Paths){
                int mirror=0;
                for(int i=-warm;i<count;i++){
                    long start=Clock.GetTimestamp();
                    Frame(cam,focus,path,Mathf.Max(0,i)/(float)(count-1));
                    cam.Render();
                    RenderTexture.active=rt;
                    pixel.ReadPixels(rect,0,0,false);
                    RenderTexture.active=active;
                    double elapsed=(Clock.GetTimestamp()-start)*(1000d/Clock.Frequency);
                    if(i<0)continue;
                    samples[i]=new Sample{ms=elapsed,reflected=well.Mirror};
                    if(samples[i].reflected)mirror++;
                    sorted[i]=elapsed;
                }
                for(int i=0;i<count;i++){
                    var s=samples[i];
                    raw.WriteLine(FormattableString.Invariant($"{path.name},{i},{Seconds*i/(count-1):F6},{s.ms:F6},{(s.reflected?1:0)}"));
                }
                Array.Sort(sorted);
                double p50=.5*(sorted[(count-1)/2]+sorted[count/2]);
                double p95=sorted[(int)Math.Ceiling(.95*count)-1];
                summary.WriteLine(FormattableString.Invariant($"{path.name},{count},{sorted[0]:F4},{p50:F4},{p95:F4},{sorted[count-1]:F4},{mirror}"));
                Debug.Log($"ORIGIN Orbit {path.name} {count} samples, median {p50:F2} ms, P95 {p95:F2} ms");
            }
        }finally{
            RenderTexture.active=active;cam.targetTexture=before;cam.ResetAspect();
            RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(pixel);
        }
    }
}
