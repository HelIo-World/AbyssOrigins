Shader "Moss/Ink wash" {
 SubShader {
 Tags{"RenderPipeline"="UniversalPipeline"}
 Pass{
    Cull Off ZWrite Off ZTest Always
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex Vert
    #pragma fragment wet
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
    float4 _Wash;
    float4 _TravelerFoot,_WalkerA,_WalkerB;
    float preserveInk(float3 d){
        return 1.-smoothstep(.403,.466,length(float3(d.x,d.z,1.61*max(0.,abs(d.y-.61)-.58))));
    }
    float4 _TravelerRight;
    float4 sampleInk(float2 uv){
        float3 c=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,uv,0.).rgb;
        return float4(c,dot(c,float3(.232,.639,.129)));
    }
    float4 lobe(float4 c,float4 a,float4 b,float4 d,float4 e,float4 farPt){
        float4 avg=(c*1.37+a+b+d+e+farPt*.63)/6.;
        float second=(1.37*c.w*c.w+a.w*a.w+b.w*b.w+d.w*d.w+e.w*e.w+.63*farPt.w*farPt.w)/6.;
        float bias=.00078+.0107*avg.w;
        float contrast=abs(second-avg.w*avg.w)/bias;
        float wt=rcp(1.+contrast*contrast);
        return float4(avg.xyz,1.)*wt;
    }
    half4 wet(Varyings i):SV_Target {
        UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
        float2 t=i.texcoord;
        float4 c=sampleInk(t);
        float z=SampleSceneDepth(t);
        float depth=LinearEyeDepth(z,_ZBufferParams);
        float3 w=ComputeWorldSpacePosition(t,z,UNITY_MATRIX_I_VP);
        float3 gap=w-_TravelerFoot.xyz;
        float cover=saturate(_TravelerRight.w+_TravelerFoot.w);
        float protect=preserveInk(gap);
        if(_WalkerA.w>.5)protect=max(protect,max(preserveInk(w-_WalkerA.xyz),preserveInk(w-_WalkerB.xyz)));
        float amount=(.27+.73*smoothstep(1.27,7.47,depth))*_Wash.x*(1.-protect*cover);
        float2 uvScale=float2(1./_ScreenParams.x,1./_ScreenParams.y)*clamp(_ScreenParams.y/1080.,.73,2.)*_Wash.y;
        float2 u=uvScale*float2(.828,.428);
        float2 v=uvScale*float2(-.285,.543);
        float4 x0=sampleInk(t-u),x1=sampleInk(t+u);
        float4 y0=sampleInk(t-v),y1=sampleInk(t+v);
        float4 a=sampleInk(t-u-v),b=sampleInk(t-u+v),d=sampleInk(t+u-v),e=sampleInk(t+u+v);
        float4 p=sampleInk(t-1.81*u),q=sampleInk(t+1.81*u);
        float4 m=sampleInk(t-1.81*v),n=sampleInk(t+1.81*v);
        float4 accum=lobe(c,x0,y0,a,p,m)+lobe(c,x0,y1,b,p,n)+lobe(c,x1,y0,d,q,m)+lobe(c,x1,y1,e,q,n);
        float3 chosen=accum.rgb/max(.0000001,accum.a);
        // Wherever the stencil crosses a silhouette keep the original ink.
        float strength=.36+.64*smoothstep(.027,1.83,accum.a);
        float3 col=lerp(c.xyz,chosen,saturate(amount*strength));
        float bright=max(col.x,max(col.y,col.z));
        float lip=max(.0,bright-.679);
        float shoulder=lip/(1.+lip*1.684);
        col*=lerp(1.,(bright-lip+shoulder)/max(.0001,bright),.73*_Wash.z);
        return half4(col,1.);
    }
    ENDHLSL
 }
 }
}

