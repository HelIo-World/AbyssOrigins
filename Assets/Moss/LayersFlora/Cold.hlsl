#ifndef FOURTH_COLD
#define FOURTH_COLD
struct RimePatch {
    float3 p:POSITION;
    float3 normal:NORMAL;
    half4 swatch:COLOR;
    float4 paint:TEXCOORD0;
    float2 contact:TEXCOORD1;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
Screen coldVertex(RimePatch a){
    UNITY_SETUP_INSTANCE_ID(a);
    Screen o;
    o.coord=TransformObjectToWorld(a.p);
    o.local=a.p;
    o.pos=meadowClip(o.coord);
    o.norm=TransformObjectToWorldNormal(a.normal);
    o.swatch=half4(SRGBToLinear(a.swatch.rgb),meshCoverage());
    o.tex=a.paint;
    o.ao=a.contact;
    return o;
}

// Air trapped at the boundary of a seasonal melt. The inner meniscus is
// dark above and thinly silvered below. Fade it before subpixel breakup.
float2 amberAir(float2 uv,float softness){
    float3 salt=frac(float3(floor(uv).xyx)*float3(.1319,.1151,.1733));
    salt+=dot(salt,salt.yzx+19.87);
    float3 b=frac((salt.yzz+salt.xxy)*salt.zyx);
    float r=.046+.173*b.z*b.z;
    float2 c=frac(uv)-lerp(.274,.726,b.xy);
    c.y*=.81+.27*b.z;
    float dist=length(c);
    float height=1.-smoothstep(r-softness,r+softness,dist);
    float rim=1.-smoothstep(.016,.023+softness,abs(dist-.84*r));
    float pin=1.-smoothstep(.17*r,.271*r+softness,length(c-float2(-.22,.39)*r));
    return float2(.28*height+.497*rim*saturate(.5+c.y*4.),pin+.81*rim*saturate(.42-c.y*6.))*
           smoothstep(.031,.226,r)*smoothstep(.101,.683,b.x)*(1.-smoothstep(.048,.24,softness));
}
half4 coldFragment(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    float3 p=i.coord;
    waterLimit(p);
    int k=(int)round(i.tex.z);
    float3 N=SafeNormalize(i.norm);
    float3 V=gladeView(p);
    N*=dot(V,N)<0.?-1.:1.;
    Light lamp=GetMainLight(TransformWorldToShadowCoord(p));
    float s=saturate(lamp.shadowAttenuation);
    float3 L=lamp.direction, H=SafeNormalize(V+L);
    float d=dot(N,L), h=saturate(dot(N,H));
    float fresnel=pow(1.-saturate(dot(N,V)),2.);
    float sky=saturate(.49+.352*N.y+.103*d);
    float sun=s*(.48+.52*saturate(d))*smoothstep(-.213,.423,d);
    float3 fill=lerp(float3(.314,.362,.527),float3(.576,.728,.898),sky);
    fill=lerp(fill,float3(1.143,1.113,1.041),sun);
    float occlusion=.317+.413*i.ao.x+.27*i.ao.y;
    float3 col=i.swatch.rgb;
    float3 q=i.local;
    float2 uv=float2(q.x-.371*q.z,q.y+.847*q.z);
    float4 br=SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,uv*float2(1.022,1.667));
    float4 fine=SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,float2(q.x+.613*q.z,q.z-.437*q.y)*float2(4.173,5.914));
    float grain=dot(br.rgb,float3(.71,.17,.12));
    float residue=dot(fine.rgb,float3(.57,.393,.037));
    col*=.779+.199*grain+.253*residue;
    float2 t=i.tex.xy;
    float rate=max(.00004,length(fwidth(uv)));
    float sharp=1.-smoothstep(.004,.032,rate);
    float3 gleam=0;
    float sparkle=.49+.264*sky+.249*s;
    if(k==166){
        // Two depths of internal fracture and air. View displacement is
        // applied to the inclusion, never to the exterior painted contour.
        float2 u=uv+.029*V.xy;
        float2 gas=amberAir(u*11.26,.59*rate*11.26+.008)*.83+
                   amberAir((u-.017*V.xy)*24.61+17.22,.6*rate*24.61+.008);
        float a=u.y*18.4+4.07*u.x-.64*abs(sin(14.311*u.x+3.28*u.y))+.204*grain;
        float fineCrack=abs(frac(u.x*3.73-6.16*u.y+.22*abs(cos(a*1.87))+.143*grain)-.5);
        float edge=(1.-smoothstep(.004,.011+rate*5.,fineCrack))*sharp;
        float depth=abs(frac(a*.32)-.5);
        float seam=1.-smoothstep(.008,.026+rate*2.,depth);
        float layer=.5+.5*sin(a*1.64);
        col=col*float3(.738,.922,1.032)*(.846+.284*layer);
        col=lerp(col,float3(.734,.967,.989),.213*edge+.146*seam);
        col*=1.-gas.x*.657;
        gleam+=float3(.681,.917,1.)*(.277*fresnel+.463*pow(h,31.)+.464*pow(h,137.)+
                    .523*gas.y+.076*edge+.07*sharp*seam+.032)+float3(.016,.036,.054)*layer;
    }else if(k==167){
        float rib=abs(t.x);
        float vein=(1.-smoothstep(.021,.187,rib))*(.19+.81*sharp);
        float crystal=smoothstep(.647,.806,residue)*(1.-smoothstep(.002,.007,rate));
        col=lerp(col,float3(.872,.899,.856),.038+.21*vein+.124*grain);
        gleam+=float3(.56,.756,.84)*(.041+.066*fresnel+.104*vein+.156*pow(h,37.)+.231*crystal);
    }else if(k==169||k==170){
        float r=t.y+.025*grain+.012*cos(t.x*14.);
        float rim=abs(r-.912);
        float band=1.-smoothstep(.017,.043,rim);
        float gills=.5+.5*cos(t.x*67.+r*.926);
        float layers=.5+.5*sin(59.*r+grain);
        float top=smoothstep(-.013,.312,N.y);
        col*=.728+.274*layers*sharp+.134*gills;
        col=lerp(col,float3(.994,.739,.331),top*(.317*band+.541*smoothstep(.937,.992,r)));
        if(k==169)col=lerp(col,col*float3(1.024,.776,.635),.4*(1.-top));
        gleam+=float3(.961,.496,.154)*(.109*pow(h,26.)+.057*fresnel+.012);
    }else if(k==172){
        gleam+=float3(1.,.692,.178)*(.121+.513*pow(h,57.)+.24*fresnel);
    }else if(k==171){
        gleam+=col*(.214+.124*fresnel+.131*sharp);
    }else{
        float bearing=uv.y+.193*uv.x+.018*grain+.048*sin(7.49*uv.x-.884*grain);
        float seam=1.-smoothstep(.008,.073+rate*5.,abs(frac(15.*bearing)-.5));
        col*=.902+.133*sin(87.*bearing)+.164*seam*sharp;
        gleam+=(k==173?float3(.947,.539,.236):float3(.46,.652,.818))*
                 (.043*fresnel+pow(h,53.)*.143+.037*seam*sharp);
    }
    float3 c=(col*fill+gleam*sparkle)*occlusion;
    return half4(reachAir(c*shadeFoot(p),p),1.);
}
#endif