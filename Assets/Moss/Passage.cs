using UnityEngine;
using static UnityEngine.Mathf;

// Seekable shots. No physics interpolation or accumulated pose deltas. The
// character is always an instance of the same room-scale prefab.
public sealed partial class GalleryWalk {
    public enum Presentation { Fixed, Action, Glide, Gesture, Explore }
    public Presentation mode{get;private set;}
    public float elapsed{get;private set;}
    public bool held=>paused;
    const float StartClock=7.55f;
    // elapsed stops at the last camera key. Keep the full playhead for the
    // idle tail, including frame remainders, reversible steps and room changes.
    double playhead;
    // The weather clock runs continuously while idle restarts on landing.
    float gestureClock,gesturePhase;
    static bool pending,carryPause;
    static Presentation carryMode;
    static double carryTime;
    static float carryClock,carryPhase;
    Wayfarer actor;
    Vector3 origin;
    bool found;
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ClearPending(){pending=false;crossing=null;ferry=null;passenger=0;}
    void Transfer(){
        PackRoam();
        pending=true;carryPause=paused;carryMode=mode;
        carryTime=playhead;carryPhase=gesturePhase;carryClock=mode==Presentation.Gesture?gestureClock:focus.time;
    }
    void Inherit(){
        if(!FindSubject())return;
        if(!pending){IdleNow();return;}
        pending=false;
        if(carryMode==Presentation.Explore&&crossing!=null){UnpackRoam();return;}
        if(carryMode==Presentation.Action)StartAction(carryTime);
        else if(carryMode==Presentation.Gesture)StartGesture(carryTime,carryClock,carryPhase);
        else{focus.time=carryClock;IdleNow();focus.Apply();}
        paused=carryPause;
    }
    bool FindSubject(){
        if(found&&actor)return true;
        if(!focus)focus=GetComponent<Focus>();
        if(!lens)lens=GetComponent<Camera>();
        if(!focus||!focus.subject||!lens)return false;
        actor=focus.subject.GetComponent<Wayfarer>();
        if(!actor||!actor.Ready)return false;
        origin=actor.transform.position;
        originalFacing=actor.transform.rotation;
        found=true;
        return true;
    }
    public void BeginAction()=>StartAction(0);
    void StartAction(double time){
        if(!FindSubject())return;
        if(Exploring&&studio)StopPath();
        int slot=studio&&index<6?index:0;
        Choose(slot);
        mode=Presentation.Action;
        paused=false;PlayTo(time,true);
    }
    public void BeginGlide(){
        if(studio||!FindSubject())return;
        Choose(0);mode=Presentation.Glide;
        paused=false;Seek(0);
    }
    public void BeginGesture(){
        if(Exploring){
            if(!studio){
                if(!Greeting){outing.greet=0;outing.blend=0;}
                paused=false;return;
            }
            StopPath();
        }
        if(!FindSubject())return;
        float phase=mode==Presentation.Gesture&&playhead>=Wayfarer.GestureDuration
            ? (float)playhead-Wayfarer.GestureDuration : focus.time-StartClock;
        StartGesture(0,focus.time,phase);
    }
    void StartGesture(double time,float clock,float phase){
        // Leave fixed cameras and manual studio turns untouched. A moving shot
        // first returns to its preset and the actor's original footprint.
        if(mode==Presentation.Action||mode==Presentation.Glide)Choose(index);
        gestureClock=clock;gesturePhase=phase;
        mode=Presentation.Gesture;
        paused=false;PlayTo(time,true);
    }
    public void StopPath(){
        LeaveExplore();
        mode=Presentation.Fixed;
        elapsed=0;playhead=0;
        if(actor){
            actor.transform.position=origin;
            IdleNow();
            if(guest){guest.ResetPose();SubmitGuest(0,Vector3.zero,0,-1,0);RememberGuest();}
            focus.Apply();
        }
    }
    void IdleNow(bool atEnd=false){
        float t=focus.time-StartClock;
        actor.Idle(atEnd?Max(0,t-Wayfarer.Duration):t,atEnd);
    }
    public void Scrub(float by){
        if(mode==Presentation.Fixed||Exploring||!FindSubject())return;
        paused=true;PlayTo(playhead+by,true);
    }
    public void Tick(float dt){
        if(Exploring){Drive(Vector2.zero,false,Vector2.zero,0,dt);return;}
        if(!FindSubject())return;
        if(mode==Presentation.Fixed){
            if(!paused)focus.time+=dt;
            IdleNow();
        }else if(paused||dt==0)FramePath(false);
        else PlayTo(playhead+dt,false);
        VisitGuest();
    }
    public void Seek(float seconds){
        if(mode==Presentation.Fixed||Exploring||!FindSubject())return;
        PlayTo(seconds,true);
    }
    void PlayTo(double seconds,bool reset){
        playhead=System.Math.Max(0d,seconds);
        float t=(float)playhead,previous=elapsed;
        bool action=mode==Presentation.Action,gesture=mode==Presentation.Gesture;
        float limit=action?Wayfarer.Duration:gesture?Wayfarer.GestureDuration:CurrentRun.Seconds;
        elapsed=Min(t,limit);
        focus.time=(gesture?gestureClock:StartClock)+t;
        bool moved=reset||previous!=elapsed;
        if(action){
            if(moved)actor.transform.position=origin+actor.transform.rotation*Wayfarer.Along(Wayfarer.Root(elapsed));
            if(t<=Wayfarer.Duration)actor.Sample(elapsed);
            else IdleNow(true);
        }else if(gesture){
            if(t<=limit)actor.CueGesture(elapsed,gesturePhase);
            else actor.Idle(t-limit);
        }else IdleNow();
        FramePath(moved);
        VisitGuest();
        focus.Apply();
    }
    void TrackStudio(){
        if(mode!=Presentation.Action||!studio)return;
        // Called after Turn as well as on every pose. Recompute from rest.
        Turn(0,0);
        if(!guest)transform.position+=actor.transform.position-origin;
    }
    static float Soft(float a,float b,float t)=>SmoothStep(0,1,InverseLerp(a,b,t));
    void Follow(float t){
        // Dolly across the direction of travel, with space in front of the
        // gaze. Hold a level horizon and filter out the heel-to-toe bob.
        float lower=Soft(.18f,2.11f,t),walk=Soft(1.27f,5.389f,t);
        float smile=Soft(5.42f,8.262f,t);
        float yaw=14.7f+lower*16.6f+walk*31.6f-smile*47.1f;
        float radius=2.322f+lower*.315f+.123f*walk-.993f*smile;
        float elevation=7.14f+1.05f*lower+5.98f*walk-8.88f*smile;
        float height=.592f-.007f*lower+.237f*smile;
        float ahead=.094f+.063f*lower-.061f*smile;
        Vector3 center=actor.transform.position+Vector3.up*height;
        Vector3 boom=Quaternion.Euler(elevation,-yaw,0)*Vector3.back;
        Vector3 eye=center+boom*radius;
        Vector3 direction=(center-eye).normalized;
        Vector3 focusPoint=center+Vector3.Cross(Vector3.up,direction)*ahead;
        transform.SetPositionAndRotation(eye,Quaternion.LookRotation(focusPoint-eye,Vector3.up));
        lens.orthographic=false;
        float nominal=32.66f+.98f*lower-1.03f*walk-5.911f*smile;
        lens.fieldOfView=CurrentRun.Frame(lens,nominal);
    }
}

