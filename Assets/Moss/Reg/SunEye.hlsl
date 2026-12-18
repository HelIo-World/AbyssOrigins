#ifndef MOSS_REG_SURFACE
#define MOSS_REG_SURFACE
// Reg. UV0 is iris-space for the lids and disc-space for the relic.
// The three authored colours of the iris move with gaze, not with the light.
float3 regIris(float2 q, float2 lid) {
    float2 d = q * float2(1.0 + .021*q.y, 1.);
    float r = length(d);
    float tarsus = lid.y-.037*sin(lid.x*3.14159);
    float3 white = lerp(float3(161,150,164),float3(249,246,238),
                         smoothstep(.035,.274,tarsus));
    white-=float3(11.,10.,7.)*smoothstep(.713,1.,abs(lid.x-.5)*2.);
    white-=float3(7.,9.,9.)*(1.-smoothstep(.008,.056,1.-lid.y));
    float3 rim = lerp(float3(49,34,37),float3(79,58,40),smoothstep(-.25,.94,q.y));
    float3 sun = lerp(float3(89,62,40),float3(230,195,81),smoothstep(-.54,.51,q.y));
    float edge = length((q-float2(0.,-.12))*float2(1.02,.95));
    float3 ring = lerp(float3(103,73,40),float3(253,241,169),smoothstep(-.69,.72,q.y));
    float3 iris = lerp(sun,ring,smoothstep(.57,.652,edge)*smoothstep(-.54,.31,q.y));
    float deep = inside(length((q+float2(.014,.186))*float2(1.07,.952)),.555);
    iris = lerp(iris,lerp(float3(87,57,32),float3(167,136,49),smoothstep(-.39,.5,q.y)),deep*.515);
    float radiation = smoothstep(.494,.923,q.y)*inside(r,.855);
    iris += float3(7.,8.,3.)*radiation;
    iris = lerp(rim,iris,inside(r,.866));
    float2 p = (q+float2(.005,.094))*float2(1.+.443*q.y,1.);
    float pupil = length(p*float2(4.83,1.827));
    iris = lerp(iris,float3(37,25,28),inside(pupil,1.0));
    iris = lerp(iris,float3(69,43,29),inside(pupil,.766)*smoothstep(-.21,.42,q.y));
    float3 paint = lerp(white,iris*(.842+.158*smoothstep(.105,.47,tarsus)),inside(r,.997));
    float spec = inside(length((q-float2(.752,-.251))*float2(1.01,1.281)),.221);
    float glint = inside(length((q+float2(.226,-.139))*float2(.87,1.28)),.046);
    return enamel(lerp(paint,float3(255,255,252),max(.998*spec,.84*glint)));
}
float3 regGaze(Screen i,float3 L,float3 V){
    float2 q=i.tex.xy*float2(.893,.994)+float2(.056*sign(i.local.x),.012);
    float3 base=regIris(q,i.ao);
    // Like the other travellers, retain the main graphic catchlight and add
    // only one much smaller moving glint, kept off the narrow pupil.
    float2 ray=headDirection(L+V).xy;
    float2 d=q-float2(-.359+.084*ray.x,.374-.058*ray.y);
    float r=length(q);
    float corona=(inside(r,.846)-inside(r,.57))*smoothstep(.133,.734,q.y);
    float veil=(1.-smoothstep(-.754,-.174,q.y))*inside(r,.77);
    // A small turned caustic runs inside the amber ring. It remains on the
    // lower iris as the highlight moves with the head.
    float2 lower=q+float2(.081,.049);
    float turn=length(lower*float2(1.113,1.));
    float arc=exp2(-820.*(turn-.745)*(turn-.745))*smoothstep(.492,.69,lower.y);
    float3 fluid=base*(1.-veil*.123)+float3(.071,.057,.024)*corona;
    fluid+=float3(.082,.079,.047)*arc;
    fluid+=float3(.477,.479,.385)*inside(length(d*float2(1.,1.23)),.072);
    fluid+=float3(.071,.065,.05)*exp2(-31.*dot(d,d));
    return lerp(base,min(fluid,1.078),_LayerMix.y);
}
float3 regFace(Screen i,float3 base,float3 N,float3 L,float shadow,float ao){
    float3 dir=headDirection(L);
    float2 uv=float2(i.local.x,1.295-i.local.y)/.320+float2(.5,.0);
    float2 mirror=float2(dir.x<0.?1.-uv.x:uv.x,uv.y);
    float2 arc=(cheekAt(mirror).rg-.5)*288.;
    float2 offset=float2(dir.x,-max(.05,dir.y))*.038;
    float veil=(cheekAt(uv+offset).b-.5)*52.;
    float feature=cheekAt(uv).a;
    float azimuth=atan2(abs(dir.x)+1.e-5,-dir.z);
    float u=(azimuth-.936)*1.586;
    float field=lerp(arc.x,arc.y,saturate(u))+max(-u,0.)*69.-max(u-1.,0.)*71.;
    float width=4.416+min(7.35,fwidth(field)*.64);
    float hard=smoothstep(-width,width,field);
    float turn=lerp(smoothstep(-30.,31.,field),hard,.742);
    float plane=smoothstep(-.345,.134,dot(N,L));
    float side=1.-smoothstep(.018,.099,-i.local.z);
    float sun=lerp(.681,turn,smoothstep(.035,.364,length(dir.xz)));
    float shade=lerp(sun,plane,side);
    float edge=1.-smoothstep(1.007,1.055,i.local.y);
    float brim=smoothstep(-3.2,1.74,veil)*(1.-side);
    float3 warm=float3(1.063,1.024,.996);
    float3 cold=float3(.725,.693,.748);
    float3 fill=lerp(cold,warm,shade)*lerp(float3(.885,.901,.947),1.,shadow);
    fill*=1.-float3(.101,.149,.157)*brim;
    fill*=1.-float3(.088,.122,.137)*edge;
    fill*=1.-float3(.116,.153,.172)*feature*(1.-side);
    // A controlled turn of the real surface on the nose and infraorbital
    // cheek. Restrict this to the front and preserve the drawn shadow edge.
    float3 planar=normalize(float3(dir.x*.741,dir.y*.8,dir.z*.57-.539));
    float lighting=dot(headDirection(N),planar);
    float nose=(1.-smoothstep(.005,.026,abs(i.local.x)))*(1.-smoothstep(.012,.043,abs(i.local.y-1.076)));
    float face=smoothstep(.049,.123,-i.local.z);
    float halfTone=(.43+.57*shade)*(.096+.112*nose);
    fill*=1.+face*halfTone*(smoothstep(.041,.927,lighting)-.678);
    fill+=float3(.022,.018,.011)*face*nose*smoothstep(.91,.99,lighting);
    return base*lerp(float3(1.,.972,.961)*(.787+.23*plane),fill,_LayerMix.y)*(1.-.388*ao);
}
float3 regLens(float2 q,float3 V){
    float3 facing = headDirection(V);
    float2 parallax = float2(facing.x+.427,-facing.y+.227)*.14;
    float2 glass = q - parallax;
    float rim = length(q);
    float iris = length(glass-float2(.062,.151));
    float3 glow = lerp(float3(65,40,82),float3(194,125,195),smoothstep(-.975,.742,q.y));
    glow += float3(41,66,77)*smoothstep(.46,.974,q.y-.093*q.x);
    glow += float3(22.,56.,64.)*smoothstep(.57,.95,rim)*saturate(.59-.394*q.x);
    float3 veil = lerp(float3(33,22,45),float3(94,61,82),smoothstep(-.47,.866,glass.y));
    float3 tint = lerp(glow,veil,1.-smoothstep(.637,.693,iris));
    tint += float3(64.,81.,97.)*smoothstep(.39,.893,q.y-.27*q.x);
    tint *= 1.-.34*smoothstep(.92,1.,rim);
    float2 h=glass-.30*parallax;
    h=mul(float2x2(.95,.312,-.312,.95),h);
    float p = length((h+float2(.432,.409))*float2(1.06,.926));
    float glimmer=max(inside(p,.203),.935*inside(length(h+float2(.286,.048)),.083));
    // Curved sky returns twice in the recessed well. A dark falloff under
    // the retaining ring, the refracted sky, and the painted lamp remain
    // separate as the viewer moves through the near oblique.
    float2 sky=h+float2(.035,.21);
    float crescent=sky.y+.094*sky.x-.39*sky.x*sky.x;
    float vault=1.-smoothstep(-.124,.023,crescent);
    float inner=1.-smoothstep(.843,1.005,rim);
    float shoulder=exp2(-62.*(rim-.814)*(rim-.814));
    float belt=smoothstep(.633,.979,glass.y-.127*glass.x);
    tint += float3(27.,33.,51.)*inner*vault*(.43+.57*saturate(.5-h.x));
    tint += float3(13.,24.,31.)*shoulder*(.36+.64*belt);
    tint += float3(27.,29.,34.)*exp2(-218.*(crescent+.076)*(crescent+.076))*inner*vault;
    float peak=smoothstep(.54,.686,iris)*(1.-smoothstep(.686,.728,iris));
    tint+=float3(11.,7.,17.)*peak*(.84-.38*glass.y);
    tint*=1.-.47*smoothstep(.782,.998,rim)*(.57-.4*q.y);
    float3 col=lerp(tint,float3(245,245,255),glimmer);
    col += float3(34.,23.,39.)*exp(-13.7*p*p);
    return enamel(clamp(col,0.,255.)) + glimmer*.083;
}
float3 regSurface(Screen i,float3 N,float3 V,float3 L,float shadow,float3 fill){
    int kind = (int)round(i.tex.z);
    float3 outpaint=fill;
    float3 base = saturate(i.swatch.rgb);
    float3 H = SafeNormalize(V+L);
    float3 q = i.local;
    float side = dot(N,L);
    float light = smoothstep(-.17,.092,side)*(.49+.51*shadow);
    float fresnel=1.-smoothstep(.0,.421,saturate(dot(N,V)));
    float ao = .216*(1.-saturate(i.ao.x))+.145*(1.-saturate(i.ao.y));

    float halfAngle=saturate(dot(N,H));
    float level=1.-smoothstep(.00129,.00552,max(length(ddx(q)),length(ddy(q))));
    if(kind==31)outpaint=regGaze(i,L,V);
    else if(kind==32)outpaint=regFace(i,base,N,L,shadow,ao);
    else if(kind==33)outpaint=regLens(i.tex.xy,V);
    else if(kind==34){
        float alt=smoothstep(.45,.84,dot(N,SafeNormalize(V+float3(.19,.91,.3))));
        float band=smoothstep(.111,.253,N.y+.18*N.z)*(.45+.55*alt);
        float3 steel=base*lerp(float3(.606,.643,.758),float3(1.052,1.021,1.003),light);
        steel*=.926+.145*band-.14*ao;
        float soft=smoothstep(.91,.988,halfAngle);
        float lobe=smoothstep(.974,.9978,halfAngle);
        float energy=lerp(.118,.225,saturate(base.g*1.32));
        float foil=energy*(soft*.516+lobe*.693+.215*pow(halfAngle,9.));
        float3 spec=float3(.866,.892,1.064)*(foil*(.514+.486*shadow)+fresnel*(.009+.025*band)+.014*band);
        float brush=spindle((q.xy+q.z*float2(.65,.26))*4.41).a;
        // A forged tube reflects a narrow slice of its sky. Use its deformed
        // tangent, including both mirrored arms and ankle bends. Height comes
        // from the authored shell and changes neither with distance nor pose.
        float high=i.tex.y;
        float axial=high-2.*floor(.5*high);
        float seam=min(axial,1.-axial);
        float flicker=.27*smoothstep(.595,.836,brush)*level*(1.-smoothstep(.01,.086,seam));
        steel*=1.+(brush-.51)*.093*_LayerMix.x*level;
        spec+=_LayerMix.x*flicker*float3(.038,.043,.052)*(.38+.62*light);
        if(high<-6.45){
            float2 pane=i.tex.xy+float2(0.,8.);
            float r=length(pane);
            float inner=length(pane-float2(.067,-.089));
            float3 pool=lerp(float3(68.,61.,99.),float3(170.,159.,213.),smoothstep(-.82,.81,pane.y));
            float3 depth=lerp(float3(43.,39.,74.),float3(82.,67.,119.),smoothstep(-.44,.79,pane.y));
            float3 glow=enamel(lerp(pool,depth,inside(inner,.654)));
            steel=glow*(1.-.48*smoothstep(.836,1.,r));
            spec=spec*.746+float3(.049,.056,.104)*smoothstep(.18,.71,pane.y)*inside(r,.853);
        }else if(high<-2.5){
            // Polished crown and bezel. A cool reflected vault turns across
            // the bevels with a warm, much softer bounce from below.
            float3 reflection=reflect(-V,N);
            float rad=reflection.y-.157*reflection.x;
            float sky=smoothstep(.039,.084,rad)*(.28+.72*smoothstep(.054,.621,rad));
            float sun=pow(saturate(dot(reflection,SafeNormalize(L+float3(.14,.183,-.082)))),28.);
            float ledge=1.-smoothstep(.015,.15,abs(rad-.089));
            float3 ceiling=float3(.67,.78,1.)*(.013*sky+.007*ledge);
            float3 ground=float3(1.,.69,.56)*(.0043*(1.-smoothstep(-.41,-.24,rad)));
            spec=spec*.821+(.62+.38*shadow)*(ceiling+ground+float3(.048,.048,.059)*sun);
            steel*=.911+.106*sky+.037*band;
        }
        if(high>1.7){
            bool cuff=high>7.5;
            bool toe=high>5.5&&!cuff;
            bool shin=high>3.5&&!toe&&!cuff;
            // Pose the true long axis of each rigid unit. Never mix centroid
            // UV derivatives with pixel-centre world positions. On MSAA edge
            // samples their difference turns a highlight into static.
            bool left=q.x>0.;
            float signX=left?1.:-1.;
            int j=cuff?(left?19:13):toe?(left?11:7):shin?(left?10:6):(left?20:14);
            float3 pole=cuff?float3(.070*signX,-.147,.013):toe?float3(0.,-1.,0.):
                         shin?float3(.005*signX,-.194,.012):float3(.070*signX,-.201,-.046);
            if(_Posed>.5)pole=mul((float3x3)_Wayfarer[j],pole);
            pole=TransformObjectToWorldDir(pole);
            float3 planar=H-pole*dot(H,pole);
            float3 projected=planar*rsqrt(max(.018,dot(planar,planar)));
            float roll=saturate(dot(N,projected));
            float width=toe?.263:(shin?.213:.204);
            float center=toe?.423:(shin?.67:.391);
            float travel=(axial-center)/width;
            float streak=exp2(-travel*travel);
            // Tight flare with a dim shoulder and a short reflected lip.
            float shoulder=smoothstep(.867,.965,roll);
            float core=smoothstep(.957,.998,roll);
            float rimLine=smoothstep(.982,.999,roll);
            float cutoff=smoothstep(.014,.19,seam);
            float span=lerp(.19,1.,streak)*cutoff;
            float strip=(shoulder*.019+core*.071+rimLine*.035)*span;
            float reflected=.012*(1.-smoothstep(.061,.18,abs(roll-.73)))*span;
            float trim=.037*rimLine*(1.-smoothstep(.014,.076,seam));
            float3 shell=float3(.77,.877,1.108)*((strip+reflected)*(.47+.53*light)+trim);
            spec=lerp(spec,shell+spec*(toe?.67:.463),cuff?.46:.87);
            steel*=1.+.084*shoulder*cutoff-.051*pow(1.-roll,2.);
        }
        outpaint=(steel+spec*_Gloss)*(1.-.762*ao);
    }
    else if(kind==36){
        float2 uv=i.tex.xy;
        float lane=cos(18.85*uv.x+1.21*sin(5.6*uv.y)+q.x*7.);
        float highlight=smoothstep(-.34,.67,lane+.25*cos(42.*uv.x+91.*q.y));
        float3 strand=strandDirection(i,N);
        float dotH=dot(H,strand)+.303+.028*lane+.038*sin(55.*q.x);
        float lobe=.74*exp2(-49.*dotH*dotH)+.26*exp2(-141.*(dotH+.094)*(dotH+.094));
        float muted=1.-smoothstep(1.119,1.18,q.y);
        float comb=spindle(uv*float2(.38,.911)+float2(.27*q.x,.24*q.z)).b;
        float valid=1.-smoothstep(.043,.154,fwidth(uv.x));
        float3 fibres=fill*(1.+(comb-.49)*.151*valid*level);
        float3 loc=SafeNormalize(float3(q.x*.91,(q.y-1.13)*.56,q.z-.022));
        float group=smoothstep(-.24,.231,dot(headDirection(L),loc));
        float3 lift=base*lerp(float3(.722,.703,.761),float3(1.047,.998,.96),group);
        float nape=smoothstep(.047,.102,q.z);
        float liftMask=smoothstep(.178,.783,uv.y)*nape;
        float3 layers=lerp(fibres,lift,.304+.123*nape)*(1.-.118*(1.-muted));
        layers*=1.+liftMask*(.091+.093*(highlight-.388));
        float plume=1.-smoothstep(.038,.117,abs(q.y-(1.162-.466*q.x*q.x+.004*lane)));
        float slip=smoothstep(.21,.83,highlight)*plume*valid*level;
        float3 sheen=float3(.088,.067,.044)*lobe*(.268+.732*light)*(.428+.572*highlight);
        sheen*=(.26+.74*muted)*(1.+.471*liftMask);
        sheen+=fresnel*float3(.014,.017,.024)+float3(.044,.030,.018)*slip*(.39+.61*light);
        outpaint=lerp(fill,layers+sheen*_Gloss,_LayerMix.y);
    }
    else if(kind==35||kind==37){
        float2 t=i.tex.xy;
        float4 grain=spindle(t*float2(.87,1.2)+q.xz*.128);
        float4 plain=spindle((q.xy+q.z*float2(.634,-.332))*3.622);
        float wrinkle=(.113*(plain.g-.503)+.129*(grain.a-.494))*level;
        float roll=(grain.r-.495)*.128*(.37+.63*level);
        float fold=smoothstep(.011,.458,N.y)*(.61+.39*plain.a);
        float silk=kind==35?.024:.032;
        float3 varied=fill*(1.+wrinkle+roll);
        // Mantle UVs are offset above the clothing atlas. Fibres follow the
        // warp down the garment, staying attached as it bends and billows.
        if(kind==35&&t.y>1.8) {
            float2 warp=float2(t.x,t.y-2.);
            float pull=sin(7.27*warp.x-.274*warp.y);
            float4 threadSample=spindle(float2(warp.x*4.08+pull*.081,warp.y*.922));
            float weave=(threadSample.b-.49)*level;
            float abrasion=smoothstep(.928,1.032,warp.y+.051*weave);
            float shadowFold=smoothstep(.074,.59,abs(dot(N,V)));
            varied*=1.+.102*weave-.043*(1.-shadowFold);
            varied+=abrasion*float3(.019,.009,.004)*(.58+.42*light);
        }
        float3 warm=float3(1.,.791,.704)*silk;
        float3 reflection=warm*(.352+.648*light)*(.467*fresnel+.591*fold+
                           pow(halfAngle,kind==35?10.:18.));
        outpaint=lerp(fill,varied+_Gloss*reflection,_LayerMix.x);
    }
    return outpaint;
}
#endif
