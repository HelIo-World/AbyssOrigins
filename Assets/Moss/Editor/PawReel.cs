using System;
using System.IO;
using UnityEngine;
using static Studio;
using Process=System.Diagnostics.Process;
using ProcessStartInfo=System.Diagnostics.ProcessStartInfo;

// Sample the live prefabs and camera stack into offscreen render targets.
// No desktop capture, animation baking, alternative mesh or runtime dependency.
public static partial class Plate {
    const int filmWidth=1920,filmHeight=1080,filmRate=30;
    public static void PawReel()=>RenderReel(false);
    public static void CreekReel()=>RenderReel(true);
    static void RenderReel(bool walk){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        Begin();
        string encoder=flag("ENCODER");
        if(!Path.IsPathRooted(encoder)||!File.Exists(encoder)||
           !Path.GetFileName(encoder).Equals("ffmpeg.exe",StringComparison.OrdinalIgnoreCase))
            throw new FileNotFoundException("Set MOSS_ENCODER to an installed ffmpeg.exe");
        string file=Path.GetFullPath(Path.Combine(proof,walk?"Dawn-Creek.mp4":"Dawn-Paws.mp4"));
        using var stream=new Process();
        stream.StartInfo=new ProcessStartInfo{
            FileName=encoder,UseShellExecute=false,RedirectStandardInput=true,
            RedirectStandardError=true,CreateNoWindow=true,WindowStyle=System.Diagnostics.ProcessWindowStyle.Hidden,
            Arguments="-nostdin -v error -y -f rawvideo -pixel_format rgba -video_size "+filmWidth+"x"+filmHeight+
              " -framerate "+filmRate+" -i pipe:0 -an -vf vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"+
              " -colorspace bt709 -color_primaries bt709 -color_trc bt709 -codec:v libx264 -threads 4 -crf 15 -preset veryfast -movflags +faststart \""+file+"\""};
        if(!stream.Start())throw new IOException("Could not start encoder");
        var errors=stream.StandardError.ReadToEndAsync();
        try{
            var dst=stream.StandardInput.BaseStream;
            if(walk){
                var nav=Opening.Check(false);
                var belt=OrbitBackdrop.Attach(nav.GetComponent<Camera>());
                try{FilmShot(dst,nav,3,FootpathTake.Frames/2);}
                finally{if(belt)belt.Remove();}
            }else{
                FilmShot(dst,Opening.Check(false),0,174);
                FilmShot(dst,Opening.Check(true),1,156);
                FilmShot(dst,Opening.Check(false),2,270);
            }
        }finally{
            stream.StandardInput.Close();
            if(!stream.WaitForExit(30000))throw new TimeoutException("Encoding the last frame");
        }
        if(stream.ExitCode!=0)throw new IOException(errors.Result);
        Debug.Log("ORIGIN real-time poses 600 frames, 30 fps, 20s, "+file);
    }

    static void FilmShot(Stream dst,GalleryWalk g,int shot,int frames){
        var camera=g.GetComponent<Camera>();
        var f=g.GetComponent<Focus>();
        var rig=Rig(g);
        var pos=rig.transform.position;
        float yaw=Vector3.SignedAngle(Vector3.back,rig.transform.rotation*Vector3.back,Vector3.down);
        var oldTarget=camera.targetTexture;
        var active=RenderTexture.active;
        bool gamma=GL.sRGBWrite;
        int cols=shot==1?3:1,h=filmHeight,w=filmWidth/cols;
        var hdr=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var ldr=RenderTexture.GetTemporary(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var canvas=new Texture2D(filmWidth,h,TextureFormat.RGBA32,false,false);
        var rgba=new byte[filmWidth*h*4];
        try{
            if(!ldr.sRGB||hdr.antiAliasing!=4||hdr.format!=RenderTextureFormat.RGB111110Float)
                throw new InvalidDataException("Expected desktop HDR and 4x MSAA");
            camera.targetTexture=hdr;camera.aspect=(float)w/h;
            g.Choose(0);f.time=PawClock;
            if(shot==3)FootpathTake.Begin(g);
            else if(shot==2)g.BeginAction();else g.BeginGesture();
            var turn=new[]{0f,-39f,-90f};
            for(int j=0;j<frames;j++){
                float time=j/(float)filmRate;
                float start=shot==0?.72f:shot==1?.42f:0;
                if(shot==3){
                    FootpathTake.Advance(g,2*j);
                    FootpathTake.Advance(g,2*j+1);
                }else{
                    g.Seek(Mathf.Max(0,time-start));
                    if(time<start)f.time=PawClock+time-start;
                }
                for(int c=0;c<cols;c++){
                    if(shot==0)Aim(camera,yaw-9f,7f,pos.y+.603f,1.413f,2.078f,pos.x,pos.z);
                    if(shot==1)Aim(camera,yaw+turn[c],0,pos.y+.605f,1.376f,0,pos.x,pos.z);
                    f.Apply();
                    if(j==0)camera.Render();
                    camera.Render();
                    GL.sRGBWrite=true;
                    Graphics.Blit(hdr,ldr);
                    GL.sRGBWrite=gamma;
                    RenderTexture.active=ldr;
                    canvas.ReadPixels(new Rect(0,0,w,h),w*c,0,false);
                    RenderTexture.active=active;
                }
                canvas.GetRawTextureData<byte>().CopyTo(rgba);
                dst.Write(rgba,0,rgba.Length);
                if(j%60==0)Debug.Log("ORIGIN reel "+shot+" frame "+j+" / "+frames);
            }
        }finally{
            GL.sRGBWrite=gamma;
            camera.targetTexture=oldTarget;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(ldr);
            RenderTexture.ReleaseTemporary(hdr);
            UnityEngine.Object.DestroyImmediate(canvas);
        }
    }
}
