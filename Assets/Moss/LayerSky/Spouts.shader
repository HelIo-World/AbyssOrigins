Shader "Moss/LayerSky/Spouts" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-103" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 #include "Pulse.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
struct View {
    float4 pos:SV_POSITION;
    centroid float2 corner:TEXCOORD0;
    centroid float4 life:TEXCOORD1;
    float3 world:TEXCOORD2;
    nointerpolation float2 stroke:TEXCOORD3;
};
View shape(float3 origin:POSITION,float4 atlas:TEXCOORD0,float2 nozzle:TEXCOORD1){
    float t=_SkyState.x;
    float2 corner=atlas.xy;
    float r=atlas.z;
    float key=atlas.w;
    float vent=nozzle.y;
    int kind=(int)round(nozzle.x);
    float angle=key*367.178+vent*146.;
    float2 rad=float2(sin(angle),cos(angle));
    float b=frac(key*183.671+.321);
    float c=frac(key*32.421+.87);
    float alpha=1.;
    float pulse=1.;
    float3 q=origin;
    float2 scale=0.;
    float u=0.;
    float twist=0.;
    if(kind==1){
        // A pressure wave travels up already moving parcels. Each retains the
        // launch energy it had at its own birth, not the current nozzle value.
        float duration=2.713+.946*b;
        u=frac(t/duration+key*57.419);
        pulse=brinePulse(t-u*duration,vent);
        float mass=.17+.83*pulse;
        float plume=u*(1.64-.64*u);
        float height=plume*(7.93+2.41*c)*mass*r;
        q.y+=height;
        float spread=r*(.076+.127*b+.637*u+1.366*pow(u,2.7));
        q.xz+=rad*spread;
        float turn=.76*height-.87*t+vent*9.41;
        q.xz+=float2(.146*height-.662+.516*sin(turn),.42*cos(turn*.79))*(1.-exp2(-.67*height));
        float radius=(.18+.219*c+u*(.37+.634*b))*r;
        scale=radius*float2(1.,1.551-.551*u);
        alpha=.431*(.482+.518*pulse);
        twist=.36*rad.x+.136*sin(turn);
    }else if(kind==2||kind==5){
        float duration=.62+.871*b;
        u=frac(t/duration+key*82.);
        pulse=kind==2?brinePulse(t-u*duration,vent):1.;
        float scatter=kind==2?.681:1.08;
        float y=(kind==2?.593+4.03*pulse:.217+1.12*c);
        q.y+=r*y*(.426+.563*b)*4.*u*(1.-u);
        q.xz+=rad*(.26+scatter*(1.37+.816*c)*u)*r;
        float width=r*(.0078+.029*c*c);
        scale=width*float2(1.,1.116+5.74*abs(1.-2.*u));
        alpha=.32+.568*b;
        if(kind==2)alpha*=.278+.722*pulse;
        twist=rad.x*scatter*.437*clamp(28.*(.5-u),-1.,1.);
    }else if(kind==3||kind==6){
        u=frac(t*(.147+.211*b)+key*17.1);
        q.xz+=rad*r*float2(.896,.531)*(.19+.821*c);
        q.y+=(.062+.46*u*u+.092*c)*r;
        q.xz+=float2(.391,-.21)*r*u;
        scale=r*float2(.473,.331)*(.412+u*1.11);
        alpha=.176;
        twist=rad.x*.271;
    }else if(kind==4){
        u=frac(t*(.449+.237*b)+key*37.4);
        q.y+=(.064+.381*u+.82*u*u)*r;
        q.xz+=rad*r*(.209+.581*c+.438*u);
        q.z-=r*(.117+.641*u);
        scale=r*(.181+.529*u)*float2(1.,1.189);
        alpha=.391;
        twist=rad.x*.312+.71*u;
    }else{
        u=frac(t*(.362+.047*b)+key*71.163);
        float progress=u*(1.26-.26*u);
        float spread=.996-.296*smoothstep(.0,.318,u)+.122*u+.197*smoothstep(.77,1.,u);
        q.xz=lerp(origin.xz,float2(-1.047,-3.497),progress);
        q.y=lerp(origin.y,-.73,u*u);
        q.x+=r*(2.*c-1.)*spread*1.193;
        q.z+=r*(.67*(c-.5)*(c-.5)-.076-.061*u-.163*b);
        scale=float2(.041+.093*b,.317+(.532+2.216*b)*u);
        twist=.023+.019*rad.x;
        alpha=.542+.219*b;
    }
    alpha*=smoothstep(.001,.097,u)*(1.-smoothstep(.681,.998,u));
    float2 corner2=scale*corner;
    float2 axes=cos(twist)*corner2+sin(twist)*float2(-corner2.y,corner2.x);
    float3 world=TransformObjectToWorld(q);
    float entrainment=kind==1||kind==3||kind==4||kind==6?1.93:.186;
    world+=passingGust(world,t)*entrainment*u*u;
    world+=UNITY_MATRIX_V[0].xyz*axes.x+UNITY_MATRIX_V[1].xyz*axes.y;
    View o;
    o.pos=TransformWorldToHClip(world);
    o.corner=corner;
    o.world=world;
    o.life=float4(u,key,alpha,pulse);
    o.stroke=float2(nozzle.x,scale.x);
    return o;
}
half4 paint(View i):SV_Target{
    float u=i.life.x;
    float key=i.life.y;
    float2 q=i.corner;
    float a=saturate(1.-dot(q,q));
    int kind=(int)round(i.stroke.x);
    float4 scroll=silkAt(q*float2(.173,.257)+float2(key*4.7,-key*3.1-.133*u));
    float4 gain=silkAt(q*float2(.253,.391)+float2(key,-u*.273)+.062*scroll.ba);
    float opacity=i.life.z;
    float3 rgb=0.;
    if(kind==2||kind==5||kind==7){
        float shine=saturate(.66+.41*q.y+.17*q.x+.186*scroll.b);
        rgb=lerp(float3(.417,.596,.489),float3(1.03,1.14,.872),shine);
        float needle=smoothstep(.17,.716,scroll.y*.42+gain.y*.58);
        opacity*=kind==7?a*a*(.336+.873*needle):smoothstep(.0,.774,a);
    }else{
        float4 shadow=fluidAt(float3(q*.398+key*4.317,key*.49+.219*u),.497);
        float swells=.31*scroll.x+.287*gain.a+.403*shadow.r;
        float cotton=smoothstep(.154,.767,swells*.663+.546*a);
        float crown=smoothstep(.361,.962,.553*shadow.g+.262*scroll.a+.186*(1.+q.y));
        float acid=kind>=4?.94:.057;
        float3 sulphur=lerp(float3(.921,.651,.317),float3(.693,.812,.326),acid);
        float3 pearl=lerp(float3(.676,.817,.853),float3(.691,.879,.622),acid);
        float3 shade=lerp(float3(.191,.343,.393),float3(.177,.352,.229),acid);
        rgb=lerp(shade,pearl,.356+.579*crown);
        rgb=lerp(rgb,sulphur,(1.-u)*(.217+.291*i.life.w));
        rgb+=float3(.173,.181,.135)*smoothstep(.483,.677,swells)*crown;
        opacity*=a*cotton;
    }
    float2 screen=GetNormalizedScreenSpaceUV(i.pos);
    float z=SampleSceneDepth(screen);
    float rear=LinearEyeDepth(z,_ZBufferParams);
    float distanceToEye=-TransformWorldToView(i.world).z;
    float contact=saturate((rear-distanceToEye)/max(.032,i.stroke.y*.681));
    float fade=1.-smoothstep(103.,205.,distanceToEye);
    opacity*=contact*_SkyState.y*fade*smoothstep(.27,2.391,distanceToEye);
    return half4(skyLocal(rgb,i.world,.986)*opacity,opacity);
}
 ENDHLSL
 Pass {
    Name "Jet plumes and spring mist"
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
