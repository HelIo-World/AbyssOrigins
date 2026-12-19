Shader "Moss/Watershed" {
 Properties {
   [NoScaleOffset] _Bristles ("Gouache", 2D) = "gray" {}
   [NoScaleOffset] _Outcrop ("Rock and bark relief", 2D) = "gray" {}
 }
 SubShader{
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "Assets/Moss/Studio.hlsl"
   #include "Assets/Moss/ReachLight.hlsl"
   #include "../DetailInstance.hlsl"
   TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
   TEXTURE2D(_Outcrop); SAMPLER(sampler_Outcrop);
   struct Cut {
       float3 p:POSITION;
       float3 n:NORMAL;
       half4 swatch:COLOR;
       float4 brush:TEXCOORD0;
       float2 contact:TEXCOORD1;
       UNITY_VERTEX_INPUT_INSTANCE_ID
   };
   float3 displace(inout Cut a){
       if(a.brush.w< -10.5 && abs(a.brush.z-105.)<.5){
           float3 seat=TransformObjectToWorld(float3(0.,0.,0.));
           float phase=.67*seat.x+.86*seat.z;
           float trailing=step(a.brush.w,-11.5);
           float t=_MossTime*31.+phase+sin(_MossTime*2.7+phase)-.37*trailing;
           float stroke=.38+.63*sin(t)+.103*cos(2.*t);
           float flight=smoothstep(.04,.41,abs(sin(.71*_MossTime+phase)));
           float phi=sign(a.p.x)*lerp(.946+.093*sin(t*.27),stroke,flight);
           float sn,cs;sincos(phi,sn,cs);
           float2x2 hinge=float2x2(cs,-sn,sn,cs);
           a.p.xy=mul(hinge,a.p.xy);
           a.n.xy=mul(hinge,a.n.xy);
       }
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
           if(a.brush.w>.61&&a.brush.w<.72){
               float x=a.brush.x,run=a.brush.y;
               float phase=run*(5.24-1.12*run*.42)-_MossTime*5.38;
               float2 eddy=float2(.016*sin(phase+.87*x)+.006*cos(9.3*x+phase),
                                  .013*cos(phase+2.76*x)+.011*sin(8.25*x+2.37*phase));
               float flex=smoothstep(.06,1.21,run)*(1.-smoothstep(2.64,2.78,run));
               p+=mul((float3x3)unity_ObjectToWorld,float3(eddy.x,0.,eddy.y))*flex;
           }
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
       // The collectors and the hot spring use this pair for a reflection ray instead
       // of baked crevice shadow. Keep it in the rotated basin's local axes.
       if(abs(a.brush.z-109.)<.31)
           o.ao=TransformWorldToObjectDir(gladeView(o.coord),true).xz;
       o.swatch=half4(SRGBToLinear(a.swatch.rgb),meshCoverage());
       return o;
   }
   // Even the high mesh can cast a simpler, independent silhouette.
   UNITY_INSTANCING_BUFFER_START(SunPacket)
       UNITY_DEFINE_INSTANCED_PROP(float, _SunPair)
   UNITY_INSTANCING_BUFFER_END(SunPacket)
   DetailCaster castCut(Cut a){
       UNITY_SETUP_INSTANCE_ID(a);
       float3 p=displace(a);
       float3 n=TransformObjectToWorldNormal(a.n);
       float4 pos=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(p,n,_LightDirection)));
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
   // The collector only needs the colour masses of distant crowns.
   // Keep the shelf itself out of its reflection, even at grazing angles.
   Pass {
      Name "CastBank"
      Tags{"LightMode"="CupBank"}
      Cull Off
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex castBank
      #pragma fragment rimTint
      #pragma multi_compile_instancing
      struct Ridge {float4 pos:SV_POSITION; half4 pigment:COLOR; float height:TEXCOORD0;};
      Ridge castBank(Cut a){
          UNITY_SETUP_INSTANCE_ID(a);
          Ridge v;
          float3 p=TransformObjectToWorld(a.p);
          v.pos=meadowClip(p);
          v.height=p.y-_CupSheet.x;
          float span=distance(p,GetCameraPositionWS());
          half3 tint=SRGBToLinear(a.swatch.rgb);
          float elevation=saturate(v.height/max(.5,span));
          float alpha=(1.-smoothstep(27.,85.,span))*(.78-.334*elevation);
          v.pigment=half4(tint*.629+half3(.013,.065,.048),alpha);
          return v;
      }
      half4 rimTint(Ridge v):SV_Target{
          clip(v.height-.025);
          return half4(v.pigment.rgb*v.pigment.a,v.pigment.a);
      }
      ENDHLSL
   }
   Pass {
     Name "Front"
     Tags{"LightMode"="ScarpLandmarks"}
     ColorMask 0 Cull Off
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex projectCut
     #pragma fragment detailDepth
     #pragma multi_compile_instancing
     ENDHLSL
   }
 }
}
