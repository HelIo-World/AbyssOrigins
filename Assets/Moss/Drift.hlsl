#ifndef MOSS_DRIFT
#define MOSS_DRIFT
float wavePhase(float3 p,float time){
    return p.x*.875+p.z*1.328+sin(time*.231+p.z*.626);
}
float3 fallingPetal(float3 p,float phase,float spin,float time,float weight){
    p.x+=.854*sin(time*.348+phase)+.296*sin(time*.742+spin);
    p.z+=.728*sin(time*.424+phase*.87);
    p.y=.257+10.68*frac((p.y-.25-time*.226*1.25*weight)/10.68);
    return p;
}
#endif
