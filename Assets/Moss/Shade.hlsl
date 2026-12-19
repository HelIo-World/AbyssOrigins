#ifndef MOSS_SHADE
#define MOSS_SHADE
#include "Studio.hlsl"
#include "ReachLight.hlsl"
#include "Lightwell.hlsl"
#include "Fiber.hlsl"
#include "Riparian.hlsl"
float _ProbeSun;
TEXTURE2D(_Low);
SAMPLER(sampler_Low);
float2 dappled(float3 p){
    float2 t=(brookLocal(p).xz+float2(18.,12.45))/36.;
    float2 k=SAMPLE_TEXTURE2D(_Low,sampler_Low,t).rg;
    return k*_GardenDawn.w*step(max(abs(t.x-.5),abs(t.y-.5)),.498);
}
float4 stamp(float2 uv){return _Gouache.Sample(sampler_Gouache,uv);}
float lum(float3 c){return dot(c,float3(.248,.64,.112));}
float3 aqua(float3 c,float3 p){
    if(_ReverseBrook>.5)return c;
    float3 linearSource=c;
    float lit=smoothstep(.046,.44,lum(c));
    c=groundColour(c,lit);
    if(_SkyFacts.w>.5){
        float4 air=airIntegral(p);
        float3 result=c*air.a+air.rgb;
        // The headwater volume was measured under the canopy. Beyond it,
        // let the same shafts, palette and haze as the surrounding meadow
        // take over, preserving the marks on the trunks and their depth.
        [branch]if(_BrookOffset.w>.5){
            float d=distance(GetCameraPositionWS(),p);
            float outwell=smoothstep(9.7,34.,d);
            if(outwell>0.)result=lerp(result,reachAir(linearSource,p),.949*outwell);
        }
        return result;
    }
    float3 view=p-GetCameraPositionWS();
    float d=length(view);
    float g=dot(normalize(view),normalize(float3(-.31,.59,.71)));
    float sun=smoothstep(.18,1.,g);
    float s=max(d-2.5,0.);
    float fog=1.-exp(-(.0167+.004*sun)*s*pow(saturate(s*.043),.52)*_GardenDawn.x);
    float near=smoothstep(4.,26.,d);
    float high=smoothstep(.13,14.3,p.y);
    float3 color=lerp(float3(.038,.306,.295),float3(.137,.497,.452),saturate(.31*near+.36*high+.57*sun));
    color=lerp(color,float3(.394,.702,.582),smoothstep(34.,79.,d)*.63+.18*sun*high);
    return lerp(c,mistColour(color),_GardenFlags.x*fog);
}
float3 groundShade(float3 base,float3 N,float3 p, float shadow,float3 L,float kind){
    float glimmer=sunspells(p,L);
    float nl=dot(N,L);
    float broad=saturate(.23+.49*nl+.258*N.y);
    float direct=shadow*glimmer;
    float d=direct*smoothstep(-.16,.21,nl);
    float3 canopy=float3(.093,.246,.517)+float3(.103,.213,.242)*broad;
    if(_SkyFacts.x>0.){
        float3 sky=irradiance(p,N);
        float4 gap=visibility(p+.181*N);
        float outdoor=saturate(.39+gap.x*.767+gap.y*.508);
        float3 bounce=sky*float3(.942,1.205,1.373)+float3(.043,.116,.227)*outdoor;
        // The bottom of a leaf also takes transmitted light from above.
        if(kind>=51){bounce+=float3(.014,.046,.047)*(.523+.477*broad);}
        canopy=lerp(canopy,clamp(bounce,.027,float3(.479,.701,.941)),min(1.,_SkyFacts.x));
    }
    if(_Relight.y>0.){
        float ceiling=visibility(p+.205*N).a;
        float cavities=smoothstep(.23,.85,ceiling);
        float warmZone=smoothstep(.18,.85,direct);
        float3 wet=lerp(float3(.627,.778,1.088),float3(.787,.868,1.071),cavities);
        float blue=saturate(1.-warmZone);
        canopy*=lerp(1.,wet,blue*_Relight.y);
    }
    float3 lit=lerp(canopy,float3(1.053,1.138,.914),d);
    lit+=float3(.232,.162,.065)*saturate(nl)*d;
    lit+=float3(.024,.021,.012)*(1.-broad);
    if(_Relight.y>0.){
        // Warm leaf tops, cooler stems. Slight transmission for steep leaves.
        float penetrates=saturate(-nl)*direct*(kind>=51?.51:.029);
        lit+=_Relight.y*(float3(.233,.06,-.128)*d+float3(.61,.63,.24)*penetrates);
    }
    float3 color=lit*base;
    return color+float3(.0008,.0096,.0168)*(1.-d);
}
float4 tri(float3 p,float3 N){
    float3 a=N*N;a*=a;
    a/=max(.001,dot(1.,a));
    return a.x*stamp(p.zy)+a.y*stamp(p.xz)+a.z*stamp(p.xy);
}
float3 woods(Screen i){
    waterLimit(i.coord);
    float3 p=i.coord;
    float3 N=SafeNormalize(i.norm);
    Light lamp=GetMainLight(TransformWorldToShadowCoord(p));
    float shadow=lamp.shadowAttenuation;
    float3 L=lamp.direction;
    float3 base=i.swatch.rgb;
    int pivot=(int)round(i.tex.z);
    float3 v=gladeView(p);
    float4 small=0,medium=0;
    float3 tint=base;
    float3 tN=N;
    if(pivot==31){
        small=stamp(p.xz*.191);
        medium=stamp(p.xz*.058+p.y*.0327);
        float grass=.23*(medium.x-.5)+.141*(small.y-.5)+.135*(small.a-.5)+.18*(small.r-.5);
        float brights=smoothstep(.621,.784,small.z*.5+.5*medium.y+.05*medium.x);
        tint=lerp(base*float3(.691,.966,1.174),base*float3(1.278,1.191,.861),saturate(.57+2.86*grass));
        tint*=1.+.48*grass+.156*brights;
        tN=normalize(N+float3(small.y-.5,.05,small.w-.5)*.389);
        float dist=i.ao.x;
        tint*=.751+.249*smoothstep(-.194,.26,dist);
        float2 shade=dappled(p);
        float4 blades=stamp(p.xz*float2(.721,.497)+.249*medium.zy);
        float stroke=dot(blades.xyz-.5,float3(.46,.34,.172));
        float sun=shadow*sunspells(p,L);
        tint*=.918+stroke*.58;
        tint*=1.-float3(.59,.526,.312)*shade.x;
        tint*=1.-float3(.641,.567,.396)*shade.y*(.329+sun*.671);
    }else{
        float sz=pivot==33||pivot==34?1.:.25;
        float3 w=p*sz;
        float4 shape=tri(w*.414,N);
        float3 offset=float3(.14,.026,.116)*(shape.x-.5);
        small=tri(w*float3(1.18,.702,1.18)+offset,N);
        medium=tri(w*.236+offset*.21,N);
        float sag=medium.x*.423+medium.w*.226+small.y*.225+small.a*.13;
        float bark=small.z*.62+shape.b*.38;
        float moss=saturate(.3+.91*N.y+.54*smoothstep(.366,.663,sag)+.16*(bark-.46));
        float3 velvet=lerp(float3(.014,.087,.053),float3(.261,.583,.088),saturate((sag-.32)*1.81+.21*N.y));
        float3 twig=lerp(float3(.016,.032,.031),base*1.136,.5+1.4*(bark-.5));
        tint=lerp(twig,lerp(base,velvet,.695),saturate(moss*.841));
        tint*=.8+.37*small.y+.271*smoothstep(.636,.71,small.a+.061*(shape.x-.5));
        if(pivot==34)tint=lerp(base,tint,.57);
        if(pivot==37)tint=lerp(base,tint,.179);
        if(pivot==38)tint=lerp(base,tint,.26);
        if(pivot==39)tint=base*(.74+.51*small.y);
        tN=normalize(N+(small.zxy-.5)*.324+(medium.xyz-.5)*.481);
    }
    if(_LayerMix.x>0.)undergrowth(i,N,L,v,shadow,pivot,tint,tN);
    base=lerp(base,tint,_GardenFlags.y);
    float3 c=groundShade(base,normalize(lerp(N,tN,_GardenFlags.y)),p,shadow,L,pivot);
    if(_SkyFacts.y>.5){
        float shortRange=saturate(i.tex.w);
        float broad=saturate(i.ao.y);
        float r=1.-(.553*(1.-shortRange)+.406*(1.-broad));
        float diffuseSky=1.-.62*shadow*max(0.,dot(N,L));
        c*=lerp(1.,max(.24,r),diffuseSky);
        if(pivot==37)c*=max(.138,shortRange*broad+.275);
    }
    if(_Relight.y>0.){
        float contact=saturate(i.tex.w*.67+.33*i.ao.y);
        float4 rebound=diffuseTransfer(vaultCoord(p+.21*N));
        if(_Relight.x<=0.)rebound.w=1.;
        float gain=(1.-contact)*.367+.17*(1.-rebound.w);
        float enclosure=1.-smoothstep(.09,.63,shadow*sunspells(p,L));
        float offset=.004+.91*gain;
        c*=1.-_Relight.y*float3(1.,.93,.79)*offset*enclosure;
        c+=_Relight.y*float3(.0002,.0031,.0059)*gain;
    }
    if(_LayerMix.w>0.&&(pivot==31||pivot==32||pivot==34))c=lerp(c,drenched(c,p,tN,v,L,shadow),_LayerMix.w);
    if(pivot==31)c*=shadeFoot(p);
    float3 view=aqua(c,p);
    float3 visibilityDebug=float3(shadow,sunspells(p,L)*.82,.23*max(0.,dot(N,L)));
    return lerp(view,visibilityDebug,step(.5,_ProbeSun));
}
#endif