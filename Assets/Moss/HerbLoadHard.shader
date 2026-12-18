Shader "Hidden/Moss/HerbLoadHard" {
Properties { [NoScaleOffset] _Thallus ("Leaf markings", 2D) = "gray" {} }
SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass{
    Name "Solid"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On ZTest LEqual
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #define HERB_SOLID 1
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
 Pass{
    Name "Early"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off ZTest Equal
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #define HERB_EARLY 1
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
}
}
