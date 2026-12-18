#ifndef MOSS_FROND_RIB
#define MOSS_FROND_RIB
// Both the small grove instances and the large solitary fern use these
// raised vascular bundles. Dampen the fibres below a pixel.
float3 flutedStem(float2 uv,float3 albedo){
    float a=uv.x*6.283185+.047*sin(6.781*uv.y);
    float e=1.-smoothstep(.009,.078,fwidth(uv.x));
    float keel=pow(saturate(.5+.5*cos(5.*a+.119*sin(7.429*uv.y))),5.);
    float peel=smoothstep(.37,.962,.5+.5*sin(23.*a+1.13*uv.y+.36*sin(4.*a+7.4*uv.y)));
    float freckles=smoothstep(.78,.94,.57*cos(12.*a+38.*uv.y)+.43*sin(23.*a-94.*uv.y));
    float fine=1.-smoothstep(.003,.028,length(fwidth(uv)));
    return albedo*(.93+.193*e*keel+fine*(.117*peel-.099*freckles))+
        float3(.013,.016,.001)*e*keel;
}
#endif