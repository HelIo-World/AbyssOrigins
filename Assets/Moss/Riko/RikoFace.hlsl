#ifndef MOSS_RIKO_FACE
#define MOSS_RIKO_FACE
// The UV tracks the moving cornea in units of 28 x 32 mm. Iris size and
// colour are local to Riko. Lid closure moves the aperture over the pupil.
float3 rikoEye(Screen i, float3 L, float3 V)
{
    // Use a single converged gaze even in a three-quarter view. The dark
    // limbus, green iris and the round pupil remain separate under the lid.
    float2 q = i.tex.xy * float2(1.833,1.725);
    q += float2(.082*sign(i.local.x), -.009);
    float2 ray = clamp(headDirection(V+L).xy,-1.,1.);
    float2 uv = i.ao;
    float shade = smoothstep(.038,.258,uv.y+.024*sin(uv.x*3.14159));
    float3 sclera = lerp(float3(169,158,168),float3(253,251,248),shade);
    sclera -= float3(18,14,9)*smoothstep(.76,1.,abs(uv.x-.5)*2.);
    float t = smoothstep(-.69,.768,q.y);
    float r = length(q*float2(1.-.062*q.y,1.));
    float3 edge = lerp(float3(30,31,37),float3(77,88,49),t);
    float3 green = lerp(float3(30,54,54),float3(154,192,104),t);
    float lower = smoothstep(-.21,.88,q.y);
    float well = length((q+float2(.009,.170))*float2(1.,.969));
    float3 canopy = lerp(float3(31,47,44),float3(87,143,84),smoothstep(-.36,.59,q.y));
    green = lerp(green,canopy,inside(well,.687));
    float arc = inside(r,.893)-inside(well,.771);
    green += lower*max(0.,arc)*float3(49,32,35);
    float visibility = 1.-smoothstep(.119,.421,fwidth(r));
    float fleck = sin(q.x*22.+q.y*7.)*sin(q.x*39.-q.y*5.);
    green += float3(22,29,16)*max(0.,inside(well,.728)-inside(well,.594))*lower*(.89+.21*visibility*fleck);
    float pupil = length((q+float2(0.,.037))*float2(1.,1.034));
    float3 pigment = lerp(green,float3(18,32,32),inside(pupil,.329));
    pigment = lerp(pigment,float3(39,65,45),inside(pupil,.232)*smoothstep(.01,.253,q.y));
    float3 col = lerp(edge,pigment,inside(r,.891));
    col *= .85+.15*shade;
    col = lerp(sclera,col,inside(r,1.0));
    // Rounded sky reflection with a second, small, green-tinted catchlight.
    float2 spot = q-float2(-.627+.086*ray.x,-.457-.056*ray.y);
    float2 glimmer = q-float2(.154+.061*ray.x,-.093-.065*ray.y);
    float2 bank = q-float2(.533+.078*ray.x,.525-.084*ray.y);
    col += exp2(-15.*dot(spot,spot))*float3(37,46,52);
    col += exp2(-34.*dot(bank,bank))*float3(34,32,26);
    col = lerp(col,float3(254,255,254),.994*inside(length(spot*float2(.971,1.129)),.239));
    col = lerp(col,float3(230,249,236),.805*inside(length(glimmer),.091));
    col += float3(47,48,33)*inside(length(bank*float2(.83,1.45)),.089);
    return enamel(clamp(col,0.,255.));
}

float3 rikoLight(Screen i, float3 N, float3 L, float shadow)
{
    // Artist-controlled planes under the visor. Turn with the head, without
    // forcing the entire face into the forward shadow of the brim.
    float3 D = headDirection(L);
    float2 q = float2(i.local.x, 1.144-i.local.y)/float2(.129,.117);
    float cheek = exp2(-6.*(q.y-.312)*(q.y-.312));
    float turn = q.x * sign(D.x) * (.92-.13*cheek);
    float lateral = saturate(length(D.xz)*1.7);
    float d = (turn - D.z*.973 + .147);
    float edge = lerp(.67,.725*smoothstep(-.044,.049,d) + .275*smoothstep(-.28,.235,d),lateral);
    float temple = smoothstep(-.1,-.005,i.local.z);
    float side = smoothstep(-.35,.08,dot(N,L));
    // Keep the broad anime grouping but let the actual cheek, eyelids,
    // nose and chin turn through it. The sculpt sits under this fill.
    float front = saturate(-i.local.z*14.);
    float shape = smoothstep(-.48,.79,dot(N,L));
    float plane = smoothstep(-.33,.28,dot(N,L));
    float2 nose = q*float2(8.37,5.67)-float2(0.,1.24);
    float2 lids = float2((abs(q.x)-.45)*4.16,q.y*4.63);
    float relief = saturate(.234+.23*exp2(-dot(nose,nose))+.105*exp2(-dot(lids,lids)));
    float glow = lerp(lerp(edge,lerp(shape,plane,.229),relief),side,temple);
    float brim = 1.-smoothstep(-.608,-.225, q.y + .034*cos(13.*q.x) - .15*q.x*D.x);
    float jaw = smoothstep(.694,.988,q.y);
    float3 light = lerp(float3(.702,.62,.633),float3(1.051,1.006,.963),glow);
    light *= lerp(float3(.922,.916,.957),1.,shadow);
    light *= 1. - float3(.119,.168,.181)*brim - float3(.107,.144,.157)*jaw;
    float under = exp2(-dot(nose+float2(0.,-.36),nose+float2(0.,-.36))*2.);
    float pocket = exp2(-dot(lids+float2(0.,.719),lids+float2(0.,.719)));
    light *= 1. - float3(.123,.17,.161)*(1.-saturate(i.ao.y));
    light *= 1. - float3(.068,.083,.089)*front*(pocket+.419*under);
    light *= 1. + float3(.133,.109,.087)*front*(shape-.66);
    light += .029*exp2(-dot(nose,nose))*smoothstep(.723,.964,dot(N,L));
    return max(float3(0.,0.,0.), saturate(i.swatch.rgb)*light);
}

// Chromatic nuances stay on Riko's pale gold locks. The hero material
// already supplies the broad anisotropic lobe and the common rim treatment.
float3 rikoSilk(Screen i,float3 N,float3 L,float3 V,float shadow,float3 color)
{
    bool bang=abs(i.tex.z-23.)<.43;
    float3 q=i.local;
    float3 h=SafeNormalize(L+V);
    float3 ray=headDirection(h);
    float2 uv=i.tex.xy;
    float bend=sin(uv.y*6.2832+.63)+.43*sin(uv.y*12.566-q.x*18.);
    float centre=bang ? 1.191-.011*cos(q.x*43.) : .727-.046*sin(abs(q.x)*19.+.34);
    centre+=bang ? .016*ray.y-.011*ray.x : .079*ray.y-.032*ray.x;
    float pointY=(q.y-centre)*(bang?74.:26.);
    float flutes=cos(25.13274*uv.x+.419*bend);
    float shift=.092*flutes+.13*bend;
    float dx=pointY+shift;
    float spread=.789*exp2(-1.78*dx*dx)+.211*exp2(-7.49*(dx+.93)*(dx+.93));
    // Fade subpixel fibres while retaining the same tone at play distance.
    float coverage=1.-smoothstep(.027,.195,abs(fwidth(uv.x)));
    float fleck=cos(75.39822*uv.x+.913*bend);
    float feather=.5+.5*smoothstep(.28,.89,flutes*.73+.49*fleck);
    float floss=lerp(.647,feather,coverage);
    float atFace=saturate(dot(V,N));
    float lit=smoothstep(-.31,.727,dot(L,N));
    float flash=spread*floss*(.22+.78*atFace)*(.363+.637*lit)*(.487+.513*shadow);
    float root=bang ? smoothstep(1.181,1.243,q.y) : smoothstep(.887,1.048,q.y);
    float3 tone=lerp(float3(1.,1.,1.),float3(.951,.921,.89),root);
    tone*=1.+(.026*flutes+.014*fleck)*coverage;
    // The underside of each sheaf carries a long soft crescent rather
    // than the same specular height as the outer fibers.
    float foil=.5+.5*cos(uv.x*12.566+.65*bend+16.*q.z);
    float drift=dx+.93+.36*foil-.23*sin(27.1*q.x);
    float second=exp2(-6.8*drift*drift)*lit*floss*atFace*coverage;
    tone*=1.+(.054*(foil-.53)+.021*bend)*coverage;
    float glint = exp2(-11.*(dx+.414-.245*foil)*(dx+.414-.245*foil))*
                  coverage*atFace*smoothstep(-.03,.86,flutes)*lit;
    if(bang)tone *= lerp(float3(1.,.99,.961),float3(.86,.836,.78),root);
    return color*tone+float3(.25,.235,.178)*(flash+.46*second+.38*glint)*_Gloss;
}
#endif
