Shader "Moss/LayerSky/Spindrift" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+7" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"

float4 _SkyPlumes[16];
float _SkyWeights[16];
float _SkyPlumeCount;
// A small vortex around each cup impact. Below the rim it expels moisture,
// then folds petals into the rising spray. No forces are applied to actors.
float3 entrain(float3 p,float t){
    float3 offset=0.;
    [loop]for(int k=0;k<(int)_SkyPlumeCount;k++){
        float4 hit=_SkyPlumes[k];
        float r=clamp(.818*hit.w,.531,2.431);
        float3 d=(p-hit.xyz)/r;
        if(dot(d,d)>28.)continue;
        float height=d.y-.681;
        float radial=dot(d.xz,d.xz);
        float spread=exp2(-.301*radial-.414*height*height)*smoothstep(-.933,.263,d.y);
        float ring=saturate(.814*radial);
        float phase=.117*hit.x+.347*hit.z-.125*hit.y+1.412*t-.81*height;
        float spin=.536*sin(.912*phase);
        float2 outward=d.xz*(.361-.224*height)+float2(-d.z,d.x)*spin;
        float rise=ring*(.687+.216*cos(phase))-.154*exp2(-3.*radial);
        offset+=float3(outward.x,rise,outward.y)*(spread*r*_SkyWeights[k]);
    }
    return offset*rsqrt(1.+.25*dot(offset,offset));
}
struct View{
    float4 pos:SV_POSITION;
    float4 uv:TEXCOORD0;
    half3 fade:TEXCOORD1;
};
View shape(float3 home:POSITION,float4 q:TEXCOORD0) {
    View o;
    int kind=(int)floor(q.w);
    float s=frac(q.w);
    bool glow=kind==1,petal=kind==2,frost=kind==3;
    float3 eye=GetCameraPositionWS();
    float t=_SkyState.x;
    float4 c=layerClimate(eye.y);
    float3 box=glow?float3(31.,12.,31.):petal?float3(21.,12.,21.):frost?float3(24.,16.,24.):float3(43.,23.,43.);
    float beat=(s*31.717+t*(.63+.19*s));
    float3 lift=float3(sin(beat),cos(beat*.837),sin(beat*.793+s*2.13));
    float current=(.247+.09*sin(.17*t))*(1.04-.213*c.y);
    float3 stream=float3(.291+.13*s,-.142-.314*s,-.113-.124*s);
    if(glow)stream=float3(.093,.037,-.13);
    if(petal)stream.y=-.61-.281*s;
    if(frost)stream+=float3(.313,-.761,.24);
    float3 breeze=t*stream+lift*(glow?.66:.289);
    breeze.x+=sin(t*.267+home.y*3.18)*current;
    float3 local=(frac(home+(breeze-eye)/box)-.5)*box;
    float edge=max(max(abs(local.x)/box.x,abs(local.y)/box.y),abs(local.z)/box.z);
    float3 gust=passingGust(eye+local,t);
    float3 wake=entrain(eye+local,t);
    local+=gust*(petal?.839:.413)+wake*(glow?.327:.973);
    float light=streakLight(eye+local,layerSunDir(eye.y),t,1.5,.476);
    float d=length(local);
    float alive=smoothstep(.621,2.14,d)*(1.-smoothstep(.37,.496,edge));
    float radius=q.z;
    float twinkle=.294+.706*smoothstep(-.67,.91,sin(beat*2.34)+.211*sin(beat*3.05));
    float alpha=(1.-.68*c.z)*(.519+.323*twinkle);
    if(glow){
        alpha*=twinkle*_SkyState.z*(.964-.474*light);
        radius*=1.+.41*_DayCycle.x;
    }
    if(petal)alpha=_SkyState.w;
    if(frost)alpha=(.154+.271*twinkle)*c.z;
    float3 right=UNITY_MATRIX_V[0].xyz;
    float3 up=UNITY_MATRIX_V[1].xyz;
    float angle=beat*(petal?2.33:.71)+gust.z+.716*wake.y;
    float b=cos(angle),a=sin(angle);
    float twist=cos(t*(1.27+.31*s)+s*11.);
    float2 xy=q.xy;
    if(petal)xy.x*=.224+.716*abs(twist);
    if(frost)xy.y*=1.29;
    xy=mul(float2x2(b,-a,a,b),xy);
    float3 p=eye+local+radius*(right*xy.x+up*xy.y);
    o.uv=q;
    o.pos=TransformWorldToHClip(p);
    o.fade=half3(alpha*alive*_SkyState.y,twist,light);
    if(o.fade.x<.001)o.pos=float4(0.,0.,0.,1.);
    return o;
}
half4 paint(View i):SV_Target{
    float2 q=i.uv.xy;
    float r=dot(q,q);
    float alpha=i.fade.x;
    float3 rgb;
    if(i.uv.w<1.) {
        float core=1.-smoothstep(.13,.47,r);
        float haze=saturate(1.-r);
        rgb=float3(.967,1.097,1.018);
        alpha*=.668*core+.19*haze*haze;
    }else if(i.uv.w<2.){
        float centre=1.-smoothstep(.005,.033,r);
        float halo=saturate(1.-r);
        rgb=lerp(float3(.932,.872,.273),float3(2.45,2.271,1.26),centre);
        alpha*=(.78*centre+.217*halo*halo*halo)*(1.+.56*_DayCycle.x);
        rgb=lerp(rgb,float3(.37,1.68,1.38),.65*_DayCycle.x);
    }else if(i.uv.w<3.){
        // Fluted rose-white tear. The distal end has a shallow cleft.
        float v=q.y;
        float u=q.x+.159*v*v*i.fade.y;
        float wide=.593+.164*v+.14*sin(v*2.341);
        float dist=u*u/(wide*wide)+v*v+.21*exp2(-78.*u*u)*smoothstep(.39,.852,v);
        float aa=clamp(.614*fwidth(dist),.047,.416);
        alpha*=1.-smoothstep(.869-aa,.869+aa,dist);
        float fillet=smoothstep(.025,.361,abs(u-.061*v));
        float curved=.84+.164*fillet+.111*i.fade.y;
        rgb=lerp(float3(.849,.66,.809),float3(1.314,1.181,1.233),smoothstep(-.73,.917,v))*curved;
    }else{
        alpha*=1.-smoothstep(.091,.83,r);
        rgb=float3(.849,.987,1.114);
    }
    if(i.uv.w<1.||i.uv.w>=2.){
        float3 shade=float3(.54,.763,.86);
        float3 clear=float3(1.16,1.109,1.023);
        rgb*=lerp(shade,clear,i.fade.z);
        rgb=groundColour(rgb,i.fade.z);
        if(i.uv.w<1.)alpha*=.52+.59*i.fade.z;
    }
    return half4(rgb*alpha,alpha);
}
 ENDHLSL
 Pass {
    Name "Gold fireflies and white petals"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off Blend One OneMinusSrcAlpha ColorMask RGB
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment paint
    ENDHLSL
 }

}
}
