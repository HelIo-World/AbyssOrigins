#ifndef KAZURA_VINE
#define KAZURA_VINE
// The collar of each squid is deliberately rigid. Curl is distributed over
// the distal arms. Both geometry passes and shadows evaluate the same pose.
struct Hydrophyte {
    float3 p:POSITION;
    float3 normal:NORMAL;
    half4 swatch:COLOR;
    float4 paint:TEXCOORD0;
    float2 contact:TEXCOORD1;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
float4 _KazuraBrood; // population in both orbits, phase lag and speed
void swimmer(float rank,float time,out float2 pivot,out float2 ahead){
    bool outer=rank<4.5;
    float offset=outer?.62+1.249*rank:1.114+2.094*(rank-5.);
    float speed=outer?.193:-.261;
    float spin=offset+speed*time+.094*(sin(rank*.827+time*.781)-sin(rank*.827));
    float size=outer?3.482:1.826;
    float s,c;
    sincos(spin,s,c);
    pivot=float2(0.,8.42)+size*float2(s,.842*c);
    ahead=normalize(float2(c,-.842*s))*(outer?1.:-1.);
}
// The two strokes are combined in local space, keeping the span of each
// bone constant. Wings hinge first at the carpus, then at the shoulder.
float2 hinge(float2 q,float r){
    float s,c; sincos(r,s,c);
    return float2(q.x*c-q.y*s,q.x*s+q.y*c);
}
void beat(inout Hydrophyte a,int kind,float time){
    float id=length(TransformObjectToWorldDir(float3(1.,0.,0.),false));
    float phase=id*32.81;
    float side=a.p.x<0.?-1.:1.;
    if(kind==154){
        // A few measured beats alternate with longer periods of gliding.
        float muscle=sin(time*1.041+phase);
        float active=smoothstep(-.352,.732,muscle);
        float rate=time*12.43+phase;
        float reach=abs(a.p.x);
        float lift=.017+.086*sin(2.09*time+phase)+.669*active*sin(rate);
        float fold=.099+active*.451*sin(rate-1.483);
        float pull=smoothstep(.365,.597,reach)*fold*side;
        float bend=smoothstep(.048,.119,reach)*lift*side;
        float2 wrist=float2(side*.464,.152), clavicle=float2(side*.079,.063);
        a.p.xy=wrist+hinge(a.p.xy-wrist,pull);
        a.p.xy=clavicle+hinge(a.p.xy-clavicle,bend);
        a.normal.xy=hinge(a.normal.xy,pull+bend);
        a.p.z-=active*.086*smoothstep(.543,.966,reach)*(1.-cos(rate));
    }else if(kind==155){
        float wave=.063*sin(time*3.481+a.p.z*7.+phase);
        a.p.y+=wave*smoothstep(.293,.847,-a.p.z);
        a.p.x-=wave*.46*side*smoothstep(.372,.786,-a.p.z);
    }else if(kind==158||kind==159){
        float stroke=time*46.6+phase+(kind==158?.623:-.32);
        float lift=.386+.807*sin(stroke-.34*a.paint.y);
        float flex=side*lift*smoothstep(.0,.192,a.paint.y);
        float2 joint=float2(.003*side,.003);
        a.p.xy=hinge(a.p.xy-joint,flex)+joint;
        a.normal.xy=hinge(a.normal.xy,flex);
    }
}
void replant(inout Hydrophyte a){
    int kind=(int)round(a.paint.z);
    float time=_MossTime;
    float tag=a.paint.w;
    if(kind>=153){
        beat(a,kind,time);
        // Fade after posing. Moving the camera must not scramble the
        // individual's phase or change the angular speed of a wing beat.
        // Amber material 156 is shared. Compound eyes are at z=.035,
        // bird eyes and beaks at z>=.225, both in authored local metres.
        bool insect=kind>=157||(kind==156&&a.p.z<.119);
        float range=insect?14.:133.;
        float d=distance(GetCameraPositionWS(),TransformObjectToWorld(float3(0.,0.,0.)));
        float scale=1.-smoothstep(.794*range,range,d);
        if(insect)scale*=smoothstep(.26,1.31,d);
        a.p*=scale;
    }else if((kind>=148&&kind<=150)||kind==152){
        float2 base,old,pivot,forward;
        swimmer(round(tag),0.,base,old);
        bool seeded=_KazuraBrood.w>0.;
        float tail=round(tag);
        if(seeded&&(tail<4.5?tail>=_KazuraBrood.x:tail>=5.+_KazuraBrood.y)){
            // Collapse the entire tagged swimmer, including both wakes,
            // to one point. The unseeded reference mesh retains all eight.
            a.p=float3(0.,-.55,8.42);
            return;
        }
        float swimClock=seeded?(time*_KazuraBrood.w+_KazuraBrood.z):time;
        swimmer(tail,swimClock,pivot,forward);
        float2 right=float2(forward.y,-forward.x);
        float2 side=float2(old.y,-old.x);
        float2 rel=a.p.xz-base;
        float u=dot(side,rel),v=dot(old,rel);
        float pulse=sin(time*4.013+tag)-sin(tag);
        if(kind==149){
            float reach=smoothstep(.29,.67,-v);
            u+=reach*.047*(sin(time*4.58+9.*v+tag)-sin(9.*v+tag));
            a.p.y+=pulse*reach*.017;
        }else if(kind==152){
            u*=1.+.123*pulse;
        }else if(kind==150){
            u*=1.+.057*pulse*a.paint.y;
        }
        if(kind!=150)a.p.y+=.0081*pulse;
        a.p.xz=pivot+right*u+forward*v;
        a.normal.xz=right*dot(side,a.normal.xz)+forward*dot(old,a.normal.xz);
    }else if(kind==143||kind==144){
        float phase=dot(a.p.xz,float2(.719,.527));
        float gust=.573*sin(phase+time*.978)+.377*sin(phase*2.139-time*1.643);
        a.p.xz+=float2(.03,.019)*gust*saturate(a.paint.y)*(kind==144?.287:1.);
    }else if(kind==146){
        float d=a.paint.y;
        float sway=sin(time*1.62+d*.731)+.27*cos(time*2.31-d*1.638);
        a.p.xz+=float2(.071,.042)*sway*smoothstep(1.1,18.,d);
    }else if(kind==151){
        float t=time*.919+tag;
        a.p+=float3(.134*sin(t),.084*cos(1.247*t),.125*sin(1.461*t));
        a.p.y+=a.paint.y*.038*sin(21.7*t+tag);
    }
}
Screen vineVertex(Hydrophyte a){
    UNITY_SETUP_INSTANCE_ID(a);
    replant(a);
    Screen o;
    o.coord=TransformObjectToWorld(a.p);
    o.local=a.p;
    o.pos=meadowClip(o.coord);
    o.norm=TransformObjectToWorldNormal(a.normal);
    o.swatch=half4(SRGBToLinear(a.swatch.rgb),meshCoverage());
    o.tex=a.paint;
    o.ao=a.contact;
    return o;
}
#ifndef VINE_PROBE
DetailCaster catchLight(Hydrophyte a){
    UNITY_SETUP_INSTANCE_ID(a);
    replant(a);
    float3 p=TransformObjectToWorld(a.p);
    float3 N=TransformObjectToWorldNormal(a.normal);
    return castDetail(ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(p,N,_LightDirection))),meshCoverage());
}
#endif
float4 inkAt(float2 uv){return SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,uv);}
float3 wetward(Screen i,float3 v,float3 L,float shade,int kind){
    float time=_MossTime;
    float2 tex=i.tex.xy;
    float3 paint=i.swatch.rgb;
    if(kind==150)return paint*float3(.963,1.014,1.024)*(.914+.168*sin(time*3.41+22.*tex.y));
    if(kind==146){
        float4 streak=inkAt(float2(tex.x*.314,tex.y*.073-time*.399));
        float4 spray=inkAt(float2(tex.x*.738+.016*sin(.442*tex.y),tex.y*.203-time*.91));
        float white=smoothstep(.37,.793,.046+.47*streak.g+.23*streak.b+.31*spray.x);
        float band=1.-smoothstep(.173,.501,abs(tex.x-.5));
        float3 stream=lerp(.93*paint,float3(.681,.887,.814),white)*(1.-.16*band);
        return stream*(.713+.249*shade);
    }
    float2 uv=i.local.xz;
    float4 fold=inkAt(uv*.147+float2(-.014,.031)*time);
    float4 pulse=inkAt(.511*uv+float2(.058,-.074)*time+.113*fold.rg);
    float4 fleck=inkAt(1.33*uv-.049*pulse.xz);
    float2 delta=(fold.yz-.5)*.338+(pulse.zx-.5)*.26+(fleck.xy-.5)*.061;
    float3 N=normalize(float3(delta.x,1.,delta.y));
    float fresnel=pow(1.-saturate(dot(N,v)),3.);
    float skims=pow(saturate(dot(N,SafeNormalize(L+v))),92.);
    float edge=1.-smoothstep(.003,.039,abs(pulse.b*.38+fold.g*.531+fleck.y*.089-.463));
    float sun=smoothstep(.472,.714,.44*fold.a+.54*pulse.x);
    float3 base=paint*float3(.937,1.,.848)*(.622+.286*shade+.157*sun+.176*fold.x);
    base=lerp(base,float3(.358,.768,.592),.316*fresnel);
    // Jade green at the shallow lip, a darker bed around the two
    // orbits. Hold the brightest highlights for the moving animals.
    float basin=1.-smoothstep(3.31,5.64,length((uv-float2(0,8.42))*float2(1.,1.13)));
    base=lerp(base*float3(.801,.878,.931),base*float3(.336,.62,.777),basin);
    if(i.tex.w< -4.5){
        // A broken band of reflected bark right beneath the clutch, then
        // a shallower turquoise rim toward the viewer. No second camera.
        float2 drift=uv+delta*.319;
        float mouth=12.45-.088*drift.x*drift.x+.173*sin(drift.x*1.54);
        float shore=mouth-drift.y;
        float tangle=inkAt(float2(.231,.561)*drift+.176*fold.rg).g;
        float band=smoothstep(.18,1.78,shore+.339*delta.x);
        float glint=1.-smoothstep(.0,.068+fwidth(shore),abs(shore-.296+.149*tangle));
        float reflectionStrength=1.-smoothstep(.12,3.89,shore+1.22*delta.x+.672*fold.z);
        float3 bank=lerp(float3(.036,.087,.091),float3(.127,.254,.173),tangle);
        base=lerp(base,bank,(.601+.232*fresnel)*reflectionStrength);
        base*=.738+.19*band+.101*fleck.b;
        base+=float3(.116,.24,.181)*glint*smoothstep(.24,.58,fold.y);
        base+=float3(.021,.051,.037)*edge*(.62+.371*tangle)*band;
    }
    return base+float3(.022,.061,.057)*edge*(.38+.61*sun)+.275*skims;
}
half4 vinePaint(Screen i,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(i.swatch.a,i.pos.xy);
    float3 p=i.coord;
    waterLimit(p);
    int k=(int)round(i.tex.z);
    float3 N=SafeNormalize(i.norm);
    float3 V=gladeView(p);
    N*=dot(V,N)<0.?-1.:1.;
    Light lamp=GetMainLight(TransformWorldToShadowCoord(p));
    float s=saturate(lamp.shadowAttenuation);
    float3 L=lamp.direction;
    float3 H=SafeNormalize(V+L);
    float3 c=i.swatch.rgb;
    float3 q=i.local;
    float fresnel=pow(1.-saturate(dot(N,V)),2.);
    float d=dot(N,L);
    float diffuse=saturate(.51+.49*d);
    float sky=saturate(.492+.377*N.y+.129*d);
    float sun=s*(.48+.52*diffuse)*smoothstep(-.27,.271,d);
    float3 fill=lerp(float3(.31,.412,.592),float3(.552,.762,.87),sky);
    fill=lerp(fill,float3(1.198,1.154,1.044),sun);
    float occlusion=.452+.339*i.ao.x+.209*i.ao.y;
    if(k>=153){
        float3 glow=float3(.018,.033,.037)*fresnel;
        if(k>=158){
            float vein=.5+.5*cos(59.*i.tex.y+3.94*i.tex.x);
            float lip=smoothstep(.72,.934,abs(i.tex.x));
            c*=.943+.209*vein-.241*lip;
            c+=float3(.091,.163,.107)*fresnel;
        }
        if(k==154||k==155){
            float ink=smoothstep(.77,.978,abs(i.tex.y));
            c*=1.-.127*ink;
            glow+=float3(.059,.058,.037)*fresnel;
        }
        if(k==156)glow+=float3(.299,.253,.172)*pow(saturate(dot(N,H)),31.);
        float shadowMask=lerp(.674,.826,sky);
        c=c*lerp(fill,1.,.231)*lerp(shadowMask,1.,i.ao.y)+glow;
    }else if(k==145||k==146||k==150){
        c=wetward(i,V,L,s,k);
    }else if(k==148||k==149||k==152){
        // The mantle catches two broad bands of cool skylight. As it
        // turns, the brighter band tracks the upturned, wet silhouette.
        float gloss=saturate(dot(N,H));
        float facing=saturate(dot(N,V));
        float taper=saturate(1.-4.6*fwidth(facing));
        float top=smoothstep(-.19,.826,N.y+.127*d);
        float border=smoothstep(.42,.81,fresnel);
        float glint=smoothstep(.897,.949,N.y*.501+facing*.5+.048*d);
        float nacre=1.-smoothstep(.05,.143,abs(facing-.695+.042*d-.082*N.y));
        float ribbon=nacre*top*(.532+.468*taper);
        float blend=smoothstep(-.484,-.397,q.y);
        float afloat=1.-smoothstep(.001,.018,abs(q.y+.45));
        float3 cool=lerp(float3(.581,.632,.851),float3(.983,.997,.974),top);
        float stria=.5+.5*cos(11.7*i.tex.y+6.283185*i.tex.x);
        float comb=lerp(.90,1.,stria)*(.71+.25*top);
        c*=cool*comb*float3(.75,.776,.905);
        c+=float3(.089,.096,.108)*glint+float3(.134,.121,.096)*ribbon;
        c+=.081*smoothstep(.812,.962,gloss)*(.52+.48*s);
        if(k==152)c*=lerp(.55,.973,smoothstep(.224,.597,i.tex.y));
        c*=1.-border*.493*max(.4,taper);
        c=lerp(float3(.087,.232,.241),c,blend);
        c+=float3(.062,.111,.099)*afloat;
    }else if(k==144||k==151){
        float pulse=.94+.06*sin(_MossTime*1.623+q.x*1.8+q.y*1.36);
        c*=pulse*(k==144?1.633:1.19);
    }else{
        float3 obj=q*.184;
        float2 uv=float2(obj.x+.638*obj.z,obj.y-.79*obj.z+.197*obj.x);
        float4 broad=inkAt(.861*uv);
        float4 fine=inkAt(4.68*uv+.113*broad.xy);
        float3 moss=float3(.266,.387,.13);
        float brush=.445*broad.a+.236*broad.g+.319*fine.r;
        float stain=.629+.553*brush+.09*fine.b;
        c*=stain;
        float3 extra=0.;
        if(k==140||k==141||k==142){
            float2 fibre=float2(.787*q.x+.692*q.z,.133*q.y+.082*q.x);
            fibre+=.24*broad.ab+.063*fine.rg;
            float4 ridges=inkAt(.863*fibre+.153*broad.rb);
            float4 bark=inkAt(2.428*fibre+.076*fine.xz);
            float crest=.442*ridges.b+.39*bark.g+.168*bark.x;
            float ridged=smoothstep(.367,.637,crest);
            if(k==142){
                float changes=smoothstep(.18,.741,.425*broad.g+.376*fine.b+.199*ridges.a);
                c*=.731+.463*changes+.117*bark.r;
                c=lerp(c,c*moss*4.,.271*broad.b);
            }else if(k==141){
                float edge=smoothstep(.463,.62,i.tex.y);
                c*=.716+.312*ridged+.211*edge;
                extra+=float3(.073,.094,.082)*pow(saturate(dot(N,H)),33.)*(.251+.67*s);
                extra+=float3(.036,.056,.043)*fresnel*edge;
            }else{
                float trace=smoothstep(.466,.692,.64*broad.b+.229*ridges.r+.131*fine.a+.163*N.y);
                float scar=1.-smoothstep(.011,.071,abs(crest-.491));
                c*=.674+.585*ridged+.182*fine.a-.188*scar;
                c=lerp(c,c*float3(.702,1.272,.421),trace);
                extra+=float3(.041,.075,.076)*(fresnel*.286+.72*pow(saturate(dot(N,H)),27.))*s*(.73+.497*crest);
                if(i.tex.w< -4.5 && i.tex.w> -5.5){
                    // Wet growth rings running along the torn bank. The
                    // diffuse occlusion and the glint follow the same fibres.
                    float2 grain=i.tex.xy*float2(1.071,6.719);
                    grain.y+=.201*broad.g+.112*fine.a+.126*sin(13.*i.tex.x);
                    float4 mark=inkAt(grain);
                    float4 chip=inkAt(grain*float2(2.3,4.7)+.12*mark.xz);
                    float cut=smoothstep(.43,.753,.712*mark.g+.288*chip.a);
                    float engraved=1.-smoothstep(.009,.097,abs(mark.b+.211*chip.r-.539));
                    float aa=1.-smoothstep(.091,.56,length(fwidth(grain)));
                    float wet=1.-smoothstep(-.273,.456,q.y+.18*(broad.r-.5));
                    float mossLine=smoothstep(.71,1.026,i.tex.y+.213*(mark.r-.5));
                    c=lerp(c,float3(.101,.146,.053),mossLine*.792);
                    c*=.766+.441*cut+aa*(.234*chip.y-.179*engraved)-wet*.141;
                    extra+=float3(.038,.083,.093)*wet*(.18+.39*mark.r+.42*fresnel);
                    extra+=float3(.027,.026,.024)*aa*cut*engraved;
                }
            }
        }else if(k==147){
            float rim=saturate(i.tex.y);
            float rib=smoothstep(.211,.967,abs(i.tex.x));
            float keratin=smoothstep(.41,.927,rim);
            c*=.731+.261*rim+.341*rib;
            extra+=float3(.066,.027,.019)*keratin*rim;
            extra*=.663+.337*s;
            extra+=float3(.077,.046,.037)*fresnel;
            extra+=float3(.199,.194,.192)*pow(saturate(dot(N,H)),37.);
        }else if(k==143){
            float centre=1.-smoothstep(.022,.133,abs(i.tex.x));
            float vein=.5+.5*cos(i.tex.y*47.-abs(i.tex.x)*9.);
            float sharp=1.-smoothstep(.134,.42,length(fwidth(i.tex.xy)));
            c*=.955+.161*sharp*(.759*vein+centre);
            extra+=c*(.18*fresnel+.149*(1.-diffuse));
        }
        c=c*fill*occlusion+extra;
    }
    return half4(reachAir(c*shadeFoot(p),p),1.);
}
#endif