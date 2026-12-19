#ifndef MOSS_SKY_WEATHER_INCLUDED
#define MOSS_SKY_WEATHER_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Ray.hlsl"
#include "../Drift.hlsl"
TEXTURE3D(_CloudVein); SAMPLER(sampler_CloudVein);
TEXTURE2D(_SilkField); SAMPLER(sampler_SilkField);
CBUFFER_START(UnityPerMaterial)
// x simulation time, y outdoor visibility, z local cup humidity, w garden.
float4 _SkyState;
float _PoolMist;
CBUFFER_END
float4 fluidAt(float3 uv,float level){
    return SAMPLE_TEXTURE3D_LOD(_CloudVein,sampler_CloudVein,uv,level);
}
float4 silkLevel(float2 uv,float level){
    return SAMPLE_TEXTURE2D_LOD(_SilkField,sampler_SilkField,uv,level);
}
float4 silkAt(float2 uv){
    return SAMPLE_TEXTURE2D(_SilkField,sampler_SilkField,uv);
}
float skyTap(float n) {
    return frac(sin(n*8.6641+.783)*3156.128);
}
float3 skyLocal(float3 rgb,float3 p,float scale){
    float3 viewer=GetCameraPositionWS();
    return reachAir(rgb,viewer+(p-viewer)*scale);
}
// One moving overhead aperture governs the shaft, falling spray and drifting
// particles. Project onto the same horizontal plane from every world point.
float streakLight(float3 p,float3 sun,float t,float lod,float eddy) {
    float2 projection=p.xz-p.y*(sun.xz/max(.121,sun.y));
    float4 rippled=silkLevel(projection*.00483+float2(.00047,-.000211)*t,lod);
    return smoothstep(.27,.836,rippled.r+.125*(eddy-.43));
}
// Slow broad fronts pass through a water curtain as a whole. Smaller ripples
// share the same moving phase as the live stems in Drift.hlsl.
float3 passingGust(float3 p,float time){
    float band=dot(p.xz,float2(.139,-.082))-.72*time+.061*p.y;
    float curl=.137*p.y+.51*sin(.21*band-.134*time);
    float gate=.17+.83*smoothstep(-.74,.946,cos(band+.45*sin(.67*curl)));
    float phase=wavePhase(.112*p,time)+.531*time;
    return gate*float3(.793+.386*sin(phase),.368+.358*cos(.737*phase+curl),
                       -.299+.443*cos(curl+.821*phase));
}

#endif
