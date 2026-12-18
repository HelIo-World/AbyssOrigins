#ifndef MOSS_DETAIL_COVERAGE
#define MOSS_DETAIL_COVERAGE
// Zero is a normal opaque draw. In a pair the sign selects complementary
// samples of the same pixel. With 4x MSAA a 50/50 mix never leaves holes or
// a doubled edge. For a single-sampled target sample zero acts as a dither.
// No frame index: no temporal flicker when the camera stands still.
uint detailCoverage(float mixValue,float2 pixel){
    if(mixValue==0.)return 0xffffffffu;
    uint2 p=(uint2)pixel;
    float residual=frac(52.9829189*frac(dot((float2)p,float2(.06711056,.00583715))));
    uint count=(uint)floor(saturate(abs(mixValue))*4.+residual);
    uint rotate=(p.x+3u*p.y)&3u;
    uint bits=count==0u?0u:count==1u?1u:count==2u?9u:count==3u?11u:15u;
    bits=((bits<<rotate)|(bits>>(4u-rotate)))&15u;
    bits*=0x11111111u;
    return mixValue<0.?~bits:bits;
}
#endif
