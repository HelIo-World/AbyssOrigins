Shader "Hidden/Moss/HerbLoadDepth" {
SubShader {
    Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
    Pass {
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
}
}
