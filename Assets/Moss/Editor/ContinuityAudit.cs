using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;
using static Studio;
using Object=UnityEngine.Object;

// Both passes render a fixed instant. Only the LOD selector is delayed by
// one frame. No contribution from camera flow, moving blades or wind.
public static partial class Plate {
    sealed class Delta : IDisposable {
        readonly Camera cam;
        readonly RenderTexture save,active,rt;
        readonly Texture2D first,second;
        readonly StreamWriter csv;
        readonly int w,h;
        public Delta(Camera c,int width,int height,string file){
            cam=c;save=c.targetTexture;active=RenderTexture.active;
            w=width;h=height;
            rt=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB,4);
            cam.targetTexture=rt;cam.aspect=(float)w/h;
            first=new Texture2D(w,h,TextureFormat.RGBA32,false);
            second=new Texture2D(w,h,TextureFormat.RGBA32,false);
            csv=new StreamWriter(Path.Combine(proof,file+".csv"));
            csv.WriteLine("view,mean_abs_rgb_8bit,pixels_gt12,pixels_gt40,max_8x8_avg,max_x,max_y");
        }
        void Take(Texture2D im){
            cam.Render();
            RenderTexture.active=rt;
            im.ReadPixels(new Rect(0,0,w,h),0,0,false);
        }
        public void Compare(string name,Action<int> setup,bool store=false){
            setup(0);Take(first);setup(1);Take(second);
            var a=first.GetRawTextureData<Color32>();
            var b=second.GetRawTextureData<Color32>();
            long sum=0;
            int peak=0,xx=-1,yy=-1,lit=0,harsh=0;
            for(int y=0;y<h-7;y+=8)for(int x=0;x<w-7;x+=8){
                int p=0;
                for(int j=0;j<8;j++)for(int i=0;i<8;i++){
                    int id=(y+j)*w+x+i;
                    var A=a[id];var B=b[id];
                    int d=Abs(A.r-B.r)+Abs(A.g-B.g)+Abs(A.b-B.b);
                    if(d>36)lit++;if(d>120)harsh++;
                    p+=d;
                }
                sum+=p;
                if(p>peak){xx=x;yy=y;peak=p;}
            }
            csv.WriteLine(FormattableString.Invariant($"{name},{sum/(3.0*(w/8*8)*(h/8*8)):F6},{lit},{harsh},{peak/192f:F4},{xx},{yy}"));
            if(store){
                File.WriteAllBytes(Path.Combine(proof,name+"-a.png"),first.EncodeToPNG());
                File.WriteAllBytes(Path.Combine(proof,name+"-b.png"),second.EncodeToPNG());
            }
        }
        public void Dispose(){
            csv.Dispose();cam.targetTexture=save;cam.ResetAspect();RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(first);Object.DestroyImmediate(second);
        }
    }
    static Vector4 ViewKey(Camera cam){
        Vector3 p=cam.transform.position;
        return new Vector4(p.x,p.y,p.z,Planting.active.detail*Clamp(.38386f/Tan(.5f*cam.fieldOfView*Deg2Rad),.5f,2.6f));
    }
    public static void Seams(){
        Begin();if(!Application.isBatchMode)throw new InvalidOperationException();
        var g=Opening.Check(false);var cam=g.GetComponent<Camera>();
        var f=cam.GetComponent<Focus>();
        int samples=int.Parse(flag("SAMPLES","60"));
        try{
            using(var series=new Delta(cam,1280,720,"FoliageSwitch")){
                g.BeginGlide();
                g.Seek(0);
                series.Compare("stationary",j=>{});
                for(int i=0;i<samples;i++){
                    float t=(i+.537f)*CurrentRun.Seconds/samples;
                    g.Seek(t-1f/60f);var a=ViewKey(cam);
                    g.Seek(t);
                    series.Compare("glide-"+i,j=>GardenDraw.selectionProbe=j==0?a:null);
                }
                g.BeginAction();
                for(int i=0;i<18;i++){
                    float t=(i+.537f)*Wayfarer.Duration/18f;
                    g.Seek(t-1f/60f);var a=ViewKey(cam);g.Seek(t);
                    series.Compare("action-"+i,j=>GardenDraw.selectionProbe=j==0?a:null);
                }
            }
        }finally{ GardenDraw.selectionProbe=null; }
        g=Opening.Check(true);cam=g.GetComponent<Camera>();f=cam.GetComponent<Focus>();
        var rig=Rig(g);
        var detail=rig.GetComponent<TravelerDetail>();
        using(var series=new Delta(cam,560,640,"CostumeSwitch")){
            foreach(int size in new[]{523,217})foreach(int angle in new[]{0,46,90,136,180,236,270,306}){
                Aim(cam,angle,6f,.604f,1.21f*640/size);
                int level=size==523?0:1;
                foreach(int pose in new[]{0,1}){
                    rig.Sample(pose==0?0:3.23f);f.Apply();
                    series.Compare("level-"+size+"-"+angle+"-"+pose,j=>detail.test=level+j,pose==1&&angle==46);
                }
            }
            detail.test=-1;
        }
        Debug.Log("ORIGIN switches "+samples+" +18 +32");
        Opening.Check(false);
    }
    public static void CostBreakdown(){
        Begin();if(!Application.isBatchMode)throw new InvalidOperationException();
        var g=Opening.Check(false);var cam=g.GetComponent<Camera>();
        var f=cam.GetComponent<Focus>();
        var sky=cam.GetComponent<Skyfield>();
        var r=Rig(g);
        var post=cam.GetComponent<UniversalAdditionalCameraData>();
        var well=Sunwell.active;
        var bed=Planting.active;
        var brook=GameObject.Find("Brook / Water").GetComponent<MeshRenderer>();
        float softness=well.softness,res=well.reflectionScale;
        int columns=sky.columns,slices=sky.intervals;
        float overlap=bed.transition;
        var quality=QualitySettings.anisotropicFiltering;
        Debug.Log("ORIGIN sampling "+quality+" / "+QualitySettings.GetQualityLevel());
        string[] names=flag("REGIONS","bank silk steps vault veil course hollow pass bank").Split(' ');
        var switches=flag("BUDGET","full no_actor no_reflection no_plants no_blooms no_grass no_air half_air no_gi no_sun no_grade no_wash no_water default_layers full").Split(' ');
        using(var cost=new Gauge.Measure(cam,proof,1920,1080,4,8,7,5,"Budget")){
            foreach(string id in names){
                g.Choose(0);
                if(id=="pass"){g.BeginAction();g.Seek(3.55f);}
                else if(id=="rush"){g.BeginGlide();g.Seek(8.302f);}
                else {Frame(g,id);r.Idle(0);f.time=7.55f;}
                string[] tests=(id=="bank"||id=="steps"||id=="rush"||flag("ALLSHOTS","0")=="1")?switches:new[]{"full"};
                foreach(string mode in tests){
                    var before=mode=="default_layers"?0f:1f;
                    f.portrait=f.surfaces=f.wilds=f.atmosphere=before;
                    if(mode=="no_surface")f.surfaces=0;
                    if(mode=="no_face")f.portrait=0;
                    if(mode=="no_light")f.atmosphere=0;
                    if(mode=="no_wild")f.wilds=0;
                    var sampler=mode=="tri"?AnisotropicFiltering.Disable:mode=="honor"?AnisotropicFiltering.Enable:quality;
                    if(QualitySettings.anisotropicFiltering!=sampler)QualitySettings.anisotropicFiltering=sampler;
                    well.frontToBack=mode!="no_depth";
                    well.softness=mode=="no_wash"?0:softness;
                    post.renderPostProcessing=mode!="no_grade";
                    well.reflect=mode!="no_reflection"&&mode!="no_water";
                    well.air=mode!="no_air";
                    well.reflectionScale=mode=="low_reflection"?.27f:res;
                    sky.columns=mode=="half_air"?144:columns;
                    sky.intervals=mode=="half_air"?64:slices;
                    sky.gather=mode!="no_gi";sky.patterns=mode!="no_sun";
                    bed.visible=mode!="no_plants";bed.transition=mode=="instant"?0:overlap;
                    bed.grasses=mode!="no_grass";bed.blossoms=mode!="no_blooms";
                    bed.detail=mode=="half_detail"?.55f:1f;
                    bool actor=mode!="no_actor";
                    if(actor!=r.gameObject.activeSelf){
                        r.gameObject.SetActive(actor);
                        // A disabled Wayfarer clears its pose. Restore the
                        // same instant before measuring any subsequent switch.
                        if(actor){
                            if(id=="pass"||id=="rush")g.Seek(g.elapsed);
                            else r.Idle(0);
                        }
                    }
                    brook.enabled=mode!="no_water";
                    well.Apply();f.Apply();sky.Evaluate();
                    cost.Probe(id,mode);
                }
            }
        }
    }
    public static void Anchor(){
        Begin();if(!Application.isBatchMode)throw new InvalidOperationException();
        var nav=Opening.Check(false);
        var cam=nav.GetComponent<Camera>();
        var f=cam.GetComponent<Focus>();
        var r=Rig(nav);
        r.Idle(0);
        foreach(string s in flag("FIELDS","bank vault silk steps veil bole hollow star mouth rush pool").Split(' ')){
            Frame(nav,s);f.Apply();
            Print(cam,s,1424,750,1,1,_=>{});
        }
        nav.BeginAction();
        Print(cam,"cling",1424,750,1,1,_=>nav.Seek(2.73f));
        nav.BeginGlide();
        Print(cam,"arch",1424,750,1,1,_=>nav.Seek(12.756f));
        Print(cam,"swirl",1424,750,1,1,_=>nav.Seek(23.021f));
    }
    public static void Tune(){ Anchor();CostBreakdown(); }
    public static void SampleTransitions(){
        Seams(); Anchor(); CostBreakdown();
    }
    public static void PassageTests(){
        Seams();
        CostBreakdown();
    }
}
