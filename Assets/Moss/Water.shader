Shader "Moss/Rivulet" {
Properties { [NoScaleOffset] _Current ("Actual shoreline",2D) = "gray" {} }
SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-99" }
 Pass {
    Name "Veil"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex weir
    #pragma fragment show
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #include "Shade.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
    #include "Pool.hlsl"
    #include "Torrent.hlsl"
    half4 show(Screen i):SV_Target{
        float3 p=i.coord;
        if(_BrookOffset.w>.5)clip(p.z+16.7);
        float3 v=GetWorldSpaceNormalizeViewDir(p);
        Light sun=GetMainLight(TransformWorldToShadowCoord(p));
        int part=(int)round(i.tex.z);
        float2 uv=i.tex.xy;
        float t=_MossTime;
        float2 pixel=i.pos.xy/_ScaledScreenParams.xy;
        float3 result=0;
        float alpha=1;
        if(part==41){
            result=rippleLight(i,p,v,sun,pixel,t);
        }else if(part<44){
            float b=i.ao.x;
            float speed=uv.y*uv.y*.617+uv.y*.354;
            float4 g=stamp(float2(b*.152+.442,speed*.391-t*.207));
            float4 h=stamp(float2(b*.41-g.x*.023+.383,uv.y*.7-t*.451));
            float fall=saturate(g.z*.532+h.z*.384+.24*g.x);
            result=lerp(float3(.238,.668,.579),float3(1.388,1.774,1.61),fall);
            result*=.865+.172*sun.shadowAttenuation;
            alpha=smoothstep(.31,.65,fall+.086)*(part==42?.92:.69)*smoothstep(0.,.151,1.-abs(uv.x-.5)*2.);
            alpha*=smoothstep(.19,.255,uv.y);
        }else{
            float2 b=i.ao;
            float4 water=stamp(p.xz*.131+float2(-.01,.113)*t);
            result=float3(.838,1.249,1.078);
            alpha=smoothstep(.23,.697,water.g)*(1.-smoothstep(.3,.918,b.y));
        }
        if(part>=45)alpha=0.;
        if(part>=42&&_LayerMix.w>0.){
            float4 source=cataract(i,part,sun,v,t);
            if(part==44||part==46){
                float gap=LinearEyeDepth(SampleSceneDepth(pixel),_ZBufferParams)-LinearEyeDepth(i.pos.z,_ZBufferParams);
                float wet=currentAt(brookLocal(p).xz,1.2).w;
                source.a*=smoothstep(.0,.24,gap)*smoothstep(-.29,.21,wet);
            }
            result=lerp(result,source.rgb,_LayerMix.w);
            alpha=lerp(alpha,source.a,_LayerMix.w);
        }

        float3 litWater=aqua(result,p);
        if(part==41){
            float sheen=pow(1.-saturate(v.y),3.)*saturate(.41+result.g);
            float band=sin(dot(p.xz,float2(.76,1.27))+.39*t)*.32+.68;
            litWater+=(_DayCycle.x*float3(.012,.167,.208)+_DayCycle.y*float3(.655,.257,.041))*sheen*band;
        }
        return half4(litWater,saturate(alpha));
    }
    ENDHLSL
 }
}
}
