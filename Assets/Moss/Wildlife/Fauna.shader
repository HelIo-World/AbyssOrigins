Shader "Moss/Wildlife/Gouache" {
 SubShader {
   Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+2" "DisableBatching"="True"}
   HLSLINCLUDE
   #include "WildPose.hlsl"
   struct Lit {
       float4 pos:SV_POSITION;
       centroid float3 p:TEXCOORD0;
       centroid float3 n:TEXCOORD1;
       centroid half3 dye:TEXCOORD2;
       centroid float4 uv:TEXCOORD3;
       centroid float3 local:TEXCOORD4;
       nointerpolation float3 key:TEXCOORD5;
   };
   Lit fauna(Wild a){
       Lit k;
       k.local=a.p;
       pose(a);
       k.p=TransformObjectToWorld(a.p);
       k.pos=meadowClip(k.p);
       k.n=TransformObjectToWorldNormal(a.n);
       k.dye=SRGBToLinear(saturate(a.pigment.rgb));
       k.uv=a.brush;
       k.key=float3(a.skin.y,a.hinge.w,UNITY_ACCESS_INSTANCED_PROP(School,_Scent).w);
       return k;
   }
   half4 brush(Lit i):SV_Target{
       waterLimit(i.p);
       int kind=(int)round(i.key.x);
       int family=(int)round(i.key.y);
       float3 n=SafeNormalize(i.n);
       float3 v=gladeView(i.p);
       float lens=saturate(dot(n,v));
       float3 h=i.dye;
       float3 p=i.local;
       Light sun=GetMainLight(TransformWorldToShadowCoord(i.p));
       float3 L=SafeNormalize(sun.direction+float3(.01,.24,-.013));
       float level=saturate(dot(n,L)*.58+.47);
       float cast=saturate(sun.shadowAttenuation);
       float diffuse=.65*smoothstep(.375,.545,level)+.35*level;
       float lit=lerp(.23,1.,cast)*diffuse;
       float turn=smoothstep(-.7,.864,n.y);
       float3 umber=lerp(float3(.41,.318,.329),float3(.588,.657,.749),turn);
       float3 rgb=h*lerp(umber,float3(1.143,1.071,.94),lit);
       float distanceToEye=length(i.p-GetCameraPositionWS());
       float3 halfWay=SafeNormalize(L+v);
       float peak=saturate(dot(halfWay,n));
       float rim=(1.-lens)*(1.-lens);
       float3 gloss=.0;
       float border=.24;
       if(kind==0||kind==4){
           // Warm belly bounce, muted hair grain and a light contour facing the skylight.
           float bristles=sin(i.uv.y*29.+1.75*sin(9.*i.uv.z+i.uv.x*4.41));
           float zoom=1.-smoothstep(.012,.103,max(fwidth(i.uv.y),fwidth(i.uv.x)));
           rgb*=1.+.041*bristles*zoom;
           if(family==0){
               // Hold detail on ivory locks even in full sun at the rim.
               rgb*=float3(.881,.887,.924);
               rgb=rgb/(1.+.102*rgb);
           }
           rgb+=.052*h*float3(1.24,.811,.651)*(1.-turn);
           gloss=pow(peak,15.)*.044*sqrt(h);
           border=.177;
       }else if(kind==1||kind==5||kind==7){
           // Gel caps, wet scales, lacquered eyes.
           float flare=smoothstep(.93,.991,peak);
           float3 spec=lerp(float3(.675,.819,1.),float3(.947,.789,.63),lit);
           float resin=kind==1?.89:kind==7?.41:.484;
           gloss=spec*(.46*pow(peak,83.)+.133*flare)*resin;
           float stripe=sin(11.31*n.y+2.31*n.x+v.z+1.364);
           rgb+=resin*(.084*rim+.059*smoothstep(.695,.961,stripe)*smoothstep(.04,.56,n.y))*float3(.59,.771,1.);
           if(kind==5)rgb+=.034*float3(.28,.68,.76)*sin(11.*p.z+26.*p.x+_ReachDay.z*1.703);
           border=.111;
       }else if(kind==6||kind==8){
           rgb+=.19*h+.061*float3(.42,.76,.694)*turn;
           gloss=.123*pow(peak,35.);
           border=.123;
       }else if(kind==10){
           return half4(reachAir(h*1.01,i.p),1.);
       }else if(kind!=9){
           gloss=.069*pow(peak,17.);
       }
       if(family==0){
           // Coarse broken locks by the muzzle. Attenuate the guard hairs in the distance.
           if(kind==0){
               float flow=51.*p.x+13.*p.y-21.*p.z+1.6*sin(11.*p.y+6.*p.z);
               float coarse=sin(flow)+.4*sin(flow*2.72+1.4);
               float fibers=1.-smoothstep(.54,1.96,fwidth(flow));
               float root=smoothstep(.53,1.135,p.z)*(1.-smoothstep(.307,.579,length(p.xy-float2(0.,.973))));
               rgb*=(1.-root*.244)*(1.+.093*coarse*fibers);
               gloss*=.42;
               border=.225;
           }else if(kind==2){
               float edge=smoothstep(.727,.985,peak);
               gloss=(.071*edge+.126*pow(peak,86.))*float3(.761,.818,.961);
               rgb=rgb*float3(.832,.879,.949);
               border=.249;
           }else if(kind==3){
               float plate=smoothstep(1.17,1.36,p.z);
               float gleam=pow(peak,126.)+.295*pow(peak,22.);
               float wet=smoothstep(.608,.904,lens)*smoothstep(.706,.951,n.y+.45);
               float mottled=.057*sin(p.x*76.+p.y*36.)+.041*cos(19.*p.x-41.*p.y);
               rgb*=1.+plate*mottled;
               rgb+=h*plate*wet*.194;
               gloss=lerp(.027,.342,plate)*gleam*float3(1.,.827,.763);
               rgb*=float3(.91,.754,.81);
               border=.333;
           }else if(kind==9){
               rgb*=.48;
               gloss=0.;
           }
       }
       rgb+=gloss*lerp(.42,1.,cast);
       rgb*=1.-border*smoothstep(.68,.994,rim);
       if(kind!=9&&kind!=7)
           rgb+=sqrt(max(0.,h))*(.071+.12*lit)*rim*turn*float3(.83,.926,1.);
       if(family>=5&&i.key.z>-6000.){
           float t=smoothstep(-.054,.041,i.p.y-i.key.z);
           rgb=lerp(.64*rgb+float3(.01,.141,.129),rgb,t);
           rgb+=.122*float3(.57,1.,.88)*(1.-smoothstep(.002,.027,abs(i.p.y-i.key.z)));
       }
       return half4(reachAir(max(0.,rgb),i.p),1.);
   }
   float4 castWild(Wild a):SV_POSITION{
       pose(a);
       float3 n=TransformObjectToWorldNormal(a.n);
       float3 p=ApplyShadowBias(TransformObjectToWorld(a.p),n,_LightDirection);
       return ApplyShadowClamping(TransformWorldToHClip(p));
   }
   half4 residual(Lit i):SV_Target{return half4(SafeNormalize(i.n),0.);}
   ENDHLSL
   Pass {
      Tags{"LightMode"="UniversalForward"}
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex fauna
      #pragma fragment brush
      #pragma multi_compile_instancing
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
      #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
      ENDHLSL
   }
   Pass {
      Tags{"LightMode"="DepthOnly"}
      ColorMask R
      HLSLPROGRAM
      #pragma target 4.5
      #pragma multi_compile_instancing
      #pragma vertex fauna
      #pragma fragment residual
      ENDHLSL
   }
   Pass {
      Tags{"LightMode"="DepthNormals"}
      HLSLPROGRAM
      #pragma target 4.5
      #pragma multi_compile_instancing
      #pragma vertex fauna
      #pragma fragment residual
      ENDHLSL
   }
   Pass {
      Tags{"LightMode"="ShadowCaster"}
      ColorMask 0
      HLSLPROGRAM
      #pragma target 4.5
      #pragma multi_compile_instancing
      #pragma vertex castWild
      #pragma fragment nullColor
      ENDHLSL
   }
   // Underwater part of a shoal, sharing the deformed vertices and body
   // colours with the main pass. Project onto the apparent point of exit
   // from water. Retain eye-space depth for the layered fins.
   Pass {
      Name "Submerged"
      Tags{"LightMode"="CupShoal"}
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex insideCup
      #pragma fragment belowTint
      #pragma multi_compile_instancing
      Lit insideCup(Wild a){
          Lit k=fauna(a);
          float depth=max(0.,k.key.z-k.p.y);
          float3 v=GetWorldSpaceNormalizeViewDir(k.p);
          float2 u=.75*v.xz;
          float3 bend=k.p;
          bend.xz+=u*depth*rsqrt(max(.09,1.-dot(u,u)));
          bend.y+=depth;
          float4 target=TransformWorldToHClip(bend);
          k.pos.xy=target.xy*(k.pos.w/max(.001,target.w));
          return k;
      }
      half4 belowTint(Lit i):SV_Target{
          float depth=i.key.z-i.p.y;
          clip(depth+.008);
          float light=saturate(.64+.414*normalize(i.n).y);
          float3 transmittance=exp2(-max(0.,depth)*float3(4.91,2.72,2.18));
          float3 pigment=i.dye*(.51+.64*light)*transmittance;
          float alpha=.973*(1.-smoothstep(.038,.389,depth));
          return half4(alpha*(pigment+float3(.016,.112,.091)),alpha);
      }
      ENDHLSL
   }
 }
}