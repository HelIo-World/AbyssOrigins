#ifndef FOURTH_BRACT
#define FOURTH_BRACT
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
    float spin=s.pose.z*6.283185;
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
    float h=a.xyz.y;
    float3 n=u*a.normal.x+up*a.normal.y+v*a.normal.z;
    float2 breadth=a.xyz.xz;
    if(kind==1){
        float d=distance(p,eye);
        // One survivor in four, sixteen and sixty-four respectively. Retain
        // the oblique white mass of the tops at grazing view; do not make
        // the stalks longer as the camera recedes.
        float factor=.74*smoothstep(10.5,13.,d)+1.23*smoothstep(18.,23.,d)
            +2.15*smoothstep(33.,42.,d);
        breadth*=1.+factor*lerp(.276,1.,smoothstep(.16,.246,h));
    }
    if(kind==0)breadth*=1.+.327*smoothstep(9.4,12.,distance(p,eye));
    float3 local=u*breadth.x+up*h+v*breadth.y;
    float bend=smoothstep(.002,kind==6?.96:.234,h);
    if(kind!=8){
        float gust=_Breeze*windField(phase,clock,spin);
        float spring=kind==7?.097:kind==6?.58:kind==1?1.04:1.24;
        local+=max(0.,h)*(.28+.72*bend)*gust*spring*float3(.974,-.092,.511);
        n-=gust*bend*spring*float3(.431,0.,.283);
        // Every blade keeps its base. Open a narrow corridor for the shoes.
        if(_TravelerFoot.w>.5){
            float3 delta=p-_TravelerFoot.xyz;
            float2 r=delta.xz;
            float pressure=(1.-smoothstep(.022,.196,dot(r,r)))*(1.-smoothstep(.097,.322,abs(delta.y)));
            float push=pressure*saturate(h*11.);
            float height=max(0.,local.y);
            local.xz+=r*rsqrt(.007+dot(r,r))*height*push*.87;
            local.y-=height*push*.72;
        }
    }
    int leaf=(int)round(a.tex.z);
    float site=floor(s.pose.w),tint=frac(s.pose.w);
    float3 colour=SRGBToLinear(a.swatch.rgb);
    if(leaf==51||leaf==104||leaf==133||leaf==134){
        if(site==5.||site==6.||site>=9.)colour=lerp(colour,colour.gbr,.231);
        if(site==9.)colour=lerp(colour,float3(.106,.177,.194),.71);
        if(site==7.)colour.b+=.236*colour.g;
        colour*=strain(site,tint);
    }else colour*=lerp(.887,1.052,tint);
    Screen o;
    o.coord=p+local*s.root.w;
    o.pos=meadowClip(o.coord);
    o.norm=n;
    o.swatch=half4(colour,1.);
    o.tex=a.tex;
    o.ao=a.ao;
    o.local=float3(h,tint,site);
    return o;
}
half4 undergrowth(Screen i):SV_Target{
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
            float grain=.927+.073*cos(7.63*uv.x-.731*uv.y);
            float ridge=pow(saturate(1.-k),7.)*smoothstep(.024,.381,uv.y)*(1.-smoothstep(.596,.98,uv.y));
            float lavender=smoothstep(.674,.987,k);
            float veins=pow(.5+.5*cos(14.3*k-4.1*uv.y),8.);
            float throat=1.-smoothstep(.127,.56,uv.y);
            outputColour*=1.-sharp*(.522*(1.-grain)+float3(.106,.155,.069)*ridge+.064*lavender
                +float3(.062,.083,.038)*veins*throat);
            outputColour*=1.-float3(.033,.052,.021)*throat;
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
        if(leaf==104||leaf==51||leaf==133||leaf==134){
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
    return half4(reachAir(outputColour*shadeFoot(p),p),1.);
}
#endif