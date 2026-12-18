Shader "Moss/Costume" {
 Properties { [NoScaleOffset] _Twine ("Costume masks", 2D) = "gray" {}
    [NoScaleOffset] _Cheek ("Facial turn",2D) = "gray" {}
    [NoScaleOffset] _Companions ("Caravan face, fringe and cap",2D) = "gray" {}
 }
 SubShader {
 Tags{"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 HLSLINCLUDE
 #define WEAR_CLOTH 1
 #include "Studio.hlsl"
 ENDHLSL
 Pass {
    Name "Color"
    Tags{"LightMode"="UniversalForward"}
    Cull Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment render
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
    #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_HIGH
    #include "Finish.hlsl"
    #include "ReachLight.hlsl"
    #include "Riko/RikoFace.hlsl"
    #include "Lightwell.hlsl"
    #include "Caravan/Paint.hlsl"
    float3 gardenLight(float3 art,Screen i,float3 N,float3 V,Light lamp){
        float3 pos=i.coord;
        float3 L=lamp.direction;
        float3 back=irradiance(pos,N);
        float3 sky=float3(.11,.13,.161)+.56*back;
        float3 bleached=.6*dot(back,float3(.35,.43,.22))+.4*back;
        float d=saturate(lamp.shadowAttenuation*sunspells(pos,L));
        float3 key=float3(1.102,1.059,.979);
        float3 shade=float3(.714,.762,.822)+bleached*float3(.94,.835,.701);
        // Thin outlines can still extrapolate by a few ulps. A negative
        // colour under sqrt would poison HDR filtering before tone mapping.
        float3 pigment=saturate(i.swatch.rgb);
        float3 response=sqrt(pigment);
        float3 local=i.local;
        int kind=(int)round(i.tex.z);
        bool face=(kind>=40&&kind<=44)||kind==1||kind==11||kind==12||kind==20||kind==21||kind==22||(kind>=31&&kind<=33);
        float g=face?.53:1.;
        float lateral=1.-smoothstep(.14,.693,saturate(dot(N,V)));
        float edge=pow(1.-max(.02,saturate(dot(N,V))),2.);
        float s=saturate(.29+.71*dot(L,N));
        float3 result=art*lerp(1.,lerp(shade,key,d*(.64+.36*s)),g);
        if(kind==2||kind==3){
            result=lerp(result,art*float3(1.054,.997,.986),.32);
        }
        if(!face){
            float sheen=.147+.26*step(7.5,kind);
            float rim=pow(saturate(.448+dot(N,L)*.713),1.31)*lateral*(.23+.77*d);
            result+=sheen*rim*response*float3(1.,.975,.786);
            result+=sky*edge*response*.242;
            result+=back*float3(.139,.217,.171)*(1.-s)*pigment;
            result*=.844+.156*smoothstep(.0,.19,local.y);
        }
        float openness=saturate(.73*back.g+.19*back.b+.12);
        float3 daylight=lerp(float3(.951,.989,1.061),float3(1.053,1.023,.957),saturate(d+.16*openness));
        result*=lerp(1.,daylight,_Relight.y*(face?.54:1.));
        if(_SkyFacts.w>.5&&_ReverseBrook<.5){
            float4 medium=airIntegral(pos);
            result=result*medium.a+medium.rgb;
        }
        return result;
    }
    half4 render(Screen i):SV_Target {
        waterLimit(i.coord);
        i.swatch.rgb=saturate(i.swatch.rgb);
        float3 p=i.coord;float3 N=SafeNormalize(i.norm);float3 cam=gladeView(p);
        Light light=GetMainLight(TransformWorldToShadowCoord(p));
        float3 L=light.direction;
        float nl=dot(N,L);
        float3 base=i.swatch.rgb;
        float shade=(.53+.47*smoothstep(-.25,.12,nl))*(.88+.12*smoothstep(-.45,.91,nl));
        float shadow=light.shadowAttenuation;
        int part=(int)round(i.tex.z);
        float3 tint=lerp(float3(.87,.88,.98),float3(1.025,1.003,.983),smoothstep(-.4,.25,nl));
        float3 lit=base*shade*tint*(.68+.32*shadow);
        if(part==1)lit=faceLight(base,i,N,L,shadow);
        if(part==11||part==12)lit=base;
        if(part==20)lit=vision(i.tex.xy,i.ao);
        if(_Finish>.5)lit=clothLight(i,N,cam,light);
        if(_Finish<=.5&&(part==31||part==33))lit=regSurface(i,N,cam,L,shadow,lit);
        if(part==21)lit=rikoEye(i,L,cam);
        if(part==22)lit=rikoLight(i,N,L,shadow);
        if(part==23||part==24)lit=rikoSilk(i,N,L,cam,shadow,lit);
        if(part>=40)lit=paintCaravan(i,part,N,cam,light,lit);
        if(part==1&&_PawBlush>0.&&_Posed>.5){
            float2 cheek=float2(abs(i.local.x)-.069,i.local.y-.751)/float2(.028,.015);
            float warmth=saturate(_PawBlush)*exp(-1.34*dot(cheek,cheek))*smoothstep(.03,.091,-i.local.z);
            lit*=lerp(float3(1.,1.,1.),float3(1.105,.836,.828),warmth);
        }
        if(_Beauty<.5)lit=float3(.86,.79,.68)*(.213+.409*saturate(nl)+.31*saturate(.56+.43*N.y))*(.7+.3*shadow);
        if(_Beauty>.5&&_TravelerRight.w>.5)lit=gardenLight(lit,i,N,cam,light);
        if(_ReachFog.w>0.){
            // A little sky hits the fur, armour and hair. Keep the eyes'
            // local contrast in blue ice, or the lead characters disappear.
            float3 rim=pow(saturate(1.-dot(N,cam)),3.)*saturate(nl+.15)*float3(.065,.081,.094);
            float keep=part==20||part==21||part==11?.74:part==1?.28:.09;
            lit=lerp(reachAir(lit+rim,p),lit,keep);
        }
        return half4(clamp(lit,0.,3.2),1);
    }
    ENDHLSL
 }
 Pass {
    Name "Depth"
    Tags{"LightMode"="DepthOnly"}
    Cull Off ColorMask R
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment onlyDepth
    ENDHLSL
 }
 Pass {
    Name "Normal"
    Tags{"LightMode"="DepthNormals"}
    Cull Off
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex skin
    #pragma fragment flatNormal
    ENDHLSL
 }
 Pass {
    Name "Shadow"
    Tags{"LightMode"="ShadowCaster"}
    Cull Off ColorMask 0
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex forShadow
    #pragma fragment nullColor
    ENDHLSL
 }
 }
}
