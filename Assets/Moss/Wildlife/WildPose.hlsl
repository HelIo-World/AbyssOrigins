#ifndef MOSS_WILD_POSE
#define MOSS_WILD_POSE
#include "Assets/Moss/Studio.hlsl"
#include "Assets/Moss/ReachLight.hlsl"
// Motion data is local to a draw. Positions, shadows and outlines take the
// same pose even for a reflected camera or a frozen field-book frame.
UNITY_INSTANCING_BUFFER_START(School)
    UNITY_DEFINE_INSTANCED_PROP(float4,_Cycle)
    UNITY_DEFINE_INSTANCED_PROP(float4,_Scent)
UNITY_INSTANCING_BUFFER_END(School)
struct Wild {
    float3 p:POSITION;
    float3 n:NORMAL;
    float4 pigment:COLOR;
    float4 skin:TEXCOORD0;  // joint, material, influence, variant
    float4 hinge:TEXCOORD1; // native pivot, species
    float4 brush:TEXCOORD2; // axial distance, cos/sin, edge
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
float2 roll2(float2 p,float a){
    float s,c;sincos(a,s,c);return float2(c*p.x-s*p.y,s*p.x+c*p.y);
}
void pose(inout Wild a){
    UNITY_SETUP_INSTANCE_ID(a);
    float4 beat=UNITY_ACCESS_INSTANCED_PROP(School,_Cycle); // age, gait, locomotion, response
    float4 hue=UNITY_ACCESS_INSTANCED_PROP(School,_Scent); // pigment, glance, visibility, wet plane or free reach
    int species=(int)round(a.hinge.w);
    int limb=(int)round(a.skin.x);
    float time=beat.x, stride=beat.y, pace=beat.z, watch=beat.w;
    float3 pivot=a.hinge.xyz;
    float3 p=a.p;
    float3 n=a.n;
    if(species<=1){
        bool large=species==0;
        float size=large?1.:.49;
        float breath=sin(2.2*time+.31*sin(1.71*time));
        float bob=(.019*breath-.030*cos(stride*2.+.441)*pace)*size;
        float hang=smoothstep(.12*size,.674*size,p.y);
        float brace=large?smoothstep(.08,.93,watch):0.;
        float close=large?smoothstep(.51,.99,watch):0.;
        float shoulderZ=a.p.z;
        p.x+=size*hang*.017*pace*sin(stride+.712);
        p.y+=hang*bob;
        if(limb>=2&&limb<=5){
            float ph=stride+((limb==2||limb==5)?0.:3.141593)+(limb>=4?-.38:.0);
            float swing=sin(ph);
            float level=1.-smoothstep(.059*size,pivot.y+.062*size,p.y);
            float clear=max(0.,cos(ph));
            float reach=(large?.197:.139)*pace;
            if(large){
                float pivoting=smoothstep(.10,.32,abs(hue.y));
                swing*=lerp(1.,-sign(pivot.x*hue.y)*.68,pivoting);
                reach*=1.-.282*brace;
            }
            p.z+=level*swing*reach;
            p.y+=level*clear*clear*reach*.563;
            p.z-=sin(3.14159*level)*clear*pace*size*.043;
            n.yz=roll2(n.yz,-swing*level*pace*.27);
            if(large){
                // Feet stay on the soil. The forelegs spread first and the
                // longer hock folds under the hip as the forequarters sink.
                bool front=limb<4;
                p.x+=sign(pivot.x)*level*brace*(front?.123:.051);
                p.z+=level*brace*(front?.179:-.103);
                p.z+=sin(level*3.14159)*brace*(front?-.051:.034);
            }
        }else if(limb==1||limb==9){
            if(limb==9){
                float shut=1.-smoothstep(.006,.021,abs(frac(time*.258+.19)-.474));
                p.y=lerp(p.y,pivot.y,.914*shut);
            }
            pivot=large?float3(0.,1.,.755):float3(0.,.515,.308);
            float sniff=sin(time*2.77)+.21*sin(time*8.41);
            float graze=smoothstep(.08,.83,sin(.691*time-.34));
            float pitch=large?lerp(.044*sniff+.034,.042+.014*breath,brace):
                (.024*sniff+.366*graze*(1.-pace))*(1.-watch)-.11*watch;
            float side=(large?.062:.166)*sin(.91*time)*(1.-watch)+hue.y;
            if(large){
                if(a.skin.w>.5){
                    float joint=a.skin.w>2.5?0.:a.skin.w>1.5?1.:1.-smoothstep(.698,.802,p.y);
                    p.y=lerp(.777,p.y,.33+.67*close);
                    float lower=joint*close*(.057+.013*sin(time*4.2));
                    p.y-=lower;p.z-=lower*.34;
                }
                p.z+=.074*brace;
                shoulderZ=.995;
            }
            p.yz=pivot.yz+roll2(p.yz-pivot.yz,pitch);
            p.xz=pivot.xz+roll2(p.xz-pivot.xz,-side);
            n.yz=roll2(n.yz,pitch);n.xz=roll2(n.xz,-side);
        }else if(limb==6){
            float sway=(large?.075:.483)*sin(2.42*time+1.611*p.z);
            p.xz=pivot.xz+roll2(p.xz-pivot.xz,sway);
            n.xz=roll2(n.xz,sway);
            p.y+=size*smoothstep(.02,.52,abs(p.z-pivot.z))*.058*sin(time*3.01+3.2*p.z);
            if(large){
                p.yz=pivot.yz+roll2(p.yz-pivot.yz,.159*brace);
                n.yz=roll2(n.yz,.159*brace);shoulderZ=pivot.z;
            }
        }else if(limb==7){
            // The bases lift first. The tips finish bending past vertical as
            // the animal braces. Side guards turn in under the crown.
            float id=abs(a.skin.w);
            float delay=saturate((.87-pivot.z)*.53);
            float sweep=smoothstep(.09+.14*delay,.866+.129*delay,watch);
            float flex=a.brush.x*a.brush.x;
            float shiver=sin(6.1*time+1.94*id+.8*flex)*.011*brace;
            float raised=a.skin.z*sweep;
            float curl=flex*sweep*(id<51.?.486-.148*delay:.088);
            float bristle=raised+curl+.024*breath+shiver;
            if(id>=100.){
                // These longer primaries swing over last, after the defensive
                // fan. The coating catches up at the tips as they extend.
                // In a confined patch keep the outer lances raised, and pull
                // their tips in if the visitor is closer than the normal standoff.
                float space=hue.w<0.?1.:saturate((hue.w-2.392)/.714);
                float draw=smoothstep(.546,.971,watch)*space;
                raised-=sweep*(1.-smoothstep(1.48,2.59,hue.w))*(hue.w<0.?0.:.972);
                float thrust=(.342+.081*sin(id*1.61))*draw;
                float curve=flex*(.124*draw-.103*sweep)+shiver*.37;
                bristle=raised+curve+.023*breath;
                p.yz=pivot.yz+(p.yz-pivot.yz)*(1.+thrust);
                p.x=pivot.x+(p.x-pivot.x)*(1.+.316*draw);
            }
            p.yz=pivot.yz+roll2(p.yz-pivot.yz,bristle);
            n.yz=roll2(n.yz,bristle+curl*.27);
            if(id>=51.&&id<100.){
                float rake=sign(pivot.x)*sweep*(id<80.?.785:.433);
                p.xz=pivot.xz+roll2(p.xz-pivot.xz,rake);
                n.xz=roll2(n.xz,rake);
            }
            shoulderZ=pivot.z;
        }else if(limb==12){
            float bounce=.032*sin(2*time+a.skin.w)+.082*pace*sin(stride*2.-.56+2.81*p.z);
            p.yz=pivot.yz+roll2(p.yz-pivot.yz,bounce);
            n.yz=roll2(n.yz,bounce);
        }else if(limb==10){
            p.y+=.017*a.brush.x*sin(time*2.72+p.x+p.z*4.21);
        }
        if(large){
            float crest=smoothstep(-.787,.967,shoulderZ);
            float front=brace*(.059-.292*crest);
            float bend=(limb>=2&&limb<=5)?smoothstep(.126,.79,a.p.y):1.;
            p.y+=front*bend;
            p.z+=brace*.103*bend;
            n.yz=roll2(n.yz,.135*brace*bend);
        }
        if(limb==0||limb==10||limb==1){
            float3 axis=large?float3(.86,.85,1.3):float3(.41,.352,.74);
            float3 stem=large?float3(0.,1.03,.035):float3(0.,.484,.057);
            float3 broad=SafeNormalize((p-stem)/(axis*axis));
            if(a.skin.y<.5)n=SafeNormalize(lerp(n,broad,large?(limb==10?.58:.348):(limb==10?.743:.287)));
        }
    }else if(species==2){
        if(limb==31){
            float side=sign(a.skin.w);
            float spread=abs(a.p.x);
            float fore=(.102+pace*(.57*sin(stride)-.14))*side;
            float tip=(.047+pace*.33*sin(stride-.931))*side;
            float bend=smoothstep(.783,1.34,spread)*tip;
            float2 wrist=float2(side*1.02,.211);
            float2 shoulder=float2(side*.2,.094);
            p.xy=wrist+roll2(p.xy-wrist,bend);
            p.xy=shoulder+roll2(p.xy-shoulder,fore);
            p.y-=.081*pace*cos(stride)*smoothstep(.04,.61,-p.z);
            n.xy=roll2(n.xy,fore+bend);
        }
        if(limb==32)p.y+=.073*sin(time*2.61)*smoothstep(.511,1.18,-p.z);
        p.y+=.071*pace*sin(stride-1.371);
    }else if(species==3){
        float tail=smoothstep(-1.4,6.,-a.p.z);
        float roll=sin(1.382*time+.743*a.p.z);
        float yaw=sin(1.382*time+.743*a.p.z+1.62);
        p.x+=tail*(1.361*roll);
        p.y+=.72*tail*cos(2.14*time+.884*a.p.z);
        p.y+=.342*p.x*p.x*sin(1.97*time+.661*p.z)*.32;
        n.xz=roll2(n.xz,-tail*yaw*.761);
        if(limb==41)p.z+=.116*sin(time*2.23)*smoothstep(.64,1.84,p.y);
    }else if(species==4){
        if(limb==53){
            float side=sign(a.skin.w);
            float raised=smoothstep(.0,.312,pace);
            float flap=(.12+raised*(.46+.24*pace)*sin(stride+abs(a.skin.w)*.452))*side;
            float2 root=float2(sign(a.skin.w)*.023,.019);
            // Tuck both pairs beneath the false leaf while it settles.
            float2 shoulder=float2(.023*side,sign(1.5-abs(a.skin.w))*.018);
            float fold=side*(1.-raised)*(abs(a.skin.w)<1.5?-1.584:-.883);
            p.xz=shoulder+roll2(p.xz-shoulder,fold);
            n.xz=roll2(n.xz,fold);
            p.xy=root+roll2(p.xy-root,flap);
            n.xy=roll2(n.xy,flap);
        }
        if(limb==52)p.z-=smoothstep(.0,.129,-p.y)*(.043*pace+.009*sin(6.78*time+a.skin.w));
        if(limb==51)p.z+=smoothstep(.034,.164,p.y)*(.014*sin(time*2.34)+.01*pace);
    }else if(species==5){
        float flex=smoothstep(-.132,.643,-a.p.z);
        float pulse=stride+5.84*a.p.z;
        p.x+=flex*.193*sin(pulse);
        n.xz=roll2(n.xz,-flex*.848*cos(pulse));
        if(limb==21)p.y+=.058*sin(stride*.738)*smoothstep(.116,.25,abs(p.x));
    }else{
        float flex=smoothstep(.106,.697,-a.p.z);
        p.x+=.211*flex*sin(stride+7.3*a.p.z);
        p.y+=.186*flex*cos(stride+4.2*a.p.z);
        p.xy*=1.+.081*sin(stride+6.91*a.p.z);
        if(limb==23)p.y+=.021*sin(time*7.14+a.skin.w+13.*a.p.z);
    }
    a.p=p*hue.z;
    a.n=n;
    a.pigment.rgb*=float3(1.+.055*hue.x,1.+.017*hue.x,1.-.057*hue.x);
}
#endif
