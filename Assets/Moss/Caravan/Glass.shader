Shader "Caravan/Quiet Glass" {
    SubShader {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-45"}
        Pass {
            Tags {"LightMode"="UniversalForward"}
            Cull Off
            ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex skin
            #pragma fragment reflectLens
            #define WEAR_CLOTH 1
            #include "../Studio.hlsl"
            float4 reflectLens(Screen i):SV_Target{
                waterLimit(i.coord);
                recallWave(i.coord);
                float2 u=i.tex.xy;
                float3 view=gladeView(i.coord);
                float3 cam=restDirection(view);
                float ndv=abs(dot(view,normalize(i.norm)));
                float2 corner=float2(u.x-.064*cam.x,u.y+.13*cam.y);
                float d=length((corner+float2(.677,.65))*float2(1.02,.89));
                float glint=.122*(1.-smoothstep(.056,.123,d));
                float glimmer=.128*(1.-smoothstep(.005,.123,abs(corner.x+.39*corner.y+.77)))*smoothstep(.36,.967,-corner.y);
                float sheen=.147*(1.-smoothstep(.748,1.,u.y))*smoothstep(.722,.861,u.y)*smoothstep(.32,.63,abs(u.x));
                float catchLight=.108*(1.-smoothstep(.012,.047,abs(corner.x+.55*corner.y+.702)))
                    *smoothstep(.5,.74,-corner.y)*(1.-smoothstep(.285,.412,abs(corner.x)));
                float a=.0106+glint+glimmer+sheen+catchLight+.103*pow(saturate(1.-ndv),4.);
                return float4(lerp(float3(.61,.876,.946),1.,saturate(glint*6.)),a);
            }
            ENDHLSL
        }
    }
}