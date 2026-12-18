#ifndef MOSS_LAYER_SKY_PULSE_INCLUDED
#define MOSS_LAYER_SKY_PULSE_INCLUDED
// Sample pressure at emission time so a plume can outlive its vent.
// The interval varies by throat. A second small burp breaks the tail.
float brinePulse(float time,float vent){
    float phase=frac(time*(.1057+.0363*vent)+vent);
    float surge=smoothstep(.024,.143,phase)*(1.-smoothstep(.25,.49,phase));
    float rebound=.417*smoothstep(.484,.537,phase)*(1.-smoothstep(.557,.693,phase));
    return saturate((surge+rebound)*(.966+.067*sin(time*4.63+vent*12.41)));
}
#endif
