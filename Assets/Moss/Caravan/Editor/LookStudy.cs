using System;
using System.IO;
using UnityEngine;
using static Studio;

// Batch-only. Asset installation is opt-in, all poses are in-memory.
public static class LookStudy {
    public static void Look(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        var shader=Read<Material>("Actor.mat").shader;
        if(UnityEditor.ShaderUtil.ShaderHasError(shader))
            foreach(var msg in UnityEditor.ShaderUtil.GetShaderMessages(shader))
                Debug.LogError($"Shader error {msg.file}({msg.line}) {msg.message}");
        TintReader.Wire("Actor","_Companions","Companions");
        UnityEditor.AssetDatabase.SaveAssets();
        string subject=flag("SUBJECT","Pair");
        if(flag("INSTALL","0")=="1"){
            if(subject=="Pair")Expedition.BuildParty();else Expedition.Build(subject);
            UnityEditor.AssetDatabase.SaveAssets();
        }
        Shader.SetGlobalFloat("_CaravanReferenceLighting", flag("PRIOR_LIGHT","0")=="1" ? 1f : 0f);
        var g=Opening.Check(true);
        var cam=g.GetComponent<Camera>();
        var f=g.GetComponent<Focus>();
        g.Tick(.01f);
        f.Apply();
        var n=g.CurrentActor.GetComponent<Wayfarer>();
        var block=new MaterialPropertyBlock();
        var p=n.transform.position;
        float clock=f.time;
        void Choose(int k){
            if(!g.SelectHero(k))throw new InvalidOperationException("No hero "+k);
            g.CurrentActor.SetPositionAndRotation(p,Quaternion.identity);
        }
        foreach(var k in new[]{0,2,1}){
            Choose(k);
            var r=k==0?n.body:((ExpeditionActor)g.Alternate).paint[0];
            float x=0,y=0,lid=0,mouth=0;
            var last=Vector4.zero;
            int blinks=0;
            for(int i=0;i<540;i++){
                g.Tick(1/60f);
                r.GetPropertyBlock(block);
                var v=block.GetVector("_Features");
                x=Mathf.Max(x,Mathf.Abs(v.z));y=Mathf.Max(y,Mathf.Abs(v.w));
                if(v.x>.5f&&last.x<=.5f)blinks++;
                lid=Mathf.Max(lid,v.x);
                if(i>0)mouth+=Mathf.Abs(last.y-v.y);
                last=v;
            }
            Debug.Log($"EXPEDITION {g.Explorer} {g.mode} 540 ticks: gaze max {x:F4},{y:F4}, lid max {lid:F4} ({blinks} blinks), mouth travel {mouth:F4}");
        }
        void Frame(int k,int stage,float yaw,float span,float dy){
            Choose(k);
            f.time=clock;
            f.Apply();
            if(k==0)n.Idle(0);
            else{
                var a=(ExpeditionActor)g.Alternate;
                a.ResetPose();
                int frames=stage==0?0:stage==1?(k==2?65:98):stage==2?(k==2?103:134):(k==2?321:355);
                a.Perform(0,Vector3.zero,0,null,-1,0);
                for(int j=0;j<frames;j++)a.Perform(1/60f,Vector3.zero,0,null,-1,0);
                if(stage>=4)a.Expression(stage==4?.52f:stage==5?1f:.0f,stage==4?.32f:stage==5?.99f:.68f);
            }
            Aim(cam,yaw,0,p.y+g.EyeLevel+dy,span,0,p.x,p.z);
        }
        Plate.Print(cam,"Cast",486,443,3,1,i=>Frame(new[]{2,0,1}[i],0,0,.374f,.0f));
        Plate.Print(cam,"Read",416,390,4,2,i=>Frame(2-i/4,i%4,0,.34f,.001f));
        Plate.Print(cam,"Shape",404,782,4,1,i=>Frame(2-i/2,0,i%2*29,1.128f,.534f-(i<2?.863f:.846f)));
        Plate.Print(cam,"Profile",490,480,3,2,i=>Frame(2-i/3,0,new[]{0,36,84}[i%3],.288f,-.015f));
        Plate.Print(cam,"Detail",726,366,2,2,i=>Frame(2-i/2,i%2*2,i%2*26,.126f,-.007f));
        Plate.Print(cam,"Lids",414,347,3,2,i=>Frame(2-i/3,4+i%3,i%3==1?27:0,.209f,-.029f));
        Plate.Print(cam,"Turn",492,490,2,2,i=>Frame(2-i/2,i%2,i<2?31:-31,.45f,-.052f));
        Plate.Print(cam,"Portrait",548,525,2,1,i=>Frame(2-i,0,0,.354f,0));
        Plate.Print(cam,"Pair",458,507,2,1,i=>Frame(2-i,2,i==0?13:-14,.436f,-.024f));
        Plate.Print(cam,"Locks",592,486,3,2,i=>Frame(2-i/3,0,new[]{-14,58,-143}[i%3],.308f,.002f));
        Plate.Print(cam,"Falls",556,676,3,1,i=>Frame(2,0,new[]{-78,136,180}[i],.66f,-.172f));
        string encoder=flag("ENCODER");
        if(encoder.Length>0)IdleClip(g,p,encoder);
        if(flag("WIDE","0")=="1"){
            var roster=subject=="Pair" ? new[]{"Riko","Reg","Pair"} : new[]{subject,"Pair"};
            foreach(var hero in roster){
                Environment.SetEnvironmentVariable("MOSS_SUBJECT",hero);
                Environment.SetEnvironmentVariable("MOSS_INSTALL","0");
                Expedition.Apply();
            }
        }
    }
    // Both prefabs share the same exposure, scale and clock. Stream the
    // offscreen buffer directly to the optional local proof encoder.
    static void IdleClip(GalleryWalk g,Vector3 p,string encoder){
        ExpeditionActor Load(int k){
            if(!g.SelectHero(k)) throw new InvalidOperationException("Missing "+k);
            return (ExpeditionActor)g.Alternate;
        }
        var riko=Load(2);
        var reg=Load(1);
        riko.gameObject.SetActive(true);
        riko.transform.SetPositionAndRotation(p+Vector3.left*.202f,Quaternion.Euler(0,-4,0));
        reg.transform.SetPositionAndRotation(p+Vector3.right*.202f,Quaternion.Euler(0,5,0));
        riko.ResetPose();reg.ResetPose();
        var f=g.GetComponent<Focus>();
        var cam=g.GetComponent<Camera>();
        const int w=1920,h=1080,frames=270;
        string file=Path.GetFullPath(Path.Combine(proof,"Glance.mp4"));
        Record(cam,encoder,file,w,h,frames,i=>{
            for(int j=0;j<2;j++){
                riko.Perform(1/60f,Vector3.zero,0,null,-1,0);
                reg.Perform(1/60f,Vector3.zero,0,null,-1,0);
                f.time+=1/60f;
            }
            f.Apply();
            Aim(cam,0,0,p.y+.825f,.494f,0,p.x,p.z);
        });
        Debug.Log("EXPEDITION 9s shared idle 1080p "+file);
    }
    internal static void Record(Camera cam,string encoder,string file,int w,int h,int frames,Action<int> frame,string labels="",int fps=30,Func<bool> finished=null){
        if(!Path.IsPathRooted(encoder)||!File.Exists(encoder)||
            !Path.GetFileName(encoder).Equals("ffmpeg.exe",StringComparison.OrdinalIgnoreCase))
            throw new FileNotFoundException("Supply a local ffmpeg.exe for MOSS_ENCODER");
        using var pipe=new System.Diagnostics.Process();
        pipe.StartInfo=new System.Diagnostics.ProcessStartInfo{
            FileName=encoder,UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardError=true,
            WindowStyle=System.Diagnostics.ProcessWindowStyle.Hidden,
            Arguments=$"-nostdin -v error -y -f rawvideo -pixel_format rgba -video_size {w}x{h} -framerate {fps} -i pipe:0"+
                $" -an -vf \"vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p{labels}\""+
                " -colorspace bt709 -color_primaries bt709 -color_trc bt709 -codec:v libx264 -threads 4 -crf 15 -preset veryfast -movflags +faststart \""+file+"\""};
        if(!pipe.Start())throw new IOException("Encoder failed to start");
        var errors=pipe.StandardError.ReadToEndAsync();
        var before=cam.targetTexture;
        var active=RenderTexture.active;
        var gamma=GL.sRGBWrite;
        var hdr=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var ldr=RenderTexture.GetTemporary(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var canvas=new Texture2D(w,h,TextureFormat.RGBA32,false,false);
        var rgba=new byte[w*h*4];
        try{
            if(!ldr.sRGB||hdr.antiAliasing!=4)throw new InvalidDataException("Expected MSAA and sRGB");
            cam.targetTexture=hdr;cam.aspect=(float)w/h;
            for(int i=0;i<frames;i++){
                frame(i);
                if(finished!=null&&finished())break;
                cam.Render();
                GL.sRGBWrite=true; Graphics.Blit(hdr,ldr);GL.sRGBWrite=gamma;
                RenderTexture.active=ldr;
                canvas.ReadPixels(new Rect(0,0,w,h),0,0,false);
                RenderTexture.active=active;
                canvas.GetRawTextureData<byte>().CopyTo(rgba);
                pipe.StandardInput.BaseStream.Write(rgba,0,rgba.Length);
            }
        }finally{
            GL.sRGBWrite=gamma;RenderTexture.active=active;
            cam.targetTexture=before;cam.ResetAspect();
            RenderTexture.ReleaseTemporary(hdr);RenderTexture.ReleaseTemporary(ldr);
            UnityEngine.Object.DestroyImmediate(canvas);
            pipe.StandardInput.Close();
            if(!pipe.WaitForExit(30000))throw new TimeoutException("Encoder did not finish");
        }
        if(pipe.ExitCode!=0)throw new IOException(errors.Result);
    }
    // Matched in-place comparison. All lanes sample the production prefab on
    // level ground. Only the velocity supplied to Perform varies between lanes.
    public static void ComparePace(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();
        var g=Opening.Check(true);
        g.Tick(.01f);
        var focus=g.GetComponent<Focus>();
        focus.Apply();
        var cam=g.GetComponent<Camera>();
        var p=g.CurrentActor.position;
        g.CurrentActor.gameObject.SetActive(false);
        const int cut=150,w=1620,h=900;
        const float dt=1f/60f;
        var file=Path.GetFullPath(Path.Combine(proof,"Stride.mp4"));
        var actors=new ExpeditionActor[6];
        var speeds=new float[6];
        var slip=new float[6];
        var flat=new int[6];
        var air=new int[6];
        var labels=",pad=iw:ih+84:0:84:0x192B2B";
        var label=new[]{"游戏步行","游戏跑步","原检查图跑步"};
        for(int i=0;i<6;i++){
            int row=i/3,lane=i%3,k=row+1;
            var a=UnityEngine.Object.Instantiate(Resources.Load<GameObject>(GalleryWalk.PartyPath(k))).GetComponent<ExpeditionActor>();
            a.transform.localScale=Vector3.one*GalleryWalk.WorldScale(k);
            a.transform.SetPositionAndRotation(p+Vector3.right*((lane-1)*.714f),Quaternion.identity);
            float scale=GalleryWalk.TravelScale(k);
            float v=lane==0?TrailMotor.WalkSpeed*scale:lane==1?TrailMotor.RunSpeed*scale:1.57f;
            speeds[i]=v;
            actors[i]=a;
            a.ResetPose();
            for(int t=0;t<180;t++)a.Perform(dt,Vector3.back*v,0,null,-1,0);
            string time=row==0?"lt(n,150)":"gte(n,150)";
            string speed=v.ToString("0.00",System.Globalization.CultureInfo.InvariantCulture);
            labels+=",drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':fontcolor="+(lane==1?"0xffda92":"0xf1f2ee")+
                $":fontsize=32:text='{label[lane]}    {speed} m/s':x={w/6+lane*w/3}-text_w/2:y=42-text_h/2:enable='{time}'";
        }
        Record(cam,flag("ENCODER"),file,w,h,cut*2,frame=>{
            int row=frame/cut;
            for(int i=0;i<6;i++){
                var a=actors[i];
                a.gameObject.SetActive(i/3==row);
                if(i/3!=row)continue;
                a.transform.rotation=Quaternion.Euler(0,frame%cut<60?23:81,0);
                for(int j=0;j<2;j++){
                    var left=a.FootLeft;
                    a.Perform(dt,Vector3.back*speeds[i],0,null,-1,0);
                    // Count flat-to-flat samples on the same sole. Include the
                    // root distance omitted by the in-place presentation.
                    if(Mathf.Abs(left.y)<.0001f&&Mathf.Abs(a.FootLeft.y)<.0001f){
                        slip[i]+=speeds[i]*dt-(a.FootLeft.z-left.z);
                        flat[i]++;
                    }
                    if(a.FootLeft.y>.005f&&a.FootRight.y>.005f)air[i]++;
                }
            }
            Aim(cam,0,0,p.y+.535f,1.19f,0,p.x,p.z);
        },labels);
        var rush=typeof(ExpeditionActor).GetField("rush",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
        for(int i=0;i<6;i++){
            float slide=100f*slip[i]/Mathf.Max(1,flat[i])/dt;
            float blend=rush==null?float.NaN:(float)rush.GetValue(actors[i]);
            Debug.Log($"MOTION {actors[i].name} speed={speeds[i]:F4} runBlend={blend:F4} flatSamples={flat[i]} forwardSlipCmPerSec={slide:F2} bothAbove5mm={air[i]}/{cut*2}");
            UnityEngine.Object.DestroyImmediate(actors[i].gameObject);
        }
    }
}
