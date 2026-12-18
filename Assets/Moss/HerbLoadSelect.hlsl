struct Sprig{
    float4 root;
    float4 axis;
    float4 pigment;
};
StructuredBuffer<Sprig> _AllSeeds;
AppendStructuredBuffer<uint> _Short;
AppendStructuredBuffer<uint> _Middle;
AppendStructuredBuffer<uint> _Far;
#ifdef HERB_SPLIT
AppendStructuredBuffer<uint> _ReflectedShort;
AppendStructuredBuffer<uint> _ReflectedMiddle;
AppendStructuredBuffer<uint> _ReflectedFar;
#ifdef HERB_OPAQUE_LIST
float4 _ProbeFoot;
#define WRITE_SEED(mainList,mirrorList,value) { uint ixWrite=(value); if(allowSolid&&ixWrite<0x1000000u)mainList.Append(ixWrite); else mirrorList.Append(ixWrite); }
#else
#define WRITE_SEED(mainList,mirrorList,value) { if(inFrame)mainList.Append(value); if(inMirror)mirrorList.Append(value); }
#endif
#else
#define WRITE_SEED(mainList,mirrorList,value) { mainList.Append(value); }
#endif
int _Count;
float4 _Frustum[6],_Eye,_Distance;
float _Moving,_PoolActive,_Spread,_Clock;
#include "Drift.hlsl"
// A tagged pair represents one plant during the hand-off. Both levels
// carry the same blend factor and use complementary MSAA samples.
uint pairTag(float d,float stop){
    float t=saturate(.5+(d/stop-1.)/_Spread);
    return (1u+(uint)round(126.*t))<<24;
}
[numthreads(64,1,1)] void Select(uint3 id:SV_DispatchThreadID){
    if(id.x>=(uint)_Count)return;
    Sprig plant=_AllSeeds[id.x];
    float3 p=plant.root.xyz;
    if(_Moving>.5){
        float phase=wavePhase(p,_Clock);
        p=fallingPetal(p,phase,plant.axis.w,_Clock,plant.pigment.w);
    }
    float dist=distance(p,_Eye.xyz)/_Eye.w;
    float r=plant.root.w*_Distance.w+.056;
    float3 q=p-2.*(p.y-.00713*p.z)*float3(0.,.999949,-.00712964);
    bool inFrame=true;
    bool inMirror=_PoolActive>.5&&p.y+.32>-r;
    [unroll]for(int i=0;i<6;i++){
        inFrame=inFrame&&(dot(_Frustum[i],float4(p,1))>=-r);
        inMirror=inMirror&&(dot(_Frustum[i],float4(q,1))>=-r);
    }
    if(!inFrame&&!inMirror)return;
    float roll=frac(plant.axis.w*.15915494);
    dist*=.895+.21*roll;
    float3 start=_Distance.xyz*(1.-.5*_Spread);
    float3 end=_Distance.xyz*(1.+.5*_Spread);
    if(dist>=end.z)return;
#ifdef HERB_OCCLUDE
    if(inFrame&&hiddenByLand(p-_Eye.xyz,r))inFrame=false;
    if(!inFrame&&!inMirror)return;
#endif
#ifdef HERB_OPAQUE_LIST
    // Only fully covered, untagged plants qualify for the fast main-view
    // pass. Keep every potentially masked primitive in the original path.
    bool allowSolid=true;
    if(_ProbeFoot.w>.5){
        float3 axis=_ProbeFoot.xyz+float3(0,.625,0)-_Eye.xyz;
        float3 ray=p-_Eye.xyz;
        float extent=length(axis);
        float q=dot(ray,axis)/max(.001,dot(axis,axis));
        // Inflation covers bending and the projection of MSAA edge samples.
        float bound=1.55*r+.22;
        float d=bound/max(.001,extent);
        float side=length(ray-q*axis)-bound;
        bool outside=length(ray)>bound+.49&&side>.86*max(.142,abs(q)+d);
        allowSolid=extent>.04&&(q-d>1.012||outside);
    }
#endif
    if(dist<start.x)
        WRITE_SEED(_Short,_ReflectedShort,id.x)
    else if(dist<end.x){
        uint ix=id.x|pairTag(dist,_Distance.x);
        WRITE_SEED(_Short,_ReflectedShort,ix)
        WRITE_SEED(_Middle,_ReflectedMiddle,ix|0x80000000u)
    }else if(dist<start.y)
        WRITE_SEED(_Middle,_ReflectedMiddle,id.x)
    else if(dist<end.y){
        uint ix=id.x|pairTag(dist,_Distance.y);
        WRITE_SEED(_Middle,_ReflectedMiddle,ix)
        WRITE_SEED(_Far,_ReflectedFar,ix|0x80000000u)
    }else if(dist<start.z)
        WRITE_SEED(_Far,_ReflectedFar,id.x)
    else WRITE_SEED(_Far,_ReflectedFar,id.x|pairTag(dist,_Distance.z))
}
