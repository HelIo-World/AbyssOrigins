using System;
using System.IO;
using UnityEngine;
using UnityEditor.AssetImporters;
using UnityEditor;

[ScriptedImporter(1,"tint")]
public sealed class TintReader : ScriptedImporter{
    public override void OnImportAsset(AssetImportContext ctx){
        byte[] b=File.ReadAllBytes(ctx.assetPath);
        int n=(int)Math.Sqrt(b.Length/4);
        if(n*n*4!=b.Length||n<16)throw new InvalidDataException(ctx.assetPath);
        var map=new Texture2D(n,n,TextureFormat.RGBA32,true,true){
            name=Path.GetFileNameWithoutExtension(ctx.assetPath),
            filterMode=FilterMode.Trilinear,anisoLevel=4,wrapMode=TextureWrapMode.Repeat
        };
        map.SetPixelData(b,0);map.Apply(true,true);
        ctx.AddObjectToAsset("Masks",map);ctx.SetMainObject(map);
    }
    public static void Wire(string material,string slot,string map){
        var t=Studio.Read<Texture2D>("Models/"+map+".tint");
        var m=Studio.Read<Material>(material+".mat");
        if(!m||!t||!m.HasProperty(slot)||ShaderUtil.ShaderHasError(m.shader))throw new InvalidDataException("Missing "+map+" or "+slot);
        if(m.GetTexture(slot)==t)return;
        m.SetTexture(slot,t);EditorUtility.SetDirty(m);
    }
}

