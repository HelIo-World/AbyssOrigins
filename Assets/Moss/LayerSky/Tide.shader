Shader "Moss/LayerSky/Tide" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection",3D)="white" {}
    [NoScaleOffset] _SilkField ("Flow",2D)="gray" {}
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+38" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Weather.hlsl"
 struct View {
    float4 pos:SV_POSITION;
    float3 p:TEXCOORD0;
    float4 uv:TEXCOORD1;
    float2 local:TEXCOORD2;
};
int _NarrowsCount;
float4 _NarrowsHeads[8],_NarrowsFins[8];
float3 wakeAt(float3 p,float pixel,float chop,float3 sea){
    float froth=0.,shade=0.;
    [loop]for(int k=0;k<_NarrowsCount;k++){
        float4 head=_NarrowsHeads[k];
        float2 offset=(p.xz-head.xy)*head.z;
        [branch]if(dot(offset,offset)<8.41){
            float4 fin=_NarrowsFins[k];
            float pressure=head.w*(1.-smoothstep(.134,.386,abs(p.y-fin.w)*head.z));
            float front=dot(offset,fin.xy);
            float width=dot(offset,float2(fin.y,-fin.x));
            float along=.62-front;
            float bend=sin(fin.z+2.2*along)*.103*smoothstep(.71,1.57,along);
            float x=abs(width+bend);
            float reach=smoothstep(.02,.39,along)*(1.-smoothstep(.58,3.23,along));
            float foam=.31*sqrt(max(0.,along))+.197*along+.106*chop;
            float stroke=max(.031,.613*pixel*head.z);
            float v=x-foam;
            float arc=1.-smoothstep(.004,.028+stroke,abs(v));
            float second=1.-smoothstep(.004,.047+stroke,abs(v+.213));
            float bubble=saturate(.53+.31*sin(12.*along+1.91*fin.z)+.53*chop);
            froth+=reach*pressure*(.38*arc+.237*second*bubble+.103*exp2(-18.*v*v))*(.419+.58*bubble);
            shade+=pressure*exp2(-3.5*front*front-9.7*width*width);
        }
    }
    sea*=1.-.58*saturate(shade);
    return sea+float3(.617,.854,1.)*saturate(froth);
}
float swell(float2 x,float t) {
    return .081*sin(dot(x,float2(.156,.043))+t*.691)
          +.029*cos(dot(x,float2(-.28,.095))-.417*t)
          +.036*sin(dot(x,float2(.412,.358))-.709*t)
          +.082*(silkLevel(x*.0228+float2(t*.0051,.073),1.77).r-.5);
}
View shape(float3 local:POSITION,float4 uv:TEXCOORD0) {
    View i;
    float time=_SkyState.x;
    float wave=swell(local.xz,time);
    float curtain=smoothstep(1.3,11.,-uv.w);
    float plume=silkLevel(float2(uv.x*5.,uv.y*.022+time*.231),1.19).g-.51;
    local.y+=wave*(1.-curtain)*(.617+.37*smoothstep(.81,8.,uv.z));
    local.xz+=local.xz/max(1.,length(local.xz))*curtain*plume*.438;
    i.local=local.xz;
    i.p=TransformObjectToWorld(local);
    i.pos=TransformWorldToHClip(i.p);
    i.uv=uv;
    return i;
}
// Cool horizontal ripples crossing the flow. The water is a moving surface
// that changes from a dark mirror to a luminous curtain as its normal tips.
float3 stream(float3 p,float2 x,float2 movement,float time,float3 eye,float foam){
    float2 s=movement*.086*time;
    float2 first=x*.026+movement*.046;
    float4 broad=silkAt(first+s*.253);
    float2 rippled=x+movement*(broad.r-.437)*1.48;
    float2 along=rippled*.0712;
    float2 across=mul(float2x2(.94,.342,-.342,.94),rippled);
    float4 slits=silkAt(along+float2(.009,-.0171)*time+s*.58);
    float4 streak=silkAt(across*float2(.0401,.0734)+s*.342+float2(.14,.291)+.028*(slits.rg-.43));
    float rough=slits.a-.455+(streak.g-.46)*.458;
    float laminar=streak.r*.721+broad.g*.21+slits.r*.121;
    float2 tilt=float2(.138*rough+.031*cos(.153*x.x+.734*time),
                      .061*(streak.a-broad.r)+.038*sin(.267*x.y-.327*time));
    float3 n=normalize(float3(tilt.x,1.,tilt.y));
    float3 reflection=reflect(-eye,n);
    float3 ray=layerSkyRay(p,float3(reflection.x,abs(reflection.y),reflection.z));
    float farGlint=pow(1.-saturate(abs(dot(n,eye))),4.);
    float3 midnight=lerp(float3(.0091,.0114,.019),float3(.024,.027,.049),laminar);
    float3 film=midnight+.139*ray*(.289+.711*farGlint);
    float silvery=smoothstep(.569,.813,slits.g*.539+streak.g*.241+laminar*.291);
    float breaking=smoothstep(.754,.965,streak.g*.561+slits.g*.261+slits.a*.119+laminar*.214);
    float alignment=pow(saturate(dot(reflection.xz,normalize(-x+.0001))),11.);
    float luminous=.021+.009*laminar+alignment*.052;
    film+=float3(.722,.795,1.132)*(silvery*luminous+.079*breaking);
    float shoal=smoothstep(.46,.917,broad.g*.26+slits.a*.4+streak.r*.347+streak.g*.22);
    film+=float3(.063,.083,.117)*foam*foam*(.17+.93*shoal);
    // Analytic reflections of the surveyed shore roots and central fall.
    // Their projected width changes with the eye and the local wave normal.
    // These four low-frequency shapes do not require a second world camera.
    float2 lookup=reflection.xz*rsqrt(max(.0001,dot(reflection.xz,reflection.xz)));
    float4 dx=float4(-82.,-38.,36.,-27.)-p.x;
    float4 dz=float4(-7.,59.,91.,-74.)-p.z;
    float4 ahead=dx*lookup.x+dz*lookup.y;
    float4 aside=abs(dx*lookup.y-dz*lookup.x);
    float4 silhouette=(1.-smoothstep(8.,24.,aside))*smoothstep(2.,19.,ahead)
                      *(1.-smoothstep(53.,194.,ahead));
    float shadow=max(max(silhouette.x,silhouette.y),max(silhouette.z,silhouette.w));
    float gloss=saturate(.69*streak.g+.44*slits.a+.15*broad.g);
    float lightDistance=dot(-x,lookup);
    float filmWidth=abs(x.x*lookup.y-x.y*lookup.x);
    float waterLine=(1.-smoothstep(7.,20.,filmWidth+13.*(broad.r-.5)))*smoothstep(6.,28.,lightDistance)
                    *(1.-smoothstep(72.,176.,lightDistance));
    film*=1.-.327*shadow*(.309+.691*gloss);
    film+=float3(.053,.059,.099)*waterLine*(.221+.818*silvery)*(.481+.519*farGlint);
    float4 foot=abs(sqrt(dx*dx+dz*dz)-19.-6.*(streak.r-.5));
    float coast=1.-smoothstep(2.4,12.,min(min(foot.x,foot.y),min(foot.z,foot.w)));
    film+=float3(.089,.132,.174)*coast*(.11*gloss+.684*breaking+.314*shoal);
    return film;
}
half4 paint(View i):SV_Target {
    float3 p=i.p;
    float3 eye=SafeNormalize(GetCameraPositionWS()-p);
    float2 x=i.local;
    float radius=max(length(x),.01);
    float2 radial=x/radius;
    float time=_SkyState.x;
    float arc=i.uv.y;
    float drop=-i.uv.w;
    float rim=1.-smoothstep(-2.,9.,i.uv.z);
    float along=arc*.0168+time*.169;
    float2 baseUv=float2(i.uv.x*6.,along);
    float4 band=silkAt(baseUv);
    float4 jet=silkAt(float2(i.uv.x*10.+.005*band.r,arc*.0105+time*.211));
    float4 foam=silkAt(float2(i.uv.x*17.+.016*jet.g,arc*.0326+time*.374)+.048*band.rr);
    float ledge=1.-smoothstep(.42,2.7,abs(i.uv.z+.31)+.475*(band.b-.46));
    float wall=smoothstep(-.183,.936,drop+.18*(foam.g-.516)+.137*(jet.r-.363));
    float vapor=smoothstep(2.,17.,drop);
    float3 pool=stream(p,x,radial,time,eye,rim);
    float shafts=.469*band.g+.214*jet.g+.153*foam.a+.328*band.r;
    float upper=smoothstep(.199,.981,shafts);
    float light=saturate(.171+.74*upper-.196*jet.b+.074*foam.b);
    float3 streamers=lerp(float3(.024,.028,.066),float3(.143,.168,.287),light);
    float3 fall=lerp(streamers,float3(.317,.398,.647),vapor*(.62+.325*band.g));
    fall*=.765+.163*band.r+.297*jet.g;
    float folds=smoothstep(.61,.78,.43*foam.g+.237*jet.g+.387*band.g);
    // The shallow feeder turns over the lip before the faster plunge.
    // Sample by arc length so each ink line remains continuous at the bend.
    float4 lace=silkAt(float2(i.uv.x*31.+.047*(jet.b-.45),arc*.067+time*.591)+.021*foam.rg);
    float fray=smoothstep(.422,.812,.42*foam.g+.249*jet.r+.383*lace.g);
    float wrap=smoothstep(-4.8,-.67,i.uv.z)*(1.-smoothstep(1.9,10.1,i.uv.z));
    float rip=smoothstep(.395,.91,.74*lace.r+.37*foam.b);
    fall*=.849+.31*fray;
    // Water gathers speed as it pours over the rim. The comb bends round
    // the lip with the geometry and breaks apart in the vertical fall.
    float chute=smoothstep(.499,.67,.36*jet.g+.27*foam.b+.32*lace.r+.18*band.g);
    float velvet=1.-smoothstep(-7.,-1.4,i.uv.z);
    float3 body=lerp(pool,fall,wall);
    body+=float3(.135,.156,.244)*chute*(.58*wrap+.32*wall*(1.-velvet));
    body*=1.-.145*wall*(1.-chute);
    body+=wrap*float3(.039,.067,.11)*(.27*folds+.446*fray+.409*rip);
    body+=ledge*(.041+.11*folds)*float3(.53,.62,.84)*(.261+.863*band.a);
    // Broken silver crests curl over the lip. The thin horizontal lines in
    // the slow water are drawn out in the vertical sheet.
    float rib=i.uv.x*39.+.111*band.g+.043*lace.a;
    float4 silk=silkAt(float2(rib,arc*.107+time*.953)+.07*jet.gb);
    float hollows=abs(.587*lace.g+.287*silk.g+.126*foam.r-.494);
    float cell=1.-smoothstep(.013,.047+.32*min(.18,fwidth(hollows)),hollows);
    float trough=jet.g*.37+lace.r*.19+.264*foam.r+.26*band.a;
    float rimWash=1.-smoothstep(.291,3.36,abs(i.uv.z+.21+(jet.r-.49)*2.18));
    float thin=smoothstep(.482,.683,trough+.087*silk.r);
    float drift=wrap*thin*(.331+.669*cell)*(.53+.49*fray);
    body+=float3(.146,.234,.291)*drift*(.59+.72*rimWash);
    body+=float3(.19,.247,.293)*rimWash*thin*(.218+.31*cell+.283*chute);
    body+=float3(.084,.158,.209)*wall*chute*(.39+.33*fray)*silk.g;
    body+=smoothstep(8.,28.,drop)*float3(.037,.061,.115);
    float pixel=min(.143,length(fwidth(p.xz))*.436);
    [branch]if(_NarrowsCount>0&&drop<.48&&radius<83.){
        body=wakeAt(p,pixel,silk.g-.487,body);
    }
    float range=distance(GetCameraPositionWS(),p);
    float open=1.-smoothstep(310.,503.,range);
    float3 fogged=skyLocal(body,p,.118+.063*(1.-wall));
    float3 farther=skyLocal(body,p,.48);
    return half4(lerp(farther,fogged,open),1.);
}
 ENDHLSL
 Pass {
    Name "Last water at the gate"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment paint
    ENDHLSL
 }
 Pass {
    Name "Depth"
    Tags {"LightMode"="DepthOnly"}
    Cull Off ZWrite On ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex shape
    #pragma fragment dep
    half dep(View i):SV_Target{return i.pos.z;}
    ENDHLSL
 }
}
}