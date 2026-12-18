#ifndef MOSS_LEAVES
#define MOSS_LEAVES
Texture2D<float4> _Thallus;
SamplerState sampler_Thallus;
float4 botany(float2 uv){
    float2 w=clamp(float2(.5+.5*uv.x,uv.y),.006,.994);
    return _Thallus.Sample(sampler_Thallus,w);
}
float3 heartwood(Screen i, float3 n,float3 L,float lit,int part,float3 result) {
    float2 xy=i.tex.xy;
    float y=saturate(xy.y);
    float x=saturate(abs(xy.x));
    float3 p=i.coord;
    float3 view=gladeView(p);
    float dist=length(p-GetCameraPositionWS());
    float close=1.-smoothstep(2.2,6.5,dist);
    float3 reflectance=i.swatch.rgb;
    float edge=smoothstep(.694,.976,x);
    float slim=.67+.33*cos(xy.x*8.4+xy.y*11.6);
    float along=saturate(dot(L,-view)*.5+.5);
    float ridge=1.-smoothstep(.0,.031+.8*fwidth(xy.x),x);
    float drop=1.-smoothstep(.0,.21,xy.y);
    float3 facing=n*sign(dot(n,view));
    float lightWrap=saturate(dot(-facing,L));
    float internal=(.21+.79*along)*lightWrap;
    if(part==55||part==59||part==57||part==60){
        float4 t=botany(xy);
        float core=t.g*.872+.212*ridge;
        float transparency=(.09+.675*internal+.27*edge);
        float body=(.731+.316*smoothstep(.012,.91,y)+.031*xy.x);
        float3 shade=float3(.742,.896,1.062);
        // Softer, desaturated shadow at the base than at an exposed tip.
        float3 shift=lerp(shade,float3(1.072,1.041,.979),saturate(lit+.32*y));
        result*=body*shift*lerp(1.,1.+.493*(t.b-.508)-.243*t.r+.156*t.g,close);
        float3 mint=lerp(float3(.28,.48,.27),float3(.91,.92,.448),lit);
        result+=mint*(.079*core+.052*t.g+.026*edge)*close*(.39+.61*y);
        result+=reflectance*float3(.792,.794,.267)*lit*transparency;
        result+=float3(.064,.092,.072)*pow(saturate(dot(facing,SafeNormalize(L+view))),18.)*lit*(.34+.66*t.b)*close;
    }else if(part==53){
        float4 t=botany(xy);
        float sheen=smoothstep(.65,.925,y);
        float rim=.51*edge+.49*sheen;
        float valley=smoothstep(.053,.397,y);
        float3 glow=lerp(float3(.624,.683,.926),float3(1.036,.931,.846),lit);
        float h=.86+.138*saturate(dot(n,L)*.5+.5);
        result*=1.+close*(.066+.227*(t.a-.47)+.057*(t.b-.5)-.14*ridge);
        result*=lerp(float3(1.01,.912,.889),float3(.975,.992,1.01),valley);
        result+=lit*glow*rim*(.054+.127*internal)+float3(.035,.021,.009)*(1.-valley);
        result*=h;
    }else if(part==54){
        float up=saturate(.29+.71*n.y);
        result*=float3(1.211,1.038,.811)*(.886+.201*up);
        result+=float3(.129,.082,.02)*lit*up;
    }else if(part==51||part==56||part==52){
        // Reeds share the patch's cool base with other species; stay quiet at distance.
        float signedSlope=dot(n,L)*.5+.5;
        float grain=.51+.49*sin(11.1*xy.x+y*4.331);
        float3 dye=lerp(float3(.601,.833,1.063),float3(1.087,1.042,.957),saturate(lit*.74+y*.54));
        float edgeEm=lit*edge*smoothstep(.035,.35,y);
        result*=dye*lerp(.74,1.053,y)*lerp(1.,.883+.085*grain+.117*ridge+.096*edgeEm,close);
        result+=.046*float3(.84,.99,.369)*edgeEm*close;
    }
    return max(result,0.);
}
#endif
