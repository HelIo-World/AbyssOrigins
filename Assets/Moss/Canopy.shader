Shader "Moss/Overhead" {
 SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Background" "Queue"="Background" "PreviewType"="Skybox"}
 Pass{
    Cull Off ZWrite Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex vert
    #pragma fragment frag
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    float _MossTime;
    #include "Lightwell.hlsl"
    struct Cloud {float4 pos:SV_POSITION;float3 dir:TEXCOORD0;};
    Cloud vert(float4 vertex:POSITION){
        Cloud r;
        r.pos=TransformObjectToHClip(vertex.xyz);
        r.dir=vertex.xyz;
        return r;
    }
    half4 frag(Cloud i):SV_Target{
        float3 D=normalize(i.dir);
        float3 daylight=normalize(float3(.3367,.9272,-.1642)+_ShaftDrift.xzy);
        float h=saturate(D.y);
        float2 uv=float2(atan2(D.z,D.x)*.31831,h);
        float4 w=tap(uv*float2(4.,.357),1.21);
        float2 top=D.xz/max(.19,h);
        float4 s=tap(top*.463+.037*w.zy,2.64);
        float arc=smoothstep(.251,.696,h);
        float alignment=saturate(dot(D,daylight));
        float3 dusk=float3(.012,.082,.081)*(.754+.491*w.y);
        dusk+=float3(.067,.175,.135)*smoothstep(.462,.58,w.x+.153*w.y);
        float3 well=lerp(float3(.085,.449,.364),float3(.474,.902,.758),smoothstep(.398,.682,s.y+.212*s.a));
        float3 sky=lerp(dusk,well,arc)+float3(2.4,2.87,1.979)*pow(alignment,28.)*(.287+.953*s.g);
        sky=mistColour(sky);
        if(_SkyFacts.w>.5){
            float4 air=airIntegral(_MeadowEye.xyz+D*90.);
            sky=sky*air.a+air.rgb;
        }
        return half4(sky,1.);
    }
    ENDHLSL
 }
 }
}

