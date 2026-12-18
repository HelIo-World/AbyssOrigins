#ifndef MOSS_INSTANCE_PAIR
#define MOSS_INSTANCE_PAIR
#include "DetailCoverage.hlsl"
UNITY_INSTANCING_BUFFER_START(DetailPacket)
    UNITY_DEFINE_INSTANCED_PROP(float, _DetailPair)
UNITY_INSTANCING_BUFFER_END(DetailPacket)
float meshCoverage(){
    #if defined(LOD_FADE_CROSSFADE)
        return unity_LODFade.x;
    #else
        return UNITY_ACCESS_INSTANCED_PROP(DetailPacket,_DetailPair);
    #endif
}
// Use light-space pixels. Turning the camera must not drag a dissolve
// through the shadow under a stationary tree.
struct DetailCaster {
    float4 pos:SV_POSITION;
    nointerpolation float pair:TEXCOORD0;
};
DetailCaster castDetail(float4 pos,float pair){
    DetailCaster o;o.pos=pos;o.pair=pair;return o;
}
half4 detailShadow(DetailCaster i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.pair,i.pos.xy);
    return 0;
}
half detailDepth(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    return i.pos.z;
}
half4 detailNormal(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    return half4(SafeNormalize(i.norm),0.);
}
#endif
