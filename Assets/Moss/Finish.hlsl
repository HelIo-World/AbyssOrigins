#ifndef MOSS_FINISH
#define MOSS_FINISH
#include "Face.hlsl"
#include "Satin.hlsl"
#include "Reg/SunEye.hlsl"
float _Finish;
float _Pigment;
float3 clothLight(Screen i,float3 N,float3 V,Light lamp){
    float3 L=lamp.direction;
    float3 H=SafeNormalize(V+L);
    float3 base=i.swatch.rgb;
    float nl=dot(N,L);
    int part=(int)round(i.tex.z);
    if(part==23){part=8;i.local.y-=.339;}
    if(part==24)part=8;
    float shadow=lamp.shadowAttenuation;
    float hi=dot(N,H);
    float nv=saturate(dot(N,V));
    float x=i.tex.x,y=i.tex.y;
    float2 uv=i.tex.xy;
    float3 q=i.local;
    // Keep separate controls for soft contact and sky openness. Small
    // enamel and eye details deliberately do not borrow the body's hue.
    float2 contact=1.-saturate(i.ao);
    float occlusion=.175*contact.y+.272*contact.x;
    float viewEdge=1.-smoothstep(.017,.48,nv);
    float sideLight=smoothstep(-.23,.35,nl);
    float roll=.915+.079*saturate(nl*.99)+.046*N.y;
    float cel=smoothstep(-.089,.063,nl+.071)*(.48+.52*shadow);
    float3 cold=float3(.478,.503,.584)+float3(.031,.053,.062)*N.y;
    float3 warm=float3(1.055,1.023,.998);
    if(part==2||part==3){
        cold=float3(.68,.613,.618);
        // The lower ears and the inside of the wrists gather a little warm bounce.
        float back=smoothstep(.13,.9,-nl);
        cold+=float3(.12,.092,.061)*back;
        occlusion*=.895;
    }
    if(part==8||part==9){
        cold=part==8?float3(.595,.587,.606):float3(.553,.541,.542);
        occlusion*=part==9?.682:.875;
        cel=lerp(cel,sideLight*(.55+.45*shadow),.46);
    }
    if(part==5||part==14){
        cold=float3(.605,.558,.628);
        occlusion*=.89;
    }
    float3 diff=base*lerp(cold,warm,cel)*roll;
    float3 fx=0;
    float streak=0;
    float3 h=headDirection(H);
    if(part==8){
        // Broken, tapered sheen follows each long hair lock. No global
        // screen-space specular stripe across the bangs.
        float flutes=.5+.5*cos(18.*x+3.*sin(y*4.35));
        float hair=cos(37.*x+2.*sin(y*10.42)+sin(q.x*112.));
        float glint=smoothstep(.21,.9,flutes+.19*hair);
        float sheen=exp(-160.*pow(abs(q.y-.852+.019*cos(q.x*28.)-.014*h.y),2.)*40.);
        float stripe=exp(-210.*pow(abs(q.y-.564+.045*sin(q.x*18.)-.024*h.x),2.)*6.);
        fx+=float3(.278,.279,.299)*(sheen+.48*stripe)*glint*(.41+.59*sideLight);
        diff*=.989+.035*flutes+.014*hair;
        fx+=.073*viewEdge;
    }else if(part==6||part==7||part==10||part==13){
        // Large facets get a short clear highlight and a weaker skirt.
        float crest=smoothstep(.901,.988,hi);
        float lightCore=smoothstep(.981,.9992,hi);
        float bronze=part==10?.44:(part==13?.255:(part==6?.248:.181));
        float3 spec=lerp(float3(.85,.909,1.0),float3(1.,.914,.612),step(.86,base.r));
        fx+=spec*bronze*(.54*crest+lightCore*.74+pow(saturate(hi),8.)*.204);
        fx+=spec*viewEdge*(.089+.23*sideLight)*(.82+.19*N.y)*bronze;
    }else if(part==9){
        float villus=pow(1.-nv,3.4);
        // Cream in the lights, cool ash in the deeper folds.
        float nap=abs(q.x)+.024*sin(10.*q.y+q.z*11.)+.059*q.y;
        float feather=sin(325.*nap+5.*sin(q.y*34.+19.*q.x))*.5+sin(143.*nap+9.*q.z)*.5;
        float hue=smoothstep(.08,.18,q.z)*smoothstep(.25,.38,q.y);
        diff*=lerp(1.,float3(1.067,1.028,.999)+.023*feather,hue);
        fx+=float3(.12,.113,.101)*(villus+.32*pow(saturate(hi),11.));
        float fibre=sin(1190.*q.x+33.*q.y+19.*sin(q.y*6.1-13.*q.x)+q.z*71.);
        diff*=1.+.021*fibre*(1.-smoothstep(.00061,.0021,fwidth(q.x)));
    }else if(part==4||part==14||part==5){
        fx+=float3(1.,.914,.911)*(.04*pow(saturate(hi),11.)+.066*pow(saturate(1.-nv),4.)*(.34+.66*sideLight));
    }else if(part==2||part==3){
        fx+=.15*float3(1.,.881,.734)*viewEdge*(.23+.78*sideLight);
    }
    if(_LayerMix.x>0.)costumeSurface(i,part,N,V,L,shadow,diff,fx);
    if(_LayerMix.y>0.)combLight(i,part,N,L,V,shadow,diff,fx);
    float3 fill=diff*max(.385,1.-float3(.891,1.,1.084)*occlusion);
    fill+=_Gloss*fx*(1.-occlusion*.93)*(.24+.76*shadow);
    if(part==1){
        fill=faceLight(base,i,N,L,shadow);
        fill*=1.-float3(.24,.32,.382)*occlusion;
    }
    if(part==11||part==12)fill=base;
    if(part==20){
        fill=vision(i.tex.xy,i.ao);
        fill=lerp(fill,porcelainIris(i,L,V,fill),_LayerMix.y);
    }
    if(part>=31&&part<=37)fill=regSurface(i,N,V,L,shadow,fill);
    return fill;
}
#endif
