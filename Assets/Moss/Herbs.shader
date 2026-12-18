Shader "Moss/Leaves" {
Properties { [NoScaleOffset] _Thallus ("Leaf markings", 2D) = "gray" {} }
SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass{
    Name "Leaf"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
 Pass{
    Name "HerbDepth"
    Cull Off ZWrite On ZTest LEqual ColorMask 0
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment reserveBlade
    #include "Studio.hlsl"
    #include "HerbLoadGrow.hlsl"
    half4 reserveBlade(Screen i,out uint surviving:SV_Coverage):SV_Target{
        surviving=bladeCoverage(i);
        waterLimit(i.coord);
        return 0;
    }
    ENDHLSL
 }
 Pass{
    Name "Leaf visible"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off ZTest Equal
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #define HERB_MIX 1
    #define HERB_EARLY 1
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
 Pass{
    Name "Leaf reflected"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #define HERB_MIX 1
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
}
}
