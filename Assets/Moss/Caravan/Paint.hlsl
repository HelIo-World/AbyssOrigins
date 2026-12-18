#ifndef CARAVAN_PAINT
#define CARAVAN_PAINT
// Set only in the editor's A/B capture. Regular scenes keep the shared control.
float _CaravanReferenceLighting;
float cLightWeight(){return _LayerMix.y*(1.-saturate(_CaravanReferenceLighting));}
TEXTURE2D(_Companions); SAMPLER(sampler_Companions);
// Local coordinates are attached to the rest head, never to the camera.
// Independent half-atlases. Mirror only the two cheek guides, never the bangs.
float4 cAtlas(float2 p,bool g){
    float2 f=clamp(.5+p/256.,.026,.974);
    f.x=.5*(f.x+(g?1.:0.));
    return SAMPLE_TEXTURE2D(_Companions,sampler_Companions,f);
}
float2 cHeadPoint(Screen i,bool g){
    return float2(i.local.x*1000.,(g?846.:862.)-i.local.y*1000.);
}
float cCanopy(float2 p,float3 d,bool g){
    float2 toward=float2(d.x,-max(.14,d.y));
    float2 a=cAtlas(p+toward*(g?8.9:9.8),g).ba;
    float e=(cAtlas(p+toward*float2(13.,g?18.:24.),g).a-.5)*48.;
    float cast=smoothstep(-3.3,1.6,(a.x-.5)*48.);
    float cap=smoothstep(-12.,5.,e);
    float root=smoothstep(-16.,1.,(a.y-.5)*48.);
    return max(cast*.72,cap*.79)+.18*root;
}
float3 cPortrait(float3 b,Screen i,float3 N,float3 d,float3 L,bool g,float shadow){
    float2 p=cHeadPoint(i,g);
    float2 sampleAt=float2(d.x<0.?-p.x:p.x,p.y);
    float2 turn=(cAtlas(sampleAt,g).rg-.5)*224.;
    float az=(atan2(abs(d.x)+1.e-5,-d.z)-.91)*1.57;
    float f=lerp(turn.x,turn.y,saturate(az))+clamp(-az,0.,1.5)*54.-max(az-1.,0.)*60.;
    float w=3.25+min(5.,.6*fwidth(f));
    float band=.65*smoothstep(-w,w,f)+.35*smoothstep(-25.,25.,f);
    float direct=lerp(.65,band,smoothstep(.07,.47,length(d.xz)));
    float front=smoothstep(.018,.08,-i.local.z);
    float curve=lerp(smoothstep(-.42,.12,dot(N,L)),direct,front);
    float shade=cCanopy(p,d,g)*front;
    // Keep the lower eyelids luminous under an overhanging cap. Directional
    // separation comes from the cast silhouette and a soft cheek turn.
    float3 bounce=lerp(g?float3(.773,.709,.721):float3(.784,.731,.759),
                       float3(1.034,1.008,.987),curve);
    float3 result=b*bounce;
    result*=1.-(g?float3(.233,.286,.269):float3(.205,.286,.31))*shade*(.77+.23*shadow);
    float jaw=smoothstep(47.,83.,p.y)*front;
    return result*(1.-float3(.035,.061,.066)*jaw*(1.-smoothstep(-.65,-.16,N.y)));
}
// Brush coordinates on the eyes are millimetres measured from the eye line.
// The eyelids and the painted focus move independently.
float cSoft(float r,float value,float blur){
    return 1.-smoothstep(r-blur,r+blur,value);
}
float cDisc(float2 p,float2 c,float2 r,float px) {
    float x=length((p-c)/r);
    return cSoft(1.,x,min(.74,px/min(r.x,r.y)));
}
// Corneal coordinates are in the local, unscaled head plane in millimetres.
// The upper lid and lash occlude the iris. A blink never squashes the pupil.
float3 cEye(Screen i,float3 L,float3 V,bool g){
    float2 m=i.tex.xy;
    float side=m.x<0?-1.:1.;
    float2 gaze=clamp(_Features.zw,-1.,1.);
    float2 v=restDirection(V).xy;
    float2 p=m-float2(side*(g?42.24:43.32),g?-.59:-.61);
    p-=gaze*(g?float2(5.38,4.03):float2(4.98,3.74));
    float2 q=p/(g?float2(11.89,17.24):float2(12.14,16.93));
    float px=clamp(.5*(length(ddx(q))+length(ddy(q))),.012,.49);
    // Rounded crown and a slightly fuller lower return. Narrow the
    // amber iris near the top, preserve a vertical axis in both eyes.
    q.x*=1.-(g?.072:.024)*q.y;
    float d=length(q);
    float x=(abs(m.x)-45.3)/18.67;
    float lid=m.y+21.4-14.25*x*x-2.23*x-28.3*_Features.x;
    float top=1.-smoothstep(-.8,8.5,lid);
    float3 white=lerp(float3(.964,.94,.917),float3(.534,.496,.576),top*.87);
    white*=1.-.082*smoothstep(.64,1.07,abs(x));

    // Riko's dark evergreen upper iris fills the opening. Reg's ochre
    // upper shadow leads into two distinct rings of yellow and pale gold.
    float3 ink=g?float3(.045,.019,.015):float3(.011,.017,.025);
    float3 pool=g?float3(.082,.051,.014):float3(.009,.026,.026);
    float3 mid=g?float3(.388,.216,.018):float3(.025,.128,.076);
    float3 leaf=g?float3(.919,.609,.064):float3(.085,.322,.139);
    float3 light=g?float3(1.013,.861,.355):float3(.298,.609,.257);
    float y=q.y+.203*q.x*q.x;
    float3 bed=lerp(pool,mid,smoothstep(g?-.5:-.65,g?.196:.34,y));
    bed=lerp(bed,leaf,smoothstep(g?-.095:.01,g?.494:.764,y));
    float bowl=length(float2(q.x*.881,q.y+.185));
    float glow=smoothstep(.548,.744,bowl)*(1.-smoothstep(.848,1.078,bowl))*smoothstep(.03,.585,y);
    bed=lerp(bed,light,(g?.728:.565)*glow);
    float core=length(float2(q.x*1.08,q.y+.132));
    bed=lerp(bed,pool,(1.-smoothstep(.515,.641,core))*(g?.28:.38));
    float ray=atan2(q.y+.154,abs(q.x)+.001);
    float spokes=saturate(.5+.265*cos(ray*24.+d*4.)+.19*sin(ray*41.-d*5.));
    bed+=light*(spokes-.32)*smoothstep(.52,.72,d)*.118*(1.-smoothstep(.052,.15,px))*smoothstep(-.21,.32,y);
    float3 border=lerp(ink,g?float3(.143,.072,.023):float3(.025,.054,.031),smoothstep(-.36,.89,y));
    float3 iris=lerp(border,bed,cSoft(g?.871:.879,d,.863*px));
    // Narrow the vertical pupil towards the lower end. Leave a sliver of
    // middle colour at its sides instead of merging it into the top shadow.
    float2 u=q-float2(0.,g?-.04:-.072);
    u.x*=g?1.+.399*smoothstep(-.19,.438,u.y):1.+.076*u.y;
    u/=g?float2(.191,.481):float2(.421,.466);
    float deep=length(u);
    float3 pupil=g?float3(.023,.009,.008):float3(.006,.014,.018);
    pupil+=smoothstep(-.58,.89,u.y)*(g?float3(.039,.016,.004):float3(.009,.036,.028));
    float aa=clamp(fwidth(deep)*.5,.01,.81);
    iris=lerp(iris,pupil,cSoft(1.,deep,aa));
    float2 arch=float2(q.x,q.y+.681-.15*q.x*q.x);
    iris+=(g?float3(.089,.076,.101):float3(.05,.087,.134))*cSoft(.221,abs(arch.y),px+.062)*.23;
    iris*=1.-.21*top;
    // Small white break along the rim for Reg, set into the pupil for Riko.
    float3 rayDir=restDirection(SafeNormalize(V+L));
    float2 glossPos=rayDir.xy*float2(.109,-.089)*cLightWeight();
    float2 k=q-(v*.109-gaze*float2(.071,.046))-glossPos;
    float2 shine=g?float2(-.853,-.314):float2(-.60,-.414);
    float a=cDisc(k,shine,g?float2(.213,.154):float2(.202,.212),px);
    float b=cDisc(k,g?float2(.178,.014):float2(.158,-.025),g?float2(.094,.073):float2(.083,.068),px);
    float c=cDisc(k,g?float2(-.428,.557):float2(.425,.519),float2(.083,.045),px);
    float coverage=cSoft(1.,d,px);
    float3 eye=lerp(white,iris,coverage);
    eye+=coverage*exp(-dot(k-shine,k-shine)*9.82)*float3(.042,.046,.056);
    float3 sun=restDirection(L);
    float dim=cCanopy(cHeadPoint(i,g),sun,g);
    float crescent=cSoft(.123,abs(d-.746),px+.035)*smoothstep(.28,.69,y);
    float upperLight=saturate(.55-.45*sun.z);
    float3 accent=light*(.034+.085*upperLight)*crescent;
    accent+=float3(.014,.023,.041)*exp2(-12.*dot(k-shine,k-shine));
    float3 litEye=eye*(1.-(dim+.22*top)*float3(.193,.20,.17))+accent*coverage;
    eye=lerp(eye,litEye,cLightWeight());
    eye=lerp(eye,float3(1.08,1.064,1.029),max(a,max(b*.682,c*.406))*smoothstep(-.36,2.65,lid));
    return eye;
}
float3 cFace(Screen i,float3 N,float3 L,float shadow,bool g){
    float3 b=saturate(i.swatch.rgb);
    float3 d=restDirection(L);
    float3 p=i.local*float3(1000.,-1000.,-1000.);
    p.y+=g?848.:864.;
    float side=abs(p.x)/96.;
    float bright=dot(N,L);
    float shadowBand=smoothstep(-.401,.21,bright+.26*(1.-smoothstep(.32,.96,side)));
    float veil=lerp(.871,.632,smoothstep(.15,.98,side));
    float sky=lerp(veil,1.,shadow);
    float direct=lerp(.47,1.,shadowBand)*sky;
    float under=1.-smoothstep(-.3,.34,N.y+.434);
    float3 darkest=g?float3(.666,.515,.497):float3(.699,.557,.551);
    float3 tint=lerp(darkest,float3(1.028,1.018,1.016),direct);
    float3 tone=lerp(float3(.853,.771,.738),1.,smoothstep(-17.,72.,p.z));
    // The red ceramic inlays are now fitted to the actual cheek surfaces.
    float3 color=b*lerp(1.,tint,.884)*tone;
    float roll=smoothstep(.21,.98,side)*smoothstep(.085,.91,-.84*bright+.53);
    color*=1.-float3(.056,.076,.08)*roll;
    // Hold the small curved nose in profile and keep the front plane soft.
    float2 dp=p.xy-float2(0,g?28.:25.5);
    float nose=exp(-dot(dp/9.,dp/9.))*smoothstep(93.,102.,p.z);
    color=lerp(color,b*lerp(1.,tone,.7),nose*.58);
    // Keep just enough directional shading to read the cheekbone in an
    // almost frontal key. Roll into the submental plane behind the chin.
    float facing=dot(N,L);
    float edgeTurn=smoothstep(.44,.92,side);
    float slope=1.-smoothstep(-.32,.93,facing);
    float low=1.-smoothstep(-.77,-.19,N.y);
    float fill=smoothstep(14.,84.,p.z);
    color*=1.-float3(.054,.079,.089)*(slope*.84+low*.63)*(1.-.87*nose)*fill;
    color*=1.-float3(.052,.084,.094)*edgeTurn*(1.-smoothstep(.028,.513,facing));
    // Small changes in orientation at the jaw should survive a warm key.
    float chin=smoothstep(48.,74.,p.y)*smoothstep(42.,75.,p.z);
    color*=1.-chin*(1.-smoothstep(-.827,-.39,N.y))*float3(.046,.071,.089);
    float brow=smoothstep(49.,83.,p.z)*(1.-smoothstep(-41.,-16.,p.y));
    color*=1.-brow*(1.-.39*shadow)*float3(.068,.14,.174);
    float2 ao=1.-saturate(i.ao);
    float contact=.171*ao.x+.084*ao.y;
    color*=1.-float3(.704,.982,1.04)*contact;
    color*=1.-under*float3(.071,.098,.105)*(1.-.74*nose);
    color+=float3(.039,.041,.039)*saturate(.69+.31*bright)*smoothstep(.57,.986,side);
    return lerp(color,cPortrait(color,i,N,d,L,g,shadow),cLightWeight());
}
// A tapered mark in the lock's own root-to-tip coordinate system. Its width
// vanishes at both ends. At a distance prefer the large planes of the cut.
float cNib(float x,float t,float centre,float extent,float width,float aa) {
    float y=(t-centre)/extent;
    float cover=saturate(1.-y*y);
    return cSoft(width*cover,abs(x),aa)*saturate(cover*4.)*saturate(width*1.68/aa);
}
float3 cHair(Screen i,float3 N,float3 L,float3 V,float shadow,bool g){
    float2 family=floor((i.tex.xy+.1)*.5);
    float2 uv=saturate(i.tex.xy-2.*family);
    float u=uv.x, t=uv.y;
    float seed=family.x;
    float variation=frac(seed*.61803+.21);
    float shift=frac(seed*.38202+.87);
    float coarse=step(.5,family.y);
    float tuft=step(3.5,family.y);
    float fall=1.-step(.4,min(abs(family.y-2.),abs(family.y-5.)));
    float aa=max(.008,.56*fwidth(i.tex.x));
    float weight=(1.-smoothstep(.055,.169,aa))*coarse;
    float3 b=i.swatch.rgb;
    float nv=saturate(dot(N,V));
    float nl=dot(N,L);
    float3 H=SafeNormalize(L+V);
    float3 k=restDirection(H);
    float lit=(.32+.68*shadow)*(.739*smoothstep(-.236,.32,nl)+.261*saturate(nl+.3));
    float3 ramp=lerp(g?float3(.616,.575,.639):float3(.65,.563,.475),
                    g?float3(1.055,1.051,1.02):float3(1.09,1.107,1.055),lit);
    // A dark seam and a reflected edge follow the turn of each section.
    float v=t-.64;
    float flow=u+(.115+.09*variation)*v+(.07-.19*shift)*(v*v*2.)-.024*(variation-.5);
    float m=flow-(.164+.219*variation);
    float n=flow-(.79-.158*shift)+.148*v*v;
    float crease=cNib(m,t,.634+.19*shift,.435,.017,aa)+.66*cNib(n+.031,t,.785-.26*fall,.29,.012,aa);
    float rim=cNib(m-.048,t,.75-.16*fall,.32,.016,aa)+.84*cNib(n-.04,t,.678-.166*fall,.51,.028,aa);
    float plane=smoothstep(.23,.52,flow)*cSoft(.23,abs(n+.072),.078);
    float root=lerp(.836,1.036,smoothstep(.13,.71-.34*fall,t));
    float3 col=b*ramp*lerp(1.,root+(.052*variation-.034)+.055*plane,coarse);
    col*=g?float3(1.01,1.02,1.04):float3(.969,1.107,1.068);
    col*=1.+weight*(.18*rim-.264*crease);
    // Lobes break at the parting. Short, offset light strokes, independent
    // of screen direction, remain stable when the hair follows the head.
    float at=lerp(lerp(.846,.575,tuft),.41,fall);
    float y=i.local.y-(g?.880:.911)+.009*k.y+(.089-.186*shift)*i.local.x;
    float delta=(variation-.46)*.093+.067*(k.x-.16);
    float c=lerp(.67,.32,shift);
    float wide=cNib(flow-c,t,at+delta,.084+.075*tuft+.137*fall,.078+.038*shift,aa);
    float fine=cNib(flow-c-.152,t,at+delta-.031,.049+.074*tuft+.064*fall,.027,aa);
    float brush=cNib(flow-c+.213,t,at+delta+.04,.074+.027*fall,.019,aa);
    float spot=smoothstep(.09,.82,.29*nl+.71*nv);
    float plume=(wide+.82*fine+.5*brush)*weight*spot;
    float beam=exp(-pow(abs(y*(g?59.:47.)),2.))*spot;
    float edge=pow(1.-nv,3.35)*smoothstep(-.32,.675,nl);
    float gloss=pow(saturate(dot(H,N)),13.);
    float3 tint=g?float3(.163,.116,.094):float3(.317,.322,.258);
    col+=tint*(.258*edge+.28*gloss+.231*beam*(1.-fall)+(.502+.253*beam)*plume)*(.607+.393*shadow);
    float2 lockPoint=cHeadPoint(i,g);
    float brim=(cAtlas(lockPoint+float2(8.*k.x,-16.*max(k.y,.2)),g).a-.5)*48.;
    float shelter=smoothstep(-18.,6.,brim)*smoothstep(.035,.093,-i.local.z);
    col*=1.-cLightWeight()*float3(.199,.241,.24)*shelter;
    return col*(1.-.215*(1.-saturate(i.ao.x))-.119*(1.-saturate(i.ao.y)));
}
float3 paintCaravan(Screen i,int part,float3 N,float3 V,Light lamp,float3 lit){
    float3 painted=lit;
    if(part==40||part==41)painted=cFace(i,N,lamp.direction,lamp.shadowAttenuation,part==41);
    else if(part==42||part==43)painted=cEye(i,lamp.direction,V,part==43);
    else if(part>=51&&part<=54){
        float3 base=i.swatch.rgb;
        float3 L=lamp.direction;
        float back=saturate(dot(N,L));
        float nv=saturate(dot(N,V));
        float edge=pow(1.-nv,3.);
        float shine=saturate(dot(N,SafeNormalize(V+L)));
        float day=.39+.61*lamp.shadowAttenuation;
        float face=.3+.7*smoothstep(-.32,.35,dot(N,L));
        float a=1.-saturate(i.ao.x),b=1.-saturate(i.ao.y);
        float3 dyed=base*lerp(float3(.54,.496,.54),float3(1.045,1.011,.98),day*face);
        dyed*=1.-.244*a-.163*b;
        if(part==51){
            // A lit jaw and the neck should belong to a single surface.
            // Avoid projecting the mantle's woven pattern onto bare skin.
            float3 skin=base*lerp(float3(.805,.693,.672),float3(1.015,1.004,.986),day*face);
            skin*=1.-float3(.51,.74,.88)*(.196*a+.116*b);
            painted=skin+edge*float3(.039,.025,.016)*back;
        }
        else if(part==52){
            // Satin boot guards and enamel are polished but not glittered.
            float3 light=float3(.968,.9,.795)*(.092*pow(shine,13.)+.052*pow(shine,41.));
            light+=float3(.034,.041,.052)*edge*(.31+.69*back);
            painted=dyed+light*day*(1.-.77*a);
        }
        else{
            float3 q=i.local;
            float2 uv=(q.xy+q.z*float2(.52,.43))*3.7;
            float fade=1.-smoothstep(.0011,.0049,max(length(ddx(q)),length(ddy(q))));
            float4 grain=spindle(uv);
            float detail=part==53?(grain.g-.49)*.119+(grain.r-.5)*.051:(grain.x-.49)*.093;
            dyed*=1.+detail*fade;
            float accent=part==53?.026:.051;
            float stroke=(.26*edge+.73*pow(shine,12.))*(.32+.68*back);
            painted=dyed+float3(1.,.9,.79)*accent*stroke*day*(1.-a*.67);
        }
    }
    // Silver finger caps, cabochon and mantle get independent responses.
    else if(part==58){
        float dir=.33+.67*smoothstep(-.37,.316,dot(N,lamp.direction));
        float sky=.64+.36*lamp.shadowAttenuation;
        float3 tint=lerp(float3(.792,.615,.564),float3(1.02,.996,.964),dir*sky);
        float occlusion=(.13*(1.-i.ao.x)+.085*(1.-i.ao.y));
        painted=i.swatch.rgb*float3(1.012,.934,.904)*tint*(1.-occlusion*float3(.63,.75,1.));
    }
    else if(part==55){
        float3 b=i.swatch.rgb;
        float3 L=lamp.direction;
        float nl=dot(N,L);
        float hv=saturate(dot(N,SafeNormalize(L+V)));
        float exposure=.47+.53*lamp.shadowAttenuation;
        float3 shaded=b*lerp(float3(.538,.563,.627),float3(1.013,1.005,.981),
                            smoothstep(-.22,.191,nl)*exposure);
        float rim=pow(1.-saturate(dot(N,V)),2.47);
        float bar=smoothstep(.867,.958,hv)*.141+smoothstep(.972,.996,hv)*.176;
        float3 shine=lerp(float3(.58,.71,.95),float3(1.,.934,.848),saturate(.54+N.y*.91));
        shaded+=shine*(bar+.167*rim*saturate(.37+nl))*exposure;
        painted=shaded*(.716+.201*i.ao.x+.083*i.ao.y);
    }
    else if(part==56){
        float facing=saturate(dot(N,V));
        float glint=pow(saturate(dot(N,SafeNormalize(V+lamp.direction))),34.);
        float3 c=i.swatch.rgb*float3(.83,.82,1.12)*(.893+.102*N.y);
        c+=float3(.19,.22,.36)*pow(1.-facing,2.1)+float3(.412,.444,.598)*glint;
        painted=c;
    }
    else if(part==57){
        float3 L=lamp.direction;float nl=dot(N,L);
        float direct=smoothstep(-.234,.182,nl)*(.436+.564*lamp.shadowAttenuation);
        float3 value=i.swatch.rgb;
        float velvet=pow(1.-saturate(dot(N,V)),3.64)*smoothstep(-.18,.61,nl);
        float2 uv=(i.local.xy+i.local.z*float2(.722,.484))*4.43;
        float3 yarn=spindle(uv).rgb;
        float fade=1.-smoothstep(.00075,.005,max(length(ddx(i.local)),length(ddy(i.local))));
        float stain=.103*(yarn.g-.5)+.051*(yarn.r-.47);
        float3 glaze=lerp(float3(.578,.458,.496),float3(1.049,1.027,1.),direct);
        float bend=.926+.074*saturate(.49+nl);
        float3 dye=value*glaze*bend*(1.+fade*stain);
        painted=(dye+float3(.089,.035,.024)*velvet)*(.71+.184*i.ao.x+.106*i.ao.y);
    }
    else if(part==48){
        float3 b=i.swatch.rgb;float3 L=lamp.direction;
        float nl=dot(N,L);float nv=saturate(dot(N,V));
        float hi=saturate(dot(N,SafeNormalize(V+L)));
        float exposure=.43+.57*lamp.shadowAttenuation;
        float3 steel=b*lerp(float3(.532,.517,.613),float3(1.029,1.003,.989),exposure*smoothstep(-.16,.167,nl));
        float gleam=.39*pow(hi,10.)+.46*pow(hi,51.)+.32*smoothstep(.975,.998,hi);
        float metalRim=pow(1.-nv,2.65)*smoothstep(-.35,.58,nl);
        steel+=float3(.202,.223,.275)*(.372*metalRim+.479*gleam)*exposure;
        // A short, broad secondary glint along the polished band.
        float3 reflected=reflect(-V,N);
        float poleProjection=dot(reflected,float3(.314,.919,-.223));
        float fw=max(.026,fwidth(poleProjection));
        float lengthMask=smoothstep(-.2,.85,reflected.x);
        float longBar=cSoft(.123,abs(poleProjection-.236),fw+.131);
        float spec=smoothstep(.18,.68,nv)*exposure*smoothstep(-.339,.564,nl);
        steel+=spec*(1.-smoothstep(.09,.34,fw))*longBar*float3(.034,.037,.051)*lengthMask;
        painted=steel*(.769+.167*i.ao.x+.064*i.ao.y);
    }
    else if(part==49){
        float2 p=i.tex.xy;
        float2 v=restDirection(V).xy;
        float2 q=p-.107*v;
        float d=length(p);
        float3 b=lerp(float3(.067,.023,.098),float3(.469,.163,.458),smoothstep(-.53,.674,q.y));
        float3 light=lerp(float3(.501,.629,1.011),float3(1.,.633,.596),smoothstep(-.6,.56,q.x));
        float a=length(q-float2(.102,.231));
        float3 dark=lerp(float3(.026,.016,.048),float3(.143,.062,.121),smoothstep(.14,.92,q.y));
        b=lerp(b,dark,1.-smoothstep(.705,.751,a));
        b+=light*(.14+.93*smoothstep(.02,.952,p.y))*smoothstep(.54,.979,d);
        b+=float3(.11,.104,.167)*smoothstep(.709,1.,-p.y);
        float px=clamp(fwidth(p.y),.008,.175);
        float2 H=q+float2(.311,.476);
        H=mul(float2x2(.864,-.502,.502,.864),H);
        float glint=cDisc(H,0,float2(.274,.212),px);
        b=lerp(b,float3(1.34,1.295,1.343),glint*.91);
        b+=float3(1.08,.976,1.074)*cDisc(q,float2(-.204,-.135),float2(.097,.084),px);
        painted=b;
    }
    else if(part==47){
        float2 p=i.tex.xy;
        float r=length(p);
        float3 core=lerp(float3(.016,.019,.027),float3(.053,.135,.153),smoothstep(.13,.91,p.y));
        float glow=smoothstep(.56,.88,r)*(.84+.46*p.y);
        float3 view=restDirection(V);
        float px=clamp(fwidth(p.y),.022,.167);
        float3 glass=core+glow*float3(.119,.246,.287);
        float2 q=p-float2(.143,.118)*view.xy;
        glass=lerp(glass,float3(1.,1.1,1.15),cDisc(q,float2(-.391,-.39),float2(.226,.15),px)*.91);
        glass+=cDisc(q,float2(.31,.433),float2(.051,.051),px)*.561;
        painted=glass;
    }
    else if(part==45||part==46)painted=cHair(i,N,lamp.direction,V,lamp.shadowAttenuation,part==46);
    return painted;
}
#endif
