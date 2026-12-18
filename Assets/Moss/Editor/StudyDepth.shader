Shader "Hidden/Moss/StudyDepth" {
 SubShader{
  Tags{"RenderPipeline"="UniversalPipeline"}
  Pass {
    Cull Off ZWrite Off ZTest Always
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex Vert
    #pragma fragment readDepth
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
    half4 readDepth(Varyings input):SV_Target{
        float z=LinearEyeDepth(SampleSceneDepth(input.texcoord),_ZBufferParams);
        float3 c=saturate(z/float3(6.,15.,42.));
        return half4(c*c,1.);
    }
    ENDHLSL
  }
 }
}
