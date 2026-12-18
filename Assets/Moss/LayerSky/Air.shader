Shader "Moss/LayerSky/Air" {
Properties {
    [HideInInspector] _SkyState ("Weather",Vector)=(0,1,0,0)
    [NoScaleOffset] _CloudVein ("Convection", 3D) = "white" {}
    [NoScaleOffset] _SilkField ("Flow", 2D) = "gray" {}
}
SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-165" "DisableBatching"="True" }
 Pass {
    Name "Through the shaft"
    Tags { "LightMode"="UniversalForward" }
    Cull Off ZWrite Off ZTest Always ColorMask RGB
    Blend One OneMinusSrcAlpha
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex airVertex
    #pragma fragment airFragment
    #include "Weather.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    struct AirView {float4 pos:SV_POSITION;};
    AirView airVertex(float3 p:POSITION){
        AirView o;
        o.pos=float4(p.xy,UNITY_RAW_FAR_CLIP_VALUE,1.);
        return o;
    }
    // Viewed from below, the Great Fault reads as concentric shelves seen in
    // perspective. The wall is at a fixed location above the playable space.
    float3 daylight(float3 p,float3 v,float4 c,float time){
        float3 col=layerSkyRay(p,v);
        float nearTop=smoothstep(735.,1920.,p.y)*smoothstep(.23,.619,v.y);
        if(nearTop>.001){
            float2 pt=p.xz+v.xz*((2385.-p.y)/max(.165,v.y));
            float r=length(pt);
            float angle=atan2(pt.y,pt.x+.0001)*.15915494;
            float dist=log2(max(1.,r)*.0064);
            float4 bark=silkLevel(float2(8.*angle,dist)*float2(1.,.843),1.47);
            float2 veined=pt*.0047+float2(.00032,-.00053)*time;
            float4 glow=silkLevel(veined,1.8);
            float4 facets=silkLevel(float2(5.*angle,dist*1.378)+bark.rg*.063,1.64);
            float ring=dist*5.03+.213*(bark.r-.37)+.143*(glow.g-.764)+.031*facets.a;
            float groove=smoothstep(.54,.91,frac(ring))*(1.-smoothstep(.91,1.,frac(ring)));
            float tooth=pow(saturate(facets.g),3.)*1.213;
            float ledge=.372+.197*facets.a+.224*glow.a+.167*bark.r-.186*groove+.118*tooth;
            float3 cliffs=lerp(float3(.089,.141,.153),float3(.722,.661,.484),
                          saturate(.748-dist*.339+.217*(bark.b-.521)))*ledge;
            float shelf=.23*facets.r+.156*bark.a+.113*bark.g;
            float pit=1.-smoothstep(-.322,-.086,dist+.617*(shelf-.232));
            float lipLace=1.-smoothstep(.0,.175,abs(dist+.342+.726*(shelf-.248)));
            float north=dot(pt,float2(.00329,-.00472));
            cliffs*=.863+.432*saturate(north+.563);
            cliffs+=lipLace*float3(.461,.396,.248)*(.34+.66*bark.a);
            float3 opening=float3(1.163,1.105,.847)*(.642+.467*glow.r);
            col=lerp(col,lerp(cliffs,opening,pit),nearTop*(1.-smoothstep(1.63,3.17,dist)));
        }
        // Distant layers of pearl and blue cloud outside the physical frustum.
        float3 farP=p+v*554.;
        float4 cirrus=fluidAt(farP*float3(.00156,.00284,.00156)+float3(.00069,.000393,-.00049)*time,.48);
        float high=smoothstep(-.087,.614,v.y);
        float w=(.031+.077*high)*(1.-.53*c.w);
        float3 tint=lerp(float3(.668,.791,.855),float3(1.19,1.15,.936),cirrus.g);
        float openness=1.-.445*c.z-.392*c.w;
        float boost=lerp(.632,1.331,cirrus.r);
        return col*lerp(1.,tint*boost,.67*openness)+w*tint*cirrus.r*openness;
    }
    // Integrate to a world-space scene hit. The sample cells keep their support
    // if a moving silhouette enters the ray. Only the last interval shortens.
    half4 airFragment(AirView i):SV_Target{
        float2 uv=GetNormalizedScreenSpaceUV(i.pos);
        float z=SampleSceneDepth(uv);
        #if !UNITY_REVERSED_Z
            z=lerp(UNITY_NEAR_CLIP_VALUE,1.,z);
        #endif
        float depth=LinearEyeDepth(z,_ZBufferParams);
        float open=_SkyState.y;
        if(depth<2.1||open<.0001)return 0;
        float3 p=GetCameraPositionWS();
        float3 delta=ComputeWorldSpacePosition(uv,z,UNITY_MATRIX_I_VP)-p;
        float range=max(.001,length(delta));
        float3 v=delta/range;
        float4 c=layerClimate(p.y);
        float time=_SkyState.x;
        float sky=smoothstep(.825,.991,depth/_ProjectionParams.z);
        float3 sun=layerSunDir(p.y);
        float beam=saturate(dot(v,sun));
        float lightShaft=.131+.282*pow(beam,4.)+.58*pow(beam,28.);
        float bright=1.-c.z*.469-c.w*.42;
        float3 air=layerAirHue(c);
        float3 soft=air*lerp(float3(.716,.821,.91),float3(1.119,1.162,1.15),smoothstep(-.4,.48,v.y));
        float3 upper=lerp(float3(.783,.853,.721),float3(.283,.312,.447),c.z);
        float3 glint=lerp(float3(1.154,1.068,.792),float3(.527,.753,.965),c.z);
        float3 rgb=0;
        float haze=1.;
        float rayStart=3.6;
        float span=5.2;
        float reach=clamp(_ReachFog.w*57.,.726,1.43);
        float3 advection=float3(.423,.176,-.584)*time;
        [loop] for(int k=0;k<12;k++){
            if(rayStart>=range||haze<.024)break;
            float station=rayStart+span*.51;
            float coverage=saturate((range-rayStart)/span);
            float3 q=p+v*station;
            float3 pos=(q+advection)*float3(.00291,.00791,.00291);
            float mip=saturate(.0093*span)*1.732;
            float4 cloud=fluidAt(pos,mip);
            float slice=(q.y+cloud.b*21.+53.*sin(q.x*.00719+q.z*.00811))*.04027;
            float deck=saturate(.37+.537*sin(slice)+.315*sin(slice*.417+1.027));
            float d=smoothstep(.371,.886,cloud.r*.812+deck*.414+cloud.b*.109);
            float centre=exp2(-dot(q.xz,q.xz)*.000031);
            float edge=smoothstep(5.,28.,station);
            float local=1.-smoothstep(78.,319.,station);
            float light=streakLight(q,sun,time,1.33+mip,cloud.a);
            float shaft=light*light*smoothstep(.52,.95,light);
            float core=(pow(light,3.)+.91*shaft)*(.433+.457*centre+.34*local);
            float mass=(.00043+.0086*d*(.156+.774*deck))*reach*edge;
            mass*=1.-.53*c.x*smoothstep(.213,.798,v.y);
            float height=1.-smoothstep(-3000.,-2840.,q.y);
            float groundFog=height*exp2(-.0132*abs(q.y+3021.))*d;
            mass+=.00674*groundFog*edge;
            float atten=exp2(-span*coverage*mass);
            float albedo=saturate(.092+.423*cloud.g+.411*light+.172*centre);
            float3 cell=lerp(soft,upper,albedo*(.246+.504*bright)*(.37+.55*d));
            cell*=.517+.593*cloud.g+.217*cloud.b;
            cell+=glint*core*lightShaft*bright;
            float3 shaftsAt=glint*lightShaft*core*local*edge*(bright+.07);
            rgb+=haze*((1.-atten)*cell+span*coverage*.0038*shaftsAt);
            haze*=atten;
            rayStart+=span;
            span*=1.335;
        }
        if(sky>.0001){
            float3 veiled=rgb+daylight(p,v,c,time)*haze;
            // Shouldering is applied to the sky only. Premultiplied haze on
            // scenery must retain its correct opacity and lighting response.
            float peak=max(veiled.r,max(veiled.g,veiled.b));
            float roll=max(peak-.445,0.);
            float mapped=min(peak,.445)+roll/(1.+roll*1.875);
            rgb=lerp(rgb,veiled*(mapped/max(peak,.0001)),sky);
            haze*=1.-sky;
        }
        return half4(max(0.,rgb)*open,(1.-haze)*open);
    }
    ENDHLSL
 }
}
}
