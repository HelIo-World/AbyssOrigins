Shader "Moss/Reach/Bank" {
 Properties {
   [NoScaleOffset] _Bristles ("Gouache",2D)="gray" {}
   [NoScaleOffset] _SilkField ("Seepage",2D)="gray" {}
   [NoScaleOffset] _Partings ("Shale and leaf impressions",2D)="gray" {}
 }
 SubShader {
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "Assets/Moss/Studio.hlsl"
   #include "Assets/Moss/ReachLight.hlsl"
   #include "../DetailCoverage.hlsl"
   float _ReliefPair;
   half4 bankShadow(float4 pos:SV_POSITION,out uint mask:SV_Coverage):SV_Target{
       mask=detailCoverage(_ReliefPair,pos.xy);
       return 0;
   }
   half4 bankNormal(Screen i,out uint mask:SV_Coverage):SV_Target{
       mask=detailCoverage(_ReliefPair,i.pos.xy);
       return flatNormal(i);
   }
   half bankDepth(Screen i,out uint mask:SV_Coverage):SV_Target{
       mask=detailCoverage(_ReliefPair,i.pos.xy);
       return i.pos.z;
   }
   TEXTURE2D(_Bristles);  SAMPLER(sampler_Bristles);
   TEXTURE2D(_SilkField); SAMPLER(sampler_SilkField);
   TEXTURE2D(_Partings); SAMPLER(sampler_Partings);

   struct Land {
       float4 pos:SV_POSITION;
       centroid float3 coord:TEXCOORD0;
       centroid float3 normal:TEXCOORD1;
       centroid float4 cut:TEXCOORD2;
       centroid half4 mineral:TEXCOORD3;
       centroid half4 life:TEXCOORD4;
   };
   float terraceRange(float a,float b,float skirt,float s){
       return smoothstep(a-skirt,a,s)*(1.-smoothstep(b,b+skirt,s));
   }
   Land ridge(Source input){
       Land o;
       o.coord=TransformObjectToWorld(input.xyz);
       o.pos=meadowClip(o.coord);
       o.normal=TransformObjectToWorldNormal(input.normal);
       o.cut=input.tex;
       float s=o.cut.x;
       // Botanical districts overlap. Receiving this interpolation per
       // vertex also keeps a broad wash at both sides of a sector boundary.
       float dry=1.-smoothstep(291.,442.,s);
       float cave=terraceRange(5804.,6036.,56.,s);
       float ice=terraceRange(6647.,6956.,191.,s);
       float green=terraceRange(7297.,8357.,162.,s);
       float below=smoothstep(9548.,10324.,s);
       float slate=smoothstep(12090.,13676.,s);
       float rime=smoothstep(14941.,16623.,s);
       float tide=smoothstep(18011.,18361.,s);
       float wet=terraceRange(962.,6950.,671.,s);
       float sulphur=terraceRange(4007.,4057.,34.,s);
       o.mineral=half4(dry,cave,below,slate);
       o.life=half4(max(ice,rime*(1.-.38*tide)),green,wet,sulphur);
       return o;
   }
   float4 daub(float2 uv){return SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,uv);}
   float4 shale(float2 uv){return SAMPLE_TEXTURE2D(_Partings,sampler_Partings,uv);}
   float4 seep(float2 uv){return SAMPLE_TEXTURE2D(_SilkField,sampler_SilkField,uv);}
   // Three fixed projections keep the same stroke attached to a vertical
   // corner, the edge of a moss cushion and a flat plane during motion.
   float4 rockWash(float3 p,float3 w){
       return daub(p.zy)*w.x+daub(p.xz)*w.y+daub(p.xy)*w.z;
   }
   float4 rockGrain(float3 p,float3 w){
       return shale(p.zy)*w.x+shale(p.xz)*w.y+shale(p.xy)*w.z;
   }
   half4 paintBed(Land i,out uint mask:SV_Coverage):SV_Target{
       mask=detailCoverage(_ReliefPair,i.pos.xy);
       float3 p=i.coord;
       waterLimit(p);
       float3 v=gladeView(p);
       float3 n=SafeNormalize(i.normal);
       float3 face=SafeNormalize(cross(ddy(p),ddx(p)));
       face*=dot(face,n)<0.?-1.:1.;
       float s=i.cut.x,u=i.cut.y;
       float dry=i.mineral.x,cave=i.mineral.y,low=i.mineral.z,slate=i.mineral.w;
       float frost=i.life.x,meadow=i.life.y,wet=i.life.z,acid=i.life.w;
       float airDistance=distance(_WorldSpaceCameraPos,p);
       float nearRange=1.-smoothstep(9.,36.,airDistance);
       float stone=saturate(i.cut.z+.47*(1.-max(0.,n.y)));
       float3 planes=n*n;
       planes*=planes;
       planes/=max(.001,planes.x+planes.y+planes.z);
       float2 skew=p.xz+float2(.329,-.72)*p.y;
       float4 clouds=daub(skew*.0267);
       float4 wash=rockWash(p*.113+.121*clouds.rbg,planes);
       float4 strokes=rockWash(p*float3(.459,.351,.493)+.121*wash.bag,planes);
       float2 dripUv=float2(.079*s+.011*length(p.xz),.023*p.y+.007*s);
       float4 drip=seep(dripUv+.052*clouds.rb);
       float4 fracture=rockGrain(p*float3(.156,.252,.183)+.026*wash.agr+.041*clouds.gar,planes);
       float4 leaves=shale(.346*p.xz+.013*wash.ba+.126*clouds.rg);
       float4 fleck=daub(skew*float2(.951,.649)+.133*strokes.zw);
       float value=dot(float4(clouds.b,wash.r,strokes.a,drip.g),float4(.305,.371,.206,.118));
       float lichen=dot(float3(clouds.a,wash.g,strokes.r),float3(.42,.39,.19));
       float warm=dot(float3(wash.a,strokes.y,clouds.g),float3(.36,.24,.40));
       float cut=saturate(.41*drip.r+.32*wash.g+.27*clouds.x);
       float lightMoss=smoothstep(.382,.714,value+.071*clouds.r);
       float pools=wet*smoothstep(.548,.771,cut)*smoothstep(.765,.989,n.y);
       float soak=saturate(.63*wet+.45*cave+.11*low);
       float rim=smoothstep(.606,.791,.41*wash.a+.31*clouds.a+.28*drip.a);
       // Shift the trail round islands of growth. There is no sharp line
       // painted along the centre and no bare lane across the flower meadow.
       float churn=abs(u+2.18*(clouds.r-.49)+1.83*(wash.y-.5)+.89*(strokes.a-.43));
       float soilBreak=smoothstep(.41,.64,.45*warm+.34*wash.b+.21*clouds.g);
       float trail=(1.-smoothstep(.07,1.27,churn+.67*strokes.y-.29))*
                    (1.-.94*meadow)*soilBreak*.61;
       float top=saturate(1.32*n.y-.19);
       float pockets=smoothstep(.418,.679,lichen+.13*top-.091*rim+.07*lightMoss);
       float mat=saturate(.58*top+.63*pockets-.88*stone+.42*meadow-.502*trail);
       mat*=saturate(1.-.51*dry-.79*cave-.78*slate-.45*low-.55*frost);
       mat=lerp(mat,.01,acid*smoothstep(2.,9.,u));
       float3 root=lerp(float3(.016,.064,.033),float3(.137,.282,.041),lightMoss);
       root=lerp(root,lerp(float3(.033,.115,.061),float3(.309,.572,.112),lightMoss),meadow);
       root=lerp(root,lerp(float3(.021,.047,.047),float3(.136,.198,.094),lightMoss),low);
       root=lerp(root,root*float3(1.13,1.03,.81),.72*warm);
       // Broad cut beds. Harder seams and cold blue planes grow out of
       // the same warm rust exposed much higher in the shaft.
       float lit=smoothstep(.255,.816,value+.091*fracture.g);
       float3 shaleHue=lerp(float3(.041,.072,.059),float3(.182,.211,.131),lit);
       float3 clay=lerp(float3(.081,.059,.043),float3(.362,.272,.167),lit);
       float3 schist=lerp(float3(.038,.042,.075),float3(.181,.181,.247),lit);
       float3 basalt=lerp(float3(.029,.062,.083),float3(.153,.213,.245),lit);
       float3 vein=lerp(shaleHue,clay,dry);
       vein=lerp(vein,schist,low);
       vein=lerp(vein,basalt,max(slate,cave));
       vein=lerp(vein,lerp(float3(.028,.074,.098),float3(.272,.448,.502),lit),frost);
       vein=lerp(vein,float3(.168,.111,.047)*(.52+lit),acid*smoothstep(2.,11.,u));
       float3 peat=lerp(float3(.037,.057,.031),float3(.197,.151,.062),warm);
       vein=lerp(vein,peat,.51*trail*(1.-max(max(dry,low),max(cave,frost))));
       // Stepped bedding is tilted across long faces, the outer rim catches
       // a little pale mineral and glancing light beneath the topsoil.
       float plane=p.y*.91+length(p.xz)*.184+3.54*clouds.g+1.517*wash.r;
       float strike=sin(plane*2.221+.793*drip.y);
       float hardness=1.-smoothstep(.35,1.74,fwidth(plane));
       float layer=(1.-smoothstep(.017,.224,abs(strike-.094)))*hardness;
       float fissure=saturate(1.-fracture.r)*(.41+.66*smoothstep(.31,.77,warm));
       float fineSplit=(1.-leaves.r)*nearRange*smoothstep(.344,.764,value);
       float exposure=saturate(.293+stone*.79+.52*slate+.31*dry);
       vein*=1.+exposure*(.371*(fracture.g-.5)+.191*(drip.g-.5)-.387*fissure-.132*fineSplit);
       vein*=1.+(.148*smoothstep(.14,.727,strike)-.286*layer)*stone;
       vein+=float3(.093,.147,.106)*smoothstep(.486,.723,drip.r)*layer*stone;
       float sheen=smoothstep(.6,.858,.52*strokes.b+.31*wash.r+.17*fleck.a);
       float snow=frost*smoothstep(.371,.811,.53*lichen+.31*frost+.36*n.y-.16*stone-.21*trail);
       vein=lerp(vein,float3(.416,.556,.622)*(.672+.431*warm),snow*.69);
       float3 pigment=lerp(vein,root,mat);
       // Shallow ochre rubs under the ferns, then broken pale scuffs on slate.
       // Follow the same winding gap as the seeded floor. Ease the wear out
       // across level landings and the flower garden.
       float scuff=(1.-smoothstep(.23,1.23,churn+.39*(strokes.y-.49)+.19*(fleck.r-.51)));
       float marked=scuff*top*saturate(1.-.93*meadow-.69*cave)*(1.-smoothstep(.07,.221,abs(n.y-1.)));
       marked*=.15+.85*smoothstep(.002,.023,1.-n.y);
       float3 bare=lerp(float3(.172,.146,.071),float3(.33,.301,.158),warm);
       bare=lerp(bare,float3(.233,.275,.296)*(.61+.68*warm),max(slate,frost));
       float polish=saturate(.15+.63*trail+.23*smoothstep(.3,.72,wash.b+strokes.g*.22));
       pigment=lerp(pigment,bare,marked*.68*polish);
       pigment+=float3(.05,.048,.032)*marked*smoothstep(.58,.85,leaves.b+.16*strokes.a)*nearRange;
       pigment=lerp(pigment,float3(.197,.309,.121),.219*rim*(1.-low)*(1.-dry)*(1.-cave));
       float chips=(leaves.b-.502)*nearRange*top;
       float stain=(leaves.a-.502)*nearRange*top*(1.-cave)*(1.-frost);
       pigment*=1.+.21*(strokes.r-.5)+.131*(fleck.a-.5)*nearRange+.21*sheen+.99*chips+.79*stain;
       pigment+=max(0.,stain)*lerp(float3(.094,.165,.024),float3(.27,.135,.047),warm);
       pigment+=max(0.,chips)*float3(.101,.099,.085);
       pigment=lerp(pigment,pigment*float3(.58,.76,.841),pools);
       // Ambient occlusion under fluted edges, shadow-map detail from actual
       // crowns, and low-frequency dapple over the open garden. Scene linear.
       float3 N=SafeNormalize(lerp(n,face,.063+.38*stone)+
              float3(strokes.g-.5,.034,strokes.r-.5)*(.195+.076*nearRange));
       Light sun=GetMainLight(TransformWorldToShadowCoord(p));
       float dotN=dot(N,sun.direction);
       float ambient=saturate(.433+.382*N.y+.177*dotN);
       float lightPools=smoothstep(.247,.676,.54*clouds.y+.32*wash.b+.14*drip.x);
       float shadow=saturate(sun.shadowAttenuation);
       float cast=shadow*smoothstep(-.168,.31,dotN)*(.662+.338*saturate(dotN));
       cast*=lerp(.58+.42*lightPools,.93+.07*lightPools,meadow)*(1.-.871*cave);
       float3 cool=lerp(float3(.236,.293,.411),float3(.519,.718,.867),ambient);
       float3 hot=lerp(float3(1.268,1.172,.972),float3(1.074,1.159,1.232),frost);
       float3 lamp=lerp(cool,hot,cast);
       lamp*=lerp(1.,float3(.538,.754,.83),cave);
       // Chipped banks use a per-piece mineral grade above the bank range.
       // Pale quartz rims catch the light above blue, shaded fracture faces.
       if(i.cut.z>1.1){
           float grade=saturate((i.cut.z-1.21)*1.35);
           float litEdge=smoothstep(.79,.99,i.cut.w);
           float3 smallRock=lerp(float3(.037,.052,.059),float3(.234,.241,.205),grade);
           smallRock=lerp(smallRock,lerp(float3(.034,.077,.097),float3(.257,.412,.477),grade),frost);
           smallRock*=.81+.2*wash.g+.18*strokes.r;
           pigment=lerp(pigment,smallRock,.81-.13*meadow);
           pigment+=lerp(float3(.042,.037,.025),float3(.097,.137,.145),frost)*litEdge*top;
       }
       float3 c=pigment*lamp;
       float facing=saturate(dot(N,v)),rimLight=pow(1.-facing,3.1);
       float mirror=pow(saturate(dot(N,SafeNormalize(v+sun.direction))),44.);
       c+=float3(.097,.164,.174)*(.42*rimLight+.62*mirror*cast)*(.289*soak+.661*pools+.32*frost);
       c+=float3(.018,.048,.032)*smoothstep(.831,.982,drip.b)*soak*stone;
       c+=float3(.009,.066,.093)*cave*smoothstep(.531,.818,cut);
       // Continue the petal clusters as brush marks below a pixel in
       // projection. Their pattern is anchored to the same standing hills.
       if(meadow>.001){
          float2 x=p.xz;
          float m=.49+.264*sin(x.x*.129+x.y*.165+.532*sin(.218*x.y))+
                  .211*sin(x.y*.112-.154*x.x);
          float lanes=smoothstep(.217,.836,.486*m+.29*wash.b+.252*strokes.b);
          float bloom=smoothstep(.431,.673,.47*fleck.a+.32*fracture.a+.21*leaves.b);
          float cover=meadow*top*smoothstep(8.,32.,airDistance)*smoothstep(.52,.96,n.y);
          float3 carpet=lerp(float3(.035,.21,.092),float3(.184,.515,.239),lightMoss);
          float3 petals=lerp(float3(.443,.576,.648),float3(1.,1.06,.93),cast);
          carpet=lerp(carpet,petals,(.17+.791*lanes)*(.123+.817*bloom));
          c=lerp(c,carpet*(.82+.26*cast),cover);
       }
       // Response of the weathered upper tunnel and the wet fracture
       // planes at the bottom of the same shaft. Do not light the recesses
       // of the bore from the full sky.
       if(s<22.){
          float inside=(1.-smoothstep(6.,21.,s));
          float earth=smoothstep(.24,.81,strokes.g*.55+.45*wash.r);
          float3 loam=lerp(float3(.059,.058,.071),float3(.226,.177,.106),earth);
          c=lerp(c,c*float3(.16,.161,.194)+loam*(.31+.25*warm),inside);
       }
       if(i.cut.z>1.8){
          float crust=smoothstep(2.42,2.56,i.cut.z);
          float lid=smoothstep(.37,.86,n.y+.26*(wash.a-.5));
          float mica=dot(face,SafeNormalize(v+sun.direction));
          float islet=pow(saturate(mica),42.);
          float bone=saturate(.32+.46*dotN+.24*(strokes.a-.5)+.28*(wash.g-.31));
          float cracks=smoothstep(.653,.87,fracture.g+.136*(wash.a-.5));
          float3 blue=lerp(float3(.019,.048,.106),float3(.208,.466,.637),bone);
          blue=lerp(blue,float3(.537,.723,.816),lid+.23*cracks*(1.-lid));
          c=lerp(c,blue*(.65+.46*cast+.18*strokes.a)+.21*islet,.85-.23*crust);
       }
       if(s>16500.){
          float flecks=smoothstep(.626,.841,.57*fracture.b+.49*wash.r);
          float windrow=smoothstep(.316,.874,.62*strokes.g+.45*drip.r);
          float frostLine=top*saturate(n.y)*smoothstep(16600.,18060.,s);
          // Wind scours through the snow blanket in broken runs. Read the
          // same stone through wet blue-grey ice on the sunny side of a ridge.
          float wind=sin(.412*(s-16700.)+.793*u+3.77*clouds.y+2.11*wash.a);
          float snowdrift=.36*warm+.24*wash.a+.23*windrow+.17*clouds.b+.119*wind+
              .115*(strokes.b-.5)+.114*(leaves.r-.47)*nearRange+.49*(n.y-.95)-.36*n.x+.18*n.z;
          float pack=smoothstep(.323,.531,snowdrift);
          float hem=smoothstep(.359,.435,snowdrift)*(1.-smoothstep(.436,.481,snowdrift));
          float3 exposed=lerp(float3(.041,.076,.135),float3(.245,.368,.423),lit);
          float3 bed=lerp(c*float3(.47,.62,.83),exposed,.52)+.057*sheen;
          float3 powder=lerp(c*float3(.59,.57,.69),float3(.562,.702,.751),.39+.52*windrow);
          float3 snowHue=lerp(bed,powder,pack)+float3(.07,.107,.114)*hem;
          c=lerp(c,snowHue*(1.-.25*flecks),frostLine);
          // Dark seams below a thin shelf of wind-scoured snow. Pigment
          // breaks across the inner sill; a single pale lip catches light.
          float scar=frostLine*smoothstep(17200.,18270.,s);
          float2 iceUV=float2(s-18350.,u)+.066*strokes.rg+.582*wash.bg+2.03*clouds.rg;
          float join=iceUV.x*.184+iceUV.y*.123+.08*sin(iceUV.y*.96)+.092*wash.y;
          float spur=iceUV.x*.11-iceUV.y*.312+.11*sin(iceUV.x*.75)+.038*strokes.y;
          float fissure=min(abs(frac(join)-.5),abs(frac(spur)-.5)+.093*strokes.g);
          float aa=clamp(fwidth(join),.002,.21);
          float exposure=smoothstep(.31,.77,strokes.x*.14+wash.z*.43+clouds.r*.54);
          float hair=1.-smoothstep(.002,.021+aa,fissure);
          float glaze=1.-smoothstep(.014,.052+aa,fissure);
          float strength=exposure*scar*(1.-smoothstep(.047,.123,aa))*(1.12-.7*pack);
          c=lerp(c,c*float3(.28,.47,.65),strength*(.48*hair+.21*glaze));
          c+=strength*float3(.157,.194,.204)*saturate(glaze-hair);
       }
       if(i.cut.z>2.96){
          // Cold translucent edges between a wind-packed cap and old,
          // blue ice below. Keep laminae attached to the fracture faces.
          float grade=i.cut.z-3.;
          float skin=smoothstep(.51,.874,grade+.286*(wash.g-.5)+.118*(strokes.a-.5));
          float facet=saturate(.53+.47*dot(face,sun.direction));
          float fresnel=pow(1.-saturate(abs(dot(face,v))),3.);
          float lane=grade*2.26+.24*wash.b+.093*strokes.y;
          float delta=abs(frac(lane)-.5);
          float band=1.-smoothstep(.018,.116+min(.12,fwidth(lane)),delta);
          float lip=1.-smoothstep(.035,.136,abs(grade-.514));
          float3 core=lerp(float3(.027,.076,.146),float3(.196,.418,.541),facet);
          core*=.626+.342*strokes.g+.36*wash.g;
          core+=float3(.142,.233,.272)*(lip+.56*fresnel+.364*band);
          float3 cap=lerp(float3(.243,.408,.527),float3(.571,.729,.798),facet);
          float glaze=.49*strokes.x+.28*wash.r+.23*leaves.b;
          float clear=smoothstep(.51,.763,glaze);
          float frostDust=smoothstep(.48,.721,.65*wash.g+.35*leaves.r);
          float scratch=sin(dot(p.xz,float2(2.13,-3.24))+.3*p.y+.911*strokes.g+1.8*wash.g);
          float slit=(1.-smoothstep(.019,.19+fwidth(scratch),abs(scratch)))*nearRange;
          cap*=.743+.391*glaze+.12*frostDust;
          float3 plate=lerp(core,lerp(c,cap,.59),skin);
          plate*=1.-.32*slit*clear;
          plate+=float3(.138,.196,.207)*smoothstep(.68,.91,strokes.g)*clear;
          c=plate*(.719+.23*shadow);
       }
       c*=saturate(i.cut.w)*shadeFoot(p);
       return half4(reachAir(max(0.,c),p),1.);
   }
   ENDHLSL
   Pass {
     Name "Color"
     Tags{"LightMode"="UniversalForward"}
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex ridge
     #pragma fragment paintBed
     #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
     #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
     ENDHLSL
   }
   Pass {
     Name "Depth"
     Tags{"LightMode"="DepthOnly"}
     ColorMask R
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex skin
     #pragma fragment bankDepth
     ENDHLSL
   }
   Pass {
     Name "Normal"
     Tags{"LightMode"="DepthNormals"}
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex skin
     #pragma fragment bankNormal
     ENDHLSL
   }
   Pass {
     Name "Shadow"
     Tags{"LightMode"="ShadowCaster"}
     ColorMask 0
     HLSLPROGRAM
     #pragma target 4.5
     #pragma vertex forShadow
     #pragma fragment bankShadow
     ENDHLSL
   }
 }
}
