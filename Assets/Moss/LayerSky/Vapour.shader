Shader "Moss/LayerSky/Vapour" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-148" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 struct View {
    float4 pos:SV_POSITION;
    float4 uv:TEXCOORD0;
    float3 p:TEXCOORD1;
};
View shape(float3 local:POSITION,float4 uv:TEXCOORD0) {
    View o;
    float t=_SkyState.x;
    float3 pt=TransformObjectToWorld(local);
    if(uv.w< -1.5){
        float seed=frac(-uv.w);
        float2 r=SafeNormalize(float3(local.x,0,local.z)).xz;
        float phase=seed*11.31+uv.z*.073+t*2.18;
        float4 drift=silkLevel(float2(.39*seed+.041*uv.x,uv.z*.008+t*.217),1.21);
        pt.xz+=r*((drift.r-.476)*1.38+.338*sin(phase)+.139*cos(phase*2.61+uv.x));
        pt.xz+=float2(-r.y,r.x)*(.57*cos(phase*1.15)+.81*uv.x*(drift.g-.38));
    }else if(uv.w<0.){
        float2 ribbon=float2(uv.x*3.,uv.y*.011+t*.213);
        float drift=(silkLevel(ribbon,1.78).r-.348)*.627;
        pt.xz+=normalize(local.xz)*drift;
    }else if(uv.w>=4.){
        float seed=frac(uv.w);
        bool drop=uv.w>=5.;
        float2 dir=normalize(local.xz);
        float2 edge=float2(-dir.y,dir.x);
        float strength=uv.z;
        float cycle=t*(.497+.173*seed)+seed*8.29;
        float pulse=sin(6.283185*cycle);
        float life=2.15+strength*1.39;
        if(!drop)life+=.21*pulse-.145*cos(2.2*cycle+seed*30.);
        float age=drop?frac(t/life+seed*12.49):uv.y*(.521+.057*pulse);
        float tick=age*life;
        float up=4.905*life;
        float drift=1.95+2.14*seed+strength*.731;
        pt.y+=(up-4.905*tick)*tick;
        pt.xz+=dir*(drift*tick)+edge*(seed-.5)*1.03*tick;
        if(drop){
            float w=(.093+.19*frac(37.*seed)*frac(5.42*seed));
            float3 axle=float3(dir.x*drift,up-9.81*tick,dir.y*drift);
            pt+=uv.x*w*UNITY_MATRIX_V[0].xyz+uv.y*(.036*axle+w*UNITY_MATRIX_V[1].xyz);
        }else{
            float fan=(1.-.51*uv.y)*(1.32+1.98*seed+.196*pulse);
            pt.xz+=edge*(uv.x*fan+.637*sin(cycle*5.4+uv.y*7.)*uv.y);
            pt.y+=uv.y*uv.x*(1.32+1.06*pulse);
        }
    }else{
        float seed=frac(uv.w);
        float cycle=t*(.089+.144*seed)+seed*4.839;
        float3 right=UNITY_MATRIX_V[0].xyz;
        float3 up=UNITY_MATRIX_V[1].xyz;
        if(uv.w<3.){
            pt.xz+=float2(.71,-.43)*sin(6.2832*cycle);
            pt.y+=uv.z*(.127+.144*sin(cycle*4.137));
            pt+=uv.z*(uv.x*right+uv.y*up);
        }else{
            pt.xz+=float2(.23,.43)*sin(cycle)+passingGust(pt,t).xz*1.65;
            pt+=uv.z*(uv.x*right+.127*uv.y*up);
        }
    }
    o.p=pt;
    o.pos=TransformWorldToHClip(pt);
    o.uv=uv;
    return o;
}
half4 paint(View i, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC):SV_Target{
    float t=_SkyState.x;
    float range=distance(i.p,GetCameraPositionWS());
    float visibility=_SkyState.y*(1.-smoothstep(266.,479.,range));
    float4 q=i.uv;
    float3 rgb;
    float alpha;
    if(q.w< -1.5){
        float seed=frac(-q.w);
        float2 belt=float2(seed*.893+.039*q.x,q.z*.0079+t*(.184+.079*seed));
        float4 dye=silkAt(belt);
        float4 fibre=silkAt(belt*float2(2.19,1.93)+float2(.014*(dye.b-.5),.031*t));
        float4 holes=silkAt(float2(.193*seed+.097*q.x,q.z*.019+t*.626)+.073*dye.xy);
        float streak=.417*dye.r+.298*fibre.g+.183*holes.r+.167*fibre.a;
        float strand=abs(q.x+.21*(holes.g-.5));
        float spread=1.-smoothstep(.15,.97,strand);
        float airy=smoothstep(.412+.093*strand,.791,streak);
        float foot=1.-smoothstep(-8.,35.,q.z);
        float fall=smoothstep(.17,.56,holes.b+.12*fibre.r);
        float envelope=smoothstep(.013,.13,q.y)*(1.-smoothstep(.58,.985,q.y));
        float3 icy=lerp(float3(.047,.067,.12),float3(.22,.318,.481),airy);
        rgb=lerp(icy,float3(.493,.581,.831),.136+.481*foot);
        rgb+=float3(.249,.328,.484)*smoothstep(.698,.941,streak+.141*holes.a);
        alpha=spread*envelope*(.04+.578*airy)*(.32+.441*fall+.27*foot);
    }else if(q.w<0.) {
        // The falling curtain is wet glass. Showing the back through the folds
        // overprints individual triangles on every horizontal turn.
        if(IS_FRONT_VFACE(face,1,0)==0)discard;
        float4 flow=silkAt(float2(q.x*3.,q.y*.0078+t*.267));
        float2 vein=float2(q.x*4.+.011*flow.r,q.y*.0111+t*.341);
        float4 streak=silkAt(vein);
        float4 brush=silkAt(float2(q.x*7.+.009*streak.a,q.y*.006+t*.133));
        float base=saturate(.501*flow.r+.34*streak.r+.163*brush.g+.071*streak.a+.033*q.z);
        float light=smoothstep(.27,.86,base*.574+flow.g*.236+.13*streak.g+.147*brush.a);
        float foot=1.-smoothstep(-15.,31.,q.y+4.*base);
        float height=1.-smoothstep(68.,247.,q.y);
        float top=1.-smoothstep(232.,347.,q.y);
        float depth=smoothstep(-31.,-13.,q.y);
        float3 dry=lerp(float3(.064,.082,.148),float3(.186,.221,.359),light);
        float3 ice=lerp(float3(.251,.249,.52),float3(.627,.727,1.083),light);
        rgb=lerp(dry,ice,foot*.993);
        rgb*=.667+.427*height;
        rgb+=.083*smoothstep(.787,.982,streak.g+.231*brush.g)*float3(.67,.71,.926);
        float rill=smoothstep(.531,.738,.51*streak.g+.20*brush.a+.31*flow.r);
        rgb*=float3(.84,.826,.802)*(.83+.28*rill);
        // Keep the broad centre readable through the separated threads.
        // A soft falloff at grazing angles breaks up the former hard edge.
        float facing=abs(dot(SafeNormalize(float3(GetCameraPositionWS().xz-i.p.xz,.001)).xy,
                     float2(cos(q.x*6.283185),sin(q.x*6.283185))));
        float edge=smoothstep(.031,.56,facing+.35*(base-.469));
        float4 slip=silkAt(float2(q.x*21.+.041*(brush.b-.5),q.y*.017+t*.452));
        float threads=smoothstep(.579,.818,slip.g*.34+slip.r*.47+.31*streak.g);
        float clump=sin(q.x*81.6814+1.473*flow.r+.25*brush.g);
        rgb*=.741+.186*light+.127*rill+.101*clump;
        rgb+=float3(.126,.186,.261)*threads*(.28+.431*rill);
        rgb+=float3(.076,.143,.168)*foot*streak.g;
        alpha=(.826+.132*light)*top*depth*(.211+.789*edge);
    }else if(q.w>=5.){
        float radius=dot(q.xy,q.xy);
        float seed=frac(q.w);
        float phase=frac(t/(2.15+q.z*1.39)+seed*12.49);
        alpha=(1.-smoothstep(.24,1.,radius))*smoothstep(.21,.36,phase)*(1.-smoothstep(.66,.88,phase));
        alpha*=.82*(1.-smoothstep(105.,220.,range));
        rgb=float3(.83,.93,1.19);
    }else if(q.w>=4.){
        float seed=frac(q.w);
        float2 coord=float2(seed+q.x*.136,q.y*.36-t*.213);
        float4 tear=silkAt(coord);
        float4 gossamer=silkAt(coord*float2(2.81,1.851)+.08*tear.ga+float2(0.,.071*t));
        float ink=.48*tear.r+.33*gossamer.g+.19*gossamer.a;
        float ragged=saturate(.29+q.y*.43+.141*abs(q.x));
        float veil=smoothstep(ragged-.096,ragged+.087,ink);
        float narrow=1.-smoothstep(.12,1.,abs(q.x+.31*(tear.g-.5)));
        rgb=lerp(float3(.189,.257,.414),float3(.642,.733,.976),smoothstep(.41,.66,ink));
        alpha=narrow*(.074+.618*veil)*smoothstep(.04,.49,q.y)*(1.-smoothstep(.68,1.,q.y));
        alpha*=(1.-smoothstep(166.,364.,range))*(.63+.37*sin(seed*83.7+t*2.1));
    }else{
        float seed=frac(q.w);
        float cycle=t*(.059+.086*seed)+seed*5.7;
        float skirt=saturate(1.-dot(q.xy,q.xy));
        float4 plume=silkAt(q.xy*.173+float2(.46*seed,-.36*cycle));
        float4 fine=silkAt(q.xy*.354+float2(.47*cycle+1.15*seed,-.532*cycle)+.034*plume.rg);
        float f=plume.r*.62+fine.r*.171+fine.a*.172;
        float a=saturate(skirt*(.327+.719*f));
        if(q.w<2.) {
            float peak=1.-abs(q.x);
            float streak=smoothstep(.621,.922,plume.g*.554+fine.a*.335+fine.g*.343);
            rgb=float3(.408,.469,.79)+float3(.401,.44,.465)*streak;
            alpha=a*a*(.122+.34*streak)*peak;
        }else if(q.w<3.){
            rgb=lerp(float3(.271,.331,.59),float3(.873,.89,1.29),f);
            alpha=a*a*(.247+.081*plume.g);
        }else{
            rgb=lerp(float3(.142,.179,.251),float3(.423,.451,.57),f);
            alpha=a*a*.203*smoothstep(4.,24.,range);
        }
    }
    alpha=saturate(alpha*visibility);
    return half4(alpha*skyLocal(rgb,i.p,.12),alpha);
}
 ENDHLSL
 Pass {
    Name "Cold falls and spume"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite Off Blend One OneMinusSrcAlpha ColorMask RGB
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment paint
    ENDHLSL
 }

}
}