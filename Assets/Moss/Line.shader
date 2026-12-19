Shader "Moss/Contour" {
 SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+45"}
 Pass{
    Tags{"LightMode"="UniversalForward"}
    Cull Front ZWrite Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex stroke
    #pragma fragment ink
    #define WEAR_CLOTH 1
    #include "Studio.hlsl"
    #include "Lightwell.hlsl"
    float _FlatTrial;
    Screen stroke(Source a){
        Screen o=skin(a);
        float3 v=TransformWorldToViewDir(o.norm);
        float size=a.tex.w*_Pen*(_ScaledScreenParams.y*.0014);
        float density=abs(UNITY_MATRIX_P[1][1])*_ScaledScreenParams.y/max(.05,o.pos.w)*.5;
        float key=dot(o.norm,_MainLightPosition.xyz);
        float faint=smoothstep(-.21,.71,key);
        float cameraScale=smoothstep(285.,1450.,density);
        float taper=lerp(.94,1.29,cameraScale)*(1.127-.196*faint);
        float projected=min(1.72*a.tex.w, size*taper);
        size=lerp(size,projected,_LayerMix.y);
        float2 outward=v.xy*rsqrt(dot(v.xy,v.xy)+.095);
        if(_FlatTrial<.5)outward.y*=sign(UNITY_MATRIX_P[1][1]);
        o.pos.xy+=2.*size*outward*o.pos.w/_ScaledScreenParams.xy;
        #if UNITY_REVERSED_Z
        o.pos.z-=unity_OrthoParams.w>.5?.0000041:.000021;
        #else
        o.pos.z+=unity_OrthoParams.w>.5?.0000041:.000021;
        #endif
        return o;
    }
    float4 ink(Screen i):SV_Target{
        clip(i.tex.w-.05);
        float arrival=recallWave(i.coord);
        float3 color=i.swatch.rgb*.104+float3(.026,.018,.025);
        float angle=smoothstep(-.35,.55,dot(SafeNormalize(i.norm),_MainLightPosition.xyz));
        float3 pigment=saturate(i.swatch.rgb);
        float3 tint=lerp(float3(.032,.016,.029),float3(.047,.026,.021),angle);
        float3 colored=tint+pigment*float3(.128,.112,.089)*(.81+angle*.51);
        color=lerp(color,colored,_LayerMix.y);
        if(_TravelerRight.w>.5&&_SkyFacts.w>.5){
            float4 air=airIntegral(i.coord);
            color=color*air.a+air.rgb;
        }
        return float4(lerp(color,float3(.75,1.,.80),arrival),1);
    }
    ENDHLSL
 }
 }
}
