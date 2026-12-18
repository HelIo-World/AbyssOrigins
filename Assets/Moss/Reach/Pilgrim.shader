Shader "Moss/Reach/Pilgrim" {
 SubShader {
  Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
  Cull Off
  HLSLINCLUDE
  #include "Assets/Moss/Studio.hlsl"
  #include "Assets/Moss/ReachLight.hlsl"
  #include "../DetailInstance.hlsl"
  struct TrailIn {
    float3 p:POSITION;
    float3 normal:NORMAL;
    float4 pigment:COLOR;
    float4 painting:TEXCOORD0;
    float2 cord:TEXCOORD1;
    UNITY_VERTEX_INPUT_INSTANCE_ID
  };
  struct TrailOut {
    float4 pos:SV_POSITION;
    float3 world:TEXCOORD0;
    half3 n:TEXCOORD1;
    centroid half3 pigment:TEXCOORD2;
    centroid float4 detail:TEXCOORD3;
    nointerpolation float coverage:TEXCOORD4;
  };
  float3 travelWind(TrailIn a){
    float3 p=TransformObjectToWorld(a.p);
    float3 root=TransformObjectToWorld(float3(0,0,0));
    float t=_ReachDay.z;
    float phase=.172*root.x-.116*root.z+6.283*a.cord.y;
    float f=sin(1.953*t+phase)+.44*sin(3.591*t+.526*phase);
    float w=a.cord.x;
    float tail=step(2.,abs(a.p.y));
    p.x+=w*(.061+.013*tail)*f;
    p.z+=w*(.038*cos(2.14*t+phase)-.014*f);
    p.y+=w*(.019+.011*saturate(.9-abs(a.p.y)))*sin(3.46*t+phase);
    return p;
  }
  TrailOut bend(TrailIn a){
    UNITY_SETUP_INSTANCE_ID(a);
    TrailOut o;
    o.world=travelWind(a);
    o.pos=TransformWorldToHClip(o.world);
    o.n=TransformObjectToWorldNormal(a.normal);
    o.pigment=SRGBToLinear(a.pigment.rgb);
    o.detail=a.painting;
    o.coverage=meshCoverage();
    return o;
  }
  struct Veil {
    float4 pos:SV_POSITION;
    nointerpolation float coverage:TEXCOORD4;
  };
  Veil flagShadow(TrailIn a){
    UNITY_SETUP_INSTANCE_ID(a);
    Veil o;
    o.pos=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(travelWind(a),TransformObjectToWorldNormal(a.normal),_LightDirection)));
    o.coverage=meshCoverage();
    return o;
  }
  half4 trailDepth(Veil f,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(f.coverage,f.pos.xy);
    return 0;
  }
  half4 stoneNormal(TrailOut f,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(f.coverage,f.pos.xy);
    return half4(SafeNormalize(f.n),0);
  }
  half4 trailInk(TrailOut f,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(f.coverage,f.pos.xy);
    float3 p=f.world,N=SafeNormalize(f.n),V=SafeNormalize(_WorldSpaceCameraPos-p);
    N*=dot(V,N)<0.?-1.:1.;
    int k=(int)round(f.detail.z);
    Light sun=GetMainLight(TransformWorldToShadowCoord(p));
    float nd=dot(N,sun.direction);
    float lit=sun.shadowAttenuation*smoothstep(-.18,.36,nd);
    float rim=pow(saturate(1.-dot(N,V)),2.42);
    float h=saturate(dot(N,SafeNormalize(sun.direction+V)));
    float2 xy=p.xz+float2(.37,.53)*p.y;
    float4 vein=SAMPLE_TEXTURE2D(_ReachSilk,sampler_ReachSilk,xy*.213);
    float4 g=SAMPLE_TEXTURE2D(_ReachSilk,sampler_ReachSilk,xy*.849+.038*vein.gr);
    float3 ink=f.pigment;
    float3 light=lerp(float3(.374,.52,.646),float3(1.228,1.141,.924),lit*(.721+.279*saturate(nd)));
    float3 c=ink*light;
    if(k==160 || k==164){
       c*=.67+.41*vein.r+.23*g.g;
       c=lerp(c,c*float3(.98,1.14,.61)+float3(.041,.064,.013),smoothstep(.53,.77,vein.g+.18*g.r)*saturate(N.y));
       c+=rim*float3(.031,.052,.049);
    }else if(k==161||k==168){
       c*=.94+.11*g.r;
       c+=ink*(.37+.36*rim);
    }else if(k==162){
       c+=float3(1.,.78,.32)*(.133*rim+.711*pow(h,54.)+.21*smoothstep(.75,.8,N.y));
    }else if(k==163||k==169){
       float bounce=.84+.102*sin(_ReachDay.z*1.382+2.02*p.x+p.y*.994);
       c=ink*(.62+bounce*.51)+float3(.94,.947,.777)*(.48*rim+.85*pow(h,21.));
    }else if(k==167){
       c*=.793+.25*vein.r+.28*g.g;
       c+=float3(.351,.662,.96)*(.263*rim+.51*pow(h,23.)+.285*pow(abs(nd),9.));
    }else if(k==165||k==166){
       float rib=saturate(1.-6.*abs(f.detail.x-.5));
       c*=.71+.42*f.detail.y+.24*rib;
       c+=ink*(.28+.32*pow(saturate(dot(-V,sun.direction)),2.));
    }
    return half4(reachAir(c,p),1);
  }
  ENDHLSL
  Pass {
   Name "Passage"
   Tags{"LightMode"="UniversalForward"}
   HLSLPROGRAM
   #pragma target 4.5
   #pragma multi_compile_instancing
   #pragma vertex bend
   #pragma fragment trailInk
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
   #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
   ENDHLSL
  }
  Pass {
   Name "Normals"
   Tags{"LightMode"="DepthNormals"}
   HLSLPROGRAM
   #pragma target 4.5
   #pragma multi_compile_instancing
   #pragma vertex bend
   #pragma fragment stoneNormal
   ENDHLSL
  }
  Pass {
   Name "Depth"
   Tags{"LightMode"="DepthOnly"}
   ColorMask 0
   HLSLPROGRAM
   #pragma target 4.5
   #pragma multi_compile_instancing
   #pragma vertex bend
   #pragma fragment trailDepth
   ENDHLSL
  }
  Pass {
   Name "Casting"
   Tags{"LightMode"="ShadowCaster"}
   ColorMask 0
   HLSLPROGRAM
   #pragma target 4.5
   #pragma multi_compile_instancing
   #pragma vertex flagShadow
   #pragma fragment trailDepth
   ENDHLSL
  }
 }
}
