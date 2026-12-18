#ifndef MOSS_TORRENT
#define MOSS_TORRENT
Screen weir(Source a){
    Screen o=skin(a);
    int kind=(int)round(a.tex.z);
    if(_LayerMix.w<=0.)return o;
    float t=_MossTime;
    float3 p=o.coord;
    float f=0.;
    if(kind==48||kind==49){
        float vy=a.ao.x;
        float cycle=kind==48?1.1:2.*vy/9.81;
        f=frac(a.tex.x+t/cycle);
        float age=f*cycle;
        float2 launch=kind==48?float2(sin(a.tex.y)*.114,-1.):float2(sin(a.tex.y),cos(a.tex.y));
        p.xz+=launch*(age*a.ao.y);
        p.y+=age*(vy-4.905*age);
        o.ao.y=f;
    }else if(kind==46){
        float phase=6.12*t+a.ao.x*4.2+a.ao.y*7.381;
        p.y+=.058*sin(a.tex.y*3.14159)*sin(phase);
        p.xz+=.089*a.tex.y*float2(sin(phase),cos(phase));
    }else if(kind>41){
        float height=saturate((5.94-p.y)*.171);
        float phase=a.ao.x*9.1+19.*sqrt(max(.01,height))-.79*t*12.2;
        float weight=kind==44?1.:smoothstep(.04,.73,height);
        p+=float3(.036*sin(phase),.018*cos(phase*.84),.05*sin(phase*.716))*weight;
    }else if(kind==41&&_Pond.y>.0){
        float channel=smoothstep(-.11,.245,a.ao.y-abs(a.tex.x));
        float2 basin=brookLocal(p).xz;
        float2 q=basin+float2(.19,.79)*t;
        float size=1.-smoothstep(.3,3.5,distance(basin,float2(-10.7,20.61)));
        p.y+=_Pond.y*channel*(.006*sin(dot(q,float2(1.01,9.6)))+.004*cos(dot(q,float2(7.8,-3.3)))+.027*size*sin(distance(basin,float2(-10.7,20.61))*12.-t*6.));
    }
    o.coord=lerp(o.coord,p,_LayerMix.w);
    o.pos=meadowClip(o.coord);
    return o;
}
float4 cataract(Screen i,int k,Light sun,float3 V,float t){
    float2 u=i.tex.xy;
    float3 p=brookLocal(i.coord);
    float e=saturate(abs(u.x*2.-1.));
    if(k==48||k==49){
        float age=i.ao.y;
        float bloom=smoothstep(.013,.115,age)*(1.-smoothstep(.78,.988,age));
        float glint=pow(saturate(abs(dot(SafeNormalize(i.norm),V))),2.);
        float3 ink=lerp(float3(.275,.676,.717),float3(1.012,1.233,1.12),glint);
        return float4(ink,bloom*(k==48?.292:.493)*smoothstep(.113,.259,p.y));
    }
    if(k==46){
        float4 foam=stamp(.233*p.xz+u*float2(.217,.356)-float2(.026,.301)*t);
        float flake=foam.x*.44+foam.y*.46+foam.z*.21;
        float ridge=abs(u.y+.22*foam.a-.716);
        float lip=1.-smoothstep(.017,.142,ridge);
        float feather=(1.-smoothstep(.315,.97,e))*smoothstep(.0,.29,u.y)*(1.-smoothstep(.496,1.,u.y));
        float f=smoothstep(.398,.704,flake);
        float3 froth=lerp(float3(.096,.316,.334),float3(.61,.875,.851),f);
        return float4(froth,feather*saturate(.015+.39*f+.184*lip)*smoothstep(.133,.244,p.y));
    }
    if(k==44){
        // The whitewater dies out at both ends of the curved skirt.
        float phase=i.ao.y-t*.429;
        float4 spin=stamp(p.xz*.25+float2(.17,.11)*sin(phase*6.28318));
        float4 arc=stamp(.294*p.xz+float2(.17*sin(6.283*phase),.162*spin.a)+.076*spin.y);
        float w=arc.r*.56+.49*spin.r;
        float r=saturate(i.ao.y);
        float surf=smoothstep(.391,.624,w+.066*sin(phase*19.));
        float3 tint=lerp(float3(.133,.457,.436),float3(.782,1.08,.982),surf);
        float edge=abs(r-.36+.174*(spin.y-.45));
        float alpha=(.178+.305*surf)*(1.-smoothstep(.137,.418,edge))*smoothstep(.0,.169,r);
        return float4(tint,alpha);
    }
    float wind=i.ao.x;
    float fall=saturate((6.09-p.y)*.169);
    // sqrt(height) is proportional to time of flight. Bands stretch with gravity.
    float flight=sqrt(fall+.014)*1.096;
    float layer=k==45?i.ao.y*1.041:0.;
    float2 advect=float2(wind,flight-.901*t);
    float4 bulk=stamp(advect*float2(.126,.297)+float2(.719,.18)+layer);
    float4 thin=stamp(advect*float2(.371,.513)+float2(.044*bulk.a,.088*bulk.y)+layer);
    float4 thread=stamp(advect*float2(.906,1.061)+float2(.027*thin.a,.031*bulk.y)+layer);
    float value=.332*bulk.z+.376*thin.r+.211*thread.x+.11*bulk.y;
    float streak=smoothstep(.413,.649,value);
    float wave=smoothstep(.501,.746,.726*thin.b+.278*thread.a);
    float rupture=smoothstep(.59,.755,thin.a+.127*bulk.z-.048*wave);
    float edge=1.-smoothstep(.69+.19*thin.y,.998,e);
    float top=k==45?smoothstep(.003,.113,u.y):smoothstep(.116,.222,u.y);
    float pool=smoothstep(.721,.973,fall);
    float band=sin(wind*14.1+.98*sin(wind*5.63)+fall*1.74);
    float fleck=saturate(.093+streak*.618+.374*wave+.153*pool+.113*band);
    float3 low=float3(.043,.292,.328);
    float3 body=lerp(low,float3(.332,.703,.679),saturate(.154+.731*streak+.084*band));
    float edgeGlow=pow(saturate(1.-abs(dot(V,SafeNormalize(i.norm)))),3.);
    float3 color=lerp(body,float3(.795,1.091,1.017),saturate(1.53*fleck-.353));
    color+=float3(.081,.103,.094)*(edgeGlow+.73*pow(streak,4.));
    color*=.794+.154*sun.shadowAttenuation+.113*pool;
    float veil=lerp(.624,.836,streak)*(1.-rupture*.376);
    if(k==43)veil=(.29+.506*fleck)*(1.-.41*rupture);
    if(k==45){
        veil=smoothstep(.296,.646,value+.088)*(1.-rupture*.47)*(.52+.19*pool);
        color=lerp(float3(.263,.652,.647),float3(.967,1.166,1.061),.31+.69*fleck);
    }
    float plunge=smoothstep(.136,.536,brookPlane(p)+.166*(thin.b-.448)+.157*(bulk.g-.412));
    return float4(color,edge*top*veil*plunge);
}
#endif
