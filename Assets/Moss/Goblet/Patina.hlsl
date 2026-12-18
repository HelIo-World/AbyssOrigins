#ifndef MOSS_WATERSHED_PAINT
#define MOSS_WATERSHED_PAINT
#include "../FrondRib.hlsl"
// Vertex swatches are scene-linear at this point. The two contact channels
// are geometric visibility at two scales. No baked directional light.
float4 gouacheAt(float2 uv){return SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,uv);}
float3 shadowHue(float3 paint,float3 n,float3 L,float shadow,float2 ao){
    float d=dot(n,L);
    float ambient=saturate(.44+.42*n.y+.14*d);
    float glow=shadow*(.49+.51*saturate(.5+.5*d))*smoothstep(-.16,.23,d);
    float3 cool=lerp(float3(.286,.373,.513),float3(.571,.756,.838),ambient);
    float3 warm=float3(1.26,1.19,1.);
    float3 fill=lerp(cool,warm,glow);
    fill+=.051*float3(.33,1.,.97)*saturate(-n.y);
    fill*=.62+.23*ao.x+.15*ao.y;
    return paint*fill;
}
// A cut of light along a folded blade. Hash the tuft in object space
// so the shaded undersides stay in register with their illuminated tips.
float bladeMark(float2 uv, float spread){
    float2 tile=floor(uv);
    float3 r=frac(float3(tile.xyx)*float3(.1031,.1030,.0973));
    r+=dot(r,r.yzx+33.33);
    float2 h=frac((r.xx+r.yz)*r.zy);
    float2 p=frac(uv)-.5;
    float a=(h.x-.5)*1.19;
    p+=float2(p.y,-p.x)*a;
    p.x+=.139*(p.y*p.y-.06)+.18*(h.y-.5);
    float shape=abs(p.x)+(.262+.032*h.x)*abs(p.y)+p.y*p.y*.72;
    float pen=1.-smoothstep(.173-spread,.264+spread,shape);
    float edge=1.-smoothstep(.011,.067+spread,abs(p.x));
    return pen*(.081+.168*h.x-.103*p.y+.068*edge-.16*sign(p.x)*saturate(13.*abs(p.x)));
}
float3 fallPaint(Screen i,float shadow,float3 paint){
    float t=_MossTime;
    float3 result=paint;
    if(i.tex.w<-.5){
        // The last two shelves meet the sea below the violet ice wall.
        float2 lane=i.tex.xy;
        float anisotropy=1.-abs(dot(SafeNormalize(i.norm),float3(0.,1.,0.)));
        float4 a=gouacheAt(float2(.87,.109)*lane+float2(.017,-.19)*t);
        float4 b=gouacheAt(float2(1.657,.191)*lane+.058*a.bg+float2(-.013,-.47)*t);
        float streak=smoothstep(.353,.747,.45*a.z+.35*b.y+.2*b.x);
        float3 slate=float3(.035,.041,.084);
        float3 froth=float3(.468,.516,.677);
        float wear=saturate((paint.r-.114)*2.27);
        float3 c=lerp(lerp(paint,slate,.421),froth,.23*wear);
        c*=.75+.31*streak+.193*b.g;
        c+=float3(.121,.129,.16)*anisotropy*(.67*streak+.094);
        result=c*(.79+.21*shadow);
    }else{
        float2 flow=i.tex.xy*float2(.226,.056);
        float4 a=gouacheAt(flow-float2(0.,t*.186));
        float4 b=gouacheAt(flow*3.32+float2(.01,t*-.421));
        float streak=smoothstep(.43,.813,.49*a.x+.22*a.g+.29*b.y);
        float fine=smoothstep(.52,.81,.54*a.b+.46*b.a);
        float3 c=lerp(.66*paint+float3(.023,.09,.098),float3(.853,1.03,.937),streak);
        c+=fine*.16;
        result=c*(.91+.095*shadow);
    }
    return result;
}
float3 rainPaint(Screen i,float3 v,float3 L,float shadow,float3 paint){
    float t=_MossTime;
    float2 uv=i.local.xz;
    float4 swing=gouacheAt(.066*uv+float2(.017,-.038)*t);
    float4 wave=gouacheAt(.23*uv+float2(-.031,.049)*t+.114*swing.rg);
    float4 fleck=gouacheAt(.641*uv-float2(.014,.047)*t);
    float2 ripple=(swing.xz-.5)*.34+(wave.gb-.5)*.26+(fleck.xw-.5)*.141;
    float3 offset=i.coord-_TravelerFoot.xyz;
    float d=length(offset.xz);
    float ring=smoothstep(.03,.21,d)*(1.-smoothstep(.27,1.52,d))*saturate(1.-abs(offset.y)*3.);
    ring*=i.tex.w*_TravelerFoot.w;
    float crest=sin(23.*d-4.*t)*ring;
    ripple+=offset.xz*.123*crest;
    float3 n=normalize(float3(ripple.x,1.,ripple.y));
    float f=pow(saturate(1.-dot(n,v)),3.);
    float edge=smoothstep(.34,.54,.48*wave.w+.23*fleck.z+.29*swing.b);
    float trails=1.-smoothstep(.008,.049,abs(.40*wave.z+.34*swing.z+.26*fleck.y-.54));
    float shine=pow(saturate(dot(n,SafeNormalize(v+L))),140.);
    float3 c=paint*(.67+.25*shadow+.176*edge+.28*(swing.a-.4));
    c+=float3(.037,.193,.166)*(trails*(.13+.59*edge)+.57*crest);
    c=lerp(c,float3(.426,.735,.701)*(.76+.39*swing.g),.57*f);
    c+=.62*shine+.2*smoothstep(.64,.77,.39*wave.a+.33*fleck.z+.28*swing.r);
    if(i.tex.w>=0. && i.tex.w<=1. && abs(i.local.y)<.012){
        // Through the broad jade pool, return a diffuse dark reflection
        // close to the encircling raised bank. A weak bronze stroke follows
        // capillary ripples, then dissolves across the watery centre.
        float distanceFromRoot=length(uv);
        float wriggle=.23*swing.y+.112*wave.r;
        float shadowBank=smoothstep(7.931,10.372,distanceFromRoot+wriggle);
        float reflection=sin(distanceFromRoot*31.4-11.345*wriggle+1.19*t);
        float attenuation=1.-smoothstep(.044,.159,fwidth(distanceFromRoot));
        float sharpFront=smoothstep(.514,.959,reflection)*attenuation;
        float3 green=float3(.053,.23,.144);
        c=lerp(c,green,shadowBank*(.23+.165*wave.b));
        c+=shadowBank*float3(.21,.192,.097)*sharpFront*(.43+.57*wave.a);
    }
    if(i.tex.w>1.12){
        // The hidden spring has an underlit vent beneath the eastern side.
        // Its warmth shows through in the hollows between reflected ripples.
        float2 pool=uv-float2(.56,.73);
        float d2=dot(pool,pool);
        float well=saturate(.87*i.tex.y+.13/(1.+d2));
        float pulse=.73+.14*sin(2.13*t+7.81*length(pool)+1.7*swing.y)+.13*wave.g;
        float mint=smoothstep(.14,.68,.46*wave.y+.54*fleck.x);
        float caustic=1.-smoothstep(.012,.04,abs(.377*swing.z+.623*wave.z-.497));
        float3 softLight=float3(.281,.386,.229)*well*pulse;
        float3 deep=float3(.029,.137,.143);
        c=lerp(deep,c,.621+.286*mint);
        c+=softLight*(.438+.856*mint)+float3(.149,.191,.111)*caustic*(.56+.44*well);
        c=lerp(c,float3(.67,.832,.521),.173*smoothstep(.881,.982,i.tex.x));
    }
    return c*shadeFoot(i.coord);
}
float3 alcoveFlux(float3 ray,float rolloff,float3 n,float3 hue){
    float r2=dot(ray,ray);
    float bend=.63+.37*dot(n,ray*rsqrt(max(.007,r2)));
    return hue*(bend/(1.+rolloff*r2));
}
float3 warmRoom(float3 p,float3 n,float3 paint,float2 ao,float3 lit){
    // The foliage around the spherical home filters sky into the atrium.
    // Moss bulk blocks most of the light from the two smaller rooms.
    float western=smoothstep(.92,1.72,-p.x);
    float eastern=smoothstep(.92,1.72,p.x);
    float partition=(western+eastern)*(1.-smoothstep(4.59,5.18,p.z));
    float3 canopy=float3(.213,.241,.199)*(1.-.523*partition);
    float3 entrance=alcoveFlux(float3(.0,1.42,-.093)-p,.517,n,float3(1.069,1.297,.949));
    float3 atrium=alcoveFlux(float3(-.186,2.452,3.89)-p,.321,n,float3(.869,1.019,.719));
    float3 niches=alcoveFlux(float3(clamp(p.x,-2.12,1.16),1.88,6.692)-p,1.221,n,float3(.697,.749,.516));
    float3 hearth=alcoveFlux(float3(2.768,1.226,4.579)-p,1.651,n,float3(2.234,1.396,.699));
    float3 service=alcoveFlux(float3(4.643,1.183,3.559)-p,.842,n,float3(.628,.775,.846));
    float3 egg=float3(-2.695,.241,3.015)-p;
    float flicker=.979+.021*sin(2.17*_MossTime);
    float3 glimmer=alcoveFlux(egg,3.21,n,float3(.621,1.847,1.497))*flicker;
    float3 cot=alcoveFlux(float3(-2.387,1.212,3.744)-p,1.418,n,float3(.901,.759,.468));
    float3 arch=alcoveFlux(float3(2.732,1.041,6.76)-p,.737,n,float3(.485,.677,.707));
    float3 local=canopy+(entrance+atrium+niches+arch)*(1.-.74*partition);
    // A small, cool light pools around the lamp foot. The canopy catches
    // secondary bounce while protecting the dark corners of the alcove.
    local+=eastern*(hearth+service)+western*(1.114*glimmer+.79*cot);
    float3 pool=.194*float3(.174,.901,.597)*western*flicker
               *exp2(-5.07*dot(egg,egg))*(.54+.46*n.y);
    // Let sky fall through the entrance onto the worn path. Two softer
    // shafts through the upper openings lift the central room separately.
    float2 path=float2(p.x-.039*p.z,(p.z-1.749)*.411);
    float rightLight=saturate(1.-abs(p.x-.453-.082*p.z));
    float warm=flicker*saturate(.614+.376*n.y);
    float3 clearway=float3(.192,.463,.331)*(exp2(-1.25*dot(path,path))+.468*rightLight);
    clearway*=warm*(1.-partition)*(1.-smoothstep(.0,1.262,p.y));
    local+=clearway;
    // Above the mezzanine, the shutters frame a much darker loft.
    float skylight=smoothstep(2.938,4.666,p.y);
    local*=1.-.611*skylight;
    local+=float3(.129,.159,.147)*skylight;
    float daylight=smoothstep(.0,.81,n.y);
    float openness=.41*ao.x+.59*ao.y;
    local*=.189+.18*openness+.631*openness*openness;
    // Soft projection of the porch and cupboard shadows onto the moss.
    float along=1.-smoothstep(2.69,3.39,p.z);
    float x=smoothstep(.286,.919,abs(p.x));
    float wall=smoothstep(2.656,3.814,length(p.xz-float2(0.,4.05)));
    float occlusion=1.-.643*saturate(.871*x*along+.79*wall+.36*x*partition);
    local*=lerp(1.,occlusion,daylight*(1.-smoothstep(.12,.65,p.y)));
    // The projection of the walls beneath the two hoods grounds the
    // partitions at a scale larger than the geometry contact radius.
    float apron=saturate(1.-abs(abs(p.x)-1.34)*1.341);
    float gap=abs(p.z-3.551);
    float jamb=apron*smoothstep(.497,1.121,gap)*(1.-smoothstep(4.447,5.471,p.z));
    local*=1.-.377*jamb*(1.-smoothstep(.0,.91,p.y));
    float3 chalk=paint*local+lit*(.041+.069*saturate(1.-abs(p.z)*.23));
    return chalk+pool;
}
half4 deck(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    waterLimit(i.coord);
    int id=(int)round(i.tex.z);
    float3 p=i.coord;
    float3 q=i.local;
    float3 N=SafeNormalize(i.norm);
    float3 V=gladeView(p);
    N*=dot(N,V)<0.?-1.:1.;
    Light lamp=GetMainLight(TransformWorldToShadowCoord(p));
    float s=saturate(lamp.shadowAttenuation);
    float3 L=lamp.direction;
    float3 H=SafeNormalize(L+V);
    float3 tint=saturate(i.swatch.rgb);
    float2 a=saturate(i.ao);
    float edge=1.-saturate(dot(N,V));
    float rim=edge*edge;
    float diffuse=saturate(.53+.47*dot(N,L));
    float2 panel=float2(q.x+.442*q.z,q.y-.749*q.z);
    float3 fi=abs(cross(ddx(q),ddy(q)));
    float3 weights=fi*fi/max(1e-24,dot(fi,fi));
    float4 broad=gouacheAt(.264*panel+.03*q.y);
    float4 detail=gouacheAt(panel*float2(.861,1.32)+broad.bg*.081);
    // Object-space blended projections on the curved interior. A single
    // projection stretches diagonal streaks across the crossing passages.
    if(id==103&&i.tex.w>1.5){
        float2 wall=float2(.578,.208);
        float4 top=gouacheAt(.299*q.xz);
        float4 side=gouacheAt(q.zy*wall+.011*q.x);
        float4 front=gouacheAt(q.xy*wall+.011*q.z);
        broad=top*weights.y+side*weights.x+front*weights.z;
        // Stretch brushstrokes in the direction of foot traffic and bend
        // the nap of the felt along the walls. Avoid isotropic gravel dots.
        wall=float2(3.841,.621);
        float rootCurl=.047*sin(5.93*q.x+2.042*q.z)+.028*cos(8.317*q.z+2.42*q.x);
        float2 worn=float2(q.x+.263*sin(2.417*q.z),q.z+.116*sin(2.332*q.x)+rootCurl);
        top=gouacheAt(worn*float2(.649,2.714)+.123*broad.zw);
        float tow=.047*sin(3.33*q.y)+.076*cos(1.04*q.z-2.89*q.x)+.074*broad.y;
        side=gouacheAt((q.zy+float2(tow,0.))*wall+.064*broad.zy);
        front=gouacheAt((q.xy+float2(tow,0.))*wall+.069*broad.rg);
        detail=top*weights.y+side*weights.x+front*weights.z;
    }
    float brush=.46*broad.a+.32*detail.g+.22*detail.r;
    float drift=.54*broad.r+.46*detail.b;
    float3 c=tint;
    if(id==110)c=fallPaint(i,s,tint);
    else if(id==109)c=rainPaint(i,V,L,s,tint);
    else{
        float3 extra=0;
        float base=.863+.226*brush+.066*drift;
        if(id==101||id==102||id==103){
            float4 fibres=gouacheAt(panel*float2(.916,.269)+.068*detail.rg);
            float bark=.67*fibres.x+.33*fibres.y;
            float stain=smoothstep(.29,.71,bark+.37*drift-.14);
            tint*=lerp(float3(.744,.837,.889),float3(1.174,1.116,.929),stain)*(.71+.55*brush);
            float lichen=smoothstep(.49,.827,.41*detail.x+.59*drift+.144*max(0.,N.y));
            if(id==103){
                if(i.tex.w>1.5){
                    float damp=smoothstep(.269,.754,.49*detail.g+.34*drift+.17*broad.b);
                    float velour=lerp(.689,1.369,damp)*(.832+.333*broad.a);
                    float3 natural=lerp(float3(.874,.961,.894),float3(.972,1.073,.847),broad.g);
                    float grassLine=1.-smoothstep(.048,.184,abs(.64*detail.x+.36*detail.b-.319));
                    float3 moorTint=i.swatch.rgb*natural*velour;
                    float thinStraw=1.-smoothstep(.014,.079,abs(.39*detail.y+.61*detail.w-.547));
                    float coarse=1.-smoothstep(.318,.536,.577*broad.y+.423*detail.g);
                    float stroke=1.-smoothstep(.158,.341,length(fwidth(q)));
                    moorTint*=1.-(.262*grassLine+.146*thinStraw)*stroke;
                    moorTint=lerp(moorTint,moorTint*float3(1.18,.758,.701),.578*coarse);
                    float lane=saturate(N.y)*(1.-smoothstep(.06,.28,q.y));
                    moorTint*=lerp(float3(1.061,1.007,.916),float3(1.129,1.153,.997),lane);
                    tint=lerp(tint,moorTint,.878);
                }else if(i.tex.w< -5.5 && i.tex.w> -6.5){
                    // The same mark follows both curved leaf cushions. Use
                    // local coordinates, so the pigment stays pinned to the wood.
                    float2 uv=float2(.91*q.x+.49*q.z, q.y-.42*q.x+.77*q.z);
                    float4 bunch=gouacheAt(.667*uv+.106*detail.rb);
                    float4 leaf=gouacheAt(uv*float2(2.19,2.91)+.081*bunch.bg);
                    float etched=1.-smoothstep(.042,.239,length(fwidth(uv)));
                    float fringe=smoothstep(.428,.689,.49*bunch.r+.321*leaf.b+.189*detail.r);
                    float flake=smoothstep(.557,.791,.71*leaf.g+.29*bunch.a);
                    float crease=1.-smoothstep(.024,.094,abs(.731*leaf.a+.269*bunch.a-.427));
                    float2 blade=uv*float2(3.42,2.235)+.396*leaf.rg+.69*bunch.ga;
                    float spread=length(fwidth(blade))*.486;
                    float marks=bladeMark(blade,spread)+.763*bladeMark(blade.yx*float2(1.17,.911)+.387,spread);
                    tint=i.swatch.rgb*(.772+.501*fringe+etched*(.34*flake-.127*crease+marks-.067));
                    tint+=float3(.058,.091,.021)*etched*marks;
                    tint+=float3(.026,.048,.009)*fringe*flake*(.36+.64*etched);
                    extra+=tint*float3(.124,.173,.172)*(.6+.4*rim);
                }else tint*=.681+.641*lichen+.163*smoothstep(.58,.75,fibres.z);
            }
            else if(id==101) tint=lerp(tint,float3(.161,.361,.109),.206*lichen);
            else if(i.tex.w< -3.5){
                // Buttress wood. Cut moss into faces looking towards the sky
                // and draw lines of fibre along the old limbs. Dampen small
                // break-up in the distance, where leaves are sub-pixel.
                float4 top=gouacheAt(.911*q.xz+.061*detail.gr);
                float4 side=gouacheAt(q.zy*float2(1.271,.452)+.049*broad.bg);
                float4 front=gouacheAt(q.xy*float2(1.271,.452)+.049*broad.ar);
                float4 flake=top*weights.y+side*weights.x+front*weights.z;
                float4 streak=gouacheAt(3.759*panel*float2(1.0,.47)+.241*flake.ba);
                float shelf=.641*flake.y+.183*detail.b+.176*streak.a;
                float upward=.26*saturate(N.y+.31);
                float grown=smoothstep(.38,.71,shelf+upward-.129);
                float3 foliage=lerp(float3(.023,.063,.024),float3(.222,.38,.089),smoothstep(.37,.861,streak.b));
                float bristle=1.-smoothstep(.023,.111,abs(.74*flake.g+.26*streak.b-.338));
                tint=lerp(tint,foliage,.677*grown);
                tint*=.536+.493*flake.r+.57*streak.g-.271*bristle;
                tint*=.62+.58*smoothstep(.232,.764,.53*detail.g+.47*streak.b);
            }
            extra+=float3(.068,.13,.119)*pow(saturate(dot(H,N)),24.)*s*stain*
                (id==103&&i.tex.w< -5.5?.211:1.);
            if(id==103 && i.tex.w>1.5)extra*=.196;
        } else if(id==104||id==105){
            float rib=1.-smoothstep(.023,.114,abs(i.tex.x));
            float longVeins=.5+.5*cos(45.*i.tex.y-7.*abs(i.tex.x));
            float needle=1.-smoothstep(.147,.376,length(fwidth(i.tex.xy)));
            tint*=.85+.23*drift+needle*(.054*longVeins+.133*rib);
            if(id==104&&i.tex.w== -1.)tint=flutedStem(i.tex.xy,tint);
            extra+=tint*(.046+.21*rim+.134*(1.-diffuse))*(.84+.16*s);
        } else if(id==106||id==107||id==108){
            float4 faults=gouacheAt(panel*float2(.173,.791)+.097*detail.br);
            float vein=smoothstep(.38,.71,.35*faults.w+.34*faults.y+.31*broad.z);
            float seam=1.-smoothstep(.003,.041,abs(faults.r*.651+drift*.349-.48));
            if(id==108){
                tint*=.692+.27*drift+.35*vein+.106*seam;
                float high=smoothstep(.41,.87,N.y)*smoothstep(.188,.755,brush);
                // Snow and weathering salts stay neutral. The tuff below
                // can carry lichen, the ice walls cannot.
                float warmth=smoothstep(-.016,.047,tint.r-tint.b);
                tint=lerp(tint,float3(.203,.315,.178),.29*high*warmth);
                float facets=dot(faults.rg,float2(.33,.67))-.522;
                tint*=.847+.312*smoothstep(-.15,.21,facets);
                if(i.tex.w< -6.){
                    // Ferric crust forms a coating over the fossils, broken at
                    // a few cleavage planes where the pyrite is still exposed.
                    float4 tarnish=gouacheAt(panel*float2(.436,.813)+.059*faults.xy);
                    float fracture=.337*tarnish.b+.291*detail.g+.372*tarnish.a;
                    float oxide=smoothstep(.402,.687,fracture);
                    float bareMetal=1.-smoothstep(.338,.534,fracture);
                    float veinlet=1.-smoothstep(.009,.041,abs(.73*tarnish.r+.27*detail.r-.54));
                    float edgeMask=1.-smoothstep(.089,.527,length(fwidth(panel)));
                    float3 band=lerp(float3(.104,.154,.204),float3(.468,.547,.534),saturate(.351+.449*N.y+.32*rim));
                    float glitter=pow(saturate(dot(H,N)),44.);
                    float3 weathered=tint*float3(1.191,.761,.558)+float3(.014,.004,.002);
                    tint=lerp(tint,weathered,.51*oxide);
                    tint*=.81+.438*drift-.193*veinlet*edgeMask;
                    extra+=band*(.083+.813*bareMetal)*(.26*rim+.671*glitter*(.247+.753*s));
                    extra+=float3(.124,.093,.061)*veinlet*edgeMask*bareMetal;
                }
            }else{
                // One opaque pass. Paint the refracted plane in object space
                // to prevent noisy depth sorting through the mass of lenses.
                float3 bounce=reflect(-V,N);
                float2 cleave=panel*float2(.766,.316)+.041*bounce.xy;
                float4 facets=gouacheAt(cleave+.057*broad.bg);
                float band=smoothstep(.423,.659,.57*facets.b+.43*broad.w);
                float glint=pow(saturate(dot(H,N)),76.);
                if(id==106){
                    float frost=smoothstep(.173,.768,N.y)*smoothstep(.254,.79,.5*drift+.5*facets.x);
                    tint=lerp(tint,float3(.693,.813,.829),.531*frost);
                    tint*=.68+.34*drift+.23*band;
                    float3 silver=lerp(float3(.133,.223,.307),float3(.269,.521,.594),bounce.y*.5+.5);
                    extra+=silver*(.199*vein+.33*rim+.093*seam+.092*band);
                    extra+=(.12+.532*s)*glint+.047*pow(saturate(dot(-L,V)),7.);
                    if(i.tex.w< -7.5){
                        // A matte hoarfrost deposit is opaque over blue-black
                        // rock. Brush it lengthwise on the free-standing ice,
                        // and across the current above the suspended crags.
                        float4 streaks=gouacheAt(.399*q.xy*float2(3.47,1.)+.057*q.z+.059*facets.ba);
                        float4 sheared=gouacheAt(.634*q.zy*float2(1.89,.76)+.076*broad.rg);
                        float4 floe=gouacheAt(q.xz*float2(1.172,.31)+.069*detail.bg);
                        float4 rime=streaks*weights.z+floe*weights.y+sheared*weights.x;
                        float frostLine=smoothstep(.313,.584,.628*rime.z+.372*drift+.139*N.y);
                        float dark=smoothstep(.567,.731,.53*rime.w+.47*faults.b-.211*N.y);
                        float3 shelf=lerp(float3(.159,.216,.291),float3(.649,.749,.773),frostLine);
                        float3 fluted=tint*(.473+.691*rime.g+.193*detail.b);
                        tint=lerp(fluted,shelf,(.113+.273*vein)*frostLine);
                        tint=lerp(tint,float3(.028,.034,.061),.814*dark);
                        extra*=.321+.163*vein;
                    }
                }else{
                    // Deep, green-black blades. Preserve the dark centre.
                    // Only a narrow part of each edge catches the light.
                    float x=min(i.tex.x,1.-i.tex.x);
                    float width=max(.007,.83*fwidth(i.tex.x));
                    float narrow=1.-smoothstep(.001,.014+width,x);
                    narrow*=1.-smoothstep(.021,.238,width);
                    float faceted=saturate(dot(bounce,float3(.381,.901,-.193)));
                    float chip=smoothstep(.547,.79,.39*facets.g+.61*faults.x);
                    float3 silver=lerp(float3(.026,.122,.143),float3(.128,.459,.181),chip);
                    tint*=.663+.198*drift+.17*band+.118*vein;
                    extra+=silver*(.13*band+.093*seam+.083*rim+(.165+.536*faceted)*narrow);
                    extra+=float3(.157,.382,.32)*pow(faceted,7.)*(.18+.25*band+.22*chip);
                    extra+=(.069+.36*s)*glint;
                }
            }
        } else if(id==111||id==116||id==117){
            float reflected=pow(saturate(dot(H,N)),id==111?31.:91.);
            float3 band=lerp(float3(.323,.263,.157),float3(.36,.564,.633),saturate(.53+.55*N.y));
            tint*=.74+.51*drift;
            extra+=band*(rim*.263+reflected*(.61+.41*s));
            if(i.tex.w< -5.5){
                // Water fungi have a tinted cuticle and a matte ochre fold.
                // The rim belongs to the lilac shoulder, not the dark pore.
                float4 sheen=gouacheAt(float2(1.913,.692)*i.tex.xy+.037*detail.rg);
                float wet=smoothstep(.297,.667,.653*sheen.x+.347*broad.r);
                float swallow=smoothstep(.033,.211,tint.r);
                float flash=pow(saturate(dot(H,N)),27.);
                float3 velvet=float3(.264,.166,.417);
                float3 pearl=float3(.446,.297,.568);
                tint*=.817+.263*wet;
                if(id==116 && i.tex.w< -6.5){
                    // Flora 036 and 038. A plum aperture connects the large
                    // hollow to the centre lobe below. Five waxy rolled lips
                    // catch the sky even at the reduced tessellation.
                    float x=saturate(i.tex.x), y=i.tex.y;
                    float a=2.*x-1., a2=a*a;
                    float groove=saturate(.5+.5*a*(16.*a2*a2-20.*a2+5.));
                    float delta=(y-.534)*4.11;
                    float eye=(1.-x)*8.67+delta*delta;
                    float under=(y-.192)*6.02;
                    float lobe=(1.-groove)*1.772+under*under;
                    float form=min(eye,lobe);
                    float width=min(.599,.47*fwidth(form));
                    float rolled=1.-smoothstep(.046,.271+width,abs(form-1.35));
                    float stain=1.-smoothstep(.806-width,1.158+width,form);
                    float top=smoothstep(.339,.911,y);
                    float glass=wet*(.51+.49*top);
                    tint=lerp(tint,float3(.066,.015,.078)*(.565+.516*y+.19*wet),stain*.867);
                    tint+=float3(.148,.058,.191)*(.439+.561*glass)*rolled*(.729+.271*top);
                    tint+=float3(.058,.036,.089)*top*top*glass;
                    swallow*=1.-.79*stain;
                }
                extra=id==116 ? (velvet*.18*rim+pearl*flash*(.061+.238*wet))*(.16+.84*swallow) : .104*extra;
            }
            if(i.tex.w>1.5){
                float3 hearthV=SafeNormalize(float3(2.768,1.153,4.597)-q);
                float3 archV=SafeNormalize(float3(.0,1.581,.274)-q);
                float clay=pow(saturate(dot(N,SafeNormalize(hearthV+V))),19.);
                float sky=pow(saturate(dot(N,SafeNormalize(archV+V))),31.);
                extra+=float3(.464,.21,.047)*clay*smoothstep(1.18,2.73,q.x);
                extra+=float3(.249,.354,.307)*sky*(1.-smoothstep(2.31,4.67,q.z));
                extra+=band*rim*.116;
            }
        } else if(id==112||id==119){
            float4 grain=gouacheAt(i.tex.xy*float2(.31,2.1)+.044*broad.br);
            float cutMark=1.-smoothstep(.012,.094,abs(grain.b*.59+grain.r*.41-.571));
            tint*=.562+.497*grain.r+.197*grain.a+.17*drift-.083*cutMark;
            tint+=tint*.079*rim;
            if((i.tex.w>1.5||i.tex.w< -8.5)&&id==112){
                float3 proj=q+.075*broad.zwy;
                float4 endgrain=gouacheAt(proj.zy*float2(1.429,4.767)+.023*detail.wx);
                float4 longgrain=gouacheAt(proj.xz*float2(.699,4.631)-.027*detail.rg);
                float4 sidegrain=gouacheAt(proj.xy*float2(.771,5.472)+.031*detail.wy);
                float4 fibres=endgrain*weights.x+longgrain*weights.y+sidegrain*weights.z;
                float streak=1.-smoothstep(.009,.074,abs(.63*fibres.r+.37*fibres.g-.449));
                float split=1.-smoothstep(.008,.042,abs(.81*fibres.a+.19*grain.r-.311));
                float polished=smoothstep(.381,.848,.62*fibres.b+.38*drift);
                tint*=.768+.36*fibres.g+.245*polished-.168*streak-.139*split;
                extra+=float3(.103,.081,.039)*(.43*polished+.57*rim)*(.187+.813*polished);
            }
        } else if(id==113||id==114){
            tint*=.791+.184*drift+.232*brush;
            if(i.tex.w>1.5){
                float fade=1.-smoothstep(.007,.061,length(fwidth(panel)));
                float fleck=smoothstep(.498,.784,.642*detail.g+.358*broad.g);
                float roll=.721+.279*saturate(.456+.547*N.y);
                tint*=roll*(.96+.132*fleck*fade);
                extra+=tint*rim*float3(.33,.28,.22);
            }
        }
        tint*=base;
        c=shadowHue(tint,N,L,s,a);
        if(i.tex.w>1.5)c=warmRoom(q,N,tint,a,c);
        if(i.tex.w< -8.5 && id==103){
            // Under the conical skylight the brightest reflected green comes
            // from the surrounding grasses and branches below, not a rim lamp.
            float baseGlow=1.-smoothstep(-1.91,.856,q.y+.343*(detail.b-.513));
            float bladed=smoothstep(.231,.742,brush);
            float3 reflected=float3(.058,.081,.026)*(.305+.695*bladed);
            c+=tint*float3(.053,.072,.029)+reflected*baseGlow*(.19+.43*a.y);
            c*=float3(.924,1.,.976)*(1.-.38*baseGlow);
        }
        c+=extra*(i.tex.w>1.5?.38:1.);
        if(id==105){
            // Matte white petals have a satin shoulder. Compress the bright
            // side uniformly to preserve lavender folds, pale veins and gold
            // pollen in direct sun without turning half the flower pure white.
            float peak=max(c.r,max(c.g,c.b));
            float over=max(.0,peak-.514);
            float satin=.514+.411*(1.-exp2(-3.51*over));
            c*=satin/max(.514,peak);
        }
        if(id==115||id==118){
            float lightLevel=id==115?(i.tex.w>1.5?(q.z>5.4?.279:1.05):.83):1.7;
            c+=tint*lightLevel*(.965+.044*sin(_MossTime*2.3+q.y*3.));
        }
        if(id==112||id==113||id==108||id==103||id==119)c*=shadeFoot(p);
    }
    return half4(reachAir(max(c,0.),p),1.);
}
#endif
