#ifndef MOSS_DAY_CYCLE
#define MOSS_DAY_CYCLE
// Night, sunset, morning haze, grazing daylight. All zeros is the
// authored midday lighting, also used for neutral study renders.
float4 _DayCycle;
float4 _ShaftDrift;
float3 sunColour(){
    float3 k=1.+float3(.19,-.06,-.285)*_DayCycle.w;
    k=lerp(k,float3(2.24,.804,.283),_DayCycle.y);
    k=lerp(k,float3(1.48,1.06,.819),_DayCycle.z);
    return lerp(k,float3(.043,.086,.257),_DayCycle.x);
}
float3 mistColour(float3 rgb){
    float lum=dot(rgb,float3(.22,.62,.16));
    float3 soft=rgb*float3(1.06,.92,.93)+lum*float3(.30,.09,.13);
    float3 evening=rgb*float3(.46,.29,.54)+lum*float3(.727,.199,.245);
    float3 lunar=rgb*float3(.031,.074,.193)+lum*float3(.01,.024,.073);
    float3 day=lerp(rgb,rgb*float3(1.155,.921,.832),_DayCycle.w);
    day=lerp(day,evening,_DayCycle.y);
    day=lerp(day,soft,_DayCycle.z);
    return lerp(day,lunar,_DayCycle.x);
}
float3 groundColour(float3 c,float exposure){
    float key=saturate(exposure);
    float lum=dot(c,float3(.23,.63,.14));
    float3 dusk=c*lerp(float3(.52,.29,.537),float3(1.76,.658,.256),key);
    dusk+=lum*lerp(float3(.172,.028,.074),float3(.327,.034,.018),key);
    float3 day=c*(1.+_DayCycle.w*lerp(float3(-.05,-.113,-.02),float3(.213,-.048,-.276),key));
    day=lerp(day,dusk,_DayCycle.y);
    day=lerp(day,c*lerp(float3(.67,.82,1.05),float3(1.21,1.05,.91),key),_DayCycle.z);
    // Raise cool bounce on green moss without turning light leaves white.
    float3 moon=c*float3(.061,.121,.298)+lum*float3(.024,.027,.093);
    float3 cold=lerp(moon,moon*float3(.83,1.21,1.29),_DayCycle.z);
    return lerp(day,cold*(.74+.39*key),_DayCycle.x);
}
// Irregular groups of luminous flowers. Sample the same world footprint
// for the petals and soft scattered glow above the shallow ground.
float moonPatch(float3 p){
    float knot=sin(dot(p.xz,float2(.88,-.59))+.87*sin(p.z*1.71))
                 +sin(dot(p.xz,float2(.57,1.22))+.51*p.y);
    return smoothstep(.29,1.58,knot);
}
float3 lunarBloom(float3 p,float3 tint,float centre){
    float glow=moonPatch(p);
    float3 star=lerp(float3(.056,.355,.607),float3(.26,1.08,.789),centre);
    float3 energy=star*lerp(.56,1.,tint)*(.13+.87*glow);
    return _DayCycle.x*_DayCycle.x*glow*energy;
}
#endif
