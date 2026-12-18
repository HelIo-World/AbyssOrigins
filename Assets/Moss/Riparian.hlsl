#ifndef MOSS_RIPARIAN
#define MOSS_RIPARIAN
Texture2D<float4> _Current;
SamplerState sampler_Current;
float chartMargin(float2 p){
    return 18.-max(abs(p.x),abs(p.y-7.));
}
float4 currentAt(float2 p,float level){
    float2 uv=(p+float2(18.,11.))/36.;
    if(any(abs(uv-.5)>.499))return float4(.5,.5,.0,.0);
    float4 sheet=_Current.SampleLevel(sampler_moss_linear_clamp,uv,level);
    return float4((sheet.xy-.5)*2.044,(sheet.z-.121)*.72,(sheet.w-.416)*1.259);
}
float3 drenched(float3 c,float3 p,float3 N,float3 V,float3 L,float shadow){
    p=brookLocal(p);
    if(p.y>1.14||chartMargin(p.xz)<.08)return c;
    float4 river=currentAt(p.xz,.39);
    // The chart stores distance to the visible shore. No wet rim on high ridges.
    float distance=smoothstep(-.46,.054,river.w);
    float e=brookPlane(p);
    float tide=.031+.073*tap(p.xz*.37,1.08).g;
    float wet=(1.-smoothstep(tide,tide+.168,e))*distance*smoothstep(.08,1.22,chartMargin(p.xz));
    float glimmer=pow(saturate(dot(N,SafeNormalize(V+L))),21.);
    float edge=pow(1.-saturate(dot(N,V)),3.);
    float3 result=c*float3(.546,.774,.914);
    result+=float3(.036,.082,.075)*(.131+.66*edge+glimmer*(1.+shadow));
    return lerp(c,result,wet);
}
#endif
