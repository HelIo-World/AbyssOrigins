using UnityEngine;
using UnityEngine.SceneManagement;
using static UnityEngine.Mathf;

// Input boundary for deterministic playbacks. Batch tests pass commands
// directly to Drive and do not query or steer the user's input devices.
public sealed partial class GalleryWalk {
    sealed class Outing {
        public readonly TrailGround ground;
        public TrailMotor motor;
        public PartyTrail party;
        public readonly OrbitRig orbit;
        public float clock;
        public int landing=-1,cup;
        public float greet=-1,blend;
        public Wayfarer.PauseFrame snapshot;
        public Outing(Camera lens,TrailGround terrain=null){
            ground=terrain??new TrailGround();
            motor=new TrailMotor(ground);
            orbit=new OrbitRig(lens,ground);
        }
    }
    Outing outing;
    static Outing crossing;
    Quaternion originalFacing;
    MouseOrbit pointer;
    public bool Exploring=>mode==Presentation.Explore;
    public TrailMotor Traveler=>outing?.motor;
    public float Bearing=>outing?.orbit.Yaw??0;
    public bool Greeting=>Exploring&&outing.greet>=0;
    // Local coordinates for the fixed camera takes and animation tests only.
    // The garden camera can still enter the creek in the streamed fourth layer.
    public void Explore(float bearing=-20){
        if(studio||!FindSubject())return;
        if(!Exploring||OnLayer)StopPath();
        outing??=new Outing(lens);
        BeginHike(origin,bearing);
    }
    void BeginHike(Vector3 start,float bearing){
        elapsed=0;
        outing.clock=0;
        outing.greet=-1;
        outing.blend=0;
        outing.motor.Reset(start,bearing);
        layer?.BeforeOrbit(outing.motor.Position,focus.time);
        outing.orbit.Height=ActorHeight;
        outing.motor.Scale=TravelScale(Hero);
        if(layer!=null&&outing.landing>=0)FrameArrival(bearing);
        else outing.orbit.Reset(outing.motor.Position,bearing);
        mode=Presentation.Explore;
        pointer=default;
        paused=false;
        if(OnLayer)ShowTeam(false);
        else{
            actor.ResetRoam();
            if(guest)guest.ResetPose();
        }
        focus.exploring=true;
        PoseOutdoor(0,0);
        focus.Apply();
        FrameLandscape();
    }
    void LeaveExplore(){
        if(!Exploring)return;
        if(Team!=null)HideTeam();
        focus.exploring=false;
        actor.transform.rotation=originalFacing;
        actor.ResetRoam();
        pointer=default;
        CloseLayer();
        if(studio)outing=null;
    }
    void PackRoam(){
        if(!Exploring)return;
        if(!studio){outing.snapshot=actor.TakeFrame();outing.snapshot.paused=paused;}
        crossing=outing;
    }
    void UnpackRoam(){
        outing=crossing;crossing=null;
        mode=Presentation.Explore;
        elapsed=outing.clock;
        focus.exploring=!studio;
        focus.time=carryClock;
        if(studio){
            // A live field pose stays frozen relative to the studio origin.
            paused=true;
        }else{
            var m=outing.motor;
            actor.transform.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
            ReenterLayer();
            outing.orbit.Rebind(lens);
            paused=outing.snapshot.paused;
        }
        actor.ShowFrame(outing.snapshot);
        FitHeldView();
        focus.Apply();
        FrameLandscape();
    }
    void PoseOutdoor(float dt,float degrees){
        if(Team!=null){MoveTeam(dt,degrees);return;}
        var m=outing.motor;
        actor.transform.SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
        if(guest){SubmitGuest(dt,m.Velocity,dt>0?degrees/dt:0,outing.greet,outing.blend);return;}
        actor.Roam(dt,m.Velocity,dt>0?degrees/dt:0,outing.ground);
        if(outing.greet>=0)actor.RambleGesture(outing.greet,outing.blend);
    }
    // Move is a camera-relative stick, X right and Y forward. Orbit is the
    // displacement in degrees since the previous frame, zoom in wheel ticks.
    public void Drive(Vector2 move,bool run,Vector2 orbit,float zoom,float seconds){
        if(!Exploring||studio||paused)return;
        float dt=Clamp(seconds,0,.1f);
        if(Pulling){Winch(dt);return;}
        var m=outing.motor;
        float heading=(outing.orbit.Yaw+orbit.x)*Deg2Rad;
        float s=Sin(heading),c=Cos(heading);
        var request=new Vector2(move.x*c+move.y*s,move.y*c-move.x*s);
        float previous=m.Yaw;
        m.Step(request,run,dt);
        layer?.BeforeOrbit(m.Position,focus.time+dt);
        if(outing.greet>=0)AdvanceGreeting(dt,move.sqrMagnitude>.000001f,m.Velocity.sqrMagnitude<.000001f);
        PoseOutdoor(dt,DeltaAngle(previous,m.Yaw));
        outing.orbit.Step(m.Position,m.Velocity,m.Yaw,orbit,zoom,dt,Team);
        elapsed=outing.clock+=dt;
        focus.time+=dt;
        focus.Apply();
        FrameLandscape();
    }
    static float Axis(KeyCode positive,KeyCode negative)=>
        (Input.GetKey(positive)?1:0)-(Input.GetKey(negative)?1:0);
    static Vector2 ReadMove()=>new Vector2(Axis(KeyCode.D,KeyCode.A),Axis(KeyCode.W,KeyCode.S));
    // Sample inside the client area only. A new window size, focus change,
    // or menu starts a fresh motion, without moving the OS cursor.
    public struct MouseOrbit {
        Vector2 last;
        Vector2Int size;
        public static bool Inside(Vector2 p,int width,int height)=>
            p.x>=0&&p.y>=0&&p.x<width&&p.y<height;
        public Vector2 Sample(Vector2 p,int width,int height){
            if(!Inside(p,width,height)){this=default;return default;}
            var frame=new Vector2Int(width,height);
            Vector2 delta=size==frame?p-last:Vector2.zero;
            last=p;
            size=frame;
            // Displacement already spans one frame, unlike keyboard rates.
            return new Vector2(delta.x,-delta.y)*(216f/Max(360,height));
        }
    }
    internal Vector2 MouseLook(Vector2 p,int width,int height,float wheel,out float zoom){
        zoom=MouseOrbit.Inside(p,width,height)?wheel:0;
        return pointer.Sample(p,width,height);
    }
    Vector2 ReadLook(float dt,out float zoom){
        Vector2 degrees=new Vector2(Axis(KeyCode.RightArrow,KeyCode.LeftArrow)*105,
            Axis(KeyCode.DownArrow,KeyCode.UpArrow)*65)*dt;
        degrees+=MouseLook(Input.mousePosition,Screen.width,Screen.height,Input.mouseScrollDelta.y,out zoom);
        return Vector2.ClampMagnitude(degrees,25f);
    }
    void OnApplicationFocus(bool focused){pointer=default;resumed=true;}
    void OnDisable(){pointer=default;ReleaseSun();}
    // A stopped playhead still needs to follow window changes. Never
    // advance the spring in a held shot, including when the game loses focus.
    void FitHeldView(){
        if(studio&&guest){FitPartyStudio();return;}
        if(!Exploring)return;
        if(studio){
            if(index<6&&lens.orthographic)
                lens.orthographicSize=Max(views[index].halfHeight+Min(.04f,.003f*Abs(tilt)),.49f/Max(.2f,lens.aspect));
        }else if(paused||!Application.isFocused||Application.isBatchMode)outing?.orbit.RefreshViewport();
    }
    public void Redistribute(){
        if(studio||MapOpen)return;
        WildSeed.Renew();
        if(OnLayer)FrameLandscape();
    }
    void PlayFrame(float dt){
        FitHeldView();
        // The stream can finish even while a newly arrived player is viewing the map.
        if(OnLayer&&(paused||MapOpen||!Application.isFocused))FrameLandscape();
        if(Application.isBatchMode||!Application.isFocused){
            pointer=default;
            if(!Exploring)Tick(dt);
            return;
        }
        if(Input.GetKeyDown(KeyCode.N))RimMusic.Toggle();
        if(Pulling){
            if(Input.GetKeyDown(KeyCode.Space))FreezeMotion(!paused);
            if(Input.GetKeyDown(KeyCode.Escape)&&!Application.isEditor)Application.Quit();
            if(!paused)Drive(default,false,default,0,dt);
            return;
        }
        if(!studio&&ReadAtlas()){CancelSense();return;}
        if(!studio&&!paused&&(Input.GetKeyDown(KeyCode.LeftShift)||Input.GetKeyDown(KeyCode.RightShift)))
            Trip.TogglePace();
        if(!studio&&Input.GetKeyDown(KeyCode.B))Redistribute();
        int change=Input.GetKeyDown(KeyCode.Q)?1:0;
        if(change!=0){
            SelectHero((Hero+change+Members)%Members);
            if(Team==null)return;
        }
        if(Input.GetKeyDown(KeyCode.Tab)&&SceneManager.sceneCountInBuildSettings>=2){
            SwitchRooms();return;
        }
        if(Input.GetKeyDown(KeyCode.Escape)&&!Application.isEditor){Application.Quit();return;}
        if(Input.GetKeyDown(KeyCode.Home)){if(Exploring&&studio)StopPath();Choose(0);paused=false;return;}
        if(!studio&&Input.GetKeyDown(KeyCode.F)){
            if(Exploring){Choose(0);paused=false;}else WalkFromBrook();
            return;
        }
        if(!studio&&mode==Presentation.Fixed&&!paused&&Input.GetMouseButtonDown(0)
            &&MouseOrbit.Inside(Input.mousePosition,Screen.width,Screen.height))WalkFromBrook();
        Vector2 wish=studio?Vector2.zero:ReadMove();
        // A held direction must not undo F, Home or the user's preset
        // selection on the next frame. Re-enter on a new press.
        if(!Exploring&&wish.sqrMagnitude>0&&(Input.GetKeyDown(KeyCode.W)||Input.GetKeyDown(KeyCode.A)||
            Input.GetKeyDown(KeyCode.S)||Input.GetKeyDown(KeyCode.D)))WalkFromBrook();
        if(Input.GetKeyDown(KeyCode.Space)&&!(Exploring&&studio))FreezeMotion(!paused);
        if(Input.GetKeyDown(KeyCode.M))BeginAction();
        if(Input.GetKeyDown(KeyCode.G))BeginGesture();
        if(!studio&&Input.GetKeyDown(KeyCode.C))BeginGlide();
        if(mode!=Presentation.Fixed&&!Exploring){
            int sign=(Input.GetKeyDown(KeyCode.Period)?1:0)-(Input.GetKeyDown(KeyCode.Comma)?1:0);
            if(sign!=0)Scrub(sign/30f);
        }
        for(int i=0;i<10&&i<views.Length;i++)
            if(Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha0+(i+1)%10)))Choose(i);
        if(Input.GetKeyDown(KeyCode.RightBracket))Choose(index+1);
        if(Input.GetKeyDown(KeyCode.LeftBracket))Choose(index-1);
        if(!studio&&Exploring){
            if(Input.GetKeyDown(KeyCode.R)){
                if(!OnLayer)Explore();
                else if(outing.landing<0)WalkFromBrook();
                else VisitSite(outing.landing);
                return;
            }
            if(paused){pointer=default;return;}
            if(Input.GetKeyDown(KeyCode.E)&&InteractWithRim())return;
            Vector2 turn=ReadLook(dt,out float zoom);
            Drive(wish,Trip.Running,turn,zoom,dt);
            return;
        }
        Tick(dt);
        if(!studio){
            if(Input.GetKeyDown(KeyCode.RightArrow))Choose(index+1);
            if(Input.GetKeyDown(KeyCode.LeftArrow))Choose(index-1);
        }else{
            float h=Axis(KeyCode.RightArrow,KeyCode.LeftArrow),v=Axis(KeyCode.UpArrow,KeyCode.DownArrow);
            if(h!=0||v!=0){Turn(70f*h*dt,45f*v*dt);TrackStudio();}
        }
    }
}

// Snapshot only on room changes. No duplicate character asset or animation
// graph. Keep the running gait and the last solved pose, including contacts.
public sealed partial class Wayfarer {
    public sealed class PauseFrame {
        internal bool paused;
        internal readonly Vector3[] shift=new Vector3[Count];
        internal readonly Quaternion[] turn=new Quaternion[Count];
        internal Vector4 face;
        internal float warmth;
        internal System.Action<Wayfarer> resume;
    }
    public PauseFrame TakeFrame(){
        var state=ramble;
        var snap=new PauseFrame{face=expression,warmth=blush,resume=other=>other.ramble=state};
        for(int j=0;j<Count;j++){
            snap.shift[j]=joints[j].localPosition;
            snap.turn[j]=joints[j].localRotation;
        }
        return snap;
    }
    public void ShowFrame(PauseFrame frame){
        frame.resume(this);
        for(int i=0;i<Count;i++){
            var link=bind[i]-(parents[i]>=0?bind[parents[i]]:Vector3.zero);
            Set(i,frame.turn[i],frame.shift[i]-link);
        }
        Send(frame.face,frame.warmth);
    }
}
