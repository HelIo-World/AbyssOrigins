#ifndef MOSS_STUDIO
#define MOSS_STUDIO
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
float4 _BrookOffset;
struct Source{
    float3 xyz:POSITION;
    float3 normal:NORMAL;
    half4 swatch:COLOR;
    float4 tex:TEXCOORD0;
    float2 ao:TEXCOORD1;
    #if defined(CREEK_TERRAIN)
    float2 cut:TEXCOORD2;
    #endif
    #if defined(WEAR_CLOTH)
    float4 groom:TEXCOORD2;
    float4 joints:TEXCOORD3;
    float4 influence:TEXCOORD4;
    float4 target:TEXCOORD5;
    #endif
};
struct Screen{
    float4 pos:SV_POSITION;
    float3 coord:TEXCOORD0;
    float3 norm:TEXCOORD1;
    // For subpixel triangles the pixel center may lie outside the face.
    // Sample authored attributes inside its MSAA coverage, especially pigment.
    centroid half4 swatch:TEXCOORD2;
    centroid float4 tex:TEXCOORD3;
    centroid float2 ao:TEXCOORD4;
    centroid float3 local:TEXCOORD5;
    #if defined(WEAR_CLOTH)
    centroid float3 strand:TEXCOORD6;
    #endif
};
float4 _LayerMix;
float _MossTime;
float _Breeze;
float4 _TravelerFoot,_TravelerRight;
#include "Drift.hlsl"
float windField(float phase,float time,float drift){
    return .089*sin(phase+time*1.638)+.057*sin(2.17*phase-time*1.13)+.021*cos(time*2.27+drift);
}
float4 _PadL,_PadR;
float padMark(float2 pt,float y,float4 foot){
    float2 offset=pt-foot.xy;
    float lift=max(0.,foot.z-y);
    float exposure=saturate(1.-lift*14.2);
    return exposure*exp2(-dot(offset*offset,float2(319.,113.))*(.63+.37*exposure));
}
float4 _WalkerA,_RightA,_PadAL,_PadAR,_WalkerB,_RightB,_PadBL,_PadBR;
float3 nearestWalker(float3 p){
    float3 d=p-_TravelerFoot.xyz;
    if(_WalkerA.w>.5){
        float3 a=p-_WalkerA.xyz,b=p-_WalkerB.xyz;
        if(dot(a,a)<dot(d,d))d=a;
        if(_WalkerB.w>.5&&dot(b,b)<dot(d,d))d=b;
    }
    return d;
}
float soleShade(float3 p,float3 origin,float2 axis,float4 lFoot,float4 rFoot){
    float3 d=p-origin;
    if(dot(d,d)>.954)return 1.;
    float u=dot(d.xz,axis);
    float v=dot(d.xz,float2(-axis.y,axis.x));
    float stamp=max(padMark(float2(u,v),d.y,lFoot),padMark(float2(u,v),d.y,rFoot));
    float ambient=exp2(-dot(d.xz,d.xz)*14.4);
    float broad=exp2(-dot(d.xz+.125*float2(1.,-.21),d.xz+.125*float2(1.,-.21))*7.2);
    float h=saturate(abs(d.y)*5.1);
    return 1.-(stamp*.436+ambient*.284+broad*.166)*(1.-h*h);
}
float shadeFoot(float3 p){
    if(_TravelerFoot.w<.5)return 1.;
    float shadow=soleShade(p,_TravelerFoot.xyz,_TravelerRight.xz,_PadL,_PadR);
    if(_WalkerA.w>.5){
        shadow=min(shadow,soleShade(p,_WalkerA.xyz,_RightA.xz,_PadAL,_PadAR));
        if(_WalkerB.w>.5)shadow=min(shadow,soleShade(p,_WalkerB.xyz,_RightB.xz,_PadBL,_PadBR));
    }
    return shadow;
}
// The reflection pass uses the same world positions, light coordinates and
// animation as the camera. Only the clip-space position is mirrored.
float _ReverseBrook;
float4 _Pond;
float4 _CupSheet;
float brookPlane(float3 p){return _ReverseBrook>1.5?p.y-_CupSheet.x:p.y-.00713*p.z;}
float3 brookAxis(){return _ReverseBrook>1.5?float3(0.,1.,0.):float3(0.,.999949,-.00712964);}
float3 gladeView(float3 p){
    if(_ReverseBrook<.5)return GetWorldSpaceNormalizeViewDir(p);
    float3 eye=GetCameraPositionWS();
    return SafeNormalize(eye-2.*brookPlane(eye)*brookAxis()-p);
}
float4 meadowClip(float3 p){
    float3 reflected=p-2.*brookPlane(p)*brookAxis();
    return TransformWorldToHClip(lerp(p,reflected,saturate(_ReverseBrook)));
}
void waterLimit(float3 p){
    if(_ReverseBrook>.5)clip(brookPlane(p)+.013);
}
float _Gallery;
float _Gloss;
float _Beauty;
float _Pen;
#include "Pose.hlsl"
float3 worldPos(Source a){
    float3 p=TransformObjectToWorld(a.xyz);
    #if defined(CREEK_TERRAIN)
    // Fit only the live terrace. The original glade keeps its own backdrop.
    if(_BrookOffset.w>.5){
        if(a.cut.y>.5)return float3(_BrookOffset.x,-14.,0.);
        p.y+=a.cut.x;
    }
    #endif
    #if defined(WEAR_CLOTH)
    if(_Breeze>0&&_Posed<.5){
        int id=(int)round(a.tex.z);
        float3 q=a.xyz;
        float pendulum=smoothstep(.024,.51,.77-q.y)*smoothstep(.074,.157,abs(q.x));
        bool silk=(id==8||id==12||id==10)&&q.z<-.06;
        float fleece=(id==9)?smoothstep(.46,.69,.92-q.y):0.;
        float h=silk?pendulum:fleece*.366;
        float3 anchor=_TravelerFoot.xyz+_TravelerRight.xyz*(.167*sign(q.x));
        float phase=wavePhase(anchor,_MossTime);
        float gust=windField(phase,_MossTime,sign(q.x)*1.655);
        float flutter=.072*sin(2.47*_MossTime-q.y*7.+phase);
        if(id==9)gust+=.017*sin(q.x*43.+.91*_MossTime);
        p+=_Breeze*h*(gust+.238*flutter)*float3(.082,-.006,.046);
    }
    #endif
    return p;
}
Screen skin(Source a){
    Screen o;
    float3 unposed=a.xyz;
    #if defined(WEAR_CLOTH)
    poseVertex(a);
    #endif
    o.coord=worldPos(a);o.pos=meadowClip(o.coord);
    o.norm=TransformObjectToWorldNormal(a.normal);
    o.swatch=half4(SRGBToLinear(a.swatch.rgb),1);
    #if defined(WEAR_CLOTH)
    o.strand=TransformObjectToWorldDir(a.groom.xyz,false);
    #endif
    o.tex=a.tex;o.ao=a.ao;o.local=unposed;
    return o;
}
half4 flatNormal(Screen i):SV_Target{
    #if defined(WEAR_CLOTH)
    recallWave(i.coord);
    #endif
    float3 N=SafeNormalize(i.norm);
    return half4(N,0);
}
half onlyDepth(Screen i):SV_Target{
    #if defined(WEAR_CLOTH)
    recallWave(i.coord);
    #endif
    return i.pos.z;
}
float3 _LightDirection;
float4 forShadow(Source a):SV_POSITION{
    #if defined(WEAR_CLOTH)
    poseVertex(a);
    #endif
    float3 n=TransformObjectToWorldNormal(a.normal);
    float3 p=ApplyShadowBias(worldPos(a),n,_LightDirection);
    return ApplyShadowClamping(TransformWorldToHClip(p));
}
half4 nullColor():SV_Target{return 0;}
#endif