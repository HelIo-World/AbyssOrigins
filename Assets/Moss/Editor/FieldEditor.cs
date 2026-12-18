using UnityEngine;
using UnityEditor;
using System.IO;
using static Studio;

public static class FieldEditor{
    static bool Fresh(string key){
        return File.GetLastWriteTimeUtc(baseDir+key+".asset")>File.GetLastWriteTimeUtc(baseDir+"Models/"+key+".bytes");
    }
    static Texture3D MakeField(string key){
        var r=Read<Texture3D>(key+".asset");
        if(r&&Fresh(key))return r;
        byte[] buf=File.ReadAllBytes(baseDir+"Models/"+key+".bytes");
        if(buf.Length!=80*40*80*8)throw new IOException("Probe volume "+key);
        if(!r){
            r=new Texture3D(80,40,80,TextureFormat.RGBAHalf,false){name=key,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            AssetDatabase.CreateAsset(r,baseDir+key+".asset");
        }
        r.SetPixelData(buf,0);
        r.Apply(false,false);EditorUtility.SetDirty(r);return r;
    }
    static Texture2D Depth(string key){
        var r=Read<Texture2D>(key+".asset");
        if(r&&Fresh(key))return r;
        byte[] buf=File.ReadAllBytes(baseDir+"Models/"+key+".bytes");
        if(buf.Length!=1536*1536*2)throw new IOException("Solar visibility");
        if(!r){
            r=new Texture2D(1536,1536,TextureFormat.RHalf,false,true){name=key,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            AssetDatabase.CreateAsset(r,baseDir+key+".asset");
        }
        r.SetPixelData(buf,0);r.Apply(false,false);EditorUtility.SetDirty(r);return r;
    }
    public static Texture3D Second(){
        const string key="Rebound";
        var r=Read<Texture3D>(key+".asset");
        if(r&&Fresh(key))return r;
        byte[] buf=File.ReadAllBytes(baseDir+"Models/"+key+".bytes");
        if(buf.Length!=80*40*80*4)throw new IOException("Invalid secondary bounce");
        if(!r){
            r=new Texture3D(80,40,80,UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm,
                UnityEngine.Experimental.Rendering.TextureCreationFlags.None){
                name=key,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            AssetDatabase.CreateAsset(r,baseDir+key+".asset");
        }
        r.SetPixelData(buf,0);r.Apply(false,true);EditorUtility.SetDirty(r);return r;
    }
    public static Skyfield Link(Camera c,Sunwell well){
        Skyfield sky=c.gameObject.AddComponent<Skyfield>();
        sky.red=MakeField("SkyRed");sky.green=MakeField("SkyGreen");sky.blue=MakeField("SkyBlue");
        sky.visibility=MakeField("SkyVisibility");sky.rebound=Second();
        sky.occluders=Depth("Blocker");sky.spectrum=well;
        sky.integrator=Read<ComputeShader>("Mist.compute");
        sky.Evaluate();return sky;
    }
}

