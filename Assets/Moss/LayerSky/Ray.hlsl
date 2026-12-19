#ifndef MOSS_LAYER_SKY_RAY_INCLUDED
#define MOSS_LAYER_SKY_RAY_INCLUDED
#include "../ReachLight.hlsl"
// Cheap untextured far radiance, in the same working space as reachAir.
// Input is a world position and a unit ray *from* it, including reflections.
// No material slots, camera-specific transforms or extra globals required.
float4 layerClimate(float y) {
    float throat=smoothstep(1510.,2060.,y);
    float grove=smoothstep(-745.,-215.,y)*(1.-smoothstep(235.,682.,y));
    float ice=1.-smoothstep(-2130.,-753.,y);
    float sea=1.-smoothstep(-2880.,-2250.,y);
    return float4(throat,grove,ice,sea);
}
float3 layerSunDir(float y) {
    float turn=sin(.000765*y);
    return normalize(float3(.283+.119*turn,.944,-.218+.045*turn)+.944*_ShaftDrift.xzy);
}
float3 layerAirHue(float4 c) {
    float3 local=lerp(float3(.219,.393,.427),float3(.501,.661,.724),c.y);
    local=lerp(local,float3(.448,.551,.489),c.x);
    local=lerp(local,float3(.147,.211,.318),c.z);
    local=lerp(local,float3(.077,.084,.143),c.w);
    // Keep a cold cast at the gate even when local ice is brightly lit.
    float3 mixed=min(_ReachFog.rgb,local*1.71+.047);
    return lerp(local,mixed,.63*saturate(_ReachFog.w*74.));
}
float3 layerSkyRay(float3 worldPosition,float3 unitWorldRay) {
    float4 c=layerClimate(worldPosition.y);
    float3 a=layerAirHue(c);
    float3 d=unitWorldRay;
    float up=smoothstep(-.47,.85,d.y);
    float down=smoothstep(.15,.93,-d.y);
    float openness=1.-.91*c.w;
    float sun=saturate(dot(d,layerSunDir(worldPosition.y)));
    float3 col=a*lerp(float3(.748,.863,.926),float3(1.272,1.361,1.37),up);
    float2 nearAxis=worldPosition.xz+d.xz*198.;
    float openEye=exp2(-dot(nearAxis,nearAxis)*.000019);
    col+=float3(.958,.931,.739)*openness*(.268*pow(sun,10.)+.613*pow(sun,89.));
    col+=a*(.331+.18*c.y)*openEye*up*openness;
    col*=1.-down*(.328+.32*c.w);
    col*=lerp(1.,_ReachTint.rgb,.138*saturate(_ReachTint.w));
    return max(col,.0002);
}
#endif
