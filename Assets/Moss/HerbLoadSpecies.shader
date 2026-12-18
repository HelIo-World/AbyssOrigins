Shader "Hidden/Moss/HerbLoadSpecies" {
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
    // Only immutable swaths containing one material ID use a constant.
    #pragma multi_compile_local HERB_51 HERB_53 HERB_55 HERB_56 HERB_57 HERB_58 HERB_59 HERB_60 HERB_MIX
    #if defined(HERB_51)
        #define HERB_KIND 51
    #elif defined(HERB_53)
        #define HERB_KIND 53
    #elif defined(HERB_55)
        #define HERB_KIND 55
    #elif defined(HERB_56)
        #define HERB_KIND 56
    #elif defined(HERB_57)
        #define HERB_KIND 57
    #elif defined(HERB_58)
        #define HERB_KIND 58
    #elif defined(HERB_59)
        #define HERB_KIND 59
    #elif defined(HERB_60)
        #define HERB_KIND 60
    #endif
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
 Pass{
    Name "Leaf pretested"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off ZTest Equal
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex grow
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    // Only immutable swaths containing one material ID use a constant.
    #pragma multi_compile_local HERB_51 HERB_53 HERB_55 HERB_56 HERB_57 HERB_58 HERB_59 HERB_60 HERB_MIX
    #if defined(HERB_51)
        #define HERB_KIND 51
    #elif defined(HERB_53)
        #define HERB_KIND 53
    #elif defined(HERB_55)
        #define HERB_KIND 55
    #elif defined(HERB_56)
        #define HERB_KIND 56
    #elif defined(HERB_57)
        #define HERB_KIND 57
    #elif defined(HERB_58)
        #define HERB_KIND 58
    #elif defined(HERB_59)
        #define HERB_KIND 59
    #elif defined(HERB_60)
        #define HERB_KIND 60
    #endif
    #define HERB_EARLY 1
    #include "Shade.hlsl"
    #include "Leaves.hlsl"
    #include "HerbLoadGrow.hlsl"
    #include "HerbLoadPaint.hlsl"
    ENDHLSL
 }
}
}
