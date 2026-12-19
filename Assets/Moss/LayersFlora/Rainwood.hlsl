#ifndef MOSS_FOURTH_RAINWOOD
#define MOSS_FOURTH_RAINWOOD
// All levels share the same pigment, section heights and vertex path.
// The geometry is beyond the walkable shore and never casts into the road.
struct RainWood {
    float3 p:POSITION;
    float3 n:NORMAL;
    half4 swatch:COLOR;
    float4 brush:TEXCOORD0;
    float2 contact:TEXCOORD1;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
struct WetDeck {
    Screen body;
    nointerpolation float4 contact:TEXCOORD6;
    nointerpolation float4 second:TEXCOORD7;
};
#if defined(UNITY_INSTANCING_ENABLED)
    UNITY_INSTANCING_BUFFER_START(CrownWater)
        UNITY_DEFINE_INSTANCED_PROP(float4,_CupStops)
        UNITY_DEFINE_INSTANCED_PROP(float4,_CupWash)
        UNITY_DEFINE_INSTANCED_PROP(float4,_CupWake)
    UNITY_INSTANCING_BUFFER_END(CrownWater)
#endif
WetDeck pineVertex(RainWood a){
    UNITY_SETUP_INSTANCE_ID(a);
    WetDeck f=(WetDeck)0;
    float4 stops=0.;
    float toWater=64.;
    #if defined(UNITY_INSTANCING_ENABLED)
        stops=UNITY_ACCESS_INSTANCED_PROP(CrownWater,_CupStops);
        f.contact=UNITY_ACCESS_INSTANCED_PROP(CrownWater,_CupWash);
        f.second=UNITY_ACCESS_INSTANCED_PROP(CrownWater,_CupWake);
    #endif
    Screen o;
    float3 p=TransformObjectToWorld(a.p);
    if(abs(a.brush.z-110.)<.31){
        // The authored four spillways lie in disjoint angular sectors.
        // The same stop is used in the colour, depth and normals passes.
        float cut=abs(a.p.x)>abs(a.p.z)?(a.p.x>0.?stops.y:stops.z):(a.p.z>0.?stops.w:stops.x);
        if(cut>0.){
            toWater=max(0.,cut+a.p.y);
            a.p.y=max(a.p.y,-cut);
            p=TransformObjectToWorld(a.p);
        }
        float drift=.19*a.p.y+1.61*_MossTime+.109*p.x+.146*p.z;
        float fall=smoothstep(.02,6.31,-a.p.y);
        float3 tangent=TransformObjectToWorldNormal(float3(a.p.z,0.,-a.p.x));
        float3 raw=gladeView(p);
        float3 facing=SafeNormalize(cross(float3(0.,1.,0.),raw));
        float weight=dot(tangent,facing);
        // Side-on thin falls must retain their diameter as the viewer moves.
        // Flip only at the edge-on singularity, where the rails coincide.
        float distanceToEye=length(_WorldSpaceCameraPos-p);
        float breadth=.051+min(.267,.00167*distanceToEye)+.084*(1.-abs(weight));
        float depth=abs(a.p.x)>abs(a.p.z)?(a.p.x>0.?31.428:34.631):(a.p.z>0.?39.224:38.14);
        float last=1.-.998*smoothstep(depth*.69,depth,-a.p.y);
        float main=saturate(a.brush.w*2.1739);
        p.xz+=facing.xz*sign(weight+.00001)*(a.brush.x*fall*last*breadth*main);
        p.xz+=smoothstep(1.3,28.,-a.p.y)*float2(.291*sin(drift),.146*cos(drift));
    }
    o.coord=p;
    o.pos=meadowClip(p);
    o.norm=TransformObjectToWorldNormal(a.n);
    o.local=a.p;
    o.swatch=half4(SRGBToLinear(a.swatch.rgb),meshCoverage());
    o.tex=a.brush;
    if(abs(a.brush.z-110.)<.31)o.tex.w=toWater;
    o.ao=a.contact;
    f.body=o;
    return f;
}
float4 rainFilaments(float2 uv){return SAMPLE_TEXTURE2D(_Bristles,sampler_Bristles,uv);}
// Shallow rolling rings around the point where another pitcher feeds this one.
// Only the stream bed and wet leaf surface pick up the transfer, never its stem.
float breakers(float3 p,float4 centre,float2 brush,float tick,bool leaf){
    float3 q=(p-centre.xyz)*centre.w;
    float d2=dot(q.xz,q.xz);
    if(centre.w<=0.||abs(q.y)>.94||d2>3.87)return 0.;
    float r=sqrt(d2);
    float2 ray=q.xz/max(.041,r);
    float curl=sin(6.21*ray.x-5.62*ray.y+2.43*tick)*.45+
               cos(6.8*ray.y+.4*tick+4.3*ray.x)*.55;
    float end=1.-smoothstep(.22,.94,abs(q.y));
    float fan=saturate(.19+.89*brush.x+.54*curl);
    float spill=smoothstep(.19,.76,fan)*(1.-smoothstep(.15,.81,r-.112*curl));
    float fleck=.63+.31*cos(16.27*ray.x+7.1*ray.y-4.5*tick+19.32*r);
    float spray=1.-smoothstep(.029,.365,r-.095*curl-.072*brush.y);
    if(leaf){
        // An inclined deck sheds water. Damp flecks follow the ribs,
        // without perfectly circular waves on the bare leaf.
        return end*(.73*spray+.56*spill*fleck);
    }
    float front=r+.065*curl+.131*(brush.y-.5);
    float wave=smoothstep(.22,.98,cos(14.6*front-6.7*tick));
    float edge=1.-smoothstep(.38,1.87,r);
    float halo=.37+.63*smoothstep(.03,.84,brush.x+.27*curl);
    return end*(.768*spray+.47*spill*fleck+.476*wave*edge*halo);
}
half4 rainwoodFragment(WetDeck f,out uint mask:SV_Coverage):SV_Target{
    mask=detailCoverage(f.body.swatch.a,f.body.pos.xy);
    Screen i=f.body;
    waterLimit(i.coord);
    float3 p=i.coord;
    float3 delta=p-_WorldSpaceCameraPos;
    float d=max(.01,length(delta));
    float3 n=SafeNormalize(i.norm);
    float3 v=gladeView(p);
    n*=dot(n,v)<0.?-1.:1.;
    Light lamp=GetMainLight(TransformWorldToShadowCoord(p));
    float3 l=lamp.direction;
    float rim=1.-saturate(dot(n,v));
    float lit=saturate(dot(l,n)*.84+.21);
    float t=_MossTime;
    float2 bearing=float2(.67*p.x+.42*p.z,.36*p.z-.72*p.x);
    // One broad wash on the trunk, one for the luminous cloud islands.
    // World anchoring stitches the 120 m stream sections together.
    float2 fibres=float2(bearing.x-.5*bearing.y,p.y+bearing.y*.37);
    float4 flux=rainFilaments(fibres*float2(.103,.021));
    float4 pen=rainFilaments(.087*float2(bearing.y,p.y*.41)+.104*flux.rb);
    float4 sky=rainFilaments(.0048*bearing+float2(.0021*t,p.y*.0036));
    float seed=pen.g*.315+flux.r*.198+.487*sky.b;
    float sun=smoothstep(.357,.662,seed);
    float3 pigment=i.swatch.rgb;
    int kind=(int)round(i.tex.z);
    float3 c;
    if(kind==109){
        float2 p2=i.local.xz;
        float4 a=rainFilaments(p2*.129+float2(.008,-.034)*t);
        float4 b=rainFilaments(p2*.366+float2(-.033,.015)*t+.144*a.rg);
        float longWave=sin(.9*p2.x+1.07*p2.y-1.1*t+.51*a.r);
        float shortWave=cos(1.46*p2.x-2.429*p2.y+.927*t+.361*b.g);
        float wave=.364+.088*longWave+.071*shortWave+.171*a.g+.097*b.b;
        float aa=min(.072,.318*fwidth(wave));
        float edge=1.-smoothstep(.018,.063+aa,abs(wave-.612));
        edge*=smoothstep(.36,.74,.72*a.x+.28*b.y)*(.56+.42*shortWave);
        float foam=smoothstep(.632,.918,.56*a.a+.44*b.w)*edge;
        float3 ripple=normalize(float3((a.x-.5)*.42,1.,(b.y-.5)*.39));
        float reflection=pow(saturate(dot(ripple,SafeNormalize(l+v))),90.);
        float depth=smoothstep(2.4,10.027,length(p2)+.224*b.y);
        float3 lake=pigment*float3(.604,1.01,1.183)*(.577+.442*wave+.434*sun);
        float shore=smoothstep(.789,.978,depth+.063*a.a);
        c=lerp(lake,float3(.394,.822,.778),saturate(.061+.351*rim*rim+.227*edge+.184*shore));
        c+=float3(.721,.935,.875)*(.358*reflection+.346*foam+.068*edge+.067*shore*wave);
        c*=.819+.265*sun+.183*depth;
        // Near and reduced rain collectors share the same folded lip.
        if(i.tex.x<=.61 && i.tex.y>=0. && i.tex.y<=1. && abs(i.tex.w)<.02){
            float mantle=(1.-smoothstep(-.07,.61,i.tex.x))*i.tex.y;
            c=lerp(c,float3(.037,.139,.116)*(.74+.52*sun),mantle*.514);
        }
    }else if(kind==110){
        float2 lane=i.tex.xy;
        float4 a=rainFilaments(float2(.44,.043)*lane-float2(.02,.177)*t);
        float4 b=rainFilaments(float2(.814,.116)*lane-float2(.004,.303)*t+.09*a.bg);
        float streak=smoothstep(.384,.688,.39*a.g+.35*b.y+.26*a.a);
        float glint=smoothstep(.56,.817,.38*a.x+.62*b.b);
        float3 thin=.507*pigment+float3(.071,.187,.201);
        float persistence=1.-smoothstep(.34,1.24,fwidth(lane.x));
        float shoulder=1.-smoothstep(.56,1.16,abs(lane.x));
        float ribbon=.5+.5*sin(16.15*lane.x+1.16*t+.71*sin(.431*lane.y-t)+2.11*b.g);
        float fizz=.112+.514*streak+.214*glint+.126*ribbon;
        c=lerp(thin,float3(.715,.939,.931),fizz)*(.82+.235*sun);
        c*=.709+.261*shoulder+.12*glint;
        c=lerp(c,float3(.387,.694,.707),.29*(1.-persistence));
        float blow=1.-smoothstep(.104,.64,i.tex.w-.107*ribbon+.134*glint);
        c=lerp(c,float3(.826,.98,.947),blow*(.54+.33*streak));
    }else if(kind==115){
        c=pigment*float3(1.28,1.23,.817)*(.717+.571*sun+.188*rim*rim);
    }else{
        float4 brush=rainFilaments(float2(.198,.081)*fibres+.061*pen.xy);
        float grain=.32*brush.r+.38*pen.b+.30*flux.a;
        float root=smoothstep(.38,.74,.41*flux.b+.59*pen.y+.103*n.y);
        float3 shade=lerp(float3(.37,.63,.719),float3(.87,1.04,.879),.5+.5*n.y);
        float m=.29+.25*sun+.46*lit;
        float3 streak=lerp(float3(.62,.781,.84),float3(1.36,1.23,.95),grain);
        float3 woody=pigment*shade*streak;
        // Narrow silver-green veins collect water along the fluted trunks.
        // Long strokes use the same world origin on neighbouring slabs.
        float2 mark=float2(bearing.x*.227+.067*pen.g,p.y*.018+.031*flux.g);
        float4 stroke=rainFilaments(mark);
        float fibre=.47*stroke.b+.23*stroke.a+.30*flux.g;
        float ridges=smoothstep(.514,.763,fibre);
        woody*=.693+.792*ridges+.259*lit;
        float3 moss=lerp(float3(.022,.081,.053),float3(.164,.361,.104),root);
        float coat=smoothstep(.293,.773,.571*flux.g+.429*brush.b+.271*n.y-.17);
        c=lerp(woody,moss,.39*coat);
        c*=.467+1.243*m;
        float damp=smoothstep(.51,.718,.54*brush.g+.46*stroke.y);
        float speck=pow(saturate(dot(n,SafeNormalize(l+v))),21.);
        c+=float3(.091,.171,.131)*(.467*speck*damp+.177*ridges*sun);
        float up=smoothstep(-.36,.6,n.y);
        c*=.75+.25*up;
        float rimlight=saturate(.29+.71*dot(l,v));
        c+=float3(.032,.083,.067)*(.39+rimlight)*rim*rim;
        if(kind==101){
            // The lip turns from dark rind to translucent jade above the veil.
            float cap=smoothstep(-2.64,-.12,i.local.y);
            c+=float3(.021,.127,.079)*cap*(.25+.67*rim+.139*sun);
            c*=.822+.184*cap+.14*sun;
            float mossback=smoothstep(-.4,.35,n.y)*cap;
            c=lerp(c,float3(.211,.383,.116),mossback*(.24*coat+.097*grain));
            if(abs(i.tex.w+2.5)<.08){
                float3 rind=pigment*(.732+.424*coat+.213*grain)*(.82+.39*sun);
                c=lerp(c,rind,.833*cap);
            }
        }
        c*=.768+.123*saturate(i.ao.x)+.109*saturate(i.ao.y);
    }
    if((kind==109||kind==101)&&(f.contact.w>0.)&&n.y>0.){
        float fleck=breakers(p,f.contact,pen.ga,t,kind==101)+breakers(p,f.second,flux.rb,t,kind==101);
        if(kind==101){
            float2 slide=(p.xz-f.contact.xz)*f.contact.w;
            float wet=1.-smoothstep(.21,1.17,length(slide)-.398*pen.g);
            c=lerp(c,c*float3(.47,.78,.81)+float3(.01,.111,.132),wet);
        }
        c=lerp(c,float3(.779,.98,.946),saturate(fleck)*.876);
    }
    float3 air=_ReachFog.rgb*(1.+.32*delta.y/d);
    float4 sheet=rainFilaments(float2(.011*bearing.y+.002*t,.037*p.y)+.136*sky.gr);
    float cloud=smoothstep(.42,.78,.59*sky.x+.41*sheet.a);
    float nearness=smoothstep(47.,189.,d);
    float trail=sky.g*.087+sheet.x*.119;
    float pollen=.5+.5*sin(.089*p.y+.386*trail+.077*bearing.y);
    float cloudbank=smoothstep(.586,.878,.534*sky.x+.235*sheet.a+.231*pollen);
    c=lerp(c,air*float3(1.24,1.297,1.19),cloud*nearness*.291);
    float3 view=reachAir(max(0.,c),p);
    float H=saturate(.637*cloudbank+.425*cloud);
    air=mistColour(air);
    float3 veil=air*float3(1.38,1.36,1.29);
    view=lerp(view,veil,H*H*.319*nearness);
    return half4(lerp(view,air,smoothstep(263.,385.,d)),1.);
}
#endif
