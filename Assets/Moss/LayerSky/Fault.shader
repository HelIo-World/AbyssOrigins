Shader "Moss/LayerSky/Fault" {
Properties {
    [NoScaleOffset] _Bristles ("Mineral wash", 2D)="white" {}
    [NoScaleOffset] _SilkField ("Striae", 2D)="gray" {}
    [NoScaleOffset] _CloudVein ("Sky flecks", 3D)="white" {}
    [NoScaleOffset] _RimHeight ("Escarpment",2D)="white" {}
    [HideInInspector] _FaultCell ("Sector",Vector)=(0,0,0,0)
}
SubShader{
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+304" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Ray.hlsl"
 #include "../DetailCoverage.hlsl"
 TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
 TEXTURE2D(_SilkField); SAMPLER(sampler_SilkField);
 TEXTURE2D(_RimHeight); SAMPLER(sampler_RimHeight);
 TEXTURE3D(_CloudVein); SAMPLER(sampler_CloudVein);
 CBUFFER_START(UnityPerMaterial)
 float4 _FaultCell;
 float _ReliefPair;
 CBUFFER_END
 float _MossTime;
 struct Mouth {
    float3 key:POSITION;
    float3 normal:NORMAL;
    float4 branch:TEXCOORD0;
    float2 tone:TEXCOORD1;
    float2 travel:TEXCOORD2;
 };
 struct View {
    float4 pos:SV_POSITION;
    centroid float3 p:TEXCOORD0;
    centroid float3 n:TEXCOORD1;
    centroid float4 feature:TEXCOORD2;
 };
 float4 rimAt(float2 address){
    // X wraps without an overlapping last texel. Y retains both end rings.
    float2 uv=(address*float2(288.,1440.)+.5)/float2(288.,1441.);
    return SAMPLE_TEXTURE2D_LOD(_RimHeight,sampler_RimHeight,uv,0.);
 }
 float2 basis(float a){
    float phi=frac(a)*6.28318530718;
    return float2(cos(phi),sin(phi));
 }
 View wallShape(Mouth v){
    View o;
    float kind=v.key.z;
    float key=v.branch.w;
    float2 slot=v.key.xy;
    float3 d=v.branch.xyz;
    float3 n=v.normal;
    // A parent and all its twigs use one deterministic transform. The rock
    // fabric and the shared boundary rows never receive this offset.
    float2 j=frac(float2(57.951,139.703)*key+_FaultCell.zw*float2(7.16,5.92))*2.-1.;
    if(kind>.5&&kind<12.5){
        slot.x+=j.x*.051;
        slot.y+=j.y*.051*(1.-step(_FaultCell.y,.1));
        float flip=step(.517,_FaultCell.w)*2.-1.;
        float3 scale=float3(flip*(1.+j.y*.143),1.+j.x*.147,1.+j.y*.133);
        d*=scale;
        n/=scale;
        if(kind>3.5&&kind<5.5){
            float sway=sin(v.tone.y+_MossTime*1.26+j.y*5.61);
            d.y+=v.tone.y*.248*sway;
        } else if(abs(kind-10.)<.25){
            float bend=sin(_MossTime*.86+j.x*4.9-.154*d.y);
            d.x+=v.tone.y*v.tone.y*.383*bend;
        }
    }
        if(v.travel.y>0.){
            // The draw distance uses the same orbit-aligned box as Slab.Rate.
            // _WorldSpaceCameraPos and the sector centre are both absolute.
            float3 centre=TransformObjectToWorld(0.);
            float3 eye=GetCameraPositionWS()-centre;
            float2 radial=normalize(centre.xz);
            float x=abs(eye.z*radial.x-eye.x*radial.y);
            float z=abs(dot(eye.xz,radial));
            float3 delta=max(0.,float3(x-70.,abs(eye.y)-64.,z-18.));
            float settle=smoothstep(v.travel.x,v.travel.y,length(delta));
            d=lerp(d,float3(0.,0.,-23.-13.*(1.-settle)),settle);
        }
    float2 cell=(_FaultCell.xy+slot)/float2(12.,45.);
    float4 ground=rimAt(cell);
    float2 unit=basis(cell.x);
    float2 side=float2(-unit.y,unit.x);
    float2 xz=unit*ground.r;
    float y=-3072.+5760.*cell.y;
    float2 horizontal;
    if(kind<.5){
        horizontal=-unit+side*ground.b;
        n=float3(horizontal.x,ground.a,horizontal.y);
    } else {
        if(kind>12.5&&(abs(_FaultCell.y-40.)>.25||_FaultCell.x>.25)){
            // Unique radial cave at the fault terminus.
            d=0.;
        }
        xz+=side*d.x-unit*d.z;
        y+=d.y;
        float radius=max(.1,length(xz));
        float2 local=float2(atan2(xz.y,xz.x)*.15915494309,(y+3072.)/5760.);
        float floorRadius=rimAt(local).g;
        float adjust=floorRadius-radius;
        xz*=1.+.5*(adjust+sqrt(adjust*adjust+2.36))/radius;
        horizontal=side*n.x-unit*n.z;
        n=float3(horizontal.x,n.y,horizontal.y);
    }
    o.p=float3(xz.x,y,xz.y);
    o.n=SafeNormalize(n);
    o.feature=float4(kind,v.tone,key);
    o.pos=TransformWorldToHClip(o.p);
    return o;
 }
 float4 rake(float2 uv,float lod){
    return SAMPLE_TEXTURE2D_LOD(_Bristles,sampler_Bristles,uv,lod);
 }
 float4 pigment(float2 uv,float lod){
    return SAMPLE_TEXTURE2D_LOD(_SilkField,sampler_SilkField,uv,lod);
 }
 float3 palette(float3 p,float3 normal,float3 eye,float4 k,float lod){
    int type=(int)(k.x+.5);
    float arc=atan2(p.z,p.x)*.15915494309;
    float y=p.y,depth=length(p.xz);
    float throat=smoothstep(1908.,2078.,y);
    float frost=1.-smoothstep(-2204.,-1267.,y);
    float low=1.-smoothstep(-611.,126.,y);
    float green=(1.-throat)*(1.-low);
    float rim=1.-smoothstep(-3028.,-2782.,y);
    // Whole turns are integral in each horizontal texture octave. The
    // mineral wash thus crosses the cut behind the observer without a seam.
    float2 terrace=float2(arc*19.+depth*.00641,y*.00981+.0041*depth);
    float4 wash=rake(terrace,lod);
    float2 shift=(wash.rg-.511)*.167;
    // Cylindrical bark stretches across the tops of projecting shelves.
    // The same pigment is projected from each major axis at the overhangs.
    float3 planar=abs(normal);
    planar*=planar;planar*=planar;
    planar/=max(.01,planar.x+planar.y+planar.z);
    float4 vein=rake(p.zy*float2(.029,.034)+shift*.67,lod+1.57)*planar.x;
    vein+=rake(p.xz*float2(.036,.032)+shift*.72,lod+1.62)*planar.y;
    vein+=rake(p.xy*float2(.033,.037)+shift*.56,lod+1.56)*planar.z;
    float4 chip=rake(float2(arc*145.+depth*.051,y*.124)+.087*vein.ba,lod+3.38);
    float4 glaze=rake(p.xz*.047+p.y*float2(.026,-.031)+.027*wash.bg,lod+2.01);
    chip=lerp(chip,glaze,.193+.436*planar.y);
    float4 runs=pigment(float2(arc*83.+depth*.011,y*.0073)+.116*wash.bg,lod+1.46);
    float4 lines=pigment(float2(arc*43.+depth*.027,y*.028)+shift.yx,lod+.91);
    float4 rock=SAMPLE_TEXTURE3D_LOD(_CloudVein,sampler_CloudVein,
                     p*float3(.0091,.0068,.0123)+.038*(wash.rbg-.5),lod*.318);
    float edge=dot(normal,eye);
    float3 sun=layerSunDir(y);
    float centre=-dot(normal.xz,p.xz/max(1.,depth));
    float variation=wash.x*.376+rock.z*.193+chip.r*.171+lines.a*.26;
    float vertical=runs.g*.63+.237*wash.g+.133*chip.b;
    float groove=smoothstep(.651,.872,vertical+.016*vein.g);
    float damp=smoothstep(.391,.716,.51*runs.a+.264*wash.b+.226*rock.r);
    float fleck=smoothstep(.47,.745,.32*chip.g+.211*runs.r+.31*vein.g+.159*wash.a);
    float chalk=smoothstep(.501,.687,.264*chip.b+.161*lines.g+.291*vein.a+.284*rock.g);
    float plane=y*.917+depth*.195+wash.b*5.612+lines.r*4.18+rock.b*9.74;
    float tier=sin(plane);
    float breakUp=sin(plane*.34+2.81*wash.r);
    float width=.133+.211*smoothstep(.66,2.74,lod);
    float seam=(1.-smoothstep(.013,width,abs(tier-.37)))*(.147/width);
    float beds=smoothstep(.21,.74,tier+breakUp*.39)*(.242+.758*fleck);
    float ceiling=saturate(.58+.459*normal.y+.148*centre);
    float occlusion=saturate(1.221-.00213*depth+.145*rock.g+.211*ceiling-.11*groove);
    float3 rust=lerp(float3(.146,.116,.083),float3(.374,.314,.201),chalk);
    float3 schist=lerp(float3(.042,.113,.127),float3(.182,.272,.199),variation);
    float3 phyllite=lerp(float3(.086,.075,.134),float3(.218,.207,.319),damp);
    float3 column=lerp(float3(.057,.084,.152),float3(.137,.216,.274),chalk);
    float3 colour=lerp(lerp(schist,rust,throat),lerp(phyllite,column,frost),low);
    float lit=dot(normal,sun);
    float grazing=pow(1.-saturate(abs(edge)),3.);
    float diffuse=smoothstep(-.186,.327,lit);
    float parcel=smoothstep(.316,.691,rock.r*.448+wash.b*.324+vein.r*.228);
    float tone=.136+.62*variation+.271*ceiling+.122*damp;
    colour*=tone*(.831+.196*vertical+.196*fleck+.174*chalk-.29*groove);
    colour*=1.+(.193*beds-.471*seam)*(.591+.636*throat);
    float crust=smoothstep(.341,.783,rock.b*.387+vein.b*.46+.153*chip.r);
    float3 lime=lerp(float3(.198,.324,.217),float3(.433,.477,.452),throat+.46*frost);
    colour+=lime*(.169*seam+.104*groove+.061*fleck)*chalk;
    float live=green*smoothstep(.381,.753,variation*.514+.163*vertical+.323*chip.a+
               .193*normal.y-.183*groove);
    float3 clump=lerp(float3(.022,.076,.032),float3(.192,.343,.076),
                    saturate(.571*crust+.229*chalk+.22*ceiling+.093*damp));
    colour=lerp(colour,clump,.82*live);
    float3 glow=0.;
    // Secondary structures have their own shade ranges. Fine strata on the
    // main wall continue through them, binding the crests into one cliff.
    if(type==1||type==3||type==10){
        float bark=smoothstep(.432,.647,.519*runs.x+.201*vein.r+.28*chip.a);
        float3 brown=lerp(float3(.039,.036,.031),float3(.199,.151,.074),bark);
        brown*=.561+variation+.159*groove;
        colour=lerp(brown,clump,.496*live+.286*ceiling);
        if(type==1)colour=lerp(colour,rust,.369*throat);
    } else if(type==2||type==13){
        colour=lerp(colour,colour*float3(.831,.958,.727),damp);
        colour=lerp(colour,clump,.57*green*saturate(normal.y+.1));
        if(type==13)colour*=.513+.42*k.z;
    } else if(type==4||type==5){
        float3 tip=lerp(float3(.235,.457,.082),float3(.461,.522,.171),k.w);
        colour=lerp(float3(.016,.054,.035),tip,saturate(.43*k.z+.23*ceiling+.4*fleck));
        colour*=.58+.36*k.y;
        glow=tip*.114*pow(saturate(-dot(sun,eye)),3.);
    } else if(type==11){
        colour=float3(.143,.224,.061)*(.46+variation);
        glow=float3(.421,.512,.094)*(k.z*.29+.231*chalk);
    } else if(type==6||type==9){
        float streak=smoothstep(.412,.876,.142*lines.b+.633*runs.a+.225*vein.r);
        colour*=.826+.287*streak+.227*k.z;
        float3 streaks=lerp(float3(.226,.194,.276),float3(.173,.269,.259),frost);
        colour+=streaks*(.231*groove+.217*streak)*crust;
    } else if(type==7||type==8||type==12){
        float3 light=lerp(float3(.154,.228,.291),float3(.337,.537,.668),variation);
        float reflected=saturate(.43+.61*reflect(-eye,normal).y);
        float glass=saturate(fleck*.227+groove*.231+.371*k.z+reflected*.147);
        colour=lerp(colour,light*lerp(.27,1.12,glass),type==12?.52:.879);
        glow+=light*(.061*chalk+.134*grazing)*(.372+.628*k.z);
    }
    float snow=smoothstep(.217,.719,normal.y+.261*wash.g+.127*chip.a-.213*groove);
    float rime=saturate(.083*frost+.737*rim+step(7.5,k.x)*.114*frost);
    colour=lerp(colour,float3(.379,.49,.517)*(.72+.453*crust),.79*snow*rime);
    float flash=pow(saturate(dot(normal,SafeNormalize(eye+sun))),18.);
    float3 glint=float3(.119,.234,.217)*damp*(flash+.213*grazing)*(.246+.754*green);
    float3 fill=lerp(float3(.181,.298,.39),float3(.713,.832,.886),ceiling);
    fill=lerp(fill,float3(.381,.362,.583),.626*low);
    float3 axial=lerp(float3(1.39,1.274,.939),float3(.683,.84,1.23),low);
    float sunlight=diffuse*(.542+.314*normal.y+.196*ceiling)*(.425+.809*parcel);
    float3 illumination=lerp(fill,axial,saturate(sunlight));
    // The upper eighty metres are weathered slate, with iron-stained
    // roots where the spurs break the seam. Moss survives in pockets.
    float scarp=smoothstep(1984.,2056.,y+12.*(wash.b-.5));
    if(scarp>.001){
        float band=smoothstep(.26,.71,variation-.11*groove);
        float3 granite=lerp(float3(.065,.056,.061),float3(.218,.224,.231),band);
        granite*=.71+.31*fleck+.34*beds-.35*groove-.33*seam;
        if(type==1||type==3||type==10){
            granite=lerp(float3(.064,.03,.021),float3(.183,.108,.069),band)*(.68+.53*fleck);
            granite+=float3(.12,.163,.151)*ceiling*chalk;
        }
        if(type==4||type==5||type==11)granite*=float3(.45,.48,.26);
        colour=lerp(colour,granite,scarp*.962);
        glow*=1.-.91*scarp;
    }
    colour*=illumination*occlusion*(.113+.887*k.y);
    colour+=glint*k.y+glow;
    // A recessed mouth points back to the third layer. Falloff is tied
    // to the carved depth, leaving the arch and its outer lip illuminated.
    float2 q=(float2(p.z-2.73,y-2086.)+2.16*(vein.br-.47)+4.3*(rock.gb-.51))/float2(21.91,17.317);
    float recess=(1.-smoothstep(.33,1.397,dot(q,q)+.139*(wash.r-.5)))*smoothstep(214.,237.,p.x);
    colour*=1.-.958*recess;
    colour+=float3(.173,.087,.027)*.127*saturate(1.-abs(q.y+.48))*recess*fleck;
    // A semi-dry brush on bands, fractured calcite and hanging vegetation.
    float trace=smoothstep(.486,.766,.257*rock.g+.315*runs.g+.428*vein.a);
    float salt=smoothstep(.452,.677,chip.b*.45+vein.r*.21+lines.r*.34);
    float crystal=saturate((chalk*.395+.605*salt)*smoothstep(.247,.719,normal.y+.39*parcel));
    float breaks=smoothstep(.294,.721,.153*chip.r+.312*wash.r+.283*runs.r+.252*vein.b);
    float occluded=lerp(.627,1.38,breaks)*lerp(.811,1.173,trace);
    colour*=lerp(.984,occluded,.853);
    float3 flecks=lerp(float3(.19,.28,.117),float3(.202,.324,.373),max(low,throat));
    colour+=flecks*(.31*crystal+.047*groove)*(.22+.78*diffuse)*(.09+.91*k.y)*(1.-recess);
    // Tight highlights pick out the slick lower cliffs near the sea.
    colour+=float3(.273,.339,.423)*(.229*crystal+.122*flash)*frost*crust;
    return max(0.,colour);
 }
 half4 cliff(View i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(_ReliefPair,i.pos.xy);
    float3 ray=GetCameraPositionWS()-i.p;
    float d=max(length(ray),.001);
    float3 eye=ray/d;
    float3 n=SafeNormalize(i.n);
    // A fragment's angular footprint is stable across MSAA edges and grazing
    // views. This avoids high-frequency flicker on distant column faces.
    float pix=2.*d/max(1.,_ScaledScreenParams.y*abs(UNITY_MATRIX_P[1][1]));
    float lod=clamp(log2(max(.01,pix*8.17))+.81*(1.-saturate(abs(dot(n,eye)))),0.,7.);
    float3 ink=palette(i.p,n,eye,i.feature,lod);
    // Keep at least two strata visible before the universal aerial veil.
    float range=.369+.317*smoothstep(49.,258.,d)+.276*smoothstep(246.,455.,d);
    float2 opening=(i.p.zy-float2(2.73,2086.))/float2(24.,18.);
    range*=1.-.38*(1.-smoothstep(.02,1.12,dot(opening,opening)))*smoothstep(224.,246.,i.p.x);
    return half4(reachAir(ink,GetCameraPositionWS()-ray*range),1.);
 }
 half4 wallNormal(View i,out uint mask:SV_Coverage):SV_Target{mask=detailCoverage(_ReliefPair,i.pos.xy);return half4(SafeNormalize(i.n),0.);}
 half wallDepth(View i,out uint mask:SV_Coverage):SV_Target{mask=detailCoverage(_ReliefPair,i.pos.xy);return i.pos.z;}
 ENDHLSL
 Pass{
    Name "Exposed erosion"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex wallShape
    #pragma fragment cliff
    ENDHLSL
 }
 Pass{
    Name "Rim depth"
    Tags {"LightMode"="DepthOnly"}
    Cull Off ZWrite On ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex wallShape
    #pragma fragment wallDepth
    ENDHLSL
 }
 Pass{
    Name "Rim normal"
    Tags {"LightMode"="DepthNormals"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex wallShape
    #pragma fragment wallNormal
    ENDHLSL
 }
}
}
