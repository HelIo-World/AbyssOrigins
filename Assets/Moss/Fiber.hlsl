#ifndef MOSS_FIBER
#define MOSS_FIBER
TEXTURE2D(_Bast);
SAMPLER(sampler_Bast);
SamplerState sampler_moss_trilinear_repeat;
float4 barkFacet(float2 st){return _Bast.Sample(sampler_moss_trilinear_repeat,st);}
float4 barkSample(float2 st){return SAMPLE_TEXTURE2D(_Bast,sampler_Bast,st);}
float4 barkTri(float3 p,float3 N){
    float3 a=N*N;a*=a;
    a/=max(.0001,dot(1.,a));
    return a.x*barkFacet(p.zy)+a.y*barkFacet(p.xz)+a.z*barkFacet(p.xy);
}
void undergrowth(Screen i,float3 N,float3 L,float3 V,float shadow,int id,inout float3 dye,inout float3 normal){
    float3 p=i.coord;
    float d=length(GetCameraPositionWS()-p);
    float detail=1.-smoothstep(9.,28.,d);
    float3 previous=dye;
    float3 bent=normal;
    if(id==31){
        // Signed bank distance originates in the terrain process. Keep a
        // cool damp band on the inside of the bend, warm tips at its crest.
        float4 cut=barkSample(p.xz*.741);
        float4 chip=barkSample(p.xz*1.81+.031*cut.xy);
        float bank=i.ao.x+.139*(cut.b-.5)+.035*(chip.a-.42);
        float water=1.-smoothstep(-.19,.11,bank);
        float earth=1.-smoothstep(.02,.31,bank);
        float3 soil=lerp(float3(.053,.049,.034),float3(.366,.291,.143),saturate(.2+.84*cut.b));
        soil*=.684+.59*chip.a+.19*cut.y;
        soil=lerp(soil,soil*float3(.473,.774,.85),water);
        dye=lerp(dye,soil,earth*(.56+.29*water));
        dye*=1.+.22*(cut.a-.76)+.109*(cut.b-.557);
        float specks=smoothstep(.73,.955,chip.w)*smoothstep(.57,.67,cut.z);
        dye+=float3(.074,.051,.02)*specks*(1.-water);
        bent=SafeNormalize(normal+float3(cut.b-.471,.0,chip.a-.484)*.24*earth);
    }else if(id>=32 && id<=37){
        bool tree=id==32||id==35||id==36;
        float4 large=barkTri(p*float3(.212,.169,.212),N);
        float4 vein=barkTri(p*float3(.482,.352,.482)+.023*(large.baa-.45),N);
        float4 cut=barkTri(p*float3(1.277,1.061,1.277),N);
        // Tube coordinates follow the arc length of the bough. Wrapped
        // triangles at the seam use world projection instead of pinching.
        float2 st=i.tex.xy;
        float segment=fwidth(st.x);
        float safe=1.-smoothstep(.025,.102,segment);
        
        float4 fiber=barkSample(float2(st.x*4.,st.y*.284));
        float path=tree?lerp(vein.r,fiber.r,.765*safe):cut.r;
        float fracture=tree?lerp(vein.g,fiber.g,.69*safe):cut.g;
        float crown=saturate(.31+.85*N.y+1.27*(large.b-.557)+.333*(vein.z-.557)+.174*(cut.a-.72));
        if(id==33)crown=saturate(crown+.178);
        if(id==37)crown*=.54;
        float moss=smoothstep(.201,.691,crown+.32*(path-.443));
        float groove=smoothstep(.075,.477,path);
        float3 rind=lerp(float3(.023,.021,.022),float3(.148,.097,.056),saturate(path+.512*(fracture-.513)+.167*(large.z-.557)));
        if(!tree)rind=lerp(float3(.032,.043,.049),float3(.154,.158,.125),saturate(.223+.557*vein.z+.487*(large.z-.5)));
        rind=rind*(.735+.34*groove+.21*fracture)+float3(.006,.01,.006);
        float3 trunk=lerp(rind,previous,tree?.39:.234);
        trunk*=.798+.383*path+.206*(vein.r-.48);
        float adaxial=smoothstep(.383,.843,vein.b*.576+cut.b*.27+cut.a*.162+.1*N.y);
        float3 carpet=lerp(previous*float3(.65,.736,.921),previous*float3(1.205,1.141,.889),adaxial);
        float tips=smoothstep(.82,1.12,cut.a+.3*(vein.z-.626));
        float erosion=smoothstep(.38,.82,fracture)*(.52+.48*groove);
        carpet*=.859+.234*path+.122*(cut.w-.766)+.089*erosion;
        carpet+=float3(.047,.048,.019)*tips*(.29+.71*crown);
        float lichen=smoothstep(.632,.801,vein.b+.11*(cut.b-.5)+.097*(cut.a-.76));
        trunk=lerp(trunk,lerp(float3(.068,.118,.082),float3(.227,.3,.127),cut.a),lichen*.327);
        dye=lerp(trunk,carpet,moss);
        dye*=.711+.35*groove+.23*(large.b-.557);
        if(id==37)dye=lerp(previous,dye,.23);
        float3 tangent=SafeNormalize(float3(N.z,.09,-N.x));
        bent=SafeNormalize(N+(normal-N)*.797+tangent*(path-.48)*(.357-.156*moss)+float3(.03,cut.a-.45,0)*.232);
        // Short reflected strokes on wet, upward-facing steps and roots.
        float glint=pow(saturate(dot(bent,SafeNormalize(L+V))),21.);
        dye+=float3(.073,.12,.11)*glint*(1.-moss)*(.35+.65*erosion)*shadow;
    }else if(id==39){
        float4 reed=barkTri(p*float3(2.1,.72,2.1),N);
        dye*=.991+.32*(reed.x-.49)+.15*(reed.g-.41)+.21*(reed.a-.76);
        float chips=smoothstep(.584,.741,reed.z+.19*(reed.w-.44));
        dye+=chips*float3(.067,.041,.024)*smoothstep(.08,.51,N.y);
    }
    float a=saturate(_LayerMix.x)*(.26+.74*detail);
    dye=max(0.,lerp(previous,dye,a));
    normal=SafeNormalize(lerp(normal,bent,a));
}
#endif

