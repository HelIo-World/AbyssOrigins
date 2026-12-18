#ifndef MOSS_GLAZE
#define MOSS_GLAZE
TEXTURE2D(_Cheek); SAMPLER(sampler_Cheek);
float3 headDirection(float3 dir){return restDirection(dir);}
float4 cheekAt(float2 p){
    return SAMPLE_TEXTURE2D(_Cheek,sampler_Cheek,clamp(p,.012,.988));
}
float3 guidedLight(float3 base,Screen i,float3 N,float3 L,float shadow) {
    // Author in mm, shade in the head's moving frame. Fold the terminators,
    // but leave the asymmetric fringe on its own side.
    float3 d=headDirection(L);
    float2 f=float2(i.local.x,.898-i.local.y)/.256+float2(.5,0.);
    float2 u=float2(d.x>=0?f.x:1.-f.x,f.y);
    float2 pair=(cheekAt(u).rg-.5)*224.;
    float2 shift=float2(d.x,-max(.12,d.y))*.049;
    float cast=(cheekAt(f+shift).b-.5)*42.;
    float contact=cheekAt(f).a;
    float lateral=length(d.xz);
    float angle=atan2(abs(d.x)+1.e-5,-d.z);
    float toSide=(angle-.925)*1.55;
    float field=lerp(pair.x,pair.y,saturate(toSide));
    field+=max(-toSide,0.)*51.-max(toSide-1.,0.)*62.;
    float w=3.3+min(6.,.65*fwidth(field));
    float side=smoothstep(-w,w,field);
    float halfTone=smoothstep(-24.,20.,field);
    float span=lerp(.63,(.77*side+.23*halfTone),smoothstep(.045,.36,lateral));
    float wrap=smoothstep(-.49,.11,dot(L,N));
    float penumbra=smoothstep(-3.1,1.2,cast);
    float temple=1.-smoothstep(.02,.096,-i.local.z);
    float jaw=1.-smoothstep(.685,.712,i.local.y);
    float direct=lerp(span,wrap,temple);
    float3 pale=float3(1.054,1.009,.975);
    float3 dusk=float3(.741,.698,.746);
    float3 lit=lerp(dusk,pale,direct);
    lit*=lerp(float3(.888,.897,.95),1.,shadow);
    lit*=1.-float3(.111,.161,.17)*penumbra*(1.-temple);
    lit*=1.-float3(.085,.126,.133)*jaw;
    lit*=1.-contact*float3(-.013,.087,.109)*(1.-temple);
    return max(0.,base*lit);
}
float3 strandDirection(Screen i,float3 N) {
    float3 defaultDir=TransformObjectToWorldDir(float3(0.,-1.,0.));
    float3 t=dot(i.strand,i.strand)>.3?i.strand:defaultDir;
    return SafeNormalize(t-.32*N*dot(t,N));
}
float3 porcelainIris(Screen i,float3 L,float3 V,float3 iris){
    float2 q=i.tex.xy;
    float3 ray=headDirection(L+V);
    float2 ellipse=float2(.46+.18*ray.x,.582-.06*ray.y);
    float2 d=q-ellipse;
    float small=inside(length(d*float2(1.,1.19)),.077);
    float band=inside(length(q),.88)-inside(length(q),.63);
    float lower=smoothstep(.21,.82,q.y)*band;
    float upper=inside(length(q),.73)*(1.-smoothstep(-.71,-.31,q.y));
    float3 rich=iris*lerp(float3(.836,.847,.862),1.,smoothstep(-.67,-.18,q.y));
    rich+=float3(.098,.101,.052)*lower+float3(.012,.015,.039)*upper;
    float2 p=(q-float2(-.674+.174*ray.x,-.31+.13*ray.y));
    float speck=exp2(-57.*dot(p,p));
    rich+=.095*speck+float3(.63,.62,.51)*small;
    float oblique=smoothstep(-.11,.68,headDirection(L).z);
    float3 paper=lerp(rich,rich*float3(.852,.879,.964),oblique);
    return min(paper,1.195);
}
void combLight(Screen i,int kind,float3 N,float3 L,float3 V,float shadow,inout float3 diff,inout float3 fx) {
    float3 q=i.local;
    float amount=_LayerMix.y;
    if(kind==8||kind==9){
        bool bang=kind==8;
        float3 t=strandDirection(i,N);
        float3 H=SafeNormalize(L+V);
        float s=dot(H,t);
        float tr=saturate(1.-abs(dot(t,L)));
        float fluting=cos((i.tex.x+sin(5.*i.tex.y)*.021)*18.849);
        float cells=smoothstep(-.5,.43,fluting+.242*cos(55.*i.tex.x+q.y*86.));
        float kink=.042*fluting+.035*sin(61.*q.x);
        float f=s+.31+kink;
        float lobes=.76*exp2(-46.*f*f)+.26*exp2(-115.*(f+.126)*(f+.126));
        float rim=pow(1.-saturate(dot(N,V)),3.);
        float amt=(.24+.76*smoothstep(-.36,.61,dot(L,N)))*(.49+.51*cells);
        float under=bang?(1.-smoothstep(.818,.872,q.y)):1.;
        float3 sheen=float3(.196,.2,.217)*lobes*amt*under;
        sheen+=float3(.067,.083,.109)*rim*(.36+.64*tr);
        // A grouped, calmer diffuse normal for the base; geometric normals stay
        // on the bright fibers. Keep a cool shadow below the hat.
        float3 localNormal=SafeNormalize(float3(q.x*.86,(q.y-.79)*.53,q.z-.02));
        float3 groomN=TransformObjectToWorldNormal(localNormal);
        float weight=bang?smoothstep(.7,.764,q.y):.38;
        float group=smoothstep(-.29,.24,dot(L,groomN));
        float3 gel=lerp(float3(.725,.731,.798),float3(1.02,1.014,1.),group);
        gel*=1.-.17*smoothstep(.797,.854,q.y);
        float3 layer=lerp(diff,gel*i.swatch.rgb,weight*.365);
        layer*=lerp(float3(.911,.919,.971),1.,under);
        diff=lerp(diff,layer,amount);
        fx=lerp(fx,fx*(bang?.454:.53)+sheen*(bang?1.:.41),amount);
    }else if(kind==3){
        float facing=saturate(dot(N,V));
        float inner=smoothstep(.994,1.201,q.y);
        float through=saturate(-dot(N,L))*smoothstep(.025,.79,-dot(L,V));
        float edge=saturate(inner*.7+.52*(1.-facing));
        diff+=amount*float3(.42,.161,.099)*edge*through*(.48+.52*shadow);
    }else if(kind==2){
        float f=1.-smoothstep(.061,.113,length(q.xz*float2(1.,.79)));
        float collar=smoothstep(.62,.69,q.y)*f;
        diff*=1.-amount*float3(.19,.249,.234)*collar;
    }
}
#endif
