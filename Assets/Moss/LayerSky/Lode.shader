Shader "Moss/LayerSky/Lode" {
Properties {
    [NoScaleOffset] _Bristles ("Pigment", 2D)="white" {}
    [NoScaleOffset] _SilkField ("Flute and tide", 2D)="gray" {}
    [NoScaleOffset] _CloudVein ("Dampness", 3D)="white" {}
}
SubShader{
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+276" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Ray.hlsl"
 TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
 TEXTURE2D(_SilkField); SAMPLER(sampler_SilkField);
 TEXTURE3D(_CloudVein); SAMPLER(sampler_CloudVein);
 float _MossTime;
 struct Rib {
    float3 pointOS:POSITION;
    float3 direction:NORMAL;
    float4 grain:TEXCOORD0;
    float2 tint:TEXCOORD1;
    float3 anchor:TEXCOORD2;
 };
 struct View {
    float4 pos:SV_POSITION;
    centroid float3 p:TEXCOORD0;
    centroid float3 n:TEXCOORD1;
    centroid float4 grain:TEXCOORD2;
    centroid float2 tint:TEXCOORD3;
 };
 View tilt(Rib i){
    // Additional flutes disappear into their own embedded bases. Distance
    // is measured at the common anchor so a whole flake stays watertight.
    float3 p=TransformObjectToWorld(i.pointOS);
    if(i.anchor.y< -650.) {
        float f=smoothstep(179.,247.,distance(GetCameraPositionWS(),i.anchor));
        p=lerp(p,i.anchor,f);
    }
    View o;
    o.pos=TransformWorldToHClip(p);
    o.p=p;o.n=TransformObjectToWorldNormal(i.direction);
    o.grain=i.grain;o.tint=i.tint;
    return o;
 }
 float4 strokes(float2 st,float l) {
    return SAMPLE_TEXTURE2D_LOD(_Bristles,sampler_Bristles,st,max(0.,l));
 }
 float4 flutes(float2 st,float l) {
    return SAMPLE_TEXTURE2D_LOD(_SilkField,sampler_SilkField,st,max(0.,l));
 }
 half4 pigment(View i):SV_Target{
    float3 p=i.p;
    float3 ray=GetCameraPositionWS()-p;
    float d=max(length(ray),.02);
    float3 eye=ray/d;
    float3 sm=SafeNormalize(i.n);
    float3 face=SafeNormalize(cross(ddy(p),ddx(p)));
    face*=dot(face,sm)<0.?-1.:1.;
    int kind=int(floor(i.grain.z+.5));
    float mineral=1.-smoothstep(-1720.,-1070.,p.y);
    float frost=1.-smoothstep(-2920.,-2230.,p.y);
    float rim=1.-smoothstep(-3024.,-2907.,p.y);
    float seed=i.grain.w;
    float plane=kind>=4?.837:kind==3?.701:.164+.522*mineral;
    float3 n=SafeNormalize(lerp(sm,face,plane));
    if(dot(n,eye)<0.)n=-n;
    float toEye=saturate(dot(n,eye));
    float grazing=pow(1.-toEye,2.);
    float pix=2.*d/max(1.,_ScaledScreenParams.y*abs(UNITY_MATRIX_P[1][1]));
    float lod=clamp(log2(max(.01,pix*8.72))+.643*grazing,0.,7.);
    float2 r=i.grain.xy;
    float2 bias=seed*float2(17.29,7.41);
    // Periodic circumferential brushwork coincides at u=0 and 1. Longitudinal
    // coordinates continue through neighbouring blocks without a fresh phase.
    float2 uv=float2(r.x*(kind==0?2.:1.),r.y*.83)+bias;
    float4 veins=SAMPLE_TEXTURE3D_LOD(_CloudVein,sampler_CloudVein,
        p*float3(.0054,.0023,.0054),max(0.,lod-2.6));
    float4 decay=strokes(p.xz*.0127+p.y*float2(.018,.006),lod-.49);
    float4 plate=strokes(uv+float2(veins.r*.12,decay.a*.09),lod+.69);
    float4 marks=strokes(p.xz*.042+p.y*float2(.037,-.013),lod+1.46);
    float4 spine=flutes(uv*float2(1.,.347)+plate.rg*.029,lod+.24);
    float4 split=flutes(uv*float2(4.,1.549)+float2(veins.a,marks.r)*.15,lod+1.27);
    float brightness=saturate(.444*plate.a+.263*decay.r+.172*marks.g+.121*veins.b);
    float speck=smoothstep(.267,.688,.258*plate.g+.211*decay.a+.291*marks.a+.24*spine.b);
    float calcite=smoothstep(.492,.812,.472*split.g+.221*marks.b+.307*spine.r);
    float seam=1.-smoothstep(.271,.541,.593*spine.r+.407*veins.r);
    float patina=smoothstep(.337,.737,.456*decay.g+.22*spine.a+.324*veins.b);
    float grain=saturate(.398*i.tint.y+.319*brightness+.283*spine.g);
    float3 umber=lerp(float3(.047,.044,.052),float3(.181,.157,.141),grain);
    float3 moss=lerp(float3(.022,.069,.047),float3(.138,.217,.091),speck);
    float3 wood=lerp(umber,moss,.68*patina);
    float3 rock=lerp(float3(.039,.035,.077),float3(.219,.191,.277),grain);
    rock=lerp(rock,float3(.138,.132,.211),.528*veins.g);
    float3 blue=lerp(float3(.019,.022,.046),float3(.112,.146,.219),grain);
    float3 base=lerp(wood,rock,saturate(.171+mineral));
    base=lerp(base,blue,frost);
    float incision=smoothstep(.556,.854,spine.g*.728+.272*plate.g);
    base*=lerp(.663,1.21,speck)*lerp(.697,1.109,1.-.827*seam)*(.874+.242*seed);
    if(kind==1||kind==3)base*=1.+.093*incision;
    if(kind>=4){
        float3 crystal=lerp(float3(.157,.161,.216),float3(.133,.182,.319),frost);
        crystal=lerp(crystal,float3(.444,.617,.791),seed*.381+calcite*.451);
        base=lerp(base,crystal,kind==5?.837:.277);
        if(kind==6)base*=.734;
    }
    // The oldest tips of the twelve green trunks remain inside the stone.
    // Each anchor uses its own survey height. This softens the contact even
    // where two neighbouring landings differ by a hundred metres.
    float socket=0.;
    if(p.y> -1227.) {
        float y0=p.x<0.?(p.z<0.?-1084.:-983.):(p.z<0.?-1026.:-1058.);
        socket=smoothstep(-92.,14.,p.y-y0+26.*(veins.g-.48)+12.*(spine.r-.513));
        float3 bark=lerp(float3(.024,.057,.054),float3(.089,.142,.134),
                         smoothstep(.336,.68,.42*patina+.26*veins.r+.32*grain));
        float speckles=smoothstep(.521,.751,.319*spine.a+.273*plate.r+.408*marks.g);
        bark+=float3(.062,.124,.047)*speckles*(1.-.643*seam);
        base=lerp(base,bark,.906*socket);
    }
    // Limestone fractures run obliquely across the frozen root fibres. Their
    // scale follows the geology; the bristle detail follows the paint.
    float strike=.271*p.y+.182*p.x-.067*p.z+2.278*veins.g+.819*plate.g+.314*decay.r;
    float groove=abs(sin(strike)+.167*sin(.767*strike)-.076*spine.r);
    float w=clamp(.064+pix*.101,.065,.226);
    float crack=(1.-smoothstep(.0,w,groove))*(.068/w)*smoothstep(.36,.684,veins.b+.173*plate.g);
    float facet=sin(.711*strike+.762*veins.g);
    float stepLight=smoothstep(-.23,.74,facet)*(.321+.679*speck);
    base*=1.+mineral*(.239*stepLight-.307*crack);
    float mantle=saturate(.437+.289*face.y+.216*grain+.136*veins.b);
    if(kind==7||kind==8) {
        float3 mica=lerp(float3(.038,.046,.072),float3(.197,.206,.318),mantle*speck);
        float3 quartz=lerp(float3(.027,.072,.102),float3(.126,.277,.405),mantle*grain);
        float3 flake=kind==7?mica:quartz;
        base=lerp(base,flake,.829)*(.81+.259*stepLight+.168*incision);
    }
    float rain=saturate(.593*patina+.223*spine.r+.339*veins.g);
    float3 sun=layerSunDir(p.y);
    float3 reflected=reflect(-eye,n);
    float3 key=SafeNormalize(sun+float3(.537,.028,.364));
    float sunny=smoothstep(-.56,.716,dot(n,key)+.196*spine.g);
    float fleck=smoothstep(.361,.722,.476*marks.g+.324*plate.g+.323*decay.r);
    float3 shade=lerp(float3(.292,.413,.596),float3(.982,.913,1.182),sunny);
    float3 rgb=base*shade*i.tint.x*(.69+.54*veins.g);
    rgb*=1.+.22*sunny-.208*(1.-sunny);
    rgb+=float3(.064,.117,.132)*crack*sunny*mineral;
    float shear=saturate(.239+.54*incision+.221*speck+.24*grazing);
    float3 glint=lerp(float3(.172,.216,.252),float3(.131,.239,.401),frost);
    rgb+=glint*calcite*shear*(.173+.27*sunny);
    rgb+=float3(.109,.139,.191)*grazing*(.232+rain*incision);
    float rime=frost*smoothstep(.291,.768,n.y+.384*patina+.131*veins.g);
    rgb=lerp(rgb,float3(.359,.437,.599)*(.589+.446*fleck),rime*.872);
    // Low-water mark drawn in the same space as the waterfall. Pulse of
    // reflected light rises along the wet basalt, sparing the denser crags.
    if(rim>0.){
        float2 x=p.xz-float2(57.,-3.);
        float t=_MossTime;
        float4 field=flutes(x*.017+float2(.035,-.017)*t+veins.rr*.062,lod-.32);
        float h=p.y+3024.;
        float wave=.377*field.r+.24*marks.g+.27*sin(.788*t+.37*x.y+.22*x.x)+.17*spine.g;
        float band=exp2(-.271*max(0.,h-wave));
        float scum=smoothstep(.4,.829,.416*field.r+.312*decay.g+.272*spine.r);
        float fringe=1.-smoothstep(.18,1.33,h-wave-.644*scum);
        float foam=fringe*smoothstep(-.83,.16,h+.119)*(.24+.76*scum);
        float tideMark=exp2(-abs(h-wave-1.39-.74*spine.b)*.719);
        float sparkle=pow(saturate(dot(reflected,sun)),12.);
        float glow=saturate(.822*field.g+.412*decay.a);
        float3 rimLight=float3(.199,.312,.617)*glow;
        rgb*=1.-.289*tideMark;
        rgb+=rimLight*(.31*band+.045*rim+.171*rain*rim*shear+.12*sparkle);
        rgb=lerp(rgb,float3(.359,.463,.681)*(.822+.406*field.g),foam*.682);
    }
    float range=.262+.23*smoothstep(59.,274.,d)+.458*smoothstep(225.,435.,d);
    return half4(reachAir(max(0.,rgb),GetCameraPositionWS()-ray*range),1.);
 }
 half4 tiltNormal(View i):SV_Target{return half4(SafeNormalize(i.n),0.);}
 half tiltDepth(View i):SV_Target{return i.pos.z;}
 ENDHLSL
 Pass{
    Name "Petrified roots"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex tilt
    #pragma fragment pigment
    ENDHLSL
 }
 Pass{
    Name "Stone depth"
    Tags {"LightMode"="DepthOnly"}
    Cull Off ZWrite On ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex tilt
    #pragma fragment tiltDepth
    ENDHLSL
 }
 Pass{
    Name "Stone normal"
    Tags {"LightMode"="DepthNormals"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex tilt
    #pragma fragment tiltNormal
    ENDHLSL
 }
}
}
