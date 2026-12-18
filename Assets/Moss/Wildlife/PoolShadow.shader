Shader "Moss/Wildlife/Contact" {
 SubShader {
   Tags{"RenderPipeline"="UniversalPipeline" "Queue"="Transparent-25" "RenderType"="Transparent"}
   Pass {
      ZWrite Off Cull Off Offset -1,-1
      Blend SrcAlpha OneMinusSrcAlpha
      HLSLPROGRAM
      #pragma target 4.5
      #pragma multi_compile_instancing
      #pragma vertex v
      #pragma fragment f
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      UNITY_INSTANCING_BUFFER_START(SurfaceStrokes)
        UNITY_DEFINE_INSTANCED_PROP(float4,_Wash)
      UNITY_INSTANCING_BUFFER_END(SurfaceStrokes)
      struct Mark {float3 p:POSITION;float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
      struct Vary {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;nointerpolation float4 mark:TEXCOORD1;};
      Vary v(Mark a){
          UNITY_SETUP_INSTANCE_ID(a);
          Vary o;o.pos=TransformObjectToHClip(a.p);o.uv=a.uv;o.mark=UNITY_ACCESS_INSTANCED_PROP(SurfaceStrokes,_Wash);return o;
      }
      half4 f(Vary i):SV_Target{
          if(i.mark.x>.5){
              // A broken bow wave and two offset threads of foam follow the
              // moving waterline. Analytic widths keep the edge quiet at range.
              float2 p=i.uv;
              float t=i.mark.y;
              float2 q=p-float2(0.,.26);
              q.x+=sin(i.mark.z+5.1*p.y)*.067*smoothstep(.05,.81,-p.y);
              float r=length(q*float2(1.,1.064));
              float deep=i.mark.x>1.5?1.:0.;
              float side=sign(q.x);
              float along=.248-q.y;
              float width=.087+.315*sqrt(max(0.,along))+.09*along+.029*deep;
              float wash=3.37*t+1.71*side+sin(t*1.97);
              float trace=abs(q.x)-width-.022*sin(wash+.73*sin(11.*p.x)+6.*q.y);
              float aa=min(.17,fwidth(trace));
              float span=.014+aa*.623;
              float stroke=1.-smoothstep(.004,span+.014,abs(trace));
              float dots=sin(31.*p.x+.68*sin(11.*p.y)+3.86*t)+sin(41.*p.y+4.176*t);
              float fade=smoothstep(-.94,.02,p.y)*(1.-smoothstep(.71,.98,abs(p.x)));
              float part=smoothstep(.065,.223,along)*(.69+.31*sin(wash+14.3*p.y));
              float kick=1.-smoothstep(.0,.021+aa*.41,abs(trace+.118+.055*sin(wash-3.*p.y)));
              float shoal=smoothstep(-1.108,.74,dots);
              float crest=part*fade*(stroke*(.147+.245*shoal)+.051*exp2(-39.*trace*trace)+kick*.153*shoal);
              float ring=frac(.681*t);
              float thread=abs(r-.24-.291*ring);
              float pearl=(1.-smoothstep(.013,.027+aa*.38,thread))*sin(3.14159*ring);
              crest+=.137*pearl*shoal*(1.-smoothstep(.33,.554,q.y));
              float shade=.246*pow(saturate(1.-dot(q,q)*2.61),2.);
              float3 ink=lerp(float3(.009,.079,.119),float3(.583,.916,1.),saturate(crest*6.61));
              return half4(ink,saturate(shade+crest)*i.mark.w*lerp(1.,.81,deep));
          }
          float r=dot(i.uv,i.uv);
          return half4(.018,.023,.034,.414*pow(saturate(1.-r),2.11));
      }
      ENDHLSL
   }
 }
}
