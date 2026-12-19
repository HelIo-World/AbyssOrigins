#ifndef MOSS_LIGHTWELL
#define MOSS_LIGHTWELL
#include "DayCycle.hlsl"
Texture2D<float4> _Gouache;
SamplerState sampler_Gouache;
Texture2D<float> _SkyOccluders;
SamplerState sampler_SkyOccluders;
Texture3D<float4> _SkyRed,_SkyBlue,_SkyGreen,_SkyVisibility;
SamplerState sampler_moss_linear_clamp;
float4 _SkyFacts,_Relight;
Texture3D<float4> _Rebound;
Texture3D<float4> _AirIntegral;
float4 _MeadowEye,_MeadowX,_MeadowY,_MeadowZ,_VeilSize;
// The scattering compute pass already works in local coordinates.
float3 brookLocal(float3 p){
    #ifdef MOSS_STUDIO
    return p-_BrookOffset.xyz;
    #else
    return p;
    #endif
}
float4 airIntegral(float3 p){
    float3 path=brookLocal(p)-_MeadowEye.xyz;
    float depth=max(.001,dot(path,_MeadowZ.xyz));
    float x=dot(path,_MeadowX.xyz)/(depth*dot(_MeadowX.xyz,_MeadowX.xyz));
    float y=dot(path,_MeadowY.xyz)/(depth*dot(_MeadowY.xyz,_MeadowY.xyz));
    float3 uv=float3(.5+.5*x,.5+.5*y,sqrt(saturate(depth/_VeilSize.w)));
    return _AirIntegral.SampleLevel(sampler_moss_linear_clamp,uv,0);
}
float4 _GardenFlags;
float4 _GardenDawn;
float3 vaultCoord(float3 p){return saturate((brookLocal(p)+float3(22.,2.,14.))/float3(44.,22.,44.));}
float4 visibility(float3 p){
    return _SkyVisibility.SampleLevel(sampler_moss_linear_clamp,vaultCoord(p),0);
}
float4 diffuseTransfer(float3 uvw){
    float4 field=_Rebound.SampleLevel(sampler_moss_linear_clamp,uvw,0);
    return float4(field.rgb*field.rgb*.125,field.a);
}
float3 irradiance(float3 p,float3 n){
    float3 t=vaultCoord(p+n*.284);
    float4 coeff=float4(1.,n);
    float3 daylight=max(float3(
        dot(_SkyRed.SampleLevel(sampler_moss_linear_clamp,t,0),coeff),
        dot(_SkyGreen.SampleLevel(sampler_moss_linear_clamp,t,0),coeff),
        dot(_SkyBlue.SampleLevel(sampler_moss_linear_clamp,t,0),coeff)),.004);
    if(_Relight.x>0.){
        float4 b=diffuseTransfer(t);
        daylight+=_Relight.x*b.rgb;
    }
    return daylight;
}
float2 roofCoord(float3 p){return (brookLocal(p).xz-p.y*float2(.3367,-.1642)/.9272+float2(32.,29.))/64.;}
float roofHeight(float2 t){return _SkyOccluders.SampleLevel(sampler_SkyOccluders,t,0);}
float4 tap(float2 uv,float level){return _Gouache.SampleLevel(sampler_Gouache,uv,level);}
float2 projection(float3 p,float3 L){return p.xz-p.y*L.xz/max(.22,L.y);}
// A few shaped clearings in the crown share sun space with the moving
// flecks, the static blocker volume, the water and the airborne dust.
float crownWindow(float2 t,float drift){
    float2 a=t-float2(-1.54,.146);
    float2 b=t-float2(-4.66,5.91);
    float2 c=t-float2(5.1,6.93);
    float2 d=t-float2(10.83,15.73);
    float2 e=t-float2(-10.1,20.17);
    float edge=dot(a*float2(.442,.396),a*float2(.442,.396));
    float grove=dot(float2(b.x+.65*b.y,b.y)*float2(.184,.282),float2(b.x+.65*b.y,b.y)*float2(.184,.282));
    float creek=dot(float2(c.x+.34*c.y,c.y)*float2(.221,.218),float2(c.x+.34*c.y,c.y)*float2(.221,.218));
    float hill=dot(d*d,float2(.079,.094));
    float mist=dot(e*e,float2(.051,.064));
    float outside=smoothstep(.596,.879,drift+.024*sin(t.x*3.2+t.y));
    float2 r=t-float2(-.7,12.17);
    float gap=dot(r*r,float2(.128,.204));
    float window=min(min(min(grove,creek),edge),min(hill,min(mist,gap)))-.397;
    window+=.26*sin(t.x*.73+t.y*.538)+.151*sin(t.x*1.45-t.y*1.692);
    float openness=1.-smoothstep(-.135,1.017,window+.965*(.52-drift));
    return max(openness,outside*.83);
}
float sunspells(float3 p,float3 L){
    if(_SkyFacts.z<.5)return 1.;
    float2 t=projection(brookLocal(p),L);
    float time=_MossTime;
    float2 shift=float2(.022*sin(time*.724+t.x*.76),.029*cos(t.y*.73+time*.945));
    float4 clusters=tap(t*.0193+float2(.362,.649),2.81);
    float4 holes=tap(t*.0722+shift*.19+float2(.243,.132),2.53);
    float4 strokes=tap(t*.0484+shift*.24+float2(-.02,.09),1.77);
    float u=clusters.x*.564+holes.x*.216+clusters.y*.109+strokes.z*.137;
    float core=smoothstep(.342,.511,u+.043*smoothstep(6.,15.,t.y));
    float fraction=smoothstep(.272,.444,strokes.a*.39+holes.r*.55+.147*holes.g);
    float wide=.104+.896*max(.114,core)*(.53+.47*fraction);
    if(_Relight.y>0.){
        float clear=crownWindow(t,.51*clusters.y+.49*holes.b);
        float leaves=smoothstep(.34,.526,strokes.w*.621+holes.y*.313+.087*clusters.z);
        float shafts=clear*(.7+.3*leaves);
        float openings=smoothstep(.555,.69,u+.041*strokes.y);
        float key=saturate(shafts+.58*openings);
        wide=lerp(wide,saturate(.036+wide*(.164+key*.971)),_Relight.y);
    }
    return wide;
}
#endif

