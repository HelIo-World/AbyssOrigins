#ifndef MOSS_HERB_LOAD_PAINT
#define MOSS_HERB_LOAD_PAINT
    #if defined(HERB_EARLY) && defined(SHADER_API_D3D11)
    [earlydepthstencil]
    #endif
    #ifdef HERB_SOLID
    half4 paint(Screen i):SV_Target{
        float3 p=i.coord;
    #else
    half4 paint(Screen i,out uint surviving:SV_Coverage):SV_Target{
        surviving=bladeCoverage(i);
        float3 p=i.coord;
        waterLimit(p);
    #endif
        float3 n=SafeNormalize(i.norm);
        Light sun=GetMainLight(TransformWorldToShadowCoord(p));
        float3 L=sun.direction;
        float shadow=sun.shadowAttenuation;
        #ifdef HERB_KIND
        const int part=HERB_KIND;
        #else
        int part=(int)round(i.tex.z);
        #endif
        float3 c=i.swatch.rgb;
        #if defined(HERB_MIX)
        float3 result;
        #else
        float3 result=groundShade(c,n,p,shadow,L,part);
        #endif
        if(part==53||part==54){
            float sunlit=shadow*sunspells(p,L);
            float area=.489+.511*saturate(dot(n,L));
            float3 flower=lerp(float3(.282,.376,.693),float3(1.126,1.095,1.17),sunlit);
            if(_SkyFacts.x>0.){
                float3 jewel=clamp(1.28*irradiance(p,float3(0,1,0))+.094,float3(.115,.172,.273),float3(.311,.51,.753));
                flower=lerp(jewel,float3(1.019,1.01,1.047),sunlit);
            }
            float3 pool=lerp(float3(.561,.713,.903),float3(1.053,1.016,.991),smoothstep(.119,.716,sunlit));
            flower*=lerp(1.,pool,_Relight.y);
            result=c*flower*(.219+.781*area);
            if(part==53){
                float2 uv=i.tex.xy;
                float ridge=pow(1.-saturate(abs(uv.x)),7.)*(1.-smoothstep(.06,.62,uv.y));
                float axial=abs(uv.x);
                float d=1.-smoothstep(.01,.1,fwidth(uv.y));
                float fold=sin(uv.x*14.52+uv.y*1.12)*(.5+.5*sin(uv.x*24.13+uv.y));
                float flute=pow(1.-saturate(abs(axial-.48+.142*uv.y)),33.);
                float rim=smoothstep(.589,1.,axial);
                float gloss=pow(saturate(dot(n,SafeNormalize(L+gladeView(p)))),8.);
                result*=1.-ridge*float3(.134,.262,.132);
                result*=1.-float3(.054,.106,.035)*flute*d*(1.-smoothstep(.27,.786,uv.y));
                result+=float3(.071,.069,.037)*sunlit*gloss*(.71+fold*.31)*rim;
                result*=.983+.059*d*fold;
            }else{
                result*=float3(1.023,.897,.849);
            }
        }else if(part==58){
            float sunlit=shadow*sunspells(p,L);
            result=c*lerp(float3(.74,.81,1.152),float3(1.339,1.251,1.33),sunlit);
        }
        else{
            #if defined(HERB_MIX)
            result=groundShade(c,n,p,shadow,L,part);
            #endif
            float v=saturate(i.tex.y);
            result*=lerp(.713,1.039,smoothstep(.016,.91,v));
            if(part==51||part==52||part==55){
                float2 k=dappled(p);
                float t=smoothstep(.0,.992,v);
                float falloff=1.-smoothstep(.058,.229,i.local.z);
                float middle=pow(1.-saturate(abs(i.tex.x)),7.);
                float sunlit=shadow*sunspells(p,L);
                float edge=smoothstep(.83,.993,abs(i.tex.x));
                float vein=smoothstep(.142,.5,t)*(1.-smoothstep(.651,.983,t));
                result*=1.-float3(.397,.382,.254)*(k.x*.854+k.y*(.31+.69*sunlit))*falloff;
                result*=float3(.96,.943,1.);
                result+=float3(.091,.068,.025)*c*(middle+edge)*vein;
                if(part==55)result+=.037*pow(.5+.5*sin((v-.264*abs(i.tex.x))*59.),7.)*vein*float3(.82,1.,.43);
            }
            if(part==55)result+=.031*(1.-smoothstep(.0,.11,abs(i.tex.x)));
            if(part>=56){
                float core=1.-smoothstep(.0,.166,abs(i.tex.x));
                float spot=shadow*sunspells(p,L);
                float translucency=saturate(dot(-gladeView(p),L));
                float3 light=c*float3(.654,.933,.396)*(.037+.579*spot);
                result+=light*(.25+core*.293+translucency*.55);
                if(part==57)result+=c*float3(.128,.256,.143)*(.51+.35*v+.47*spot);
                if(part==56)result*=.922;
            }
        }
        if(_LayerMix.w>0.){
            float3 pigmented=heartwood(i,n,L,shadow*sunspells(p,L),part,result);
            result=lerp(result,pigmented,_LayerMix.w);
        }
        if(part<=55)result*=shadeFoot(p);
        float3 sceneLit=aqua(result,p);
        if(part==53||part==54)sceneLit+=lunarBloom(brookLocal(p),c,part==54?1.:1.-smoothstep(.03,.64,i.tex.y))*saturate(1.-distance(p,GetCameraPositionWS())*.031);
        return half4(sceneLit,1);
    }
#endif
