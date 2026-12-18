// Offscreen diagnostic for the near horizontal discontinuity at the bend.
// Uses a private in-memory clone of the real water shader. No scene saves.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using static Studio;
using Object=UnityEngine.Object;

public static class BrookBand {
    static readonly string[] Labels={"raw","thickness","bank","lighting","transmit","bottom",
        "body","reflected","water","air","chart","source","distort","height","attenuation","current","normal","flat"};
    static Shader Instrument(){
        string water=File.ReadAllText(baseDir+"Water.shader");
        string pool=File.ReadAllText(baseDir+"Pool.hlsl");
        const string end="return max(water,0.);";
        if(!pool.Contains(end))throw new InvalidDataException("Update BrookBand probes");
        pool=pool.Replace("float roof=brookCanopy(p);",
            "float roof=smoothstep(-.09,.31,p.y-roofHeight(roofCoord(p)));");
        pool=pool.Replace(end,@"
        if(_BandProbe==1.)return float3(saturate(depth*.3),fade,zEye*.032);
        if(_BandProbe==2.)return bank;
        if(_BandProbe==3.)return float3(direct,roof,shadow);
        if(_BandProbe==4.)return float3(transmit.g,deepness,clean);
        if(_BandProbe==5.)return bottom;
        if(_BandProbe==6.)return body;
        if(_BandProbe==7.)return reflected;
        if(_BandProbe==8.)return water;
        if(_BandProbe==9.){float4 a=airIntegral(p);return float3(3.*a.r,2.*a.g,a.a*.74);}
        if(_BandProbe==10.)return float3(.5+.026*p.z,chart,saturate(bankWidth*.172));
        if(_BandProbe==11.)return SampleSceneColor(pixel);
        if(_BandProbe==12.)return float3(.5+warp*17.,.5+5.*(under.y-pixel.y));
        if(_BandProbe==13.)return float3(.5+2.*p.y,.5+.05*roofHeight(roofCoord(p)),rim);
        if(_BandProbe==14.)return float3(sun.shadowAttenuation,sunspells(p,sun.direction),contact);
        if(_BandProbe==15.)return float3(.5+.4*bedFlow.x,.5+.4*bedFlow.y,bedFlow.z);
        if(_BandProbe==16.)return float3(.5+3.*n.x,.5+3.*n.z,.6*rim);
        if(_BandProbe==17.)return .25;
        return max(water,0.);");
        water=water.Replace("Moss/Rivulet","Hidden/Moss/BrookBand")
            .Replace("#include \"Pool.hlsl\"","float _BandProbe;\n"+pool)
            .Replace("#include \"Shade.hlsl\"","#include \"Assets/Moss/Shade.hlsl\"")
            .Replace("#include \"Torrent.hlsl\"","#include \"Assets/Moss/Torrent.hlsl\"")
            .Replace("half4(aqua(result,p),","half4(_BandProbe>0.?max(0.,result):aqua(result,p),");
        var s=ShaderUtil.CreateShaderAsset(water,true);
        if(!s||!s.isSupported||ShaderUtil.ShaderHasError(s)){
            if(s)foreach(var m in ShaderUtil.GetShaderMessages(s))Debug.LogError(m.message);
            throw new InvalidOperationException("BrookBand instrumentation failed");
        }
        s.hideFlags=HideFlags.HideAndDontSave;
        return s;
    }
    static void CheckBatch(){
        if(!Application.isBatchMode||Application.isPlaying||!flag("TAG").StartsWith("BrookBand")||
           Path.GetFileName(flag("TAG"))!=flag("TAG"))throw new InvalidOperationException("Use a BrookBand* editor batch.");
    }
    static void Inspect(bool detail){
        CheckBatch();Begin();
        var nav=Opening.Check(false);
        var lens=nav.GetComponent<Camera>();
        var focus=nav.GetComponent<Focus>();
        var actor=focus.subject.gameObject;
        var well=Sunwell.active;
        var water=Read<Material>("Water.mat");
        var targets=new List<MeshRenderer>();
        foreach(var r in Object.FindObjectsByType<MeshRenderer>())
            if(r.sharedMaterial==water&&r.enabled)targets.Add(r);
        if(!water||targets.Count==0)throw new InvalidOperationException("No visible water");
        bool wasActive=actor.activeSelf;
        float softness=well.softness;
        var pos=lens.transform.position;
        var rot=lens.transform.rotation;
        float fov=lens.fieldOfView;
        Shader probe=null;
        Material test=null;
        actor.SetActive(false);
        void Pose(int index,float phase,float pitch=0){
            var shot=OrbitSurvey.Paths[index];
            shot.At(phase,out var eye,out var direction);
            lens.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(direction)*Quaternion.Euler(pitch,0,0));
            lens.fieldOfView=shot.vertical;
            well.Apply();focus.Apply();
        }
        void Snap(string file,int w=800,int h=450){
            Plate.Print(lens,file,w,h,1,1,_=>{well.Apply();focus.Apply();});
        }
        try{
            Pose(0,0);Snap(detail?"bend":"bend-native");
            Snap("bend-hd",1600,900);
            Pose(0,0,4);Snap("tilt");
            Pose(0,.28f);Snap("nearby");
            Pose(0,.6f);Snap("turn");
            Pose(0,1f);Snap("west");
            Pose(2,0f);Snap("ford");
            Pose(9,.5f);Snap("spray");
            Pose(0,0);
            if(!detail){
                float clock=focus.time;
                try{
                    Plate.Print(lens,"time",800,450,2,2,k=>{
                        focus.time=clock+k*.537f;
                        well.Apply();focus.Apply();
                    });
                }finally{focus.time=clock;focus.Apply();}
                return;
            }
            well.softness=0;
            Snap("unwashed");
            foreach(var m in targets)m.enabled=false;
            Snap("bed");
            foreach(var m in targets)m.enabled=true;
            probe=Instrument();
            test=new Material(water){shader=probe,hideFlags=HideFlags.HideAndDontSave};
            foreach(var m in targets)m.sharedMaterial=test;
            for(int i=0;i<Labels.Length;i++){
                test.SetFloat("_BandProbe",i);
                Snap("probe-"+Labels[i]);
            }
            if(ShaderUtil.ShaderHasError(probe)){
                foreach(var m in ShaderUtil.GetShaderMessages(probe))Debug.LogError(m.message);
                throw new InvalidOperationException("Water probe did not compile");
            }
        }finally{
            foreach(var m in targets){m.sharedMaterial=water;m.enabled=true;}
            if(test)Object.DestroyImmediate(test);
            if(probe)Object.DestroyImmediate(probe);
            lens.transform.SetPositionAndRotation(pos,rot);lens.fieldOfView=fov;
            well.softness=softness;actor.SetActive(wasActive);
            well.Apply();focus.Apply();
            Debug.Log("ORIGIN BrookBand restored "+proof);
        }
    }
    public static void Probe()=>Inspect(true);
    public static void Review(){
        Inspect(false);
        CreekTest.River();
    }
}
