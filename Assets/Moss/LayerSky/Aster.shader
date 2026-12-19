Shader "Moss/LayerSky/Aster" {
Properties {
    [NoScaleOffset] _Bristles ("Ground pigments", 2D)="white" {}
    [NoScaleOffset] _SilkField ("Shear rings", 2D)="gray" {}
    [NoScaleOffset] _CloudVein ("Pores", 3D)="white" {}
}
SubShader{
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+152" "DisableBatching"="True"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Ray.hlsl"
 #include "../DetailCoverage.hlsl"
 float _ReliefPair;
 TEXTURE2D(_Bristles); SAMPLER(sampler_Bristles);
 TEXTURE2D(_SilkField); SAMPLER(sampler_SilkField);
 TEXTURE3D(_CloudVein); SAMPLER(sampler_CloudVein);
 float _MossTime;
 struct Stone {
    float3 p:POSITION;
    float3 n:NORMAL;
    float4 coat:TEXCOORD0;
    float4 misc:TEXCOORD1;
    float3 seat:TEXCOORD2;
 };
 struct View {
    float4 pos:SV_POSITION;
    centroid float3 p:TEXCOORD0;
    centroid float3 n:TEXCOORD1;
    centroid float4 coat:TEXCOORD2;
    centroid float4 misc:TEXCOORD3;
    centroid float occlusion:TEXCOORD4;
 };
 View stoneVertex(Stone i){
    float3 p=TransformObjectToWorld(i.p);
    if(i.seat.y>420.){
        float3 root=i.seat;
        float a=smoothstep(58.,81.,distance(GetCameraPositionWS(),root));
        float vine=(abs(i.coat.x-5.5)<.9)?saturate((root.y-p.y)*.236):0.;
        p.xz+=vine*vine*float2(.014,-.031)*sin(1.782*_MossTime+.433*root.x-.319*p.y);
        p=lerp(p,root,a);
    }
    View o;
    o.p=p;o.pos=TransformWorldToHClip(p);
    o.n=TransformObjectToWorldNormal(i.n);o.coat=i.coat;o.misc=i.misc;
    o.occlusion=(i.seat.y>420.)?1.:i.misc.w;
    return o;
 }
 float4 marks(float2 uv,float lod){
    return SAMPLE_TEXTURE2D_LOD(_Bristles,sampler_Bristles,uv,max(lod,0.));
 }
 float4 slate(float2 uv,float lod){
    return SAMPLE_TEXTURE2D_LOD(_SilkField,sampler_SilkField,uv,max(lod,0.));
 }
 float4 fluid(float3 st,float lod){
    return SAMPLE_TEXTURE3D_LOD(_CloudVein,sampler_CloudVein,st,max(lod,0.));
 }
 half4 stonePixel(View i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(_ReliefPair,i.pos.xy);
    float3 p=i.p;
    float3 ray=GetCameraPositionWS()-p;
    float d=max(length(ray),.02);
    float3 eye=ray/d;
    float3 sm=SafeNormalize(i.n);
    float3 face=SafeNormalize(cross(ddy(p),ddx(p)));
    face*=dot(face,sm)<0.?-1.:1.;
    int kind=int(floor(i.coat.x+.5));
    bool crystal=kind==3||kind==4;
    float3 n=SafeNormalize(lerp(sm,face,crystal?.931:kind==8||kind==9?.742:kind>=5?.443:.328));
    if(dot(n,eye)<0.)n=-n;
    float pix=2.*d/max(1.,_ScaledScreenParams.y*abs(UNITY_MATRIX_P[1][1]));
    float grazing=pow(1.-saturate(dot(n,eye)),2.);
    float lod=clamp(log2(max(.01,pix*28.))+.792*grazing,0.,8.);
    float4 pore=fluid(p*float3(.023,.036,.027),lod-2.86);
    float4 press=slate(p.xz*.013+p.y*float2(-.013,.007),lod-1.88);
    float ore=i.misc.y;
    float mouth=saturate(i.misc.x);
    float h=i.coat.z;
    float t=_MossTime;
    float cavity=saturate(i.occlusion);
    float3 halfEye=SafeNormalize(eye+float3(.29,.89,.218));
    float sunny=saturate(.48*n.y+.217*n.x-.17*n.z+.49);
    float sparkle=pow(saturate(dot(halfEye,n)),36.);
    float3 rgb=0.;
    // Cut quartz shares a hue family with the floor pieces. Internal faults
    // move more slowly than the face reflections. Chips expose a chalk cap.
    if(crystal){
        float palette=ore;
        float3 core=palette<.384?float3(.013,.133,.147):
                    palette<.71?float3(.028,.067,.148):
                    palette<.918?float3(.103,.171,.195):float3(.119,.053,.096);
        float3 crown=palette<.384?float3(.174,.518,.444):
                    palette<.71?float3(.114,.268,.514):
                    palette<.918?float3(.389,.534,.498):float3(.436,.188,.239);
        float3 inward=p-eye*(.122+.196*pore.r)*(.93-.49*h);
        float4 cut=fluid(inward*.068+float3(.13,.046,.177),lod-1.181);
        float4 sheet=slate(float2(.14*(inward.x+1.42*inward.z)+i.misc.z,.347*h+.131*inward.y)+cut.rr*.046,lod+.79);
        float4 grain=marks(p.xz*.222+p.y*float2(-.063,.041),lod+1.432);
        float facet=saturate(.4+.52*dot(n,float3(-.428,.659,.509))+.09*sheet.b);
        float split=smoothstep(.365,.772,sheet.g*.42+cut.r*.47+.11*grain.a);
        float flaw=smoothstep(.539,.723,sheet.a*.431+.241*cut.b+.328*sheet.r);
        float mortar=.17+.83*smoothstep(.097,.816,h);
        float edge=1.-smoothstep(.857,.924,saturate(dot(sm,face)));
        float near=1.-smoothstep(9.,74.,d);
        float fresnel=smoothstep(.018,.718,grazing);
        float flash=pow(saturate(dot(n,SafeNormalize(eye+float3(-.513,.717,-.49)))),15.);
        float glow=.08+.49*split+.16*flaw+.26*facet;
        rgb=lerp(core*.461,crown,.104+glow*.446)*(.52+.33*facet+.48*mouth)*mortar;
        rgb*=.55+.76*facet+.14*grain.g;
        rgb+=crown*(.16*flaw+.23*edge*near+.21*fresnel+.112*cut.g)*mortar;
        rgb+=float3(.618,.841,.801)*(.591*sparkle+.116*flash+.106*edge*glow*near)*mortar;
        float wet=kind==4?smoothstep(.88,.97,h):smoothstep(.81,.98,h);
        rgb+=wet*lerp(core,crown,.72)*(.28+.267*sunny);
        // Light passing through the final taper picks up the neighbouring
        // mineral, with a finer line in place of broad glowing borders.
        float slice=abs(h-.742-.051*(sheet.b-.48));
        float silver=1.-smoothstep(.012,.034+min(.12,pix*.69),slice);
        float opal=1.-smoothstep(.015,.052,abs(sheet.g-.591-.128*grain.b));
        rgb*=.503+.747*cavity;
        rgb+=crown*(.087+.13*split+.14*fresnel)*mortar*facet;
        rgb+=float3(.607,.78,.744)*(.14*silver+.074*opal)*mortar*(.41+.57*near);
        rgb*=1.-.143*(1.-smoothstep(.01,.47,h));
    }else{
        // Weighted projections retain grain on horizontal shelves, wet
        // overhangs and nearly vertical walls, with broad breaks before detail.
        float3 w=n*n;w*=w;w/=max(.0001,w.x+w.y+w.z);
        float2 warp=(pore.ba-.5)*.047;
        float4 rock=marks(p.zy*float2(.079,.136)+warp,lod+.81)*w.x+
                    marks(p.xz*.114+warp,lod+.81)*w.y+
                    marks(p.xy*float2(.079,.136)+warp,lod+.81)*w.z;
        float4 salt=marks(p.xz*.314+p.y*float2(.17,-.22)+warp*.451,lod+2.13);
        float4 seams=slate(float2(.117*p.x+.147*p.z,.236*p.y-.051*p.z)+warp,lod+1.81);
        float stratum=.752*p.y+.17*p.z-.116*p.x+2.84*pore.a+.561*rock.g;
        float softBand=.5+.5*sin(.59*p.y+.138*p.x+.074*p.z+4.1*pore.r+1.73*press.g);
        float rift=.5+.5*cos(stratum*4.);
        float strat=1.-smoothstep(.07,.34,rift+.141*seams.a);
        float plane=saturate(.322*pore.r+.217*salt.g+.284*rock.r+.177*press.b);
        float shallow=smoothstep(.238,.713,plane+.071*ore);
        float fossil=smoothstep(.49,.79,.231*seams.b+.437*rock.a+.168*salt.g+.164*pore.a);
        float crack=smoothstep(.39,.726,.627*seams.r+.189*rock.a+.184*pore.g);
        float3 cold=lerp(float3(.012,.023,.043),float3(.091,.137,.178),shallow);
        float3 green=lerp(float3(.027,.064,.057),float3(.149,.207,.114),shallow);
        float3 quartz=lerp(float3(.029,.099,.117),float3(.149,.249,.252),shallow);
        float patina=smoothstep(.34,.72,.41*pore.r+.279*rock.g+.311*seams.g);
        float shade=.481+.238*sunny+.144*press.r+.387*mouth;
        float wet=fossil*(.293+.52*grazing+.38*crack+.34*sparkle);
        rgb=lerp(cold,green,mouth*.834*patina);
        rgb=lerp(rgb,quartz,(.127+.291*crack)*patina*(1.-.79*mouth));
        rgb*=shade*(1.-.236*strat)*(.816+.314*rock.r);
        rgb=lerp(rgb,float3(.045,.097,.046)+.113*plane*float3(.44,1.,.216),
                 mouth*smoothstep(.12,.793,n.y+.312*press.r)*patina);
        rgb+=float3(.129,.167,.196)*wet*.618;
        rgb+=float3(.122,.261,.287)*fossil*crack*(.177+.358*i.misc.z);
        rgb+=float3(.069,.114,.158)*(.231+.329*press.r)*grazing;
        rgb*=.35+.801*cavity;
        rgb*=.864+.226*softBand;
        if(kind==0){
            // Quartz reflecting onto the damp wall, dark slate between
            // the chambers and a warm rim underneath the exposed overhangs.
            float slide=smoothstep(.243,.786,softBand);
            float polish=.38+.51*slide+.27*wet;
            float3 reflection=float3(.052,.177,.181)*(.18+.524*i.misc.z)*cavity;
            rgb=rgb*(.591+.246*sunny+.154*mouth+.276*wet)+
                   reflection*(.466*polish+.367*strat+.171*shallow);
            rgb+=float3(.214,.211,.153)*mouth*press.b*sunny*.221;
        }
        if(kind==8){
            // Slate, tilted along the same bedding plane as the host wall.
            // A cool reflected band on the underside and small rubbed breaks
            // at its chipped edges keep the rim from becoming a bright tube.
            float q=stratum*1.42+.39*rock.g+.328*seams.r;
            float band=abs(frac(q)-.5);
            float fade=1.-smoothstep(.04,.59,fwidth(q));
            float fissure=(1.-smoothstep(.014,.089,band))*fade;
            float chip=(1.-smoothstep(.016,.076,abs(band-.113)))*fade;
            float tilted=saturate(.462+.39*dot(n,float3(-.67,.517,.44)));
            float slope=smoothstep(-.317,.72,n.y+.312*salt.g);
            float3 slate=lerp(float3(.009,.022,.037),float3(.041,.097,.127),tilted);
            float3 patinated=lerp(slate,float3(.081,.148,.127),slope*mouth*patina);
            rgb=lerp(patinated,rgb,.321+.253*slope+.213*wet)*(.368+.712*cavity);
            rgb*=.791+.29*tilted+.21*plane-.376*fissure;
            rgb+=float3(.066,.161,.164)*(.281*crack+.316*chip*shallow+.58*fossil*wet)*cavity;
            rgb+=float3(.061,.126,.139)*grazing*crack*(.23+.34*slope);
        }
        if(kind==9){
            float3 crust=lerp(float3(.018,.028,.043),float3(.07,.222,.179),shallow*crack);
            rgb=lerp(crust,rgb,.24+.19*wet);
            rgb+=float3(.18,.213,.204)*fossil*crack*(grazing+.16);
            rgb*=.283+.717*cavity;
        }
        if(kind==7){
            float throat=i.coat.w;
            rgb=lerp(rgb,rgb*1.9+float3(.267,.478,.485),throat*throat);
        }
        if(kind==2){
            float3 vein=lerp(float3(.061,.127,.168),float3(.114,.25,.208),i.misc.z);
            rgb=lerp(rgb,vein*(.81+.73*wet+.31*shallow),.67*fossil+.21);
            rgb+=vein*(.311*grazing+.262*shallow+.244*fossil);
        }
        if(kind==5)rgb=lerp(float3(.012,.008,.012),float3(.177,.119,.053),plane*sunny)*(.59+.54*cavity);
        if(kind==6)rgb=lerp(float3(.021,.037,.026),float3(.238,.342,.08),shallow)*(.49+.473*mouth);
        rgb*=.58+.42*i.coat.w;
    }
    float aerial=.345+.42*smoothstep(17.,124.,d)+.229*smoothstep(119.,305.,d);
    return half4(reachAir(max(.0003,rgb),GetCameraPositionWS()-ray*aerial),1.);
 }
 half4 normalView(View i,out uint mask:SV_Coverage):SV_Target{mask=detailCoverage(_ReliefPair,i.pos.xy);return half4(SafeNormalize(i.n),0.);}
 half writeDepth(View i,out uint mask:SV_Coverage):SV_Target{mask=detailCoverage(_ReliefPair,i.pos.xy);return i.pos.z;}
 ENDHLSL
 Pass{
    Name "Eroded ledges"
    Tags {"LightMode"="UniversalForward"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex stoneVertex
    #pragma fragment stonePixel
    ENDHLSL
 }
 Pass{
    Name "Stone depth"
    Tags {"LightMode"="DepthOnly"}
    Cull Off ZWrite On ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex stoneVertex
    #pragma fragment writeDepth
    ENDHLSL
 }
 Pass{
    Name "Stone normal"
    Tags {"LightMode"="DepthNormals"}
    Cull Off ZWrite On
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex stoneVertex
    #pragma fragment normalView
    ENDHLSL
 }
}
}