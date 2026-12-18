Shader "Moss/Fourth/Understory" {
SubShader {
    Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+3"}
    Pass{
        Name "Petals"
        Tags{"LightMode"="UniversalForward"}
        Cull Off ZWrite On
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex rootVertex
        #pragma fragment undergrowth
        #pragma multi_compile_instancing
        #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
        #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
        #include "../Studio.hlsl"
        #include "../ReachLight.hlsl"
        #include "Bract.hlsl"
        ENDHLSL
    }
}
}