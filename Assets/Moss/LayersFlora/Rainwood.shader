Shader "Moss/Fourth/Rainwood" {
 Properties { [NoScaleOffset] _Bristles ("Gouache", 2D) = "gray" {} }
 SubShader{
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "Assets/Moss/Studio.hlsl"
   #include "Assets/Moss/ReachLight.hlsl"
   #include "../DetailInstance.hlsl"
   TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
   #include "Rainwood.hlsl"
   ENDHLSL
   Pass{
     Name "Color"
     Tags{"LightMode"="UniversalForward"}
     Cull Off
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex pineVertex
     #pragma fragment rainwoodFragment
     #pragma multi_compile_instancing
     ENDHLSL
   }
   Pass{
     Name "Depth"
     Tags{"LightMode"="DepthOnly"}
     Cull Off ColorMask R
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex pineVertex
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
     #pragma vertex pineVertex
     #pragma fragment detailNormal
     #pragma multi_compile_instancing
     ENDHLSL
   }
 }
}
