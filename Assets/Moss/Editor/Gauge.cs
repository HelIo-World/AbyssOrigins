using UnityEngine;
using UnityEngine.Rendering;
using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using System.Globalization;
using static Studio;
using Object=UnityEngine.Object;
using Stopwatch=System.Diagnostics.Stopwatch;

// Same output target for every case. A 1x1 readback at the end of each block
// prevents attributing work still queued on the GPU to the following variant.
public static class Gauge {
    public sealed class Measure : IDisposable {
        readonly Camera camera;
        readonly RenderTexture original,was;
        readonly RenderTexture rt;
        readonly Texture2D pixel;
        readonly string csv;
        public readonly int width,height,samples,warmups,blocks;
        static string Number(double x)=>x.ToString("0.000",CultureInfo.InvariantCulture);
        public Measure(Camera c,string folder,int w=1920,int h=1080,int aa=4,int n=7,int warm=5,int count=5,string file="Cost"){
            camera=c;original=c.targetTexture;was=RenderTexture.active;
            width=w;height=h;samples=n;warmups=warm;blocks=count;
            rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="Synchronous camera target",antiAliasing=aa};
            rt.Create();camera.targetTexture=rt;camera.aspect=(float)w/h;
            pixel=new Texture2D(1,1,TextureFormat.RGBA32,false);
            Directory.CreateDirectory(folder);
            csv=Path.Combine(folder,file+".csv");
            var meta=Path.ChangeExtension(csv,".txt");
            File.WriteAllText(meta,"Offscreen URP camera, editor batch. Includes CPU, GPU and amortized readback. No player loop.\n"+
                SystemInfo.graphicsDeviceName+" / "+SystemInfo.graphicsDeviceType+" / VRAM "+SystemInfo.graphicsMemorySize+" MiB\n"+
                SystemInfo.processorType+" / RAM "+SystemInfo.systemMemorySize+" MiB\n"+
                "Unity "+Application.unityVersion+" / "+QualitySettings.activeColorSpace+" / "+w+"x"+h+" / "+rt.antiAliasing+"x MSAA\n"+
                warm+" warmups. "+count+" blocks of "+n+" renders each, synchronized with 1x1 readback after each block.\n");
            File.WriteAllText(csv,"view,settings,median_ms,min_ms,max_ms,"+string.Join(",",Enumerable.Range(1,blocks).Select(i=>"trial_"+i))+"\n");
        }
        void Sync(){
            RenderTexture.active=rt;
            pixel.ReadPixels(new Rect(width/2,height/2,1,1),0,0,false);
            RenderTexture.active=was;
        }
        public double Probe(string shot,string setting){
            for(int i=0;i<warmups;i++)camera.Render();
            Sync();
            double[] times=new double[blocks];
            for(int i=0;i<blocks;i++){
                var t=Stopwatch.StartNew();
                for(int f=0;f<samples;f++)camera.Render();
                Sync();t.Stop();times[i]=t.Elapsed.TotalMilliseconds/samples;
            }
            var a=times.OrderBy(x=>x).ToArray();
            double med=(a[(blocks-1)/2]+a[blocks/2])*.5;
            File.AppendAllText(csv,shot+","+setting+","+Number(med)+","+Number(a[0])+","+Number(a[blocks-1])+","+string.Join(",",times.Select(Number))+"\n");
            Debug.Log("ORIGIN ms "+shot+" / "+setting+"   "+Number(med)+"   ["+Number(a[0])+", "+Number(a[blocks-1])+"]");
            return med;
        }
        public void Dispose(){
            RenderTexture.active=was;camera.targetTexture=original;
            rt.Release();Object.DestroyImmediate(rt);Object.DestroyImmediate(pixel);
        }
    }
    public static void Test(){
        Begin();
        var camera=ForestStudy.Build(false);
        var well=camera.GetComponent<Sunwell>();
        var sky=camera.GetComponent<Skyfield>();
        var plant=Planting.active;
        var hero=camera.GetComponent<Focus>();
        int columns=sky.columns,slices=sky.intervals;
        float mir=well.reflectionScale;
        var detail=hero.subject.GetComponent<TravelerDetail>();
        var post=camera.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        float amount=well.softness;
        var ids=flag("SHOTS","0").Split(' ');
        var modes=flag("COST","complete no_reflection no_air half_air no_gi no_plants no_actor complete").Split(' ');
        using(var cost=new Measure(camera,proof)){
            foreach(string s in ids){
                int id=int.Parse(s);ForestStudy.Frame(camera,id);
                foreach(string mode in modes){
                    well.softness=mode=="no_wash"?0:amount;
                    post.renderPostProcessing=mode!="no_grade";
                    detail.test=mode=="master"?0:mode=="walk"?1:mode=="hill"?2:-1;
                    well.visibilityTest=mode!="force_reflection";well.dapple=mode!="no_bed";
                    well.reflect=mode!="no_reflection";
                    well.air=mode!="no_air";
                    well.reflectionScale=mode=="low_reflection"?.27f:mir;
                    sky.columns=mode=="half_air"?144:columns;
                    sky.intervals=mode=="half_air"?64:slices;
                    sky.gather=mode!="no_gi";sky.patterns=mode!="no_dapple";
                    plant.visible=mode!="no_plants";
                    plant.detail=mode=="ground"? .5f:1f;
                    hero.subject.gameObject.SetActive(mode!="no_actor");
                    if(mode=="lean"){sky.columns=144;sky.intervals=64;well.reflect=false;plant.detail=.8f;}
                    well.Apply();sky.Evaluate();hero.Apply();
                    cost.Probe(ForestStudy.shots[id],mode);
                }
            }
        }
    }
}

