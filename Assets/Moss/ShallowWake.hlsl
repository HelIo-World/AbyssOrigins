#ifndef MOSS_SHALLOW_WAKE
#define MOSS_SHALLOW_WAKE
// xyz: sole impact in world metres. w: propagating radius, negative at rest.
// x/y are surface slopes, z a broken leading highlight, w the slim trough.
float _ShallowCount;
float4 _ShallowMarks[15],_ShallowFlow[15];

float4 shallowWake(float3 p,float2 grain,float2 viewDir){
    float4 total=0.;
    float pixel=max(.001,max(length(ddx(p.xz)),length(ddy(p.xz))));
    float2 offset=(grain-.5)*.058;
    float detail=1.-smoothstep(.03,.109,pixel);
    if(detail<=0.||_ShallowCount<.5)return total;
    [loop] for(int k=0;k<(int)_ShallowCount;k++){
        float4 mark=_ShallowMarks[k];
        float3 delta=p-mark.xyz;
        float radius=abs(mark.w);
        if(abs(delta.y)>.266||dot(delta.xz,delta.xz)>(radius+.216)*(radius+.216))continue;
        bool idle=mark.w<0.;
        float2 d=delta.xz+offset*(.38+.74*radius);
        float r=sqrt(dot(d,d)+.00001);
        if(abs(r-radius)>.57)continue;
        float2 dir=d/r;
        float4 flow=_ShallowFlow[k];
        float forward=dot(dir,flow.xy);
        // Stretch each footfall along its actual stride and let the
        // reflected arc open towards the moving ankle.
        float crossWind=dir.x*dir.y;
        float sector=sin(dot(dir,float2(5.1,3.5))+flow.z-3.7*crossWind+flow.w*2.);
        float x=r-radius*(1.+.134*forward*forward+.035*forward+.021*sector);
        if(x<-.47||x>.15)continue;
        float fade=1.-smoothstep(.045,.265,abs(delta.y));
        fade*=smoothstep(.045,.204,r)*detail;
        float power=idle?.73*(1.-smoothstep(.32,1.04,radius)):
                          (1.-smoothstep(.35,1.43,radius))*(1.-.91*smoothstep(-.14,.68,forward));
        power*=fade*smoothstep(.068,.178,radius);
        // Dispersion separates the quieter returning tooth from the crest.
        float w=.015+radius*.016;
        float band=rsqrt(w*w+pixel*pixel*.56);
        float2 ax=float2(x,x+.081+.064*radius+.014*sector)*band;
        float2 arc=exp2(-ax*ax);
        float2 shade=ax+1.35;
        float2 dip=exp2(-shade*shade*.84);
        float facing=dot(dir,viewDir);
        float gloss=.37+.63*saturate(.52-.78*facing+.48*grain.y);
        float sunward=.13*sector+.11*facing+.27*crossWind;
        float breakup=.28+.72*smoothstep(.30,.66,grain.x+sunward);
        float gain=power*breakup*w*band;
        float crest=arc.x+.47*arc.y;
        float valley=dip.x+.42*dip.y;
        total.xy+=dir*gain*(crest-valley)*.136;
        float sliver=smoothstep(.39,.74,grain.y-sunward)*arc.x*arc.x*arc.x;
        total.z+=gain*gloss*(.55*crest+.35*arc.x*arc.x+.19*arc.y*arc.y+.85*sliver);
        total.w+=gain*valley;
    }
    return clamp(total,float4(-.28,-.28,0.,0.),float4(.28,.28,.94,.92));
}

float3 waveInk(float3 color,float4 wake,float light){
    // Optical contrast, not opaque ink. The jade shallows remain visible.
    color*=1.-.30*wake.w;
    return color+float3(.254,.337,.287)*wake.z*(.68+.32*light);
}
#endif
