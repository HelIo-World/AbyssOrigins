#ifndef MOSS_HERB_LOAD_GROW
#define MOSS_HERB_LOAD_GROW
// Both passes must use the identical animated vertices and sample masks.
    float _TrailView;
    struct Sprig{float4 root;float4 axis;float4 pigment;};
    StructuredBuffer<Sprig> _AllSeeds;
    StructuredBuffer<uint> _Selected;
    Screen grow(Source input,uint serial:SV_InstanceID){
        Screen o;
        uint id=_Selected[serial];
        Sprig s=_AllSeeds[id&0x00ffffffu];
        float time=_MossTime;
        #ifdef HERB_KIND
        const int kind=HERB_KIND;
        #else
        int kind=(int)round(input.tex.z);
        #endif
        float spin=s.axis.w;
        float3 up=s.axis.xyz;
        float3 p=s.root.xyz;
        float h=input.xyz.y;
        float phase=wavePhase(p,time);
        if(kind==58){
            p=fallingPetal(p,phase,spin,time,s.pigment.w);
            up=normalize(float3(cos(time*2.59+spin),sin(time*1.82+phase)+.6,cos(.47*phase+time*1.231)));
            spin+=time*1.46;
        }
        p+=_BrookOffset.xyz;
        float cs=cos(spin),sn=sin(spin);
        float3 u=SafeNormalize(cross(up,abs(up.z)<.85?float3(0,0,1):float3(1,0,0)));
        float3 v=cross(u,up);
        float3 x=u*cs-v*sn;
        float3 z=v*cs+u*sn;
        float3 local=x*input.xyz.x+up*h+z*input.xyz.z;
        float3 n=x*input.normal.x+up*input.normal.y+z*input.normal.z;
        float heightFactor=saturate(h*7.);
        float breeze=windField(phase,time,spin);
        if(kind!=58){
            float force=max(0,h)*heightFactor*breeze*s.pigment.w;
            local+=force*float3(.974,-.092,.511);
            n-=breeze*heightFactor*float3(.42,0,.275);
        }
        if(kind==58){
            float avoid=smoothstep(.321,1.42,distance(GetCameraPositionWS(),p));
            local*=avoid;
        }
        if(_TrailView>.5&&kind<=55){
            // Bend from the stem base. Preserve a continuous, solid flower,
            // even as the view crosses its petals near the traveler's feet.
            float3 away=nearestWalker(p);
            float nearFeet=1.-smoothstep(.045,.303,dot(away.xz,away.xz));
            nearFeet*=1.-smoothstep(.19,.48,abs(away.y));
            float3 toEye=GetCameraPositionWS()-p+away;
            float q=saturate(dot(toEye,away)/max(.01,dot(toEye,toEye)));
            float3 side=away-toEye*q;
            float lane=(1.-smoothstep(.03,.31,dot(side,side)))*(1.-smoothstep(.18,.46,q));
            float press=max(nearFeet,lane*.63)*heightFactor;
            float lift=max(0.,local.y);
            local.xz+=away.xz*rsqrt(.004+dot(away.xz,away.xz))*lift*(press*.672);
            local.y-=lift*(press*.723);
        }
        o.coord=p+local*s.root.w;
        o.pos=meadowClip(o.coord);
        o.norm=n;
        o.tex=input.tex;o.ao=input.ao;
        o.swatch=half4(SRGBToLinear(input.swatch.rgb)*s.pigment.xyz,1.);
        o.local=float3(heightFactor,(float)(id>>24),h);
        return o;
    }
    // Open a narrow sightline only for large silhouettes in the near field.
    // Plants level with the character retain their original sample coverage.
    uint openSight(float3 p,uint2 pixel){
        float3 eye=GetCameraPositionWS();
        float3 axis=_TravelerFoot.xyz+float3(0,.625,0)-eye;
        float3 ray=p-eye;
        float q=dot(ray,axis)/max(.001,dot(axis,axis));
        if(q>=.92)return 15u;
        float3 offset=ray-axis*q;
        float3 right=SafeNormalize(float3(axis.z,0,-axis.x));
        float x=dot(offset,right);
        float y2=max(0.,dot(offset,offset)-x*x);
        float r2=(x*x*7.72+y2*3.82)/max(.02,q*q);
        float keep=smoothstep(.026,.23,dot(ray,ray));
        keep*=1.-(1.-smoothstep(.78,1.88,r2))*(1.-smoothstep(.66,.91,q));
        if(keep>=1.)return 15u;
        float d=frac(52.9829189*frac(dot((float2)pixel,float2(.06711056,.00583715))));
        uint n=(uint)min(4.,floor(4.*keep+d));
        uint mask=n==0u?0u:n==1u?1u:n==2u?9u:n==3u?11u:15u;
        uint rot=(3u*pixel.x+pixel.y+2u)&3u;
        return ((mask<<rot)|(mask>>(4u-rot)))&15u;
    }
    uint sampleMask(Screen i){
        uint tag=(uint)round(i.local.y);
        if(tag==0u)return 0xffffffffu;
        uint2 p=(uint2)i.pos.xy;
        float jitter=frac(52.9829189*frac(dot((float2)p,float2(.06711056,.00583715))));
        float partial=((tag&127u)-1u)*(4./126.);
        uint active=(uint)min(4.,floor(partial+jitter));
        uint seed=(p.x+3u*p.y)&3u;
        uint bits=active==0u?0u:active==1u?1u:active==2u?9u:active==3u?11u:15u;
        bits=((bits<<seed)|(bits>>(4u-seed)))&15u;
        return tag>=128u?bits:15u^bits;
    }

    uint bladeCoverage(Screen i){
        uint mask=sampleMask(i);
        if(_TrailView>.5&&_ReverseBrook<.5&&i.tex.z>55.5)mask&=openSight(i.coord,(uint2)i.pos.xy);
        return mask;
    }
#endif
