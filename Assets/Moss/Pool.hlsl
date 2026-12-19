#ifndef MOSS_RIPPLES
#define MOSS_RIPPLES
#include "ShallowWake.hlsl"
Texture2D<float4> _SkyBelow;
float edgeShape(float2 p){
    float4 a=stamp(p*.413+float2(.16,.71));
    float4 b=stamp(p*.294+float2(.07,.34));
    float2 field=float2(lerp(a.y,a.x,.57),lerp(b.z,b.x,.59));
    float r=abs(field.x+.64*field.y-.82);
    return 1.-smoothstep(.006,.027+.48*max(.006,fwidth(r)),r);
}
// The sun map stores heights. Where an overhanging trunk ends, a single
// comparison can step from a high branch straight to the riverbed. Filter
// visibility in fixed sun space so the penumbra stays put as the view moves.
float brookCanopy(float3 p){
    const float cells=128.; // 64 m chart, one control point every half metre
    float2 t=roofCoord(p)*cells;
    float2 center=floor(t)+.5;
    float2 f=t-center;
    // Quadratic B-spline weights meet with a continuous slope at cell edges.
    float2 a=.5*(.5-f)*(.5-f);
    float2 b=.75-f*f;
    float2 c=.5*(.5+f)*(.5+f);
    float3 wx=float3(a.x,b.x,c.x);
    float3 wy=float3(a.y,b.y,c.y);
    float sunlit=0.;
    [unroll]for(int y=0;y<3;y++){
        [unroll]for(int x=0;x<3;x++){
            float2 uv=(center+float2(x-1,y-1))/cells;
            sunlit+=wx[x]*wy[y]*smoothstep(-.09,.31,p.y-roofHeight(uv));
        }
    }
    return sunlit;
}
float3 rippleLight(Screen i,float3 p,float3 v,Light sun,float2 pixel,float t){
    float zEye=LinearEyeDepth(i.pos.z,_ZBufferParams);
    float dist=LinearEyeDepth(SampleSceneDepth(pixel),_ZBufferParams);
    float depth=max(.0,dist-zEye);
    float fade=smoothstep(.019,.186,depth);
    float2 flow=normalize(float2(i.ao.x,1.));
    // Shear the short-wave coordinates by the centreline; a pair of swells
    // and a faster capillary cross-ripple travel at different speeds.
    float2 map=brookLocal(p).xz;
    float2 s=map+flow*(t*.127);
    float2 span=float2(i.tex.x,i.tex.y+t*.269);
    float4 g=stamp(s*.127+span*.022);
    float4 f=stamp(span*float2(.103,.317)+t*float2(.007,.014)+g.xz*.054);
    float4 h=stamp(map*float2(.044,.161)-float2(.007,.014)*t+g.xz*.031);
    // Outside the local bake the surface continues along its authored
    // centreline. A zero shoreline distance would make the entire far stream
    // appear to break into foam at the last row of the current map.
    float4 bedFlow=currentAt(map,.342);
    float chart=smoothstep(.08,1.75,chartMargin(map));
    float bankWidth=max(.0,i.ao.y-abs(i.tex.x));
    bedFlow=lerp(float4(-flow,min(.63,depth),bankWidth),bedFlow,chart);
    float current=_LayerMix.w*_Pond.y;
    float2 along=bedFlow.xy;
    float2 crossFlow=float2(-along.y,along.x);
    float t0=frac(.344*t+.079*g.y);
    float t1=frac(t0+.5);
    float2 head=map*.61+.094*g.xz;
    float4 tideA=stamp(head-.436*along*(t0-.5));
    float4 tideB=stamp(head-.436*along*(t1-.5));
    float4 tide=lerp(tideA,tideB,abs(t0-.5)*2.);
    float shelf=1.-smoothstep(.034,.353,bedFlow.w);
    float2 bend=float2(.0087*(g.z-.49)+.0085*(f.y-.5),.032*(f.x-.49)+.021*(h.w-.5)+.0041*(g.b-.51));
    bend+=.014*float2(cos(12.*span.y+f.z*.616),sin(17.*span.y+12.*f.x))*float2(.2,.44);
    float2 rill=map-float2(-10.71,20.53);
    float fromFall=length(rill);
    float swell=(1.-smoothstep(.798,4.69,fromFall));
    float radial=fromFall*15.82-t*7.441+2.66*(g.g-.5);
    float burst=swell*sin(radial);
    float riffle=dot(tide.xz-.457,float2(.598,.393));
    bend+=current*(.023*crossFlow*riffle+.012*along*(tide.b-.47)+.017*burst*rill/max(fromFall,.477));
    float4 steps=shallowWake(p,lerp(g.rb,f.yx,.55),v.xz);
    bend+=steps.xy*.065;
    bend*=_Pond.y*fade*.814;
    float2 warp=bend*min(1.6,1.37/(.193+.186*zEye));
    float3 n=normalize(float3(bend.x*5.4,1.,bend.y*2.79-.009));
    // Keep the local character shadow separate from the soft tree shadow.
    float roof=brookCanopy(p);
    float3 delta=nearestWalker(p);
    float contact=_TravelerFoot.w*(1.-smoothstep(.12,.98,dot(delta,delta)));
    float shadow=lerp(.08+.92*roof,sun.shadowAttenuation,contact);
    float direct=shadow*sunspells(p,sun.direction);
    float rim=pow(1.-saturate(dot(v,n)),3.67);
    float2 under=saturate(pixel+.61*warp);
    float deep=LinearEyeDepth(SampleSceneDepth(under),_ZBufferParams);
    under=deep<zEye+.017?pixel:under;
    float3 bank=SampleSceneColor(under);
    float3 tint=lerp(float3(.006,.105,.125),float3(.031,.461,.337),direct);
    float3 liquid=lerp(float3(.009,.184,.177),float3(.082,.622,.487),direct);
    float3 transmit=exp(-depth*float3(3.65,2.138,2.145));
    float3 bottom=bank*float3(.48,.931,.921);
    float2 bed=map+float2(.032,.117)*t+warp*3.1+.34*g.xy;
    float mosaic=edgeShape(bed*.313);
    float submerged=smoothstep(.04,.39,depth)*(1.-smoothstep(1.12,3.42,depth));
    float glow=direct*_Pond.z*mosaic*submerged*(.72*max(.0,h.z)+.09);
    bottom+=float3(.297,.573,.416)*glow;
    float deepness=saturate(bedFlow.z*2.11);
    float clean=1.-smoothstep(.326,.483,bedFlow.z);
    float agitation=(.74+.26*tide.b)*(.52+.48*deepness);
    float organic=smoothstep(.5,.79,tide.x*.58+g.b*.33+tide.a*.26);
    float3 wetSand=bank*float3(.86,.991,.818)+float3(.028,.069,.074);
    bottom=lerp(bottom,wetSand,current*clean*.518);
    tint=lerp(tint,float3(.009,.123,.167)+float3(.042,.151,.089)*direct,current*.78);
    liquid=lerp(liquid,float3(.017,.229,.224)+direct*float3(.056,.326,.167),current*.64);
    float3 body=lerp(lerp(tint,liquid,.134+.756*g.x),bottom,transmit);
    float2 skyUV=saturate(pixel+warp);
    float3 scene=0;
    if(_Pond.x>.001){
        // Local averaging keeps a glint in a canopy reflection and softens
        // isolated bright subpixels. Spread more along the moving normal.
        float2 dx=float2(.00139,.00074)+warp*.073;
        float2 dy=float2(-.00066,.00287)+warp.yx*.17;
        scene=_SkyBelow.SampleLevel(sampler_moss_linear_clamp,skyUV,0).rgb*.354;
        scene+=.1615*(_SkyBelow.SampleLevel(sampler_moss_linear_clamp,skyUV+dx,0).rgb+
                        _SkyBelow.SampleLevel(sampler_moss_linear_clamp,skyUV-dx,0).rgb+
                        _SkyBelow.SampleLevel(sampler_moss_linear_clamp,skyUV+dy,0).rgb+
                        _SkyBelow.SampleLevel(sampler_moss_linear_clamp,skyUV-dy,0).rgb);
    }
    if(_Pond.w>.5)return scene;
    float3 fill=lerp(float3(.017,.182,.164),float3(.056,.361,.243),f.g);
    float3 reflected=lerp(fill,scene,_Pond.x);
    reflected*=float3(.83,1.087,1.161);
    float openness=.86+.45*rim;
    float reflectance=saturate(.253+rim*.492+.065*direct)*fade;
    float3 water=lerp(body,reflected*openness,reflectance);
    // The watercolour side of the sky is much brighter on a shallow view.
    water+=float3(.054,.109,.097)*fade*(.44+.56*direct)*(.36+.64*rim);
    float star=smoothstep(.746,.904,f.y*.399+g.b*.274+.26*h.g+.133*g.x);
    float seam=1.-smoothstep(.0,.07,abs(h.w*.86+f.y*.29-.574));
    float sparkle=(star*seam+smoothstep(.923,.996,h.g*.619+.434*f.r)*.425)*_Pond.y;
    float shore=1.-smoothstep(.023,.19,depth);
    float foam=shore*(.14+.79*smoothstep(.441,.79,g.b*.21+f.y*.59+h.x*.24));
    foam*=smoothstep(.053,.173,f.a);
    water+=float3(.68,.856,.849)*((1.37*direct+.55)*sparkle*fade+(.187+.366*direct)*foam);
    if(current>0.){
        float glare=smoothstep(.771,.993,tide.g*.817+tide.r*.261+.159*g.r);
        float calligraphy=dot(tide.rb-.532,float2(.67,.39));
        float fine=1.-smoothstep(.014,.046+.43*fwidth(calligraphy),abs(calligraphy));
        float speckle=glare*fine*(.05+.417*direct)*(1.-smoothstep(.033,.194,fwidth(calligraphy)));
        float bankline=bedFlow.w+.137*(tide.b-.491)+.095*(g.r-.43);
        float wake=(1.-smoothstep(.017,.112,abs(bankline-.038)))*smoothstep(.296,.637,tide.w);
        float shorebreak=shelf*(1.-smoothstep(.0,.018+.45*fwidth(bankline),abs(bankline-.122)))*organic;
        float circle=swell*smoothstep(.719,.957,cos(radial))*(.16+.79*organic);
        float whites=saturate(.313*circle+.048*organic*shelf+.199*wake+.30*shorebreak);
        float3 spume=lerp(float3(.32,.624,.661),float3(.917,1.181,1.051),direct);
        float sparkleA=speckle*smoothstep(.031,.21,depth)*agitation*(1.-smoothstep(5.,19.,zEye));
        float3 stirred=water+current*float3(.042,.063,.058)*(tide.r-.486)+float3(.778,.956,.926)*sparkleA;
        stirred=lerp(stirred,spume,whites);
        water=lerp(water,stirred,current);
    }
    return max(waveInk(water,steps*_Pond.y,direct),0.);
}
#endif
