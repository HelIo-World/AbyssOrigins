Shader "Moss/Grove" {
 Properties { [NoScaleOffset] _Bast ("Bark and moss masks", 2D) = "gray" {}
[NoScaleOffset] _Current ("Actual shoreline",2D) = "gray" {} }
 SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 HLSLINCLUDE
 #define CREEK_TERRAIN
 #include "Shade.hlsl"
 ENDHLSL
 Pass {
    Name "Color"
    Tags{"LightMode"="UniversalForward"}
    Cull Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment render
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    half4 render(Screen i):SV_Target{return half4(woods(i),1);}
    ENDHLSL
 }
 Pass {
    Name "Depth"
    Tags{"LightMode"="DepthOnly"}
    Cull Off ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment onlyDepth
    ENDHLSL
 }
 Pass {
    Name "Reserve"
    Tags{"LightMode"="GladeReserve"}
    Cull Off ColorMask 0 ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment nullColor
    ENDHLSL
 }
 Pass {
    Name "Normal"
    Tags{"LightMode"="DepthNormals"}
    Cull Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment flatNormal
    ENDHLSL
 }
 Pass {
    Name "Shadow"
    Tags{"LightMode"="ShadowCaster"}
    Cull Off ColorMask 0
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex forShadow
    #pragma fragment nullColor
    ENDHLSL
 }
 }
}


