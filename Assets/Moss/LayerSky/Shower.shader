Shader "Moss/LayerSky/Shower" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-123" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
 float4 _SkyPlumes[16];
 float _SkyWeights[16];
struct View{
    float4 pos:SV_POSITION;
    float4 uv:TEXCOORD0;
    float3 p:TEXCOORD1;
    float3 fade:TEXCOORD2;
};
View shape(float3 local:POSITION,float4 uv:TEXCOORD0) {
    View o;
    float t=_SkyState.x;
    float3 eye=GetCameraPositionWS();
    float3 right=UNITY_MATRIX_V[0].xyz,up=UNITY_MATRIX_V[1].xyz;
    float3 pt=0.;
    float alpha=1.;
    float light=.5;
    float softWidth;
    if(uv.w<0.){
        float s=-uv.w;
        float y=eye.y+uv.y;
        float2 axis=local.xz;
        float2 norm=eye.xz-axis;
        float2 side=normalize(float2(norm.y+.00001,-norm.x));
        float q=y*.048+5.4*s;
        float2 turn=float2(sin(q),cos(q*.47));
        float2 wiggle=float2(cos(.287*q+4*s),sin(q*.367-5.34*s));
        float2 drift=turn*.298+wiggle*.924;
        float width=uv.z*(.93+.147*sin(q+.71*t));
        softWidth=width*.58;
        pt=float3(axis.x,y,axis.y);
        pt.xz+=drift+side*uv.x*width+passingGust(pt,t).xz*.891;
        light=streakLight(pt,layerSunDir(eye.y),t,1.72,.474);
        alpha=(1.-smoothstep(306.,395.,abs(uv.y)));
        uv.y=y;
    }else{
        int index=(int)floor(uv.w);
        float4 anchor=_SkyPlumes[index];
        float r=anchor.w;
        float seed=frac(uv.w);
        float offset=frac(.0771*anchor.x+.0519*anchor.z-.01127*anchor.y);
        float rev=(seed<.309?.273:seed<.643?.417:.767)*(1.14-.46*local.y)/sqrt(max(r*.4,.181));
        float cycle=frac(t*rev+local.y+offset);
        float bubble=1.-abs(2.*cycle-1.);
        float airborne=4.*cycle*(1.-cycle);
        float height=seed<.309?.731*cycle:seed<.643?.297*airborne:.58*airborne;
        float3 plume=float3(local.x,0.,local.z)*(.621+1.37*cycle);
        float3 wind=passingGust(anchor.xyz,t);
        plume.xz+=(float2(.133,-.088)+.369*wind.xz)*cycle*cycle;
        light=streakLight(anchor.xyz,layerSunDir(eye.y),t,1.42,.474);
        plume.y=height*local.y;
        float scale=uv.z*(seed<.309?.631+.796*cycle:1.);
        softWidth=scale*r*.86;
        pt=anchor.xyz+r*(plume+scale*(uv.x*right+uv.y*up));
        alpha=_SkyWeights[index]*smoothstep(.0,.413,bubble);
        uv.z=cycle;
    }
    o.p=pt;
    o.uv=uv;
    o.fade=float3(alpha,light,max(.047,softWidth));
    o.pos=TransformWorldToHClip(pt);
    if(alpha<=0.&&uv.w>=0.)o.pos=float4(0.,0.,0.,1.);
    return o;
}
half4 paint(View i):SV_Target{
    float4 q=i.uv;
    float3 p=i.p;
    float range=distance(GetCameraPositionWS(),p);
    float t=_SkyState.x;
    float alpha=i.fade.x*_SkyState.y;
    // A card that intersects a curved catchment has a straight, camera-facing
    // cutoff under the usual depth test. Soften in view metres, over the
    // physical plume width. Tiny beads keep much sharper edges than steam.
    float eyeZ=-TransformWorldToView(p).z;
    float sceneZ=LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.pos)),_ZBufferParams);
    alpha*=smoothstep(0.,i.fade.z,sceneZ-eyeZ);
    float3 water;
    if(q.w<0.){
        float y=p.y;
        float wet=smoothstep(-1042.,-787.,y)*(1.-smoothstep(1667.,1971.,y));
        float2 coord=float2(q.x*.114+q.w,q.y*.0083+t*.244);
        float4 stem=silkAt(coord);
        float4 feed=silkAt(float2(.216*q.x,.023*y+.451*t)+stem.rr*.021);
        float4 body=fluidAt(float3(.0054*p.x,.0169*p.y-.0061*t,.0054*p.z),1.88);
        float foam=saturate(.51*stem.g+.354*feed.g+.228*stem.r+.129*feed.a);
        float blend=1.-smoothstep(.33,.94,abs(q.x)+.244*(.52-feed.r));
        float veil=.63+.69*(body.r-.5);
        float visibility=.091+.643*pow(foam,1.39);
        alpha*=wet*blend*veil*visibility*_SkyState.z;
        alpha*=smoothstep(4.,46.,range)*(1.-smoothstep(158.,363.,range));
        water=lerp(float3(.327,.519,.516),float3(1.101,1.174,1.085),foam);
        water=skyLocal(water,p,.374);
    }else{
        float seed=frac(q.w);
        float2 local=q.xy;
        float radial=saturate(1.-dot(local,local));
        float2 uv=local*.197+float2(2.32*seed+.068*q.z,3.71*seed-.137*q.z);
        float4 puff=silkAt(uv);
        float4 spray=silkAt(uv*.61+.031*puff.rg+float2(.17,-.041));
        float crest=puff.r*.506+spray.b*.234+.267*spray.r;
        float bright=smoothstep(.348,.854,crest);
        float ribbon=smoothstep(.308,.717,puff.a*.433+spray.g*.614);
        float opacity=seed<.309?smoothstep(.029,.835,radial)*(.084+.31*bright):
                      seed<.643?radial*(.073+.359*ribbon):radial*.63;
        alpha*=opacity*smoothstep(.251,2.1,range)*(1.-smoothstep(141.,327.,range));
        // Broad mist should not flatten the entire image in close-ups.
        alpha*=1.-.48*smoothstep(.28,.92,i.fade.z/max(eyeZ,.05));
        float3 deep=float3(.241,.577,.481),foam=float3(.903,1.027,1.043);
        float3 colour=lerp(deep,foam,.372+.451*bright+.21*ribbon);
        water=skyLocal(colour,p,.627)*(.93+.07*bright);
    }
    water*=lerp(float3(.638,.792,.854),float3(1.179,1.093,.921),i.fade.y);
    return half4(water*alpha,alpha);
}
 ENDHLSL
 Pass {
    Name "The falling ribbons"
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
