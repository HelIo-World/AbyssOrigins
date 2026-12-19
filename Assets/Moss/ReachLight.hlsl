#ifndef MOSS_REACH_LIGHT
#define MOSS_REACH_LIGHT
#include "DayCycle.hlsl"
// Scene-linear. xyz = air / diffuse tint, w = density / tint strength.
// A disabled district must be exactly neutral in the garden and study.
float4 _ReachFog, _ReachTint;
// A world-space aperture shared with the volume above the chasm. It moves
// with the field clock, never the camera. Use explicit mip levels because
// the same function is called inside the different paint branches.
TEXTURE2D(_ReachSilk); SAMPLER(sampler_ReachSilk);
float4 _ReachDay;     // xz projection, simulation seconds, strength
float4 _ReachHalo;    // lit centre + inverse radius
float4 _ReachHue;     // key colour + amount
float reachOpening(float2 projection,float t,float lod){
    float2 advect=float2(.00047,-.000211)*t;
    float4 silk=SAMPLE_TEXTURE2D_LOD(_ReachSilk,sampler_ReachSilk,projection*.00483+advect,lod);
    float4 grain=SAMPLE_TEXTURE2D_LOD(_ReachSilk,sampler_ReachSilk,projection.yx*float2(.021,.028)-.91*advect,lod+1.);
    return smoothstep(.347,.664,silk.r+.226*(grain.r-.49)+.057*(grain.g-.4));
}
float3 reachWash(float3 rgb,float3 p,float d){
    if(_ReachDay.w<=0.)return rgb;
    float2 projection=p.xz-p.y*(_ReachDay.xy+_ShaftDrift.xy);
    float trace=reachOpening(projection,_ReachDay.z,clamp(.014*d,0.,3.8));
    float twilight=1.-smoothstep(-2130.,-700.,p.y);
    float3 shadow=lerp(float3(.56,.70,.83),float3(.55,.73,.93),twilight);
    float3 sun=lerp(float3(1.51,1.46,1.14),float3(1.09,1.34,1.51),twilight);
    float3 halo=(p-_ReachHalo.xyz)*_ReachHalo.w;
    float glow=_ReachHue.w*exp2(-1.45*dot(halo,halo));
    float3 c=rgb*lerp(shadow,sun,trace);
    float3 color=lerp(rgb,c,_ReachDay.w*(1.-.6*smoothstep(47.,211.,d)));
    color=groundColour(color,trace);
    color+=_ReachHue.rgb*glow*(.046+min(rgb,.63)*.91);
    float peak=max(color.r,max(color.g,color.b));
    float excess=max(0.,peak-.774);
    return color*((peak-excess+excess/(1.+excess*.929))/max(.0001,peak));
}
float3 reachAir(float3 rgb, float3 p){
    float3 ray=p-_WorldSpaceCameraPos;
    float d=max(.001,length(ray));
    float3 painted=reachWash(max(0.,rgb),p,d)*lerp(1.,_ReachTint.rgb,saturate(_ReachTint.w));
    float up=ray.y/d;
    float r=max(0.,d-2.7)*max(0.,_ReachFog.w);
    float3 air=mistColour(_ReachFog.rgb)*(1.+.32*up);
    r*=1.+.51*_DayCycle.z-.147*_DayCycle.x;
    return lerp(painted,air,saturate(1.-exp2(-r*(.72+.28*saturate(r*.45)))));
}
#endif
