using System;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using System.IO;

// Inspect the actual linear image before the post-processing stack. Very few
// invalid samples can contaminate an entire bloom pyramid.
public static class LightAudit {
    static void Inspect(Camera c,string name,int w,int h,bool post,int samples,RenderTextureFormat format=RenderTextureFormat.Default) {
        var data=c.GetUniversalAdditionalCameraData();
        var wasPost=data.renderPostProcessing;
        data.renderPostProcessing=post;
        var t=RenderTexture.GetTemporary(w,h,24,format!=RenderTextureFormat.Default?format:(post?RenderTextureFormat.ARGB32:RenderTextureFormat.ARGBHalf),post?RenderTextureReadWrite.sRGB:RenderTextureReadWrite.Linear,samples);
        var a=RenderTexture.active;
        var previous=c.targetTexture;
        var tex=new Texture2D(w,h,TextureFormat.RGBAFloat,false,true);
        try{
            c.targetTexture=t;
            c.aspect=(float)w/h;
            c.Render();
            RenderTexture.active=t;
            tex.ReadPixels(new Rect(0,0,w,h),0,0,false);tex.Apply();
            int invalid=0,hot=0,white=0;
            float peak=0;
            string first="";
            var px=tex.GetRawTextureData<Color>();
            for(int i=0;i<px.Length;i++){
                var p=px[i];
                bool bad=!float.IsFinite(p.r+p.g+p.b);
                if(bad)invalid++;
                else peak=Math.Max(peak,p.maxColorComponent);
                if(p.maxColorComponent>6)hot++;
                if((bad||p.maxColorComponent>6)&&first.Length<230)first+=" "+(i%w)+","+(h-1-i/w)+" "+p;
                if(p.r>.99f&&p.g>.99f&&p.b>.99f)white++;
            }
            Debug.Log("LUMA "+name+" "+w+"x"+h+" msaa"+samples+" max "+peak+" invalid "+invalid+" hot "+hot+" white "+white+first);
            if(invalid>0||hot>0||white>w*h/20)
                throw new InvalidDataException("Nonfinite or overexposed output in "+name);
            if(post&&format!=RenderTextureFormat.RGB111110Float){
                var png=new Texture2D(w,h,TextureFormat.RGB24,false,false);
                png.ReadPixels(new Rect(0,0,w,h),0,0,false);png.Apply();
                File.WriteAllBytes(Studio.proof+"/"+name+".png",png.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(png);
            }
        }finally{RenderTexture.active=a;c.targetTexture=previous;c.ResetAspect();data.renderPostProcessing=wasPost;RenderTexture.ReleaseTemporary(t);UnityEngine.Object.DestroyImmediate(tex);}
    }
    public static void GuardAndBuild(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch validation only");
        var profile=Studio.Read<VolumeProfile>("Airlight.asset");
        if(!profile.TryGet(out Bloom bloom))throw new InvalidDataException("Bloom missing");
        bloom.clamp.Override(PaletteEditor.bloomCeiling);
        EditorUtility.SetDirty(bloom);
        AssetDatabase.SaveAssets();
        Check();
        Opening.Verify();
        Opening.Package();
    }
    public static void Check(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch validation only");
        Studio.Begin();
        var nav=Opening.Check(false);
        var c=nav.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        var well=Sunwell.active;
        var actor=focus.subject.GetComponent<TravelerDetail>();
        for(int n=0;n<3;n++){
            focus.time=7.55f+n*.79f;focus.Apply();
            if(n==0){
                Inspect(c,"opening",1424,750,true,4);
                Inspect(c,"packed",1424,750,true,4,RenderTextureFormat.RGB111110Float);
                Inspect(c,"native",1424,750,true,4,RenderTextureFormat.BGRA32);
                Inspect(c,"normal",1424,750,true,1,RenderTextureFormat.BGRA32);
                Inspect(c,"hdr32",1424,750,false,4,RenderTextureFormat.RGB111110Float);
            }
            Inspect(c,"raw"+n,1424,750,false,4);
        }
        // Verify every garden angle with HDR still linear, before post.
        foreach(var shot in nav.views){
            nav.Choose(Array.IndexOf(nav.views,shot));
            Inspect(c,"view-"+shot.title,1424,750,false,4);
        }
        nav.Choose(0);
        well.softness=0f;well.Apply();
        Inspect(c,"noWash",1424,750,false,4);
        Inspect(c,"single",1424,750,false,1);
        Inspect(c,"small",1280,720,false,4);
        Inspect(c,"large",1920,1080,false,4);
        focus.billow=false;focus.Apply();
        Inspect(c,"still",1424,750,false,4);
        focus.incident=false;focus.Apply();
        Inspect(c,"noSky",1424,750,false,4);
        focus.finish=false;focus.Apply();
        Inspect(c,"noFinish",1424,750,false,4);
        actor.ink.GetComponent<Renderer>().enabled=false;
        Inspect(c,"noInk",1424,750,false,4);
    }
}
