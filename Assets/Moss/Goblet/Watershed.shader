Shader "Moss/Watershed" {
 Properties { [NoScaleOffset] _Bristles ("Gouache", 2D) = "gray" {} }
 SubShader{
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "Assets/Moss/Studio.hlsl"
   #include "Assets/Moss/ReachLight.hlsl"
   #include "../DetailInstance.hlsl"
   TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
   struct Cut {
       float3 p:POSITION;
       float3 n:NORMAL;
       half4 swatch:COLOR;
       float4 brush:TEXCOORD0;
       float2 contact:TEXCOORD1;
       UNITY_VERTEX_INPUT_INSTANCE_ID
   };
   float3 displace(Cut a){
       // The open doorway in the collision survey is the actual near state.
       // Beyond the ladder the curtain falls back into its narrow Y-shaped slit.
       if(a.brush.w < -2.5 && abs(a.brush.z-113.)<.5){
           float3 threshold=TransformObjectToWorld(float3(0.,0.,0.));
           float3 eye=TransformObjectToWorld(float3(0.,1.,0.));
           float d=distance(_WorldSpaceCameraPos,eye);
           if(_TravelerFoot.w>.5) d=min(d,distance(_TravelerFoot.xyz,threshold));
           a.p.x+=a.brush.x*smoothstep(1.85,3.75,d);
       }
       float3 p=TransformObjectToWorld(a.p);
       // Weights bend the upper fan and the flowers. The foot of a stem stays fixed.
       if(a.brush.z>=103.5&&a.brush.z<105.5&&a.brush.w>0.&&a.brush.w<=1.){
           float h=saturate(a.brush.y);
           float phase=dot(p.xz,float2(.93,1.31));
           float wave=.62*sin(1.27*_MossTime+phase)+.38*cos(2.01*_MossTime+1.7*phase);
           p+=h*h*a.brush.w*wave*float3(.027,-.004,.014);
       }
       if(abs(a.brush.z-110.)<.31&&a.brush.w>.1){
           float arc=sin(.84*a.p.y+1.75*_MossTime);
           p.xz+=smoothstep(.45,3.,-a.p.y)*float2(.032*arc,.017*arc);
       }
       return p;
   }
   Screen projectCut(Cut a){
       UNITY_SETUP_INSTANCE_ID(a);
       Screen o;
       o.coord=displace(a);
       o.pos=meadowClip(o.coord);
       o.norm=TransformObjectToWorldNormal(a.n);
       o.local=a.p;
       o.tex=a.brush;
       o.ao=a.contact;
       o.swatch=half4(SRGBToLinear(a.swatch.rgb),meshCoverage());
       return o;
   }
   // Even the high mesh can cast a simpler, independent silhouette.
   UNITY_INSTANCING_BUFFER_START(SunPacket)
       UNITY_DEFINE_INSTANCED_PROP(float, _SunPair)
   UNITY_INSTANCING_BUFFER_END(SunPacket)
   DetailCaster castCut(Cut a){
       UNITY_SETUP_INSTANCE_ID(a);
       float3 n=TransformObjectToWorldNormal(a.n);
       float4 pos=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(displace(a),n,_LightDirection)));
       return castDetail(pos,UNITY_ACCESS_INSTANCED_PROP(SunPacket,_SunPair));
   }
   ENDHLSL
   Pass{
     Name "Color"
     Tags{"LightMode"="UniversalForward"}
     Cull Off
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex projectCut
     #pragma fragment deck
     #pragma multi_compile_instancing
     #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
     #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
     #include "Patina.hlsl"
     ENDHLSL
   }
   Pass{
     Name "Depth"
     Tags{"LightMode"="DepthOnly"}
     Cull Off ColorMask R
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex projectCut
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
     #pragma vertex projectCut
     #pragma fragment detailNormal
     #pragma multi_compile_instancing
     ENDHLSL
   }
   Pass{
     Name "Shadow"
     Tags{"LightMode"="ShadowCaster"}
     Cull Off ColorMask 0
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex castCut
     #pragma fragment detailShadow
     #pragma multi_compile_instancing
     ENDHLSL
   }
 }
}
