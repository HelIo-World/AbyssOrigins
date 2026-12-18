Shader "Moss/LayerSky/Stratum" {
Properties {
    [NoScaleOffset] _Bristles ("Gouache", 2D) = "gray" {}
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+13" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 #include "../Studio.hlsl"
 #include "../DetailCoverage.hlsl"
 #include "Pulse.hlsl"
float _ReliefPair;
TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
float4 pigments(float2 q,float mip){
    return SAMPLE_TEXTURE2D_LOD(_Bristles,sampler_Bristles,q,mip);
}
Source shiftRock(Source a){
    float t=_SkyState.x;
    float2 uv=a.tex.xy;
    if(abs(a.tex.z-188.)<.25){
        // Ripple across the free falling part only. Never dislodge the brim.
        float j=a.tex.w;
        float arc=smoothstep(.014,.212,uv.y)*(1.-smoothstep(.915,1.,uv.y));
        float phase=uv.y*16.11-5.98*t;
        float dx=.123*sin(.754*phase+uv.x)-.069*sin(.411*phase);
        float dz=.169*cos(.51*phase+uv.x*7.77+j*19.9)+.091*sin(phase+2.1*uv.x);
        // Thin sheets bend together rather than turning into corkscrews.
        float side=sin(phase*.83+8.6*j)*.108;
        a.xyz.xz+=arc*lerp(float2(dx,dz),float2(side,.91*dx),saturate(j));
    }else if(abs(a.tex.z-190.)<.25){
        float w=sin(a.xyz.x*3.+1.23*a.xyz.z-4.963*t);
        float flutter=sin(9.8*t+a.xyz.z*7.1+a.tex.w*5.8);
        float lift=smoothstep(.053,.324,a.xyz.y);
        a.xyz.y+=(.071*w+.053*cos(t*2.813+a.xyz.z*6.))*saturate(1.8-uv.y)
                  +(.154*w+.139*flutter)*lift;
        a.xyz.xz+=float2(w,flutter)*(.081*lift);
    }else if(abs(a.tex.z-189.)<.25&&a.tex.w<1.){
        a.xyz.y+=.18*brinePulse(t,a.tex.w)*exp2(-dot(uv,uv)*3.);
    }
    return a;
}
Screen shape(Source a){return skin(shiftRock(a));}
float4 stoneShadow(Source a):SV_POSITION{return forShadow(shiftRock(a));}
float3 strata(Screen i,float3 N,float3 V,float3 L,float lit,int id,float mip){
    float3 p=i.local;
    float h=dot(p.xz,float2(.9231,-.6164));
    float2 base=float2(p.x+.587*p.z,p.y+.259*p.z-.152*p.x);
    float4 macro=pigments(base*.0697,mip);
    float4 scratch=pigments(base*float2(.2231,.3121)+macro.yw*.081,mip+2.05);
    float4 dye=pigments(base*float2(.546,.432)+scratch.zx*.037,mip+3.114);
    float4 streak=silkLevel(float2(.097*h,.026*p.y)+.054*macro.rg,mip);
    float stain=.348*macro.x+.213*scratch.a+.214*macro.b+.225*streak.r;
    float veins=sin(.346*h+3.23*macro.r+1.136*scratch.b+p.y*2.13);
    float width=.142+.175*smoothstep(.618,3.16,mip);
    float quartz=(1.-smoothstep(.0,width,abs(veins-.46)))*(.142/width);
    float hollows=smoothstep(.497,.718,.38*scratch.r+.294*macro.b+.326*dye.a);
    float pores=smoothstep(.64,.847,.493*dye.g+.241*scratch.b+.266*dye.a);
    float cut=saturate((.673+.26*macro.r+.218*scratch.a)*(.92+.179*dye.x));
    float3 tint=i.swatch.rgb;
    float diff=dot(N,L);
    float rim=pow(saturate(1.-dot(N,V)),3.71);
    float facing=saturate(dot(N,SafeNormalize(V+L)));
    float facet=pow(facing,67.);
    float grazing=pow(saturate(.49+.51*reflect(-V,N).y),7.);
    float ao=.47+.346*i.ao.x+.184*i.ao.y;
    float3 b=0.;
    if(id==180||id==181){
        float chip=smoothstep(.551,.731,.571*scratch.g+.377*streak.g+.219*dye.b);
        float plate=smoothstep(.513,.711,.521*macro.g+.479*scratch.r);
        tint*=.679+.413*stain+.222*plate-.16*hollows+.197*chip-.123*pores;
        tint+=float3(.046,.081,.073)*(quartz*(.156+.431*chip)+streak.g*.132);
        tint=lerp(tint,tint*float3(.73,1.193,.93),.43*chip);
        b+=float3(.085,.164,.172)*(.518*grazing+.313*rim)*(.229+.908*chip);
        b+=float3(.447,.573,.728)*facet*(.113+.593*chip)*lit;
    } else if(id==182||id==184){
        float crag=.437*streak.g+.37*scratch.x+.193*macro.b;
        float wet=smoothstep(.442,.911,crag);
        tint*=.638+.487*stain+.29*wet-.244*hollows+.148*dye.a;
        float ferric=smoothstep(.462,.63,.156*scratch.a+.256*macro.g+.588*streak.a);
        float3 patina=lerp(float3(.25,.664,.491),float3(.528,.269,.116),ferric);
        tint=lerp(tint,patina,.126*hollows*(1.-wet));
        tint+=quartz*float3(.126,.084,.043)*(.169+.792*wet);
        b+=float3(.484,.667,.697)*(facet*(.21+.69*wet)*lit+.167*rim*wet);
    }else if(id==183||id==185){
        // Calcite: warm bottom, short mirror edges and cool transport
        // through the thinner plates facing away from the key.
        float glimmer=smoothstep(.385,.77,.271*macro.z+.39*streak.g+.339*dye.g);
        tint*=.781+.26*glimmer+.141*scratch.r;
        float translucency=pow(saturate(-dot(L,V)),3.3)*saturate(.5-.5*diff);
        float3 sheen=layerSkyRay(i.coord,reflect(-V,N));
        b+=tint*(.126+.227*translucency)+(.061+.283*rim)*sheen;
        b+=float3(.653,.932,.921)*(.771*facet+.137*grazing)*(.25+.75*lit);
        b+=float3(.079,.134,.141)*(.362*quartz+glimmer);
    }else{
        tint*=.656+.49*stain+.167*hollows+.194*scratch.b;
        b+=float3(.068,.157,.037)*saturate(-dot(N,L));
    }
    float sky=saturate(.58+.417*N.y+.054*diff);
    float3 fill=lerp(float3(.307,.414,.524),float3(.581,.723,.845),sky);
    float key=smoothstep(-.114,.208,diff)*lit*(.604+.396*saturate(diff));
    float3 direct=lerp(fill,float3(1.41,1.27,1.062),key);
    return max(0.,tint*(direct*ao*cut)+b*(.579+.421*ao));
}
float3 falling(Screen i,float lit,float mip){
    float t=_SkyState.x;
    float v=i.tex.y;
    float u=i.tex.x;
    float fillet=i.tex.w;
    // v is travel time, not height. Advect the folds, gaps and fine spray
    // together, with the thinnest outer runs faster and generally lighter.
    float clock=v-t*(.354+.038*fillet);
    float lane=u*lerp(.413,.092,fillet)+1.71*fillet;
    float4 roll=silkLevel(float2(.313*lane,clock*.235),mip+.69);
    float warp=.046*(roll.g-.5)+.014*sin(6.7*clock+u*4.2);
    float4 runs=silkLevel(float2(lane+warp,.739*clock),mip+.39);
    float4 spray=silkLevel(float2(1.81*lane+.027*runs.y,1.687*clock),mip+1.21);
    float4 veilBreak=pigments(float2(1.17*lane+warp,clock*2.714),mip+.81);
    float wide=.31*roll.b+.26*runs.r+.23*runs.a+.2*veilBreak.g;
    float veil=smoothstep(.38,.685,wide);
    float rim=smoothstep(.71,1.,abs(u));
    float split=smoothstep(.43,.689,.577*runs.y+.27*spray.a+.153*roll.g);
    float edge=1.-smoothstep(.037,.097,abs(wide-.593));
    float mist=smoothstep(.714,1.,v+.065*spray.b);
    float contact=1.-smoothstep(.12,.55+.914*veilBreak.b,i.local.y);
    float3 glass=lerp(float3(.027,.185,.183),i.swatch.rgb*.534,.264+.581*veil);
    float3 foam=lerp(float3(.32,.62,.543),float3(.843,.949,.773),veil);
    float white=saturate(.058+split*(.22+.547*veil)+.092*spray.g+.183*rim+.253*fillet);
    float3 p=lerp(glass,foam,white);
    p+=float3(.119,.173,.134)*edge*(.33+.67*split);
    p=lerp(p,float3(.651,.826,.653),mist*(.25+.451*runs.g));
    p=lerp(p,float3(.814,.959,.773),contact*(.69+.308*spray.g));
    return p*(.838+.162*lit);
}
float3 froth(Screen i,float mip){
    float t=_SkyState.x;
    float2 q=i.tex.xy;
    float4 crest=silkLevel(float2(q.x*2.,q.y*.53-t*.36),mip);
    float4 bubbles=silkLevel(i.local.xz*.263+.121*crest.rg+float2(-.043,.062)*t,mip+.41);
    float drips=smoothstep(.347,.706,crest.b*.483+bubbles.b*.517);
    return lerp(i.swatch.rgb*.81,float3(.786,.928,.627),.196+.61*drips+.186*crest.a);
}
float3 liquid(Screen i,float3 V,float3 L,float lit,int id,float mip){
    float t=_SkyState.x;
    float2 q=i.tex.xy;
    float4 p=silkLevel(q*.0947+t*float2(-.016,.027),mip);
    float4 r=silkLevel(q*.302+float2(.035,-.053)*t+p.gb*.069,mip+.67);
    float radial=length(q);
    float hot=id==189&&i.tex.w<1.?brinePulse(t,i.tex.w):0.;
    float swell=(.052+.079*hot)*cos(radial*8.62-t*5.348+3.*p.r);
    float2 offset=.163*(p.xz-.5)+.213*(r.yz-.5)+q/max(.06,radial)*swell;
    float3 n=normalize(float3(offset.x,1.,offset.y));
    float3 shine=layerSkyRay(i.coord,reflect(-V,n));
    float glint=pow(saturate(dot(n,SafeNormalize(V+L))),124.);
    float bank=pow(saturate(1.-dot(V,n)),3.);
    float foam=smoothstep(.617,.84,.613*p.b+.387*r.b);
    float3 dye=lerp(i.swatch.rgb,float3(.396,.527,.142),.15*foam);
    float3 under=id==189?float3(.082,.274,.196):float3(.194,.321,.046);
    float3 col=dye*(.723+.329*lit+.327*r.r)+under*(.241+.214*p.r+hot);
    col=lerp(col,shine,.128+.363*bank);
    col+=float3(.314,.386,.218)*(foam+.746*glint);
    if(id==187){
        // Roots of the five chutes, in local pool space. Short broken
        // foam lines spread from the impact, leaving open water between.
        float2 delta=i.local.xz+float2(1.04,3.77);
        float mainDist=length(delta*float2(.69,1.17))-2.21;
        float secondary=length(float2(abs(i.local.x-.15)-5.95,i.local.z+3.67))-.72;
        float spread=min(mainDist,secondary)+.64*(p.g-.5)+.29*r.r;
        float wash=1.-smoothstep(.17,2.49,spread);
        float surge=cos(9.83*spread-4.97*t+1.871*p.b);
        float crest=smoothstep(.56,.98,.58*surge+.65*r.b);
        float bubbles=smoothstep(.38,.72,.58*r.r+.42*r.b);
        float froth=wash*(.124+.493*crest+.364*bubbles*wash);
        col=lerp(col,float3(.672,.874,.634),froth);
    }
    return col;
}
half4 paint(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(_ReliefPair,i.pos.xy);
    waterLimit(i.coord);
    float3 V=gladeView(i.coord);
    float3 N=SafeNormalize(i.norm);
    N=dot(N,V)<0.?-N:N;
    Light key=GetMainLight(TransformWorldToShadowCoord(i.coord));
    float3 L=key.direction;
    float lit=key.shadowAttenuation;
    int id=(int)round(i.tex.z);
    // A one metre brush stroke needs a different band than a 15 cm brush.
    // Recover pixel footprint analytically so MSAA centroid interpolation on
    // steep facets cannot introduce a salt-and-pepper shimmer in the mip.
    float range=max(.01,distance(GetCameraPositionWS(),i.coord));
    float span=2.*range/max(1.,_ScaledScreenParams.y*abs(UNITY_MATRIX_P[1][1]));
    float mip=log2(max(.011,span)*53.14)+.53*(1.-saturate(dot(N,V)));
    float3 rgb=0.;
    if(id==188)rgb=falling(i,lit,max(.23,.71*mip));
    else if(id==190)rgb=froth(i,max(.1,mip+1.27));
    else if(id>=187)rgb=liquid(i,V,L,lit,id,max(.1,mip+.593));
    else rgb=strata(i,N,V,L,lit,id,mip);
    return half4(min(1.12,reachAir(rgb,i.coord)),1.);
}
half rockDepth(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(_ReliefPair,i.pos.xy);
    return onlyDepth(i);
}
half4 rockNormal(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(_ReliefPair,i.pos.xy);
    return flatNormal(i);
}
half4 rockShade(float4 pos:SV_POSITION,out uint mask:SV_Coverage):SV_Target{
    // Only the near shelf casts a shadow. Fade its texels before releasing it.
    mask=detailCoverage(_ReliefPair,pos.xy);
    return 0;
}
 ENDHLSL
 Pass {
    Name "Vitreous fault"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment paint
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    ENDHLSL
 }
 Pass {
    Name "Depth"
    Tags {"LightMode"="DepthOnly"}
    Cull Off ZWrite On ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment rockDepth
    ENDHLSL
 }
 Pass {
    Name "Normal"
    Tags {"LightMode"="DepthNormals"}
    Cull Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment rockNormal
    ENDHLSL
 }
 Pass {
    Name "Shadow"
    Tags {"LightMode"="ShadowCaster"}
    Cull Off ColorMask 0
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex stoneShadow
    #pragma fragment rockShade
    ENDHLSL
 }
}
}
