// Compile the independent face layer with the same shader model as URP.
struct Screen{float4 tex:TEXCOORD0;float3 local:TEXCOORD1;float2 ao:TEXCOORD2;float4 swatch:TEXCOORD3;};
float _Gloss;
float3 headDirection(float3 x){return x;}
float3 SafeNormalize(float3 x){return x*rsqrt(max(dot(x,x),1.e-9));}
float inside(float a,float b){return 1.-smoothstep(b-.1,b+.1,a);}
float3 enamel(float3 a){return a/255.;}
#include "../../Assets/Moss/Riko/RikoFace.hlsl"
float4 verify(Screen i):SV_Target{
    float3 N=float3(.321,.673,.494);
    float3 L=float3(.31,.846,.317);
    float3 V=float3(-.167,.123,.98);
    float3 c=rikoEye(i,L,V)+rikoLight(i,N,L,.88);
    return float4(rikoSilk(i,N,L,V,.88,c),1.);
}