using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using System;
using static Studio;

public static class PaletteEditor{
    public const float bloomCeiling=8f; // linear HDR, well above all intentional glints
    public const string preferred="pearl";
    public static void Link(Camera camera){
        var box=camera.gameObject.AddComponent<Skybox>();
        box.material=Mat("Canopy");
        camera.clearFlags=CameraClearFlags.Skybox;
        var v=New<Volume>("Through the canopy");
        v.isGlobal=true;v.priority=207;
        var profile=Make<VolumeProfile>("Airlight.asset");
        v.sharedProfile=profile;
        Set(camera,v,preferred);
    }
    static T Component<T>(VolumeProfile profile) where T:VolumeComponent{
        if(!profile.TryGet(out T value)){
            value=profile.Add<T>();
            value.name=typeof(T).Name;
            AssetDatabase.AddObjectToAsset(value,profile);
            EditorUtility.SetDirty(profile);
        }
        EditorUtility.SetDirty(value);
        return value;
    }
    public static void Set(Camera camera,Volume v,string look){
        bool raw=look=="raw";
        var data=camera.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=!raw;
        v.weight=raw?0:1;
        if(raw)return;
        var p=v.sharedProfile;
        var grade=Component<ColorAdjustments>(p);
        var tm=Component<Tonemapping>(p);
        var s=Component<ShadowsMidtonesHighlights>(p);
        var glow=Component<Bloom>(p);
        var vignette=Component<Vignette>(p);
        var white=Component<WhiteBalance>(p);
        bool aces=look=="aces",gentle=look=="neutral",agx=look=="sky";
        tm.mode.Override(aces?TonemappingMode.ACES:agx?TonemappingMode.AgX:gentle?TonemappingMode.Neutral:TonemappingMode.None);
        white.temperature.Override(1.4f);white.tint.Override(1.1f);
        grade.postExposure.Override(agx?.28f:aces?-.19f:gentle?.42f:.037f);
        grade.contrast.Override(aces?-14f:agx?4f:6.5f);
        grade.saturation.Override(aces?-15f:agx?8f:-3.1f);
        grade.hueShift.Override(1.7f);
        s.shadows.Override(new Vector4(.944f,.992f,1f,-.0017f));
        s.midtones.Override(new Vector4(.986f,1f,.991f,0));
        s.highlights.Override(new Vector4(1f,.994f,.984f,0));
        s.shadowsStart.Override(.008f);s.shadowsEnd.Override(.183f);
        s.highlightsStart.Override(.43f);s.highlightsEnd.Override(.837f);
        glow.threshold.Override(.764f);
        glow.clamp.Override(bloomCeiling);
        glow.intensity.Override(.196f);
        glow.scatter.Override(.748f);glow.highQualityFiltering.Override(true);
        glow.tint.Override(new Color(1f,.98f,.936f));
        vignette.color.Override(new Color(.056f,.145f,.158f));
        vignette.intensity.Override(.18f);vignette.smoothness.Override(.273f);
        v.sharedProfile=p;
    }
    public static void Trials(){
        Begin();
        var camera=ForestStudy.Build(false);
        var v=UnityEngine.Object.FindAnyObjectByType<Volume>();
        int h=int.Parse(flag("HEIGHT","396"));
        int w=h*16/9;
        string[] looks=flag("LOOKS","raw pearl neutral aces sky").Split(' ');
        foreach(var l in looks){
            Set(camera,v,l);
            foreach(var s in flag("SHOTS","1 12").Split(' ')){
                int i=int.Parse(s);
                ForestStudy.Frame(camera,i);
                Photograph(camera,l+"-"+ForestStudy.shots[i],w,h,1,1,j=>{});
            }
        }
        Set(camera,v,preferred);
        AssetDatabase.SaveAssets();
    }
}

