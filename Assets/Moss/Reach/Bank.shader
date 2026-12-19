Shader "Moss/Reach/Bank" {
 Properties {
   [NoScaleOffset] _Bristles ("Gouache",2D)="gray" {}
   [NoScaleOffset] _SilkField ("Seepage",2D)="gray" {}
   [NoScaleOffset] _Topsoil ("Understory and mineral dust",2D)="gray" {}
   [NoScaleOffset] _Partings ("Shale and leaf impressions",2D)="gray" {}
 }
 SubShader {
   Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
   HLSLINCLUDE
   #include "Assets/Moss/Studio.hlsl"
   #include "Assets/Moss/ReachLight.hlsl"
   #include "../DetailCoverage.hlsl"
   float _ReliefPair;
   float4 _BankUpper, _BankMiddle, _BankLower;
   float4 _VaultOpenings[3], _VaultFrames[3];
   // The volumetric effect already lights the footprint itself. Only add
   // the broad reflection on inclined wet planes and cool diffuse bounce.
   float3 vaultLight(float3 p,float3 v,float3 n,float wet) {
       float3 reflected=0.;
       [unroll]for(int j=0;j<3;j++){
           float4 well=_VaultOpenings[j],axis=_VaultFrames[j];
           float3 d=p-well.xyz;
           float2 local=float2(dot(d.xz,axis.xy)-.147*d.y,
                               dot(d.xz,float2(-axis.y,axis.x))+.096*d.y);
           local/=max(.7,float2(well.w,axis.z));
           float footprint=exp2(-.29*dot(local,local));
           float3 h=SafeNormalize(v-SafeNormalize(d));
           float polish=pow(saturate(dot(n,h)),16.);
           float3 light=lerp(float3(.19,.529,.618),float3(.621,.753,.574),axis.w*axis.w);
           reflected+=light*footprint*axis.w*(.054+wet*(.08+.526*polish));
       }
       return reflected*saturate(.27+.68*_MainLightColor.rgb);
   }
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

   TEXTURE2D(_Topsoil); SAMPLER(sampler_Topsoil);
   TEXTURE2D(_NearShade); SAMPLER(sampler_NearShade);
   float4 _ShadeWindow;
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
       float cave=terraceRange(_BankUpper.y-116.,_BankUpper.y+116.,56.,s);
       float ice=terraceRange(_BankUpper.z-122.,_BankUpper.z+86.,118.,s);
       float green=terraceRange(_BankUpper.w+17.,_BankMiddle.x+358.,110.,s);
       float below=smoothstep(_BankMiddle.y-259.,_BankMiddle.y+138.,s);
       float slate=smoothstep(_BankMiddle.z-238.,_BankMiddle.w-81.,s);
       float rime=smoothstep(_BankLower.x-185.,_BankLower.y-131.,s);
       float tide=smoothstep(_BankLower.z-133.,_BankLower.w-71.,s);
       float wet=terraceRange(962.,_BankUpper.z+82.,484.,s);
       float sulphur=terraceRange(_BankUpper.x-25.,_BankUpper.x+25.,34.,s);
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
   // Bedding on dark flutes and ice has its own long axis. A narrow bevel
   // takes a pale wash, while split joints retain their deep indentation.
   float3 brokenPrism(Land i,float3 p,float3 n,float3 face,float3 v){
       bool ice=i.cut.z>6.;
       float edge=smoothstep(.186,.703,frac(i.cut.z));
       float2 local=i.cut.xy;
       float4 veins=daub(float2(local.x*.191,local.y*.044));
       float4 broad=daub(p.xz*.083+p.y*.043);
       float4 slab=shale(float2(local.x*.267,local.y*.21)+.092*veins.rb+.163*broad.gr);
       float4 stroke=daub(float2(local.x*.68,local.y*.286)+.118*broad.ra);
       float3 planes=n*n;
       stroke=lerp(stroke,rockWash(p*float3(.327,.117,.416)+.024*broad.gra,planes),.572);
       float4 salt=shale(float2(local.x*1.19,local.y*.49)+.014*stroke.gb);
       float period=.201*local.y+.137*local.x+.186*veins.a+.213*broad.g+.097*slab.r;
       float dist=abs(frac(period)-.5);
       float aa=min(.28,.54*fwidth(period));
       float seam=1.-smoothstep(.004,.024+aa,dist);
       float range=smoothstep(.359,.657,.394*stroke.r+.45*slab.g+.156*veins.r);
       float band=smoothstep(.099,.387,dist)*range;
       float strokeHue=smoothstep(.339,.71,.39*veins.y+.41*stroke.z+.2*broad.a);
       float fissure=smoothstep(.526,.736,.63*slab.r+.267*salt.b+.184*broad.g);
       Light sun=GetMainLight(TransformWorldToShadowCoord(p));
       float3 N=SafeNormalize(lerp(n,face,.493));
       float light=saturate(dot(N,sun.direction)*.51+.487);
       float facet=saturate(.7*light+.151*edge+.258*strokeHue);
       float rim=pow(1.-saturate(dot(N,v)),3.);
       float rock=i.cut.w;
       float ridge=smoothstep(.34,.83,edge+.037*strokeHue);
       float vein=smoothstep(.39,.71,.32*salt.g+.47*veins.b+.266*broad.g);
       float3 pigment;
       if(ice){
          float3 core=lerp(float3(.023,.088,.151),float3(.193,.397,.504),facet);
          float snow=smoothstep(.44,.98,N.y+.416*ridge+.207*range);
          core*=.783+.257*stroke.y+.211*strokeHue+.153*band;
          float3 dust=lerp(float3(.278,.473,.543),float3(.712,.877,.866),facet);
          pigment=lerp(core,dust,.78*snow);
          float crack=(1.-smoothstep(.016,.069+aa,dist))*(.39+.61*range);
          float capillary=smoothstep(.634,.813,.478*slab.g+.344*broad.r+.328*salt.g);
          float glint=pow(saturate(dot(reflect(-v,N),sun.direction)),38.);
          pigment+=float3(.131,.232,.27)*(.84*ridge+.7*crack+.481*vein*rim+.39*capillary);
          pigment+=float3(.17,.28,.34)*glint;
          pigment*=.691+.31*rock;
       }else{
          float3 cleft=lerp(float3(.024,.033,.047),float3(.147,.178,.176),facet);
          float3 iron=lerp(float3(.071,.053,.069),float3(.251,.192,.129),facet);
          float warmth=smoothstep(.438,.816,.36*veins.a+.37*stroke.b+.31*broad.g);
          pigment=lerp(cleft,iron,warmth*.631);
          pigment*=.718+.41*stroke.y+.299*band-.317*fissure-.598*seam*range;
          pigment+=float3(.094,.108,.105)*(.671*ridge+.256*vein*range+.341*rim);
          pigment*=.23+.761*rock;
       }
       return pigment*lerp(float3(.71,.822,1.),float3(1.14,1.16,1.18),sun.shadowAttenuation*light);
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
       [branch]if(i.cut.z>9.) {
           // Broken chips take their colour from the parent geodes. Use
           // the geometric normal for the individual cleaved surfaces.
           float k=saturate(i.cut.z-9.1);
           float h=saturate(i.cut.w);
           float3 litPlane=lerp(float3(.014,.064,.071),float3(.124,.335,.289),h);
           float3 cleft=lerp(float3(.014,.021,.056),float3(.116,.212,.354),h);
           float3 quartz=lerp(litPlane,cleft,smoothstep(.31,.611,k));
           quartz=lerp(quartz,float3(.331,.513,.488)*h,smoothstep(.713,.829,k));
           float3 axis=SafeNormalize(face*.935+.065*n);
           float bevel=saturate(.48+dot(axis,float3(.39,.24,-.39)));
           float sheen=pow(1.-saturate(abs(dot(axis,v))),3.);
           float prism=pow(saturate(dot(axis,SafeNormalize(v+float3(.47,.813,-.29)))),22.);
           float2 panel=p.xz+p.y*float2(.492,.647);
           float4 chips=daub(panel*(.911+.37*k));
           float4 streak=shale(panel*float2(.64,1.214)+.011*chips.ba);
           float gleam=smoothstep(.421,.771,.33*chips.g+.26*chips.a+.41*streak.r);
           float inclusion=(1.-smoothstep(.007,.078,abs(.37*chips.r+.63*streak.g-.54)));
           float rim=saturate(1.-dot(face,n));
           float glaze=.631+.362*gleam+.126*streak.a;
           float3 rgb=quartz*(.23+.59*bevel+.147*sheen)*(.084+.737*h)*glaze;
           rgb+=float3(.106,.227,.239)*(.071*inclusion+.146*rim+.124*gleam)*h;
           rgb+=float3(.181,.39,.371)*(.541*prism+.236*sheen)*h*(.62+.51*gleam);
           return half4(reachAir(rgb*shadeFoot(p),p),1.);
       }
       [branch]if(i.cut.z>7.5){
           float tone=saturate(i.cut.z-8.);
           float2 uvM=float2(p.x*.26+p.z*.157,p.y*.139);
           float4 moss=SAMPLE_TEXTURE2D_LOD(_Bristles,sampler_Bristles,uvM,clamp(log2(max(1.,airDistance*.101)),0.,5.));
           float spangle=smoothstep(.31,.76,.32*moss.a+.37*moss.g+.31*moss.r);
           float3 stem=lerp(float3(.009,.032,.024),float3(.073,.148,.046),saturate(.52*tone+.58*spangle));
           float3 lit=stem*(.43+.64*i.cut.w)*(.52+.75*saturate(n.y*.68+.53));
           return half4(reachAir(lit,p),1.);
       }
       [branch]if(i.cut.z>5.)return half4(reachAir(brokenPrism(i,p,n,face,v),p),1.);
       float3 cavityShade=0.;
       // The ceiling projects far enough to frame a shot below the rim.
       // Use broad beds and softer secondary fractures where the details
       // would be lost in haze. A thin, cool bounce reaches eroded edges.
       bool tooth=i.cut.z>4.08;
       float cavity=tooth?1.:smoothstep(.11,.49,-n.y)*smoothstep(.77,.94,i.cut.z)*
                       (1.-smoothstep(1.01,1.11,i.cut.z))*smoothstep(288.,392.,s);
       [branch]if(cavity>.001){
           float3 weights=pow(abs(n),3.);
           weights/=max(.001,dot(weights,float3(1.,1.,1.)));
           float4 cloud=daub(.022*p.xz+.007*p.y);
           float4 spill=rockWash(p*float3(.059,.073,.062)+.081*cloud.rba,weights);
           float4 marks=rockWash(p*.327+.017*spill.bgr,weights);
           float4 scar=rockGrain(p*float3(.119,.215,.129)+.079*cloud.gbr,weights);
           float bed=p.y*.197+.041*p.x-.072*p.z+.32*spill.r+.286*cloud.b;
           float lamina=abs(frac(bed)-.5);
           float shelf=1.-smoothstep(.014,.089+.52*min(.3,fwidth(bed)),lamina);
           float ridge=smoothstep(.379,.731,.58*spill.r+.327*cloud.g+.148*marks.r);
           float cut=smoothstep(.561,.849,.524*scar.g+.38*spill.b+.251*cloud.a);
           float facet=saturate(dot(lerp(n,face,.217),normalize(float3(.42,-.13,.79)))*.472+.561);
           float pigment=saturate(.5*facet+.67*ridge+.26*(marks.g-.48)-.319*cut);
           float3 fold=lerp(float3(.026,.037,.054),float3(.194,.239,.213),pigment);
           float rust=smoothstep(.462,.77,.49*cloud.r+.38*spill.g+.27*marks.b);
           fold=lerp(fold,float3(.162,.123,.091)*(.59+.753*pigment),.729*rust);
           float mat=smoothstep(.36,.73,.411*spill.a+.323*marks.b+.37*cloud.b);
           float biota=(1.-max(max(cave,frost),max(dry,low)))*smoothstep(.0,.8,n.y+.52);
           fold=lerp(fold,float3(.041,.116,.052)*(.59+.853*ridge),mat*biota*.857);
           fold*=.63+.64*marks.g-.24*cut-.32*shelf*(.3+.69*ridge);
           fold+=float3(.059,.068,.047)*smoothstep(.51,.88,.69*spill.b+.331*marks.g)*facet;
           float3 bounce=fold*(.381+.594*facet)*(.51+.505*i.cut.w);
           bounce=lerp(bounce,bounce*float3(.51,.751,1.12),max(cave,slate));
           if(tooth||cavity>.999)return half4(reachAir(max(0.,bounce),p),1.);
           // Adjacent triangles blend through the same rim as the bank.
           cavityShade=bounce;
       }
       float nearRange=1.-smoothstep(9.,36.,airDistance);
       float stone=saturate(i.cut.z+.47*(1.-max(0.,n.y)));
       float3 planes=n*n;
       planes*=planes;
       planes/=max(.001,planes.x+planes.y+planes.z);
       float2 skew=p.xz+float2(.329,-.72)*p.y;
       float4 clouds=daub(skew*.0267);
       float4 wash=rockWash(p*.113+.049*clouds.rbg,planes);
       float4 strokes=rockWash(p*float3(.459,.351,.493)+.013*wash.bag,planes);
       float2 dripUv=float2(.079*s+.011*length(p.xz),.023*p.y+.007*s);
       float4 drip=seep(dripUv+.052*clouds.rb);
       float4 fracture=rockGrain(p*float3(.156,.252,.183)+.026*wash.agr+.041*clouds.gar,planes);
       float4 leaves=shale(.346*p.xz+.002*wash.ba+.019*clouds.rg);
       float4 fleck=daub(skew*float2(.951,.649)+.002*strokes.zw);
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
       mat*=saturate(1.-.51*dry-1.0*cave-.78*slate-.45*low-.55*frost);
       mat=lerp(mat,.01,acid*smoothstep(2.,9.,u));
       float3 root=lerp(float3(.024,.056,.032),float3(.113,.205,.052),lightMoss);
       root=lerp(root,lerp(float3(.023,.087,.057),float3(.139,.315,.097),lightMoss),meadow);
       root=lerp(root,lerp(float3(.021,.047,.047),float3(.136,.198,.094),lightMoss),low);
       root=lerp(root,root*float3(1.05,1.04,.98),.72*warm);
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
       // Outer buttresses share one stone palette with the hand-built
       // roadside slabs. Keep damp, overhanging planes cool and dark.
       float exposureLine=smoothstep(.42,.92,stone)*(1.-.91*dry)*(1.-low)*(1.-cave)*(1.-frost);
       float edgeOil=smoothstep(.49,.68,.42*drip.g+.39*wash.a+.19*strokes.a);
       float3 cliffRock=lerp(float3(.052,.07,.071),float3(.216,.232,.201),lit);
       cliffRock*=.815+.249*wash.g+.197*strokes.b-.275*fissure;
       float crustLine=1.-smoothstep(.043,.159,abs(strike+.44));
       cliffRock*=1.+.081*strike-.23*layer+.082*crustLine*hardness;
       cliffRock+=float3(.023,.026,.014)*edgeOil*smoothstep(.3,.71,n.y);
       vein=lerp(vein,cliffRock,exposureLine*.75);
       // Soft leaf litter and moss share a peat bed, with exposed pockets
       // below the herbs. No broad lime polish showing through sparse roots.
       float litter=top*nearRange*smoothstep(.472,.732,.37*clouds.a+.43*strokes.g+.20*leaves.g);
       float moisture=saturate(.5+.55*(warm-.46)+.17*drip.b);
       float3 umber=lerp(float3(.044,.054,.036),float3(.123,.117,.047),moisture);
       root=lerp(root,umber,litter*(.59-.12*meadow));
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
       pigment=lerp(pigment,float3(.157,.243,.089),.172*rim*(1.-low)*(1.-dry)*(1.-cave));
       float chips=(leaves.b-.502)*nearRange*top;
       float stain=(leaves.a-.502)*nearRange*top*(1.-cave)*(1.-frost);
       pigment*=1.+.21*(strokes.r-.5)+.131*(fleck.a-.5)*nearRange+.21*sheen+.99*chips+.79*stain;
       pigment+=max(0.,stain)*lerp(float3(.094,.165,.024),float3(.27,.135,.047),warm);
       pigment+=max(0.,chips)*float3(.101,.099,.085);
       pigment=lerp(pigment,pigment*float3(.58,.76,.841),pools);
       // One linear, mip-filtered tile carries four separate impressions.
       // Rotate a second octave over the first, do not displace the
       // markings with the tip of the brush or the terrain normal.
       float ground=top*(1.-smoothstep(.96,1.12,i.cut.z))*(1.-smoothstep(9.,21.,airDistance));
       float2 dirt=p.xz*(1./4.8);
       float2 scaleX=ddx(dirt),scaleY=ddy(dirt);
       [branch]if(ground>.001){
           float4 pore=_Topsoil.SampleGrad(sampler_Topsoil,dirt,scaleX,scaleY)-(.50196);
           float2x2 twist=float2x2(.61,1.274,-1.274,.61);
           float4 dash=_Topsoil.SampleGrad(sampler_Topsoil,mul(twist,dirt)+.23,
                          mul(twist,scaleX),mul(twist,scaleY))-(.50196);
           float splits=max(max(cave,frost),saturate(.58*slate+.67*stone+.33*trail));
           float sedimentMask=smoothstep(.28,.641,.41*wash.g+.33*strokes.b+.22*clouds.a);
           float gravel=lerp(.12,.83,sedimentMask)*saturate(.52+1.1*trail-.2*meadow+.48*splits);
           float wood=saturate(1.-max(max(dry,cave),max(frost,acid))*1.17-.84*slate);
           float marks=wood*(.64+.53*smoothstep(.21,.67,.61*wash.r+.34*clouds.g+.14*strokes.g));
           float cracks=(pore.a+.31*dash.a)*splits*(.27+.75*sedimentMask);
           float debris=(pore.b+.42*dash.b)*gravel;
           float leaflet=(pore.g+.54*dash.g)*marks;
           float brush=(pore.r+.47*dash.r)*(.86-.43*splits);
           float3 cinders=lerp(float3(.095,.085,.058),float3(.113,.144,.166),splits);
           float3 paper=lerp(float3(.119,.198,.056),float3(.391,.21,.051),smoothstep(.437,.641,warm));
           float3 flecks=max(0.,debris)*cinders+max(0.,leaflet)*paper;
           float depthRisk=brush+clamp(cracks*.98+debris*1.16+leaflet*1.06,-.57,.44);
           pigment=max(.0005,pigment*(1.+ground*depthRisk)+ground*flecks);
       }
       // Ambient occlusion under fluted edges, shadow-map detail from actual
       // crowns, and low-frequency dapple over the open garden. Scene linear.
       float3 N=SafeNormalize(lerp(n,face,.063+.249*stone)+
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
           smallRock=lerp(smallRock,lerp(float3(.034,.077,.097),float3(.257,.412,.477),grade),max(cave,frost));
           smallRock*=.81+.2*wash.g+.18*strokes.r;
           float patina=.509*leaves.r+.17*leaves.g+.321*fleck.b;
           smallRock*=lerp(1.,.459+.52*patina+.251*strokes.a+.149*face.y,max(cave,frost));
           smallRock*=.83+.196*leaves.g+.257*fleck.b-.097*fracture.a;
           smallRock+=float3(.056,.078,.083)*smoothstep(.48,.751,patina)*litEdge;
           pigment=lerp(pigment,smallRock,.81-.13*meadow);
           pigment+=lerp(float3(.042,.037,.025),float3(.097,.137,.145),frost)*litEdge*top;
       }
       // On the outer escarpment, cuts through successive cool beds
       // break up the vertical run of the wash. Do not tint the path.
       float back=smoothstep(5.,13.,u)*exposureLine*(1.-smoothstep(1.,1.16,i.cut.z));
       float slopeRock=meadow*(1.-smoothstep(.536,.827,n.y+.21*(wash.b-.5)))*
                  (1.-smoothstep(.13,.2,i.cut.z));
       [branch]if(back>.001||u>6.39||slopeRock>.001){
       float foliation=.252*p.y+.038*p.x-.067*p.z+.367*clouds.g+.113*wash.r;
       float outcrop=.5+.5*sin(6.28*foliation+.58*drip.b);
       float wallJoint=smoothstep(.411,.76,.41*drip.y+.49*clouds.b+.23*strokes.r);
       float grit=smoothstep(.286,.681,.52*wash.r+.39*clouds.g+.23*fracture.a-.138*drip.y);
       float3 coolWall=lerp(float3(.021,.035,.038),float3(.143,.169,.137),grit);
       coolWall*=.72+.33*wallJoint+.26*outcrop-.22*fissure;
       coolWall=lerp(coolWall,float3(.092,.162,.054)*(.63+.48*lightMoss),.73*top*wallJoint);
       // Beds carry long stress lines and scattered shelves of olive and
       // turquoise lichen. Rain darkens a split and leaves a warm dry rim.
       float bluff=smoothstep(6.4,14.,u)*smoothstep(.15,.31,i.cut.z)*(1.-smoothstep(1.,1.1,i.cut.z))*
                    (1.-max(max(dry,cave),max(acid,frost)));
       float steps=p.y*.63+.074*p.z-.104*p.x+.38*clouds.g+.17*wash.r+.121*strokes.y;
       float grainRift=smoothstep(.52,.67,.51*wash.b+.38*drip.r+.23*fracture.a);
       float layerY=abs(frac(steps+.41)-.5);
       float sediment=(1.-smoothstep(.011,.08,layerY))*grainRift;
       float patches=smoothstep(.48,.715,.46*drip.b+.33*wash.a+.21*strokes.y+.08*fracture.b);
       float canopy=smoothstep(.052,.731,n.y+.56*(patches-.5)+.127*(wallJoint-.5)+.84*(1.-saturate(i.cut.z)));
       float3 iron=lerp(float3(.024,.037,.054),float3(.178,.157,.126),grit);
       float3 erosion=lerp(coolWall,iron,.69*grainRift);
       erosion*=.78+.32*smoothstep(.3,.58,strokes.g)+.15*crustLine-.46*sediment;
       erosion+=float3(.048,.053,.046)*smoothstep(.09,.24,layerY)*patches*wallJoint;
       float3 mossCap=lerp(float3(.012,.047,.027),float3(.141,.262,.066),saturate(.54*wallJoint+.62*patches));
       mossCap*=.71+.56*smoothstep(.33,.64,strokes.b+.23*(wash.a-.5));
       mossCap=lerp(mossCap,float3(.038,.113,.093)*(.51+.72*grit),.48*slate+.42*low);
       pigment=lerp(pigment,coolWall,.89*back);
       // Exposed folds of slate alternate with the windward grass.
       float seamBed=smoothstep(.27,.64,patches+.48*wash.b+.21*fracture.a-.22);
       pigment=lerp(pigment,lerp(erosion,mossCap,.57*seamBed),slopeRock*(.66+.31*grainRift));
       pigment=lerp(pigment,lerp(erosion,mossCap,canopy*(1.-low)*(.733+.25*patches)),.88*bluff);
       }
       float3 c=pigment*lamp;
       float facing=saturate(dot(N,v)),rimLight=pow(1.-facing,3.1);
       float mirror=pow(saturate(dot(N,SafeNormalize(v+sun.direction))),44.);
       c+=float3(.097,.164,.174)*(.42*rimLight+.62*mirror*cast)*(.289*soak+.661*pools+.32*frost);
       c+=float3(.018,.048,.032)*smoothstep(.831,.982,drip.b)*soak*stone;
       c+=float3(.009,.066,.093)*cave*smoothstep(.531,.818,cut);
       [branch]if(cave>.02&&top>.03&&i.cut.z<1.13){
          // Pale calcite veins terminate at dry patches. A second set of
          // shears crosses at an angle, with mineral dust in their hollows.
          float3 trace=float3(.21*fracture.r+.46*strokes.r+.33*wash.a,
                              .43*wash.g+.37*leaves.g+.20*clouds.a,
                              .43*clouds.r+.361*wash.a+.209*leaves.b);
          float2 fault=float2(dot(p.xz,float2(.139,-.384)),dot(p.xz,float2(.586,.326)));
          fault+=float2(.31*wash.r+.49*clouds.a,.51*wash.a+.34*clouds.g)+.078*trace.xy;
          float2 dist=abs(frac(fault)-.5);
          float2 pix=fwidth(fault);
          float2 close=1.-smoothstep(.024,.191,pix);
          float2 breakLine=(1.-smoothstep(.003,.021+.52*pix,dist))*close;
          float2 rimLine=(1.-smoothstep(.0,.012+.39*pix,abs(dist-.031)))*close;
          float cutMask=smoothstep(.426,.642,trace.x)*(1.-smoothstep(.66,.79,trace.z));
          float veinlet=smoothstep(.58,.734,trace.y+.164*strokes.g);
          float washed=smoothstep(.524,.641,trace.z+.048*strokes.r);
          float wetFilm=smoothstep(.344,.718,trace.y)*smoothstep(.908,.998,n.y);
          float sheen=wetFilm*(.39+.59*washed);
          float pale=dot(rimLine,float2(.87,.61))*veinlet*cutMask;
          float pressure=dot(breakLine,float2(.811,.721))*cutMask;
          float3 quartz=c*(1.-.49*pressure-.243*sheen);
          quartz+=float3(.076,.161,.171)*pale;
          quartz+=float3(.051,.137,.134)*(.23*washed*cutMask+.33*rimLight*sheen);
          quartz+=vaultLight(p,v,N,sheen);
          c=lerp(c,quartz,top*cave);
       }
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
       // The last burrow and the exposed descent to the first cup.
       // Bring back the moss in sheltered seams before the meadow opens.
       if(s<437.){
          float tail=1.-smoothstep(241.,437.,s+54.*(wash.b-.5)+21.*(clouds.g-.5));
          float throat=1.-smoothstep(8.,23.,s);
          float mouth=smoothstep(7.,16.,s)*(1.-smoothstep(16.,30.,s));
          float hue=smoothstep(.27,.71,.28*clouds.b+.31*strokes.g+.41*wash.r);
          float etch=smoothstep(.49,.78,.57*fracture.g+.29*drip.g+.14*wash.a);
          float slip=smoothstep(.51,.68,.43*strokes.r+.37*fracture.a+.2*wash.b);
          float3 slateWall=lerp(float3(.073,.063,.064),float3(.228,.241,.253),hue);
          float3 maroon=lerp(float3(.048,.032,.048),float3(.208,.156,.171),hue);
          float3 host=lerp(slateWall,maroon,throat);
          host*=.8+.22*slip+.28*strokes.a-.42*etch;
          host*=lerp(lamp,float3(.29,.283,.37)*(.52+.41*top),throat);
          host+=float3(.16,.226,.24)*(.16+.84*slip)*(.19+.81*cast)*(.36*rimLight+.54*mouth+.51*mirror);
          float patch=smoothstep(.57,.82,.39*wash.a+.33*clouds.g+.28*fracture.g+.11*top);
          float lichenSeal=patch*(.26+.45*smoothstep(80.,360.,s))*(1.-.72*throat);
          host=lerp(host,float3(.084,.102,.046)*(.48+.62*hue)*lamp,lichenSeal);
          c=lerp(c,host,tail);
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
       if(s>_BankLower.y-205.){
          float flecks=smoothstep(.626,.841,.57*fracture.b+.49*wash.r);
          float windrow=smoothstep(.316,.874,.62*strokes.g+.45*drip.r);
          float frostLine=top*saturate(n.y)*smoothstep(_BankLower.y-145.,_BankLower.z-107.,s);
          // Wind scours through the snow blanket in broken runs. Read the
          // same stone through wet blue-grey ice on the sunny side of a ridge.
          float wind=sin(.412*(s-_BankLower.y+196.)+.793*u+3.77*clouds.y+2.11*wash.a);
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
          float scar=frostLine*smoothstep(_BankLower.y+165.,_BankLower.z+22.,s);
          float2 iceUV=float2(s-_BankLower.w+82.,u)+.066*strokes.rg+.582*wash.bg+2.03*clouds.rg;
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
       // The little shadows live on solid soil, never on sliver tops,
       // faces, overhanging shelves or a character in front of them.
       [branch]if(airDistance<11.5&&top>.03&&i.cut.z<=1.01&&_ShadeWindow.w>0.){
          float2 tile=(p.xz*_ShadeWindow.z-_ShadeWindow.xy)/_ShadeWindow.w;
          float occ=SAMPLE_TEXTURE2D_LOD(_NearShade,sampler_NearShade,tile,0).r;
          float strength=top*(1.-smoothstep(7.3,11.48,airDistance));
          c*=1.-float3(1.04,.931,.729)*occ*strength;
       }
       c*=saturate(i.cut.w)*shadeFoot(p);
       c=lerp(c,cavityShade,cavity);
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
