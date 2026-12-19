#ifndef MOSS_POSE
#define MOSS_POSE
#if defined(WEAR_CLOTH)
// One set of palette entries for the body, its contour, mirrored image and shadow.
// The unposed position is carried separately for the painted material coordinates.
float4x4 _Wayfarer[41];
float4 _Features; // lid closure, lip closure, gaze X, gaze Y
float4 _Listening; // zero by default; cast, brow, mouth corners, asymmetry
float _RegGrip;
float _OpenLeft;
float _Posed;
float _PawBlush;

// A single three-dimensional dissolve over the whole silhouette.
// Sample the same anchored motes in the colour, ink, glass and depth
// passes so no part (including the shadow) pops in before the rest.
float4 _HomeLight;
float recallWave(float3 world){
    if(_HomeLight.w<=0)return 0;
    float3 p=world-_HomeLight.xyz;
    float3 q=p*float3(43.,36.,48.);
    float3 a=sin(q.yzx+1.54*sin(q.xzy*.72));
    float scatter=dot(a,float3(.109,.084,.106))+.057*cos(2.*q.z-q.x);
    float gap=_HomeLight.w-(.47+.09*p.y+scatter);
    clip(gap);
    return (1.-smoothstep(.63,1.,_HomeLight.w))*(.68+.32*exp2(-8.*gap));
}
void poseVertex(inout Source a){
    if(_Posed<.5)return;
    int4 j=int4(round(a.joints*255.));
    float4 w=a.influence;
    float4x4 m=_Wayfarer[j.x]*w.x;
    if(w.y>.0)m+=_Wayfarer[j.y]*w.y;
    if(w.z>.0)m+=_Wayfarer[j.z]*w.z;
    if(w.w>.0)m+=_Wayfarer[j.w]*w.w;
    float3 delta=0;
    // Choose the hand in bind space, before the arm crosses the body.
    float curl=_RegGrip*(1.-(a.xyz.x>0.?_OpenLeft:0.));
    if(a.target.w>.5)delta=a.target.xyz*(a.target.w<1.5?_Features.x:a.target.w<2.5?_Features.y:curl);
    // Lid geometry sweeps across the iris. Keep its painted radius in millimetres.
    if(abs(a.tex.z-20.)<.45)
        a.tex.xy+=delta.xy*float2(56.24297,-57.40528)-_Features.zw;
    if(abs(a.tex.z-21.)<.45)a.tex.xy+=delta.xy*float2(36.705330,-30.019212)-_Features.zw;
    if(abs(a.tex.z-31.)<.45)a.tex.xy+=delta.xy*float2(61.023387,-40.807166)-_Features.zw;
    // The two travelling companions have a recessed sclera. Its Brush UV
    // already lives in orbital space and must not slip when it retracts.
    // Both ink and skin receive the same local lift, also in depth passes.
    if (abs(_Listening.x)>.5 && (abs(a.tex.z-11.)<.5 || abs(a.tex.z-40.5)<1.)) {
        bool boy=_Listening.x<0;
        float3 t=a.xyz*1000.;
        float offset=t.x-(boy?3.6:9.);
        float side=clamp(offset/16.,-1.,1.)*_Listening.w;
        float forward=smoothstep(64.,89.,-t.z);
        float brow=smoothstep(19.,29.,t.y-(boy?846.:862.));
        float2 span=float2((abs(offset)-17.)/13.,(t.y-(boy?793.:803.))/9.);
        float corner=pow(saturate(1.-dot(span,span)),2.);
        float lift=(boy?1.77:2.62)*_Listening.y*(1.+.36*side)*brow;
        lift+=(boy?1.32:1.91)*_Listening.z*(1.+.49*side)*corner;
        delta.y+=.001*lift*forward*(1.-smoothstep(.02,.43,_Features.y));
    }
    a.xyz=mul(m,float4(a.xyz+delta,1.)).xyz;
    a.normal=SafeNormalize(mul((float3x3)m,a.normal));
    a.groom.xyz=mul((float3x3)m,a.groom.xyz);
}
float3 restDirection(float3 world){
    float3 d=TransformWorldToObjectDir(world);
    return _Posed>.5?mul(d,(float3x3)_Wayfarer[4]):d;
}
#endif
#endif
