// Offscreen-only constants for the two Unity entry points.
// Engine-provided math and directional light are the only stand-ins.
cbuffer TestView : register(b0) {
    row_major float4x4 projection;
    float4 pos;
    float4 lamp;
    float4 _ReachFog;
    float4 _ReachTint;
    float4 _TravelerFoot;
    float4 _TravelerRight;
    float4 _PadL;
    float4 _PadR;
    float _Family;
    float _MossTime;
    float _Breeze;
    float siteTag;
};
#define _WorldSpaceCameraPos (pos.xyz)
#define _ReverseBrook 0.
float3 SRGBToLinear(float3 p){return lerp(p/12.92,pow(saturate((p+.055)/1.055),2.4),step(.04045,p));}
float3 SafeNormalize(float3 p){return p*rsqrt(max(1.e-12,dot(p,p)));}
float3 GetCameraPositionWS(){return pos.xyz;}
float3 GetWorldSpaceNormalizeViewDir(float3 p){return SafeNormalize(pos.xyz-p);}
float4 TransformWorldToHClip(float3 p){return mul(float4(p,1),projection);}
struct Light{float3 direction;float shadowAttenuation;};
float4 TransformWorldToShadowCoord(float3 p){return float4(p,1.);}
Light GetMainLight(float4 p){
    Light sky;
    sky.direction=lamp.xyz;
    float spot=.45*sin(.78*p.x+.68*p.z)+.29*cos(.5*p.z-1.03*p.x)+.19*sin(2.47*p.x+1.56*p.z);
    sky.shadowAttenuation=smoothstep(-.68,.15,spot+.23);
    return sky;
}
#define UNITY_VERTEX_INPUT_INSTANCE_ID
#define UNITY_SETUP_INSTANCE_ID(a)
#define VINE_PROBE
#define SAMPLE_TEXTURE2D(name,samp,uv) name.Sample(samp,uv)
Texture2D<float4> _Bristles;
SamplerState sampler_Bristles;
float3 TransformObjectToWorld(float3 p){return p;}
float3 TransformObjectToWorldDir(float3 p,bool doNormalize){return doNormalize?SafeNormalize(p):p;}
float3 TransformObjectToWorldNormal(float3 p){return SafeNormalize(p);}
#ifdef CROWN_TEST_INSTANCE
    #define UNITY_INSTANCING_ENABLED
    cbuffer PairView:register(b4){float4 shift,scale;};
    float3 turn(float3 p){
        return float3(shift.w*p.x+scale.w*p.z,p.y,shift.w*p.z-scale.w*p.x);
    }
    float3 shiftToWorld(float3 p){return shift.xyz+turn(scale.xyz*p);}
    float3 tilt(float3 p){return SafeNormalize(turn(p/scale.xyz));}
    #define TransformObjectToWorld(x) shiftToWorld(x)
    #define TransformObjectToWorldNormal(n) tilt(n)
    #define UNITY_INSTANCING_BUFFER_START(b) cbuffer b##Buffer : register(b3) { struct {
    #define UNITY_DEFINE_INSTANCED_PROP(type, name) type name;
    #define UNITY_INSTANCING_BUFFER_END(b) } b[128]; };
    #define UNITY_ACCESS_INSTANCED_PROP(b, name) b[3].name
#endif
#include "Synced.hlsl"
struct Base{float4 ndc:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;};
Base flatVertex(Source a){
    Base b;
    b.p=a.xyz;b.ndc=TransformWorldToHClip(a.xyz);
    b.n=a.normal;
    return b;
}
float4 earth(Base a):SV_Target{
    float3 p=a.p;
    Light l=GetMainLight(float4(p,1));
    float stripe=.26*sin(p.z*.62+1.23*p.x)+.34*cos(.49*p.x-.94*p.z)+.17*sin(8.43*p.x+5.6*p.z);
    float3 c=lerp(float3(.043,.151,.047),float3(.139,.335,.074),.5+.5*stripe);
    float contour=1.03*sin(p.z*.347);
    float road=smoothstep(.04,.64,abs(p.x-contour));
    if(siteTag>=8||siteTag==5||siteTag==6)c=lerp(float3(.121,.098,.127),float3(.115,.195,.17),.5+.5*stripe);
    if(siteTag<3.5)c*=float3(.731,.876,1.262);
    c=lerp(float3(.157,.117,.064)*(.82+.25*stripe),c,road);
    c*=lerp(float3(.337,.44,.628),float3(1.213,1.097,.882),saturate(l.shadowAttenuation*dot(a.n,l.direction)));
    return float4(reachAir(c*shadeFoot(p),p),1.);
}