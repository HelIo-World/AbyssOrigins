#ifndef MOSS_WATERSHED_PAINT
#define MOSS_WATERSHED_PAINT
#include "../FrondRib.hlsl"
#include "../ShallowWake.hlsl"
// Vertex swatches are scene-linear at this point. The two contact channels
// are geometric visibility at two scales. No baked directional light.
// Both the etched albedo and the light-facing edge are driven by the
// same mip-filtered mark. Reconstruct a small surface gradient without
// splitting the instanced meshes for UV tangents.
float4 washAt(float2 p){
    return SAMPLE_TEXTURE2D(_Outcrop,sampler_Outcrop,p);
}
float3 cutNormal(float3 p,float3 n,float height,float limit){
    float3 dx=ddx(p),dy=ddy(p);
    float3 a=cross(dy,n),b=cross(n,dx);
    float det=dot(dx,a);
    float3 relief=(ddx(height)*a+ddy(height)*b)*sign(det)/max(.00000001,abs(det));
    float weight=limit*rsqrt(max(dot(relief,relief),limit*limit));
    return SafeNormalize(n-weight*relief);
}
float4 bedPigment(float3 q,float3 axes){
    return washAt(q.zy)*axes.x+washAt(q.xz)*axes.y+washAt(q.xy)*axes.z;
}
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
        if(abs(i.tex.w-.46)<.02){
            // Stronger silver streaks emerge after the sheet has cleared
            // the ledge. The inlet still reflects the colour of the pool.
            float churn=smoothstep(1.,4.7,i.tex.y+.6*(a.y-.5));
            float spray=smoothstep(.65,.8,abs(i.tex.x))*(.39+.61*fine);
            float3 inlet=lerp(float3(.075,.245,.217),float3(.228,.462,.384),a.y);
            c=lerp(inlet,c,.087+.782*churn)+float3(.163,.206,.148)*spray;
        }
        if(i.tex.w>.61&&i.tex.w<.72){
            // Silver catches on the raised folds, with deep cool channels
            // between them. Leave the foot of the fall milkier than the lip.
            float paper=.43*b.g+.32*a.x+.25*b.y;
            float falloff=saturate(.273+.316*i.tex.y);
            float flute=.31*sqrt(paint.r)+.41*streak+.28*paper;
            float comb=.5+.5*sin(21.1*i.tex.x+.17*i.tex.y+.671*paper);
            flute*=.79+.281*comb;
            float froth=smoothstep(2.11,2.73,i.tex.y+.56*(a.y-.5));
            float3 stream=lerp(float3(.034,.139,.128),float3(.274,.563,.459),saturate(.84*flute+.16*a.y));
            float fibres=smoothstep(.321,.813,flute+.108*fine+.107*step(.66,i.tex.w));
            c=lerp(stream,float3(.731,.862,.756),.6*fibres+.29*froth);
            c+=float3(.047,.079,.079)*fine;
            c=lerp(float3(.074,.195,.141),c,.632+.368*falloff);
            c*=.687+.313*shadow;
        }
        result=c*(.91+.095*shadow);
    }
    return result;
}
float4 waterStroke(float2 uv){
    // Low-pass the dry-brush fibres before deriving water normals.
    return SAMPLE_TEXTURE2D_BIAS(_Bristles,sampler_Bristles,uv,1.22);
}
TEXTURE2D(_CupBelow); SAMPLER(sampler_CupBelow);
float3 rainPaint(Screen i,float3 v,float3 L,float shadow,float3 paint){
    float t=_MossTime;
    float2 uv=i.local.xz;
    float4 swing=waterStroke(.066*uv+float2(.017,-.038)*t);
    float4 wave=waterStroke(.18*uv+float2(-.022,.033)*t+.049*swing.rg);
    float4 fleck=waterStroke(.41*uv-float2(.014,.047)*t);
    float2 ripple=(swing.xz-.5)*.27+(wave.gb-.5)*.205+(fleck.xw-.5)*.096;
    float4 wake=shallowWake(i.coord,lerp(wave.rg,fleck.zw,.54),v.xz)*saturate(i.tex.w);
    ripple+=wake.xy;
    float3 n=normalize(float3(ripple.x,1.,ripple.y));
    float f=pow(saturate(1.-dot(n,v)),3.);
    float edge=smoothstep(.34,.54,.48*wave.w+.23*fleck.z+.29*swing.b);
    float stroke=.45*wave.z+.41*swing.z+.14*fleck.y;
    float spread=fwidth(stroke);
    float trails=1.-smoothstep(.009,.049+.34*spread,abs(stroke-.54));
    trails=lerp(trails,.27,smoothstep(.041,.135,spread));
    float shine=pow(saturate(dot(n,SafeNormalize(v+L))),140.);
    float3 c=paint*(.67+.25*shadow+.176*edge+.28*(swing.a-.4));
    c+=float3(.037,.163,.15)*trails*(.11+.45*edge);
    c=lerp(c,float3(.426,.735,.701)*(.76+.39*swing.g),.57*f);
    c+=.30*shine+.11*smoothstep(.64,.77,.39*wave.a+.33*fleck.z+.28*swing.r);
    if(i.tex.w>=0. && i.tex.w<=1. && abs(i.local.y)<.012){
        // The lip and the surface share a signed distance in collector
        // space. Keep the dark reflection broad, the meniscus broken, and
        // the channels through the bark clear of the bright edge.
        float bank=i.tex.x;
        float soften=min(.11,.52*fwidth(bank));
        float fade=1.-smoothstep(.016,.094,soften);
        float lap=bank+.032*(wave.g-.5)+.021*sin(.82*t+12.*swing.g);
        float shade=(1.-smoothstep(.026,.86,lap+.19*(swing.r-.5)))*i.tex.y;
        // Colour under the surface follows depth. Refracted light runs
        // across the floor, becoming illegible towards grazing angles.
        float2 q=uv+.21*swing.gb+.107*wave.zx+.43*wake.xy;
        float2 a=sin(q*float2(4.5,3.41)+float2(-.87,.63)*t+2.11*sin(q.yx*1.48));
        float rip=dot(a,float2(.53,-.37))+.286*sin(dot(q,float2(3.1,4.41))+.57*t);
        float span=fwidth(rip);
        float lace=1.-smoothstep(.01,.071+.52*span,abs(rip));
        lace*=1.-smoothstep(.094,.37,span);
        float sand=smoothstep(.254,.716,.47*swing.b+.313*wave.a+.217*fleck.y);
        float bankGreen=1.-smoothstep(.2,5.79,lap+2.*(swing.z-.51));
        float3 jade=lerp(float3(.019,.128,.106),float3(.071,.306,.229),sand);
        float3 bed=.317*paint+jade*.56+float3(.025,.019,.003)*bankGreen;
        bed+=float3(.083,.133,.082)*lace*sand*(.26+.74*edge);
        bed+=float3(.009,.054,.046)*trails*(.23+.63*edge);
        // As the viewing angle flattens the far rim eclipses the sky.
        float2 ray=normalize(-i.ao+float2(.0001,0.));
        float theta=dot(ray,uv);
        float bankDist=sqrt(max(.001,115.-dot(uv,uv)+theta*theta))-theta;
        float over=bankDist*max(.0,v.y+ripple.x*.16)
            +.164*sin(3.6*ray.x+5.4*ray.y)+.53*(wave.g-.48);
        float sky=smoothstep(.147,.912,over);
        float3 above=lerp(float3(.016,.073,.054),float3(.262,.452,.411),sky*(.72+.46*swing.g));
        c=lerp(bed*(.617+.383*shadow),above,.048+.648*f);
        c+=.216*shine*shadow+.13*smoothstep(.69,.802,.39*wave.a+.33*fleck.z+.28*swing.r);
        float3 reflectedTree=float3(.026,.108,.087)*(.56+.71*wave.g);
        c=lerp(c,reflectedTree,shade*(.37+.37*fleck.b));
        float foam=(1.-smoothstep(.003,.024+soften,abs(lap-.044)))*smoothstep(.33,.61,.64*fleck.g+.36*wave.a);
        float secondary=(1.-smoothstep(.002,.015+soften,abs(lap-.119-.074*wave.x)))*smoothstep(.498,.75,swing.a);
        c+=float3(.215,.349,.275)*(foam+.38*secondary)*fade*(.463+.45*shadow)*(.225+.775*smoothstep(.317,.633,swing.a))*i.tex.y;
        float3 ripples=_DayCycle.x*float3(.015,.084,.091)+_DayCycle.y*float3(.206,.114,.047);
        // Resolve small glints only where a ripple still spans a pixel.
        float scope=smoothstep(3.4,15.,distance(i.coord,GetCameraPositionWS()));
        float broadGlow=smoothstep(.23,.74,swing.b*.63+.37*swing.g);
        float reflected=lerp(trails,.14+.41*broadGlow,.43+.51*scope);
        c+=ripples*reflected*(.32+.33*edge+.29*f);
    }
    if(i.tex.w>1.12){
        // The view ray, in the spring's own axes, hits an elliptical bank.
        // Compare height at the intersection to the same broken horseshoe
        // of ledges as the model. No mirror camera, screen-space history or
        // bright, painted-in reflections when looking straight down.
        float2 local=i.ao;
        float2 drift=(wave.xz-.49)*.106+(swing.bg-.5)*.097+(fleck.yw-.5)*.046+wake.xy;
        float2 ray=-local+drift;
        float2 center=uv+float2(0.,.104);
        float2 footprint=center*float2(.22173,.25252);
        float2 direction=ray*float2(.22173,.25252);
        float a=max(.00002,dot(direction,direction));
        float b=dot(footprint,direction);
        float run=max(0.,sqrt(max(.0,b*b+a*(1.-dot(footprint,footprint))))-b)/a;
        float2 shore=center+ray*run;
        float y=run*max(.03,abs(v.y)+dot(local,drift)*.86);
        float head=smoothstep(-2.74,1.78,shore.y);
        float rack=sin(.97*shore.x+1.25*shore.y)+.48*sin(4.8*shore.x-1.33*shore.y);
        float ledgeHeight=.28+2.51*head+(.26+.37*head)*rack+.64*(swing.g-.5);
        float rock=1.-smoothstep(ledgeHeight-.31,ledgeHeight+.68,y);
        float silver=1.-smoothstep(.48,1.17,abs(shore.x-.48+.74*drift.x));
        silver*=smoothstep(.6,3.6,shore.y)*(1.-smoothstep(2.36,2.84,y));
        float3 foliage=lerp(float3(.014,.042,.029),float3(.079,.163,.063),edge*.69+wave.b*.31);
        float3 cloud=lerp(float3(.113,.252,.233),float3(.481,.661,.624),
                           smoothstep(.37,.64,.69*swing.a+.31*wave.r));
        float3 reflection=lerp(cloud,foliage,rock);
        reflection=lerp(reflection,float3(.249,.549,.472)*(.54+.58*fleck.g),silver);
        float sheet=1.-smoothstep(.066,.25,spread);
        float bank=i.tex.x+.027*(swing.b-.5)+.022*drift.y;
        float tide=smoothstep(.64,.95,bank);
        float vent=saturate(i.tex.y);
        float3 jade=lerp(float3(.012,.103,.106),float3(.071,.329,.239),.67*vent+.16*edge+.17*swing.z);
        float3 sand=lerp(float3(.114,.221,.131),float3(.274,.346,.162),swing.a);
        float3 bed=lerp(jade,sand,tide*.72);
        bed+=float3(.067,.093,.046)*(.55+.28*wave.g)*trails*sheet*(.25+.58*tide+.46*vent);
        c=(bed+.112*paint)*(.596+shadow*.404)*(1.-.35*head*tide);
        c=lerp(c,reflection,.107+.448*f+.183*rock+.173*silver);
        // Wake from the spill is pinched across the current, broken up
        // into widening arcs where it meets warm upwelling water.
        float2 source=(uv-float2(.475,2.172))*float2(.736,1.);
        float d=length(source)+.085*(wave.r-.5)+.057*(swing.g-.5);
        float phase=d*(2.23-.286*min(3.,d))-.912*t+.164*swing.y;
        float width=fwidth(phase);
        float arc=1.-smoothstep(.007,.048+.56*width,abs(frac(phase)-.5));
        float churn=1.-smoothstep(.46,2.69,d);
        float mottle=smoothstep(.357,.641,.38*fleck.a+.34*wave.g+.28*fleck.x);
        float whitewater=arc*churn*(1.-smoothstep(.04,.27,width))*(.079+.511*mottle);
        whitewater+=.71*(1.-smoothstep(.17,.773,d+.282*(.5-edge)));
        float broken=(1.-smoothstep(.002,.011+.42*fwidth(bank),abs(bank-.958-.009*fleck.b)))*mottle;
        c+=float3(.337,.463,.389)*(.782*whitewater+.392*sheet*broken+.041*trails*edge);
        c+=.163*shine*shadow*sheet;
    }
    // The same swells and individual heel ripples bend the translucent
    // waterline image. A short horizontal filter softens the narrow edges.
    [branch] if(i.tex.w>.5 && _CupSheet.w>0 && abs(i.coord.y-_CupSheet.x)<.096){
        float2 pixel=i.pos.xy/_ScaledScreenParams.xy;
        float2 bend=ripple*float2(.043,.027)+wake.xy*float2(.036,.041);
        float2 here=pixel+bend;
        float2 toe=float2(_CupSheet.y*1.18,0.);
        float4 echo=SAMPLE_TEXTURE2D_LOD(_CupBelow,sampler_CupBelow,here,0)*.5;
        echo+=SAMPLE_TEXTURE2D_LOD(_CupBelow,sampler_CupBelow,here-toe,0)*.25;
        echo+=SAMPLE_TEXTURE2D_LOD(_CupBelow,sampler_CupBelow,here+toe,0)*.25;
        float gain=(.432+.428*f)*_CupSheet.w*(1.-.48*wake.z);
        float3 shade=echo.rgb*.489+float3(.005,.026,.026)*echo.a;
        c=c*(1.-gain*echo.a)+gain*shade;
    }
    return waveInk(c,wake,shadow)*shadeFoot(i.coord);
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
    if(id==108&&(abs(i.tex.w+3.)<.08||abs(i.tex.w+4.25)<.08)){
        // Damp sandstone. Three object-space projections keep the pigment
        // attached to bevels at grazing angles, even on mirrored instances.
        float3 u=q*float3(.362,.271,.362);
        broad=gouacheAt(u.zy)*weights.x+gouacheAt(u.xz)*weights.y+gouacheAt(u.xy)*weights.z;
        u=q*float3(1.46,1.79,1.46)+.009*broad.bgr;
        detail=gouacheAt(u.zy)*weights.x+gouacheAt(u.xz)*weights.y+gouacheAt(u.xy)*weights.z;
    }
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
                if(i.tex.w< -4.08){
                    // The oval rings unwrap in metres along the actual bent
                    // branch. Only scar relief follows the grain; tiny islands
                    // of lichen travel across the grooves independently.
                    float2 lanes=i.tex.xy;
                    lanes.x+=.009*flake.b+.013*sin(5.4*lanes.y+6.283185*lanes.x);
                    float4 rind=washAt(lanes);
                    float4 moss=washAt(lanes*float2(2.,1.38)+.076*flake.br);
                    float split=(rind.g-.502)+.433*(moss.g-.502);
                    float island=lerp(rind.b,moss.b,.34+.366*grown);
                    float cut=smoothstep(.013,.21,-split);
                    float ridge=smoothstep(.012,.23,split);
                    float growth=smoothstep(.132,.49,island)*(.31+.43*grown);
                    float3 ochre=lerp(float3(.057,.039,.028),float3(.221,.133,.065),.56*streak.g+.44*flake.b);
                    float3 mosses=lerp(float3(.043,.112,.071),float3(.321,.404,.197),smoothstep(.246,.811,island));
                    float nearField=1.-smoothstep(10.,36.,distance(p,GetCameraPositionWS()));
                    float3 cortex=lerp(tint,ochre,.368*(1.-grown));
                    cortex*=1.+.316*ridge-.465*cut+.19*(moss.r-.5);
                    tint=lerp(tint,lerp(cortex,mosses,growth),nearField);
                    float3 bumped=cutNormal(p,N,.017*split+.0023*island,.361);
                    N=SafeNormalize(lerp(N,bumped,.789*nearField));
                }
            }
            if((id==101||id==103)&&abs(i.tex.w+2.5)<.08){
                // Wet bark stays dark beneath the steps of moss. Sample
                // the fibre across each beetling ledge and up its face.
                float2 radial=q.xz/max(.01,length(q.xz));
                float2 paper=q.xz+.46*q.y*radial;
                float4 blot=waterStroke(paper*.387+.041*broad.ba+float2(.019,.011)*p.xz);
                float4 hair=waterStroke((paper+.074*blot.ga)*float2(1.34,1.73)+.33*q.y);
                float4 thread=waterStroke(blot.zw*.041+q.xz*.931+q.y*.136+radial*length(q.xz)*.17);
                float grain=smoothstep(.363,.678,.56*thread.a+.25*hair.b+.19*blot.a);
                float split=1.-smoothstep(.008,.092,abs(.69*thread.g+.31*hair.a-.397));
                float flecks=smoothstep(.568,.783,.723*hair.r+.277*blot.a);
                float sharp=1.-smoothstep(.013,.084,length(fwidth(paper)));
                float dry=smoothstep(.014,.193,q.y+.084*(blot.y-.51));
                float moss=id==103?1.:smoothstep(.103,.349,q.y+.174*blot.r+.112*N.y-.191);
                float2 streak=paper*4.25+.162*blot.bg;
                float width=length(fwidth(streak))*.434;
                float marks=bladeMark(streak,width)+.73*bladeMark(streak.yx+.337,width);
                float3 barkWash=lerp(float3(.63,.69,.77),float3(1.43,1.23,.946),grain);
                float3 pad=lerp(float3(.502,.714,.992),float3(1.32,1.123,.823),.64*grain+.36*blot.b);
                float3 raw=i.swatch.rgb*lerp(barkWash,pad,moss);
                raw*=.803+.375*blot.r+sharp*(.187*flecks-.252*split+moss*marks);
                raw+=float3(.064,.069,.015)*sharp*moss*(.44*flecks+marks);
                float presence=smoothstep(-2.23,-1.19,q.y);
                tint=lerp(tint,raw,presence);
                base=lerp(base,.924+.15*blot.y,presence);
                extra+=float3(.047,.101,.094)*s*(1.-dry)*(.2+.8*grain)*pow(saturate(dot(H,N)),45.);
                extra+=float3(.046,.069,.002)*moss*sharp*flecks*dry;
            }
            extra+=float3(.068,.13,.119)*pow(saturate(dot(H,N)),24.)*s*stain*
                (id==103&&i.tex.w< -5.5?.211:abs(i.tex.w+2.5)<.08?.135:1.);
            if(id==103 && i.tex.w>1.5)extra*=.196;
        } else if(id==104||id==105){
            float rib=1.-smoothstep(.023,.114,abs(i.tex.x));
            float longVeins=.5+.5*cos(45.*i.tex.y-7.*abs(i.tex.x));
            float needle=1.-smoothstep(.147,.376,length(fwidth(i.tex.xy)));
            tint*=.85+.23*drift+needle*(.054*longVeins+.133*rib);
            if(id==104&&abs(i.tex.w-.306)<.001){
                // Short oblique veins branch out of the rachis. Let the
                // finer ones resolve to pigment at normal walking distance.
                float2 leaflet=i.tex.xy;
                float margin=abs(leaflet.x);
                float mid=1.-smoothstep(.011,.057+.21*fwidth(leaflet.x),margin);
                float split=leaflet.y*5.98-margin*(.621+.136*leaflet.y);
                float minorVein=1.-smoothstep(.012,.099,abs(frac(split)-.5));
                float taper=1.-smoothstep(.052,.27,fwidth(split));
                float ribs=taper*minorVein*(1.-smoothstep(.48,.997,margin));
                float window=needle*(.42*mid+.19*ribs+.18*smoothstep(.764,.941,margin));
                float sunlit=saturate(.21+.55*diffuse+.213*rim);
                tint*=.896+.227*sunlit+.13*leaflet.x;
                tint+=window*float3(.197,.221,.067)*(.371+.607*leaflet.y);
                extra+=float3(.026,.038,.009)*(1.-diffuse)*s*leaflet.y;
            }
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
                if(abs(i.tex.w+3.)<.08){
                    // Each individual block carries the height of its cut
                    // courses. The irregular, short joints end at the same
                    // change of plane in near and distant meshes.
                    float cold=i.tex.x<0.?1.:0.;
                    float height=i.tex.y,seed=abs(i.tex.x);
                    float cleavage=2.866*height+.631*q.z-.363*q.x+.137*(broad.g-.5)+.03*detail.b+.84*seed;
                    float fw=fwidth(cleavage);
                    float joint=frac(cleavage)-.5;
                    float edgeCut=1.-smoothstep(.006,.023+.031*detail.a+.41*fw,abs(joint));
                    float open=1.-smoothstep(.037,.266,fw);
                    float lip=smoothstep(.004,.044,joint)*(1.-smoothstep(.049,.129,joint));
                    float faultsCol=.443*broad.b+.42*detail.a+.136*detail.r;
                    float grit=smoothstep(.383,.659,faultsCol);
                    float corner=smoothstep(.19,.711,.49*broad.g+.31*detail.b+.174*faults.y);
                    float pale=smoothstep(.487,.653,.39*detail.r+.338*broad.r+.272*detail.a);
                    float shelf=.28+.72*corner;
                    float3 wetRock=lerp(float3(.129,.126,.118),float3(.151,.207,.246),cold);
                    float3 tracery=lerp(float3(.356,.317,.198),float3(.222,.424,.398),cold);
                    tint=lerp(tint,tint*.736+wetRock*.254,.67*smoothstep(.1,.56,height));
                    tint*=.773+.24*broad.a+.203*detail.b+.184*grit-.166*(1.-shelf);
                    tint*=1.-.365*open*edgeCut*shelf+.167*lip*pale*open;
                    float flakes=smoothstep(.61,.754,.661*detail.g+.239*broad.r+.114*detail.a);
                    tint+=tracery*open*flakes*(.16*grit+.284*lip);
                    float layerMark=.38*detail.g+.46*broad.a+.16*detail.a;
                    float foot=1.-smoothstep(-.4,.36,height+.29*layerMark-.181);
                    tint*=1.-.321*foot;
                    float light=saturate(dot(N,H));
                    extra+=float3(.089,.171,.162)*s*pow(light,29.)*(.34*pale+.19*corner)*(.24+.76*foot);
                    // Olive moss likes near-horizontal facets and persists in
                    // wet grooves. Cold slate carries mineral bloom instead.
                    float stain=height+.482*N.y+.27*(pale-.5)+.23*(corner-.56);
                    float wetMask=smoothstep(.61,.94,stain)*(1.-cold);
                    float3 moss=lerp(float3(.027,.071,.032),float3(.157,.298,.064),saturate(.38*corner+.62*grit));
                    moss*=1.+(.41*flakes+.26*(detail.y-.5))*open;
                    tint=lerp(tint,moss,wetMask*.61);
                    tint+=float3(.074,.113,.027)*saturate(wetMask*grit*flakes);
                    tint+=float3(.021,.042,.043)*cold*smoothstep(.66,.854,stain)*(.68*pale+.34*grit);
                }
                if(abs(i.tex.w+4.25)<.08){
                    // Chute: fracture lines are continuations of the beds
                    // cut into the aperture, interrupted where the lip flaked.
                    float band=.863*q.y+.201*q.x+.084*q.z+.093*sin(1.16*q.x);
                    float course=band+.051*(broad.a-.5)+.034*(detail.g-.5);
                    float width=fwidth(course);
                    float cuts=frac(course+.194)-.5;
                    float reveal=1.-smoothstep(.049,.27,width);
                    float cleft=1.-smoothstep(.003,.019+.51*width,abs(cuts));
                    float quartz=smoothstep(.009,.027,cuts)*(1.-smoothstep(.031,.063,cuts));
                    float grain=.48*faults.a+.321*broad.b+.199*detail.y;
                    float drag=smoothstep(.26,.531,grain);
                    float scoured=smoothstep(.498,.696,grain);
                    float iron=smoothstep(.53,.68,.47*broad.a+.329*detail.b+.201*faults.g);
                    float under=1.-smoothstep(.29,1.96,abs(q.z+.261));
                    tint=lerp(tint,tint*float3(.759,.871,.971),under);
                    tint*=.69+.261*detail.b+.288*broad.a+.18*scoured;
                    tint*=1.-.45*reveal*cleft*drag-.1*under;
                    tint+=float3(.134,.118,.069)*quartz*iron*reveal;
                    tint=lerp(tint,tint*.64+float3(.093,.052,.036),iron*.39);
                }
                if(abs(i.tex.w+4.9)<.08){
                    // Porous chalk caught on the waterline. Short mineral
                    // growth bands follow the sculpted rim at each tier.
                    float damp=1.-smoothstep(.077,.221,q.y+.051*(broad.x-.5));
                    float pores=.34*detail.z+.49*detail.a+.17*faults.g;
                    float poreMask=(1.-smoothstep(.297,.451,pores))*saturate(N.y+.66);
                    float shell=.58*brush+.29*detail.g+.13*detail.r;
                    float layer=19.*q.y+1.36*q.z-.42*q.x+.46*broad.b+.181*detail.x;
                    float saline=1.-smoothstep(.014,.071,abs(frac(layer)-.5));
                    saline*=1.-smoothstep(.066,.36,fwidth(layer));
                    float flat=smoothstep(.59,.93,N.y);
                    float3 chalk=lerp(float3(.177,.099,.048),float3(.619,.56,.413),smoothstep(.257,.696,shell));
                    tint=lerp(tint,chalk,.23+.18*flat);
                    tint*=1.-.164*poreMask+.096*saline;
                    tint=lerp(tint,tint*float3(.54,.709,.657)+float3(.021,.064,.056),damp);
                    extra+=float3(.081,.099,.092)*s*damp*pow(saturate(dot(N,H)),25.);
                }
                if(abs(i.tex.w+3.)<.08||abs(i.tex.w+4.25)<.08||abs(i.tex.w+4.9)<.08){
                    // Jointing is distinct from leaf litter. Use the sloping
                    // ledges on each block to break up the line of moss.
                    float fade=1.-smoothstep(12.,41.,distance(p,GetCameraPositionWS()));
                    float3 uvw=q*float3(.296,.328,.296)+.019*broad.bag;
                    uvw.y+=.043*q.z+.079*q.x;
                    float4 beds=bedPigment(uvw,weights);
                    float chisel=beds.r-.502, crack=beds.a-.502;
                    float lime=beds.b;
                    float veinBlend=smoothstep(.147,.76,N.y+.68*drift);
                    float3 mineral=lerp(float3(.173,.21,.176),float3(.542,.576,.356),lime);
                    float coolness=step(.012,tint.b-tint.r);
                    mineral=lerp(mineral,lerp(float3(.096,.18,.212),float3(.439,.664,.697),lime),coolness);
                    float cover=smoothstep(.109,.388,lime)*veinBlend*(.28+.29*high);
                    if(abs(i.tex.w+4.9)<.08)cover*=.124;
                    tint=lerp(tint,mineral,cover*fade);
                    tint*=1.+fade*(.481*chisel+.926*crack*(.74+.33*drift));
                    float3 etched=cutNormal(p,N,chisel*.0021+crack*.0095+lime*.0026,.312);
                    N=SafeNormalize(lerp(N,etched,.83*fade));
                }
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
                    // Slight parallax between the surface of a cut and
                    // inclusions beneath it. Keep the roots deep blue.
                    float height=saturate(i.tex.y);
                    float layer=dot(q,float3(.426,1.712,-.514))+.264*detail.y+.113*facets.w;
                    float side=dot(bounce,float3(-.043,.097,.191));
                    float offset=side*(.182+.818*height)+.397*facets.b;
                    float seamDepth=abs(frac(layer+offset)-.5);
                    float dx=fwidth(layer+offset);
                    float flaw=(1.-smoothstep(.006,.037+.28*dx,seamDepth))*(1.-smoothstep(.068,.317,dx));
                    float weight=smoothstep(.372,.819,.43*facets.a+.571*faults.g);
                    float inclusion=weight*flaw*(.29+.71*height);
                    float polish=saturate(.496*broad.a+.583*facets.b+.19*drift);
                    float3 shade=lerp(float3(.041,.136,.224),float3(.203,.443,.325),polish);
                    tint*=.581+.198*drift+.16*band+.124*vein+.13*height;
                    tint*=.826+.207*height+.162*weight-.183*seam;
                    extra+=shade*(.054+.197*inclusion+.061*weight*rim)*(.24+.76*height);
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
        // On the exposed final ramp the tuff and its lichen have the
        // same grey/iron character as the shaft behind them. Use the
        // existing swatch as a value map, including the dark crevices.
        if(p.y>2007. && (id==108||id==101||id==103)){
            float rind=smoothstep(2007.,2056.,p.y+4.*(broad.r-.5));
            float deposit=smoothstep(.37,.72,.49*broad.a+.33*detail.r+.18*detail.g);
            float3 shale=lerp(float3(.76,.64,.622),float3(.851,.929,.996),deposit);
            float value=dot(tint,float3(.28,.57,.15));
            float3 outcrop=shale*(.019+value*.653);
            float waterline=smoothstep(.54,.78,.46*broad.g+.39*detail.a+.15*detail.b);
            outcrop+=float3(.074,.121,.126)*waterline*saturate(.34+.56*N.y);
            float moss=smoothstep(.061,.196,tint.g-tint.r);
            outcrop=lerp(outcrop,outcrop*float3(.75,.911,.47),.8*moss);
            tint=lerp(tint,outcrop,.933*rind);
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
    float3 painted=reachAir(max(c,0.),p);
    float nearLight=exp2(-.018*distance(p,GetCameraPositionWS()));
    if(id==105)painted+=lunarBloom(p,tint,.5)*nearLight;
    if(id==115||id==118)painted+=tint*(.64*_DayCycle.x+.25*_DayCycle.y)*nearLight;
    if(id==109){
        float shimmer=saturate(dot(c,float3(.47,.33,.2))+.052*detail.y);
        float3 glint=_DayCycle.x*float3(.017,.123,.182)+_DayCycle.y*float3(.397,.169,.037);
        painted+=glint*(.26+rim)*shimmer*nearLight;
    }
    return half4(painted,1.);
}
#endif
