#ifndef MOSS_SATIN
#define MOSS_SATIN
TEXTURE2D(_Twine);
SAMPLER(sampler_Twine);
float4 spindle(float2 uv){
    return SAMPLE_TEXTURE2D(_Twine,sampler_Twine,uv);
}
void costumeSurface(Screen i,int kind,float3 N,float3 V,float3 L,float shadow,inout float3 dye,inout float3 fx){
    float3 q=i.local;
    float2 t=i.tex.xy;
    float3 first=dye;
    float3 spark=0.;
    float fd=max(length(ddx(q)),length(ddy(q)));
    float close=1.-smoothstep(.0015,.0062,fd);
    float ndl=saturate(dot(L,N));
    float bloom=pow(saturate(dot(N,SafeNormalize(L+V))),14.);
    float rim=1.-smoothstep(.013,.38,saturate(dot(N,V)));
    if(kind==5||kind==14){
        bool mantle=q.y>.39&&q.z>-.039&&i.swatch.r<.39;
        float4 roll=spindle(float2(t.x*2.+.05*q.z,t.y*1.17));
        float4 twill=spindle((q.xy+float2(.652,-.292)*q.z)*3.6);
        // The slats have an enclosed rim and follow the original grain,
        // distinct from rounded folds cut on the bias in the sash.
        if(mantle){
            float2 local=abs(t-.5);
            float side=1.-smoothstep(.365,.472,local.x);
            float base=1.-smoothstep(.022,.115,abs(t.y-.927));
            float4 leather=spindle(float2(t.x*.45+.6*abs(q.x),t.y*.608+.412*q.z));
            float fade=(.34+.66*close);
            float seam=(1.-smoothstep(.009,.037,abs(local.x-.42)))*fade;
            float abrasion=smoothstep(.411,.751,leather.r+.41*(roll.w-.5));
            float strokes=.387*(leather.x-.47)+.21*(roll.w-.516);
            dye*=1.+strokes*fade-.13*(1.-side)-.164*seam-.14*(1.-smoothstep(.088,.43,t.y));
            dye*=lerp(float3(.937,.94,.989),float3(1.088,1.048,.995),leather.r);
            spark+=float3(.048,.033,.028)*(.44+.56*ndl)*(.303+.697*abrasion)*((1.-side)*.47+.684*base)*fade;
            spark+=float3(.014,.012,.01)*bloom;
        }else{
            float fiber=(twill.g-.501)*.112+(roll.w-.51)*.115;
            float band=(roll.r-.48)*.092;
            dye*=1.+fiber*close+band*(.55+.45*close);
            // Dyed fabric picks up a little warmth along the roll.
            float fold=smoothstep(.011,.396,N.y)*(.56+.44*twill.a);
            spark+=float3(.046,.031,.032)*(fold*.49+rim*.61)*(.413+.587*ndl);
            if(kind==14)spark+=bloom*float3(.019,.013,.011)*(.66+.61*roll.w);
        }
    }else if(kind==8||kind==9){
        // Advect fibres along each lock's own length. Projection along a
        // single world axis would leave concentric whorls over curved fur.
        float longCoat=step(.24,i.tex.w)*step(8.5,kind);
        float2 uv=float2(t.x*lerp(.286,3.,longCoat),t.y*.847+.44*q.z);
        float4 crest=spindle(uv);
        float4 fold=spindle(float2(t.x*.556+.25*q.x,t.y*.69+.45*q.y));
        float stroke=.232*(crest.b-.49)+.136*(fold.b-.49);
        float seam=1.-smoothstep(.044,.151,fwidth(t.x));
        dye*=1.+stroke*(kind==9?.81:.49)*(.22+.78*close)*seam;
        if(kind==9){
            float gather=smoothstep(.061,.366,q.z);
            dye*=1.+float3(.073,.037,-.014)*(gather-.3);
            spark+=float3(.051,.044,.036)*smoothstep(.49,.79,crest.b)*(.35+.65*ndl)*close;
        }
    }else if(kind==2||kind==3){
        float4 coat=spindle(t*float2(1.,.741));
        dye*=1.+.063*close*(coat.b-.49);
        float soft=smoothstep(.042,.515,1.-saturate(dot(N,V)));
        spark+=float3(.052,.023,.009)*soft*(.12+.88*max(0.,-dot(N,L)));
    }else if(kind==6||kind==7||kind==10||kind==13){
        float4 flecks=spindle((q.xy+q.z*float2(.653,.319))*4.78);
        float bristle=smoothstep(.586,.73,flecks.a);
        float2 seam=min(t,1.-t);
        float hem=(1.-smoothstep(.017,.08,seam.y));
        spark+=(.033+.13*bristle)*hem*float3(1.,.94,.826)*(.4+.6*ndl)*close;
        dye*=1.+.113*(flecks.a-.52)*close;
    }
    dye=lerp(first,max(0.,dye),saturate(_LayerMix.x));
    fx+=spark*_LayerMix.x;
}
#endif

