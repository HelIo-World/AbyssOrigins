Shader "Moss/Fourth/Cold" {
 Properties {[NoScaleOffset] _Bristles ("Gouache", 2D) = "gray" {}}
 SubShader {
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "../Studio.hlsl"
   #include "../ReachLight.hlsl"
   #include "../DetailInstance.hlsl"
   TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
   #include "Cold.hlsl"
   ENDHLSL
   Pass{
     Name "Bank mineral and fungi"
     Tags{"LightMode"="UniversalForward"}
     Cull Off
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex coldVertex
     #pragma fragment coldFragment
     #pragma multi_compile_instancing
     #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
     #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
     ENDHLSL
   }
   Pass{
     Name "Depth"
     Tags{"LightMode"="DepthOnly"}
     Cull Off ColorMask R
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex coldVertex
     #pragma fragment detailDepth
     #pragma multi_compile_instancing
     ENDHLSL
   }
   Pass{
     Name "Normal"
     Tags{"LightMode"="DepthNormals"}
     Cull Off
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex coldVertex
     #pragma fragment detailNormal
     #pragma multi_compile_instancing
     ENDHLSL
   }
 }
}