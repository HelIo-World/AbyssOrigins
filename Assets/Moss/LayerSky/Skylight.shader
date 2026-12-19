Shader "Moss/LayerSky/Skylight" {
Properties {
    [NoScaleOffset] _SilkField ("Broken light", 2D)="gray" {}
    [NoScaleOffset] _CloudVein ("Wet air", 3D)="white" {}
}
SubShader{
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-176" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
 float _MossTime;
 struct Slice{
    float3 vertex:POSITION;
    float3 radial:NORMAL;
    float4 throat:TEXCOORD0;
    float4 extent:TEXCOORD1;
 };
 struct Window{
    float4 clip:SV_POSITION;
    float3 p:TEXCOORD0;
    nointerpolation float3 radial:TEXCOORD1;
    nointerpolation float4 throat:TEXCOORD2;
    nointerpolation float4 extent:TEXCOORD3;
 };
 Window trace(Slice i){
    Window o;
    o.p=TransformObjectToWorld(i.vertex);
    o.clip=TransformWorldToHClip(o.p);
    o.radial=i.radial;o.throat=i.throat;o.extent=i.extent;
    return o;
 }
 // World to the oblique frame of the skylight. Only a single back face
 // covers the eye, both outside the mouth of the beam and within it.
 float3 shear(float3 v,float3 radial){
    return float3(dot(v,radial)-.147*v.y,
                  dot(v,float3(-radial.z,0.,radial.x))+.096*v.y,-v.y);
 }
 float2 windowMask(float3 q,float seed,float t){
    float2 st=q.xy;
    float2 uv=st*float2(.132,.248)+seed*float2(.171,.581);
    float4 fibre=silkLevel(uv+t*float2(.00313,.00078),.9);
    float shaft=st.x+.129*(fibre.r-.5)+.158*sin(st.y*5.37+seed);
    float2 st2=float2(shaft,st.y);
    float line1=exp2(-88.*(shaft+.311)*(shaft+.311));
    float line2=exp2(-313.*(shaft-.519)*(shaft-.519));
    float core=exp2(-9.*shaft*shaft);
    float broken=.21+.79*smoothstep(.277,.665,.614*fibre.r+.386*fibre.a);
    float along=1.-smoothstep(.33,.981,abs(st.y)+.127*fibre.g);
    float aperture=1.-smoothstep(.36,1.04,dot(st2,st2)*.793);
    float a=(core*.481+line1*.73+line2*.39)*along*broken;
    return float2(a,aperture*along);
 }
 half4 shafts(Window i):SV_Target{
    float3 cam=GetCameraPositionWS();
    float3 ray=SafeNormalize(i.p-cam);
    float z=SampleSceneDepth(GetNormalizedScreenSpaceUV(i.clip));
    float reach=LinearEyeDepth(z,_ZBufferParams)/max(.001,-dot(UNITY_MATRIX_V[2].xyz,ray));
    float3 base=shear(cam-i.throat.xyz,i.radial);
    float3 dir=shear(ray,i.radial);
    float3 inv=rcp(lerp(-1.,1.,step(0.,dir))*max(.00001,abs(dir)));
    float3 ext=float3(i.throat.w,i.extent.xy);
    float3 bound0=float3(-ext.x*1.86,-ext.y*1.37,-2.);
    float3 bound1=float3(ext.x*1.86,ext.y*1.37,ext.z);
    float3 t0=(bound0-base)*inv,t1=(bound1-base)*inv;
    float3 amin=min(t0,t1),amax=max(t0,t1);
    float lo=max(0.,max(amin.x,max(amin.y,amin.z)));
    float hi=min(reach,min(amax.x,min(amax.y,amax.z)));
    if(hi<=lo)return 0.;
    float fade=1.-smoothstep(67.,129.,lo);
    float t=_MossTime;
    float thickness=(hi-lo)/7.;
    float l=0.,h=0.;
    [unroll]for(int j=0;j<7;j++){
        float u=lo+thickness*(j+.5);
        float3 local=(base+dir*u)/ext;
        float4 billow=fluidAt((cam+ray*u)*.041-t*float3(.003,.013,.001),1.3);
        float2 q=windowMask(local,i.extent.z,t);
        float light=smoothstep(-.048,.027,local.z)*(1.-smoothstep(.537,.978,local.z));
        float dust=(.37+.87*billow.r)*light*smoothstep(.133,1.24,u);
        l+=q.x*dust;h+=q.y*dust;
    }
    float3 endPoint=(base+dir*reach)/ext;
    float2 footprint=windowMask(endPoint,i.extent.z,t);
    float baseLight=smoothstep(-.01,.11,endPoint.z)*(1.-smoothstep(.81,.999,endPoint.z));
    float caustic=baseLight*(.27*footprint.y+footprint.x)*.28;
    float3 shaft=lerp(float3(.191,.564,.631),float3(.611,.729,.546),smoothstep(0.,1.,i.extent.w-.34));
    float3 beam=shaft*(1.-exp2(-thickness*(.076*l+.023*h)));
    float3 ring=float3(.682,.873,.662)*caustic;
    return half4((beam+ring)*sunColour()*i.extent.w*fade,0.);
 }
 ENDHLSL
 Pass{
    Name "Cavern illumination"
    Tags {"LightMode"="UniversalForward"}
    Cull Front ZWrite Off ZTest Always Blend One One ColorMask RGB
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex trace
    #pragma fragment shafts
    ENDHLSL
 }
}
}
