Shader "Moss/Wildlife/Silhouette" {
 SubShader {
   Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+48" "DisableBatching"="True"}
   Pass {
      Tags{"LightMode"="UniversalForward"}
      Cull Front ZWrite Off
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex stroke
      #pragma fragment ink
      #pragma multi_compile_instancing
      #include "WildPose.hlsl"
      struct Edge{float4 pos:SV_POSITION;float3 p:TEXCOORD0;half3 color:TEXCOORD1;};
      Edge stroke(Wild a){
          pose(a);
          Edge i;
          i.p=TransformObjectToWorld(a.p);
          i.pos=meadowClip(i.p);
          float3 n=TransformWorldToViewDir(TransformObjectToWorldNormal(a.n));
          float2 u=n.xy/max(.26,length(n.xy));
          float px=lerp(.81,.39,smoothstep(3.,15.,length(i.p-GetCameraPositionWS())));
          i.pos.xy+=u*px*i.pos.w*2./_ScreenParams.xy*a.brush.w;
          #if UNITY_REVERSED_Z
          i.pos.z-=.000021*i.pos.w;
          #else
          i.pos.z+=.000021*i.pos.w;
          #endif
          i.color=SRGBToLinear(.47*a.pigment.rgb+float3(.081,.056,.072));
          return i;
      }
      half4 ink(Edge i):SV_Target{
          waterLimit(i.p);return half4(reachAir(i.color,i.p),1.);
      }
      ENDHLSL
   }
 }
}
