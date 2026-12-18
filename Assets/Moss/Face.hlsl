#ifndef MOSS_FACE
#define MOSS_FACE
float3 enamel(float3 c){return SRGBToLinear(c*(1./255.));}
float inside(float x,float w){
    float dx=max(fwidth(x)*.62,.006);
    return 1.-smoothstep(w-dx,w+dx,x);
}
float3 vision(float2 uv,float2 st){
    float2 q=uv;
    float rr=length(float2(q.x*(1.-.029*q.y),q.y));
    float3 sclera=lerp(float3(175,164,175),float3(255,254,252),smoothstep(.015,.262,st.y+.047*sin(st.x*3.14)));
    sclera+=float3(-4,-4,-2)*smoothstep(.83,1.,abs(st.x-.5)*2.);
    float3 color=float3(53,52,36);
    // The beaded iris has an ochre outer halo, a translucent chartreuse well,
    // a darker central disk and a separate horizontal red pupil.
    float3 halo=lerp(float3(86,87,39),float3(249,244,143),smoothstep(-.73,.5,q.y+.08*uv.x));
    halo+=float3(10,10,6)*smoothstep(.7,.94,q.y);
    color=lerp(color,halo,inside(rr,.924));
    float2 axis=q+float2(.016,.067);
    float r2=length(axis);
    float3 body=lerp(float3(47,56,35),float3(147,156,59),smoothstep(-.77,.81,q.y));
    body=lerp(body,float3(55,79,33),inside(r2,.557)*(.28+.26*smoothstep(.3,.82,q.y)));
    body+=float3(43.,42.,4.)*smoothstep(.32,.76,axis.y);
    float ring=inside(r2,.774)-inside(r2,.745);
    color=lerp(color,body,inside(r2,.77));
    color=lerp(color,float3(93,95,39),.83*ring);
    float edge=length((q-float2(.004,.004))*float2(1.,2.18));
    color=lerp(color,float3(49,40,28),inside(edge,.43));
    color=lerp(color,lerp(float3(95,49,32),float3(122,67,40),smoothstep(-.151,.145,q.y)),inside(edge,.353));
    color*=1.-.163*(1.-smoothstep(-.83,-.55,q.y));
    color=lerp(sclera,color,inside(rr,1.006));
    float spot=length((q+float2(.735,.335))*float2(.95,1.15));
    float blink=length((q+float2(.35,.51))*float2(.86,1.37));
    color=lerp(color,float3(255,255,253),max(.986*inside(spot,.26),.44*inside(blink,.044)));
    color+=float3(12.,11.,9.)*exp(-23.*spot*spot);
    return enamel(min(color,255.));
}
#include "Glaze.hlsl"
float3 faceLight(float3 base,Screen i,float3 N,float3 L,float shadow) {
    float3 dir=headDirection(L);
    float2 xy=float2(i.local.x,.755-i.local.y)/float2(.102,.11);
    float2 q=xy*float2(dir.x<0?-1.:1.,1.);
    float jaw=smoothstep(.32,.662,q.y);
    float lateral=q.x+.053*sin(q.y*6.3)+.115*exp(-41.*dot(q,q));
    float back=dir.z/max(.15,length(dir.xz));
    float edge=smoothstep(-.1,.1,lateral-back+.084);
    float topShadow=smoothstep(.24,.41,-q.y+.074*sin(q.x*11.6)+.028*cos(q.x*28.1)+dir.y*.02);
    float shade=lerp(.86,1.04,edge)*lerp(.866,1.,shadow);
    float tint=.059*jaw+.145*topShadow;
    float3 face=base*float3(1.016,1.003,1.)*shade*(1.-tint);
    float plane=dot(N,L);
    float3 side=base*(.56+.433*smoothstep(-.24,.09,plane))*(.719+.281*shadow);
    float3 original=lerp(side,face,smoothstep(.023,.09,-i.local.z));
    if(_LayerMix.y>0.)original=lerp(original,guidedLight(base,i,N,L,shadow),_LayerMix.y);
    return original;
}
#endif
