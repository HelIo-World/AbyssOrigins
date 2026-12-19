#ifndef FOURTH_BRACT
#define FOURTH_BRACT
#include "../FrondRib.hlsl"
#include "../DetailCoverage.hlsl"
struct Sprout {float4 root;float4 pose;};
StructuredBuffer<Sprout> _Growth;
float _Family;

// The base colour stays editable on each leaf in Blender. Shift the family
// with elevation and dampness at the root, not by the final pixel position.
float3 strain(float site,float tint){
    float3 salt=lerp(float3(.741,.808,.902),float3(1.152,1.092,.944),tint);
    if(site<1.5)return salt*float3(.882,.815,.793);
    if(site<3.5)return salt*float3(.726,.947,1.247);
    if(site<4.5)return salt*float3(.832,.913,1.121);
    if(site<6.5||site>8.5){
        float3 washed=site>8.5?float3(.697,.814,1.47):float3(.634,.81,1.529);
        return salt*washed;
    }
    if(site>7.5)return salt*float3(.767,.791,1.282);
    if(site==7.)return salt*float3(.698,1.112,1.286);
    return salt;
}
Screen rootVertex(Source a,uint number:SV_InstanceID){
    Sprout s=_Growth[number];
    float3 p=s.root.xyz;
    int kind=(int)_Family;
    float tiltY=sqrt(saturate(1.-dot(s.pose.xy,s.pose.xy)));
    float3 up=float3(s.pose.x,tiltY,s.pose.y);
    float width=floor(s.pose.z)*(1./512.);
    float spin=frac(s.pose.z)*6.283185;
    float tag=floor(s.pose.w*(1./16.));
    s.pose.w-=16.*tag;
    float lodPair=tag==0.?0.:tag<128.?-tag*(1./128.):(tag-128.)*(1./128.);
    float clock=_MossTime;
    float3 eye=GetCameraPositionWS();
    float phase=wavePhase(p,clock);
    if(kind==8){
        // A detached calyx turns across the breeze as it falls.
        up=normalize(float3(sin(spin+.831*clock),.4+cos(phase+1.378*clock),sin(.371*phase+1.74*clock)));
        spin+=clock*1.28;
    }
    float sn,cs;
    sincos(spin,sn,cs);
    float3 tangent=SafeNormalize(cross(up,abs(up.z)>.87?float3(1.,0.,0.):float3(0.,0.,1.)));
    float3 bitangent=cross(tangent,up);
    float3 u=tangent*cs-bitangent*sn,v=bitangent*cs+tangent*sn;
    float site=floor(s.pose.w),tint=frac(s.pose.w);
    float h=a.xyz.y;
    float3 n=u*a.normal.x+up*a.normal.y+v*a.normal.z;
    float2 breadth=a.xyz.xz;
    // Thin a fading bloom around its own axis. Do not lower the flower
    // head, change the wind phase, or fatten distant stems into trunks.
    if(kind<2){
        float spread=kind==1?lerp(.185,1.,smoothstep(.16,.246,h)):1.;
        breadth*=min(1.,width)+max(width-1.,0.)*spread;
    }
    if(kind==0||kind==2){
        // A different silhouette for each root. Phase stays attached to
        // the same blade when triangles disappear in the next LOD.
        float different=frac(a.ao.y*1.694+frac(s.pose.z)*.891+tint*.78);
        float shape=lerp(-1.,1.,different);
        float tip=saturate(h*6.);
        float curve=(kind==0?.233:.285)*tip;
        breadth+=(shape*curve)*float2(breadth.y,-breadth.x);
        breadth*=1.+.36*(tint-.5)-.216*shape;
        h*=1.+shape*(kind==0?.29:.21);
        n=normalize(n+.15*shape*(v-u));
    }
    float3 local=u*breadth.x+up*h+v*breadth.y;
    float bend=smoothstep(.002,kind==6?.96:.234,h);
    if(kind!=8){
        float gust=_Breeze*windField(phase,clock,spin);
        float spring=kind==7?.097:kind==6?.58:kind==1?1.04:1.24;
        local+=max(0.,h)*(.28+.72*bend)*gust*spring*float3(.974,-.092,.511);
        n-=gust*bend*spring*float3(.431,0.,.283);
        // Every blade keeps its base. Open a narrow corridor for the shoes.
        if(_TravelerFoot.w>.5){
            float3 delta=nearestWalker(p);
            float2 r=delta.xz;
            float pressure=(1.-smoothstep(.022,.196,dot(r,r)))*(1.-smoothstep(.097,.322,abs(delta.y)));
            float push=pressure*saturate(h*11.);
            float height=max(0.,local.y);
            local.xz+=r*rsqrt(.007+dot(r,r))*height*push*.87;
            local.y-=height*push*.72;
        }
    }
    int leaf=(int)round(a.tex.z);
    float3 colour=SRGBToLinear(a.swatch.rgb);
    if(leaf==137||leaf==138){
        float3 tintArea=lerp(float3(.62,.84,1.12),float3(1.034,1.025,.841),smoothstep(.245,.743,tint));
        if(leaf==138)tintArea*=lerp(float3(.68,.96,1.29),float3(1.01,.99,1.),a.ao.y);
        if(site==7.)tintArea*=float3(.61,1.,1.22);
        else if(site>=8.)tintArea*=float3(.81,.87,1.17);
        else tintArea*=float3(.807,.907,.981);
        colour*=tintArea;
        float crest=smoothstep(.36,.98,a.tex.y);
        colour*=lerp(float3(.969,.96,.966),float3(.79,.84,.951),crest*a.ao.y);
        if(site==9.||site==6.){
            // Cool salt needles taking on a pale rim at the ice pillars.
            float3 rime=lerp(float3(.033,.072,.104),float3(.258,.417,.374),a.tex.y);
            colour=lerp(colour,rime,site==6.?.87:.68);
        }
    }else if(leaf==51||leaf==104||leaf==133||leaf==134){
        if(site==5.||site==6.||site>=9.)colour=lerp(colour,colour.gbr,.231);
        if(site==9.)colour=lerp(colour,float3(.106,.177,.194),.71);
        if(site==7.)colour.b+=.236*colour.g;
        colour*=strain(site,tint);
    }else colour*=lerp(.887,1.052,tint);
    Screen o;
    o.coord=p+local*s.root.w;
    o.pos=meadowClip(o.coord);
    o.norm=n;
    o.swatch=half4(colour,lodPair);
    o.tex=a.tex;
    o.ao=a.ao;
    o.local=float3(h,tint,site);
    return o;
}
half4 undergrowth(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    float3 p=i.coord;
    waterLimit(p);
    int leaf=(int)round(i.tex.z);
    float3 n=SafeNormalize(i.norm);
    Light key=GetMainLight(TransformWorldToShadowCoord(p));
    float3 L=key.direction;
    float axis=dot(n,L);
    float3 c=i.swatch.rgb;
    float sun=key.shadowAttenuation;
    float broad=saturate(.468+.36*n.y+.172*axis);
    float3 sky=lerp(float3(.264,.315,.466),float3(.52,.698,.831),broad);
    float3 outputColour;
    if(leaf==130||leaf==131||leaf==58){
        float area=.58+.42*saturate(.19+.81*axis);
        float3 day=lerp(float3(.433,.537,.772),float3(1.057,1.047,1.092),sun);
        outputColour=c*area*day;
        if(leaf==130){
            float2 uv=i.tex.xy;
            float sharp=1.-smoothstep(.082,.46,length(fwidth(uv)));
            float k=abs(uv.x);
            // Pale inner petal with a scalloped blush border. The width is
            // analytic in petal UVs so it also survives the mid-distance fan.
            float y=uv.y;
            float serration=.009*sin(64.*uv.x+24.*y)+.005*sin(107.*uv.x-31.*y);
            float border=y+.44*k*k+.121*k+serration*sharp;
            float aa=.021+min(.18,.7*fwidth(border));
            float centre=1.-smoothstep(.634-aa,.634+aa,border);
            float blush=1.-smoothstep(.012,.035+aa,abs(border-.627));
            float spine=(1.-smoothstep(.009,.043+.23*aa,k))*(1.-smoothstep(.43,.78,y));
            float forks=pow(.5+.5*cos(21.36*k-12.1*y),5.);
            float shade=1.-smoothstep(.102,.39,y);
            float lavender=smoothstep(.674,.987,k);
            outputColour*=1.-sharp*(.021*(1.-cos(7.63*uv.x-.731*uv.y))+float3(.114,.128,.083)*centre
                +float3(.043,.103,.081)*blush+float3(.091,.108,.076)*spine+.029*lavender
                +float3(.02,.026,.011)*forks*centre);
            outputColour*=1.-float3(.066,.091,.05)*shade;
            float gloss=pow(saturate(dot(n,SafeNormalize(L+gladeView(p)))),19.);
            outputColour+=sun*gloss*(.019+.052*lavender)*float3(1.,.964,1.069);
        }
        if(leaf==131)outputColour*=float3(.914,.881,.949);
        if(leaf==58)outputColour*=1.286;
        // Keep separate petal tips in the bright flower banks. The shoulder
        // acts on luminance peaks only, preserving lavender-green balance.
        float peak=max(outputColour.r,max(outputColour.g,outputColour.b));
        float over=max(0.,peak-.619);
        outputColour*=(peak-over+over/(1.+2.74*over))/max(.00001,peak);
    }else{
        float lit=sun*saturate(.414+.586*axis);
        float3 direct=lerp(sky,float3(1.174,1.135,.937),lit);
        float contact=.73+.27*saturate(i.ao.x);
        outputColour=c*direct*contact;
        if(leaf==137||leaf==138){
            float x=abs(i.tex.x),y=saturate(i.tex.y);
            float clear=1.-smoothstep(.052,.69,length(fwidth(i.tex.xy)));
            float3 viewer=gladeView(p);
            float spine=1.-smoothstep(.008,.084,x);
            float edge=smoothstep(.746,.97,x);
            float3 golden=float3(.934,.97,.751);
            float back=saturate(dot(-viewer,L));
            float glow=lerp(.047,.21,back*back)*saturate(.65-.53*axis);
            float occlusion=lerp(.51,1.,smoothstep(-.018,.125,i.local.x));
            float rib=.16*spine+.093*edge+.079*(.5+.5*i.tex.x);
            if(leaf==138){
                float fan=pow(saturate(.5+.5*cos(49.*y-12.*x+2.35*x*x)),5.);
                float variegation=(.126*fan+.184*spine)*smoothstep(.063,.29,y)*(1.-x);
                float reflected=pow(saturate(dot(n,SafeNormalize(L+viewer))),17.);
                rib+=variegation;
                outputColour+=float3(.027,.047,.039)*reflected*sun*clear;
                outputColour+=float3(.013,.019,.004)*spine*clear*saturate(.22+1.2*y);
            }
            outputColour+=c*golden*(glow*sun+.055*back)*(.24+.76*y);
            outputColour*=occlusion*(.951+.118*y+clear*rib);
        }else if(leaf==139){
            float x=abs(i.tex.x),y=i.tex.y;
            float aa=min(.34,length(fwidth(i.tex.xy)));
            float rib=1.-smoothstep(.025,.066+aa,x);
            float stripe=1.-smoothstep(.045,.124+aa,abs(y-.49+.31*x));
            outputColour*=.851+.21*y+(.3*stripe+.144*rib)*(1.-smoothstep(.035,.32,aa));
            outputColour+=float3(.017,.033,.006)*sun*y;
        }else if(leaf==141){
            outputColour=outputColour*.88+float3(.063,.034,.012)*i.tex.y;
        }else if(leaf==104||leaf==51||leaf==133||leaf==134){
            if(leaf==104&&i.tex.w== -1.)outputColour=flutedStem(i.tex.xy,outputColour);
            float v=saturate(i.tex.y);
            float root=smoothstep(-.014,.144,i.local.x);
            float edge=abs(i.tex.x);
            float stripe=1.-smoothstep(.014,.197,edge);
            float clarity=1.-smoothstep(.082,.39,length(fwidth(i.tex.xy)));
            float secondary=pow(.5+.5*cos(48.*v-8.21*edge),6.);
            float seam=.148*stripe+.082*secondary*(1.-edge);
            float facing=saturate(dot(-gladeView(p),L));
            float3 transmitted=c*float3(.672,.942,.493)*sun*(.17+.201*facing)*saturate(.56-.44*axis);
            outputColour=(outputColour+transmitted)*(.571+.429*root)*(.881+.119*v+seam*clarity);
        }else if(leaf==116){
            float3 viewer=gladeView(p);
            float rim=pow(1.-saturate(abs(dot(n,viewer))),2.);
            float glint=pow(saturate(dot(n,SafeNormalize(viewer+L))),72.);
            outputColour+=float3(.292,.353,.644)*(.313*rim+.73*glint*sun);
            outputColour+=float3(.027,.038,.069)*saturate(.5-.5*n.y);
        }else if(leaf==135){
            outputColour+=float3(.043,.019,.077)*saturate(i.tex.y);
        }else if(leaf==132){
            outputColour*=lerp(.831,1.09,saturate(i.tex.y));
        }
    }
    float3 painted=reachAir(outputColour*shadeFoot(p),p);
    if(leaf==130||leaf==131||leaf==58)
        painted+=lunarBloom(p,c,leaf==130?1.-smoothstep(.05,.67,i.tex.y):.73)*saturate(1.-distance(p,GetCameraPositionWS())*.021);
    return half4(painted,1.);
}
#endif