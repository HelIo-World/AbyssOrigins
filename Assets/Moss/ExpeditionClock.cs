using UnityEngine;
using static UnityEngine.Mathf;

// One expedition, one clock. This is separate from animation, physics,
// presentation scrubbing and time spent compiling/loading a scene.
public sealed class ExpeditionClock {
    public const int DaySeconds=48*60;
    const int SecondsPerMinute=DaySeconds/1440;
    double seconds=8*60*SecondsPerMinute;
    public int Day=>1+(int)(seconds/DaySeconds);
    public int Minute=>(int)(seconds%DaySeconds/SecondsPerMinute);
    public float Hour=>(float)(seconds%DaySeconds*24.0/DaySeconds);
    public void Tick(double dt){
        if(dt>0&&!double.IsInfinity(dt))seconds+=dt;
    }
    // Development preview. Use actual time of day, including the day wrap.
    public void NextLight(){
        double m=seconds%DaySeconds/SecondsPerMinute;
        int next=m<345?345:m<480?480:m<720?720:m<990?990:m<1170?1170:m<1380?1380:1785;
        Tick((next-m)*SecondsPerMinute);
    }
    static float Fade(float a,float b,float x){
        float k=Clamp01((x-a)/(b-a));
        return k*k*(3-2*k);
    }
    public Vector4 Spectrum(float exposure){
        float h=Hour;
        float dawn=Fade(5,7,h),sunset=Fade(19,21,h);
        float early=Fade(4.75f,6.24f,h)*(1-Fade(6.24f,8.75f,h));
        float gold=Fade(16.4f,19.32f,h)*(1-Fade(19.32f,21,h));
        float slant=Fade(12,17,h)*(1-sunset)+.32f*dawn*(1-Fade(7,12,h));
        return new Vector4(1-dawn+sunset,gold,early,slant)*exposure;
    }
    public Vector2 Deflection(float exposure){
        float h=Hour;
        // Ambient light still falls in from the throat at night.
        float travel=Fade(4.5f,6.2f,h)*(1-Fade(6.2f,12,h))-Fade(12,19,h)*(1-Fade(19,21.5f,h));
        return exposure*new Vector2(travel*.59f,travel*.23f);
    }
}

public sealed partial class GalleryWalk {
    Light daylight;
    Quaternion midday;
    float shadowDepth;
    static readonly int spectrumId=Shader.PropertyToID("_DayCycle");
    static readonly int offsetId=Shader.PropertyToID("_ShaftDrift");
    bool resumed;
    void WorldFrame(){
        if(PrologueInput(Time.unscaledDeltaTime))return;
        if(!Application.isBatchMode&&Application.isFocused){
            StepSun(resumed?0:Time.unscaledDeltaTime,Input.GetKeyDown(KeyCode.F6));
            resumed=false;
        }
        PlayFrame(Min(.1f,Time.deltaTime));
    }
    public void StepSun(double seconds,bool preview=false){
        if(studio||paused||MapOpen)return;
        if(preview)Trip.Clock.NextLight();
        else Trip.Clock.Tick(seconds);
        ApplySun();
    }
    void ApplySun(){
        var clock=Trip.Clock;
        float open=studio?0:OnLayer?1-.88f*Descent.Near(Station,Descent.Cave,92,152):1;
        var blend=clock.Spectrum(open);
        var tilt=clock.Deflection(open);
        Shader.SetGlobalVector(spectrumId,blend);
        Shader.SetGlobalVector(offsetId,new Vector4(tilt.x,tilt.y,0,0));
        if(studio)return;
        if(!daylight){
            daylight=RenderSettings.sun;
            if(!daylight)return;
            midday=daylight.transform.rotation;
            shadowDepth=daylight.shadowStrength;
        }
        // Work relative to the authored light, never accumulate rotations.
        Vector3 baseRay=midday*Vector3.forward;
        Vector3 azimuth=Quaternion.AngleAxis(tilt.x*99,Vector3.up)*baseRay;
        azimuth.y*=1-.52f*Abs(tilt.x)/.59f;
        daylight.transform.rotation=Quaternion.FromToRotation(baseRay,azimuth)*midday;
        daylight.shadowStrength=shadowDepth*(1-.53f*blend.x);
    }
    void ReleaseSun(){
        if(daylight){
            daylight.transform.rotation=midday;
            daylight.shadowStrength=shadowDepth;
            daylight=null;
        }
        Shader.SetGlobalVector(spectrumId,Vector4.zero);
        Shader.SetGlobalVector(offsetId,Vector4.zero);
    }
}
