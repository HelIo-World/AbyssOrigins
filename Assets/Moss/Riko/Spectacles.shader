Shader "Moss/Riko/Spectacles"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+12" }
        Pass
        {
            Name "Clear glass"
            Tags { "LightMode"="UniversalForward" }
            ZWrite Off Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex skin
            #pragma fragment lensShade
            #pragma target 3.5
            #define WEAR_CLOTH 1
            #include "../Studio.hlsl"

            // A very thin meniscus on the lower half of each spectacle.
            // Keeping refraction out of this pass preserves the painted eye line.
            half4 lensShade(Screen i) : SV_Target
            {
                waterLimit(i.coord);
                float3 V = gladeView(i.coord);
                float3 v = restDirection(V);
                float facing = saturate(abs(dot(V, SafeNormalize(i.norm))));
                float signX = sign(i.local.x);
                float2 t = i.tex.xy;
                float edge = pow(pow(abs(t.x),2.68456)+pow(abs(t.y),2.59067),.38);
                float clear = 1. - smoothstep(.80,.99,edge);
                float rim = smoothstep(.935,1.002,edge);
                float beam = t.x*signX+.47*t.y+.65-.69*v.x-.48*v.y;
                float glint = exp2(-79.*beam*beam)*clear*smoothstep(-.3,.69,-t.y+.18);
                glint += .42*exp2(-390.*(beam-.257)*(beam-.257))*clear;
                float shine = saturate(.157*rim+.269*glint+.109*(1.-facing)*(1.-facing));
                float3 col = lerp(float3(.44,.722,.786),float3(.976,.985,1.),saturate(5.*shine));
                float pearl = exp2(-116.*(beam-.173)*(beam-.173))*smoothstep(.28,.83,-t.y);
                // Retain the real upper rim of the polished glass only where
                // it catches the sky. It must never erase the eyelid.
                // Keep the unframed top clear in front of the pupil.
                float h=saturate(abs(t.x)*1.31+abs(t.y)*.12);
                shine*=lerp(.115,1.,smoothstep(.35,.91,h));
                shine+=.163*pearl*rim*h;
                return half4(col, .016+shine);
            }
            ENDHLSL
        }
    }
}
