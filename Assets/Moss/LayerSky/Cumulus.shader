Shader "Moss/LayerSky/Cumulus" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-137" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
struct View {
    float4 pos:SV_POSITION;
    float3 p:TEXCOORD0;
};
View shape(float3 local:POSITION) {
    View o;
    o.pos=TransformObjectToHClip(local);
    o.p=local;
    return o;
}
// The two limestone fans only trap the outside of the plume. The central
// cable rises faster, folds over and tears off into slow damp balloons.
float4 droplet(float3 p,float t,float mip,float sun){
    float y=p.y;
    float phase=.162*y-.468*t;
    float bend=.119*y+.127*t;
    float2 axis=float2(2.47*sin(bend)+1.14*cos(phase),2.12*cos(.084*y+.16*t));
    float2 off=p.xz-axis;
    float width=length(off*float2(.86,1.13));
    float foot=1.-smoothstep(-17.,-2.,y);
    float cap=smoothstep(8.,22.,y);
    float carriage=1.64*sin(.948*phase+1.7)+1.27*cos(1.53*phase);
    float belt=exp2(-.033*(y-12.)*(y-12.));
    float neck=exp2(-.0193*y*y);
    float coil=sin(.367*y-.833*t+.134*off.x+.063*off.y);
    float radius=5.57+foot*3.04+cap*1.97+carriage+2.61*belt-1.47*neck+.76*coil;
    float2 twist=float2(-off.y,off.x)*(.18*cos(phase)+.1*sin(bend));
    float3 q=float3(off.x+twist.x,y,off.y+twist.y);
    float3 lookup=q*float3(.0204,.0162,.0204);
    lookup+=float3(.0011,-.0482,.0033)*t;
    float4 body=fluidAt(lookup,mip);
    float3 micro=q*float3(.0453,.0361,.0453)+.051*(body.bra-.5);
    float4 lobe=fluidAt(micro+float3(-.0073,-.119,-.0021)*t,mip+.144);
    float cut=width-radius+(body.b-.5)*2.71+(body.r-.5)*5.41+(lobe.r-.5)*2.96;
    float cover=1.-smoothstep(-.984,1.412,cut);
    float leaks=1.-smoothstep(-1.21,2.593,cut);
    float shape=(.51+.61*body.r)*cover+.326*lobe.r*leaks;
    // The filaments remain attached to the ledges as the central jet pulls
    // away. Condensate drifts onto the two low overhangs before breaking up.
    float drift=.811*sin(.226*off.x+.496*t)+1.24*(lobe.b-.5);
    float waists=min(abs(y+2.47-.132*off.x+drift),abs(y-3.14+.32*off.x+drift));
    float bridge=(1.-smoothstep(.26,2.42,waists))*(1.-smoothstep(2.,7.,abs(off.y)));
    float glisten=smoothstep(.386,.717,body.r*.483+lobe.b*.517);
    float traction=bridge*(.186+.93*glisten);
    float thin=smoothstep(.36,.773,body.b*.63+lobe.r*.37);
    float comb=1.-smoothstep(.124,.62,abs(waists-.537));
    float skein=thin*comb*saturate(1.-.091*abs(off.y));
    float strands=1.-smoothstep(.18,1.81,abs(cut-2.17-.616*body.b));
    float fog=smoothstep(.367,.829,lobe.a*.36+body.b*.64)*smoothstep(3.7,6.1,width)*(1.-smoothstep(6.,16.,width));
    float ext=smoothstep(-27.8,-19.,y)*(1.-smoothstep(20.53,37.27,y+.037*width*width));
    ext*=1.-smoothstep(12.,18.,abs(p.z));
    ext*=1.-smoothstep(16.,23.,abs(p.x));
    float d=ext*(.434*shape+.12*traction+.213*skein+.076*strands*glisten+.009*fog);
    float luma=smoothstep(.127,.976,.797*body.g+.291*lobe.g+.091*cap-.12*foot+.066*coil);
    float cool=.37*smoothstep(-2.21,1.42,-cut)+.161*neck;
    float rim=1.-smoothstep(.416,1.475,abs(cut));
    float edge=saturate((.216+sun*.58)*rim+.227*strands+.216*smoothstep(.617,.819,body.r));
    float3 shadow=lerp(float3(.067,.063,.174),float3(.097,.218,.334),body.b);
    float3 milk=lerp(float3(.391,.723,.828),float3(1.141,.962,.824),saturate(.461*sun+.611*cap));
    float3 light=lerp(shadow,milk,luma*(1.-.586*cool));
    light+=float3(.247,.331,.304)*edge+float3(.272,.337,.321)*skein;
    float glaze=(.46*traction+.392*strands)*glisten;
    light+=float3(.195,.394,.438)*glaze;
    return float4(light,d);
}
half4 paint(View i):SV_Target{
    float exposure=_SkyState.y;
    float2 screen=GetNormalizedScreenSpaceUV(i.pos);
    float depth=SampleSceneDepth(screen);
    float3 eye=TransformWorldToObject(GetCameraPositionWS());
    float3 ray=SafeNormalize(i.p-eye);
    float3 back=float3(23.9,33.33,18.4);
    float3 centre=float3(0.,5.,0.);
    float3 inv=rcp(max(abs(ray),.00001))*(step(0.,ray)*2.-1.);
    float3 mn=(centre-back-eye)*inv;
    float3 mx=(centre+back-eye)*inv;
    float3 a=min(mn,mx);
    float3 b=max(mn,mx);
    float start=max(max(a.x,a.y),max(0.,a.z));
    float end=min(min(b.x,b.y),b.z);
    // Truncate the last luminous section at opaque rock, rather than
    // blending a flat particle card across the lip and its smaller cuts.
    float solid=LinearEyeDepth(depth,_ZBufferParams);
    float3 view=TransformObjectToWorldDir(ray);
    float viewZ=dot(view,-UNITY_MATRIX_V[2].xyz);
    end=min(end,solid/max(.0001,viewZ));
    float fade=exposure*(1.-smoothstep(172.,276.,length(eye)));
    if(end<=start||fade<.0001)return 0.;
    float3 radiance=0.;
    float transmission=1.;
    float span=max(.733,(end-start)/40.);
    float mip=.284+.983*smoothstep(76.,212.,start);
    float sun=pow(saturate(.537+.463*dot(view,layerSunDir(GetCameraPositionWS().y))),4.);
    float t=_SkyState.x;
    [loop]for(int k=0;k<40;k++){
        float at=start+span*k;
        if(at>=end||transmission<.016)break;
        float interval=min(end-at,span);
        float3 q=eye+(at+.5*interval)*ray;
        float4 cloud=droplet(q,t,mip,sun);
        float attenuation=exp2(-interval*cloud.w);
        radiance+=cloud.xyz*(1.-attenuation)*transmission;
        transmission*=attenuation;
    }
    float aOut=max(.0,1.-transmission);
    float3 pigment=radiance/max(.0001,aOut);
    float3 proxy=TransformObjectToWorld(eye+ray*lerp(start,end,.426));
    pigment=skyLocal(pigment,proxy,.92);
    return half4(pigment*(aOut*fade),aOut*fade);
}
 ENDHLSL
 Pass {
    Name "Condensate veil"
    Tags {"LightMode"="UniversalForward"}
    Cull Front ZTest Always ZWrite Off Blend One OneMinusSrcAlpha ColorMask RGB
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment paint
    ENDHLSL
 }

}
}
