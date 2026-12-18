#if !UNITY_EDITOR
using System;
using System.IO;
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using System.Linq;
using Mode=GalleryWalk.Presentation;

// Explicit batch-only release check. No desktop capture, input or file open dialogs.
// Only the camera's own render target can be read and all output is local.
public sealed partial class PlayerProof:MonoBehaviour{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch(){
        if(!Application.isBatchMode)return;
        var args=Environment.GetCommandLineArgs();
        if(!args.Contains("-dawnProof")&&!args.Contains("-expeditionProof")&&!args.Contains("-layerProof"))return;
        var go=new GameObject("Batch validation");
        DontDestroyOnLoad(go);
        go.AddComponent<PlayerProof>();
    }
    int errors,playbackChecks,gestureChecks;
    string folder,stage="startup";
    void ReadLog(string line,string trace,LogType type){
        if(type==LogType.Error||type==LogType.Exception||type==LogType.Assert)errors++;
    }
    void OnEnable(){Application.logMessageReceived+=ReadLog;}
    void OnDisable(){Application.logMessageReceived-=ReadLog;}
    void Update(){
        if(Time.realtimeSinceStartup>200f){Debug.LogError("ORIGIN batch timed out / "+stage);Application.Quit(10);}
    }
    void Check(bool valid,string detail){
        // ReadLog counts each failed check once, along with engine errors.
        if(!valid)Debug.LogError("ORIGIN failed "+stage+" / "+detail);
    }
    IEnumerator Start(){
        // A failed scene load, bind or PNG write must not strand a batch player.
        var run=Run();
        while(true){
            bool more;
            try{more=run.MoveNext();}
            catch(Exception ex){
                Debug.LogError("ORIGIN failed "+stage+" / "+ex);
                Debug.Log("ORIGIN finished checks / "+errors+" errors");
                Application.Quit(3);more=false;
            }
            if(!more)yield break;
            yield return run.Current;
        }
    }
    IEnumerator Run(){
        Debug.Log("ORIGIN player "+Application.unityVersion+" "+SystemInfo.graphicsDeviceName+" "+SystemInfo.graphicsDeviceType+" "+Application.isBatchMode);
        if(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null){
            Debug.LogError("ORIGIN no GPU available");Application.Quit(12);yield break;
        }
        folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Player"));
        Directory.CreateDirectory(folder);
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;
        if(Environment.GetCommandLineArgs().Contains("-layerProof")){
            var seq=Tour();
            while(seq.MoveNext())yield return seq.Current;
            yield break;
        }
        if(Environment.GetCommandLineArgs().Contains("-expeditionProof")){
            folder=Path.GetFullPath(Path.Combine(Application.dataPath,"..","..","Proof","Expedition","Player"));
            Directory.CreateDirectory(folder);
            yield return null;
            var props=new MaterialPropertyBlock();
            foreach(int id in new[]{1,2}){
                var nav=Camera.main.GetComponent<GalleryWalk>();
                nav.Choose(0);
                Check(nav.SelectHero(id),"party selection");
                var actor=nav.Alternate as ExpeditionActor;
                var detail=nav.CurrentActor.GetComponent<TravelerDetail>();
                Check(actor&&actor.mantle==(id==1)&&actor.joints.Length==Wayfarer.Count,"body and joints");
                Check(detail&&detail.close&&detail.walk&&detail.hill,"three mesh levels");
                nav.FreezeMotion(true);
                Save(Camera.main,nav.Explorer+"Stand",1600,900);
                nav.BeginGesture();
                for(int i=0;i<86;i++)nav.Tick(1f/60f);
                nav.FreezeMotion(true);
                actor.paint[0].GetPropertyBlock(props);
                var palette=props.GetMatrixArray("_Wayfarer");
                var face=props.GetVector("_Features");
                var response=props.GetVector("_Listening");
                Check(palette!=null&&palette.Length==Wayfarer.Count&&face.y>.1f,"greeting");
                for(int i=0;i<3;i++){
                    if(i!=0){
                        nav.SwitchRooms();
                        yield return null;yield return null;
                        nav=Camera.main.GetComponent<GalleryWalk>();
                    }
                    Check(nav.studio==(i==1)&&nav.CurrentActor==actor.transform&&nav.Hero==id,"same actor across rooms");
                    actor.paint[0].GetPropertyBlock(props);
                    Check(props.GetMatrixArray("_Wayfarer").SequenceEqual(palette)&&
                          props.GetVector("_Features")==face&&props.GetVector("_Listening")==response,"same posed bones and face");
                    Save(Camera.main,nav.Explorer+new[]{"Garden","Studio","Return"}[i],1600,900);
                }
                nav.StopPath();
            }
            // Freeze the live motor in mid-run. Inspect the renderer that
            // actually reached each room, including the restored native rig.
            foreach(int id in new[]{2,0}){
                var nav=Camera.main.GetComponent<GalleryWalk>();
                Check(nav.SelectHero(id),"stride selection");
                nav.Explore(180);
                for(int step=0;step<103;step++)nav.Drive(Vector2.up,step>=37,Vector2.zero,0,1f/60f);
                Check(nav.Traveler.Velocity.magnitude>1.2f,"running sample");
                nav.FreezeMotion(true);
                Matrix4x4[] pose=null;
                Vector4 expression=default;
                float grip=0;
                for(int i=0;i<3;i++){
                    if(i!=0){
                        nav.SwitchRooms();
                        yield return null;yield return null;
                        nav=Camera.main.GetComponent<GalleryWalk>();
                    }
                    Check(nav.Exploring&&nav.studio==(i==1)&&nav.Hero==id&&nav.held,"held run in both rooms");
                    var hero=nav.CurrentActor;
                    var body=id==0?hero.GetComponent<Wayfarer>().body:hero.GetComponent<ExpeditionActor>().paint[0];
                    body.GetPropertyBlock(props);
                    var live=props.GetMatrixArray("_Wayfarer");
                    Check(live.Length==Wayfarer.Count,"run palette");
                    if(i==0){
                        pose=live;expression=props.GetVector("_Features");grip=props.GetFloat("_RegGrip");
                        if(id==2)Check(grip>.75f,"closed running glove");
                    }else{
                        float worst=0;
                        for(int j=0;j<live.Length;j++)for(int k0=0;k0<16;k0++)
                            worst=Mathf.Max(worst,Mathf.Abs(live[j][k0]-pose[j][k0]));
                        Check(worst<.00001f&&props.GetVector("_Features")==expression&&
                            props.GetFloat("_RegGrip")==grip,"held run palette, gaze and grip");
                        Debug.Log($"ORIGIN held run {nav.Explorer} studio={nav.studio} max delta={worst:G3}");
                    }
                    Save(Camera.main,nav.Explorer+"Run"+new[]{"Garden","Studio","Return"}[i],1440,810);
                }
                nav.FreezeMotion(false);
                nav.Drive(Vector2.up,true,Vector2.zero,0,1f/60f);
                Check(nav.Traveler.Velocity.magnitude>1.2f,"resume run");
                nav.StopPath();
            }
            Check(Camera.main.GetComponent<GalleryWalk>().SelectHero(0),"return to Nanachi");
            Debug.Log("ORIGIN party finished / "+errors+" errors");
            Application.Quit(errors==0?0:3);
            yield break;
        }
        int k=0;
        foreach(var next in new[]{0,1,0,1,0,1,0}){
            stage="load "+k+" / "+(next==0?"Dawn":"Study");
            // Round trips check idle tails, mid-stride and the held gesture.
            // Inspect the inherited state before Choose, FreezeMotion or Seek.
            if(k>0)Camera.main.GetComponent<GalleryWalk>().SwitchRooms();
            else if(next!=SceneManager.GetActiveScene().buildIndex)SceneManager.LoadScene(next);
            yield return null;yield return null;
            var cam=Camera.main;
            var nav=cam.GetComponent<GalleryWalk>();
            var focus=cam.GetComponent<Focus>();
            var d=focus.subject.GetComponent<TravelerDetail>();
            var rig=focus.subject.GetComponent<Wayfarer>();
            Check(SceneManager.GetActiveScene().buildIndex==next&&nav.studio==(next==1)&&focus.studio==nav.studio,"wrong room");
            Check(nav.views.Length==(next==0?22:10),"preset count "+nav.views.Length);
            Check(d.close&&d.hill&&d.walk,"missing detail mesh");
            if(!rig||!rig.Ready||!rig.ground)throw new InvalidDataException("Missing bind or terrain");
            if(next==0){
                Check(Sunwell.active&&Planting.active&&Planting.active.groups.Count==12,"garden buffers");
            }else Check(!Sunwell.active&&!Planting.active,"garden leaked into studio");
            Debug.Log("ORIGIN switch "+k+" / "+SceneManager.GetActiveScene().name+" / "+nav.views.Length+" / "+d.close.vertexCount);
            if(k==1||k==2){
                stage=k==1?"Tab after glide to Study":"Tab after action to Dawn";
                CheckMoment(nav,cam,focus,rig,k==1?Mode.Fixed:Mode.Action,false);
            }
            if(k==2){
                nav.Scrub(-frame);
                Playback(nav.elapsed==Wayfarer.Duration&&Mathf.Approximately(focus.time,clock-frame),"inherited idle step");
                nav.Scrub(frame);
                CheckMoment(nav,cam,focus,rig,Mode.Action,false);
                PauseAt(nav,cam,focus,rig,Mode.Action,3.55f);
                Packed(cam,"action-dawn",1424,750,true);
            }
            if(k==3||k==4){
                stage="Tab to "+SceneManager.GetActiveScene().name;
                CheckMoment(nav,cam,focus,rig,Mode.Action,!nav.studio);
                if(k==3){
                    Packed(cam,"action-study",1424,750,true);
                    stage="C in Study";nav.BeginGlide();
                    Playback(nav.mode==Mode.Action&&nav.held&&nav.elapsed==mark,"glide must stay in the garden");
                }else FinishAndReset(nav,cam,focus,rig,Wayfarer.Duration);
            }
            if(k<2||k==4){
                nav.FreezeMotion(true);focus.time=7.55f;nav.Tick(0);focus.Apply();
            }
            if(k<2){
                foreach(int n in Enumerable.Range(0,nav.views.Length)){
                    stage="preset "+n+" / "+nav.views[n].title;
                    nav.Choose(n);
                    yield return null;
                    Check(nav.index==n,"selected "+nav.index);
                    // Force the same packed HDR path as the Windows backbuffer.
                    // An ARGB32 screenshot alone can hide NaNs that break bloom.
                    Packed(cam,nav.views[n].title,1424,750,k==0&&(n==0||n==3));
                    if(k==0&&new[]{0,1,2,3,4,5,6,7,8,9}.Contains(n))
                        Save(cam,nav.views[n].title,1920,1080);
                    if(k==1&&new[]{0,1,4,5,6,9}.Contains(n))
                        Save(cam,"studio-"+n,1440,1080);
                }
                stage=k==0?"glide tail in Dawn":"action tail in Study";
                if(k==0)nav.BeginGlide();else nav.BeginAction();
                float limit=k==0?CurrentRun.Seconds:Wayfarer.Duration;
                nav.Seek(limit+1.25f);nav.FreezeMotion(true);
                Playback(nav.elapsed==limit&&Mathf.Approximately(focus.time,7.55f+limit+1.25f),"seek past last camera key");
                Remember(nav,cam,focus,rig);
            }
            if(k==4){
                nav.Choose(0);Save(cam,"return",1920,1080);
                nav.FreezeMotion(false);
                yield return null;yield return null;
                Check(focus.time>7.55f,"clock did not resume");
                nav.FreezeMotion(true);focus.time=10.34f;nav.Tick(0);focus.Apply();
                Save(cam,"breeze",1280,720);
                // Destroy releases the float readback at the end of the frame.
                yield return null;
                Packed(cam,"wind",1280,720,false);
                yield return null;
                Packed(cam,"wide",1920,1080,false);
                yield return null;
                Packed(cam,"resize",1571,891,false);
                yield return null;
                Packed(cam,"tall",900,1000,false);
                yield return null;
                nav.FreezeMotion(false);
                for(int j=0;j<5;j++){
                    focus.time=9.13f+j*1.293f;nav.Tick(0);focus.Apply();
                    Packed(cam,"moving-"+j,1424,750,false);
                    yield return null;
                }
                // Exercise both sides of the former 523 px pop on real targets.
                foreach(var size in new[]{(1280,720,151),(1424,750,145),(1920,1080,86)}){
                    nav.BeginGlide();nav.FreezeMotion(true);
                    foreach(int frame in new[]{size.Item3-1,size.Item3}){
                        nav.Seek(frame/60f);
                        Packed(cam,"approach-"+size.Item1+"-"+frame,size.Item1,size.Item2,false);
                        Check(d.shown==0&&d.body.sharedMesh==d.close&&d.ink.sharedMesh==d.close,"continuous costume across approach");
                        yield return null;
                    }
                }
                PauseAt(nav,cam,focus,rig,Mode.Glide,12.75f);
                Packed(cam,"glide",1424,750,true);
                FinishAndReset(nav,cam,focus,rig,CurrentRun.Seconds);
                yield return null;
                HoldGesture(nav,cam,focus,rig);
                Packed(cam,"gesture-dawn",1424,750,true);
            }
            if(k==5||k==6){
                stage="G Tab to "+SceneManager.GetActiveScene().name;
                VerifyGesture(nav,focus,rig);
                if(k==5){
                    Packed(cam,"gesture-study",1424,750,true);
                    ReplayGesture(nav,cam,focus,rig);
                }else FinishGesture(nav,cam,focus,rig);
            }
            k++;
        }
        yield return null;
        Debug.Log("ORIGIN playback "+playbackChecks+" checks / "+Wayfarer.Count+" joints / Dawn-Study-Dawn");
        Debug.Log("ORIGIN gesture "+gestureChecks+" checks / "+Wayfarer.Count+" joints / Dawn-Study-Dawn");
        Debug.Log("ORIGIN finished checks / "+errors+" errors");
        Application.Quit(errors==0?0:3);
    }
    const float frame=1f/30f;
    readonly Matrix4x4[] pose=new Matrix4x4[Wayfarer.Count];
    Vector4 face;
    GalleryWalk.Seat shot;
    float mark,clock,blush;
    void Playback(bool valid,string detail){playbackChecks++;Check(valid,detail);}
    static bool SameView(Camera cam,GalleryWalk.Seat seat)=>
        cam.transform.position==seat.eye&&Quaternion.Angle(cam.transform.rotation,seat.rotation)<.1f&&
        cam.orthographic==seat.orthographic&&Mathf.Approximately(cam.orthographic?cam.orthographicSize:cam.fieldOfView,
            seat.orthographic?seat.halfHeight:seat.fov);
    void Remember(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig){
        mark=nav.elapsed;clock=f.time;shot=new GalleryWalk.Seat("",cam);face=rig.expression;blush=rig.blush;
        for(int j=0;j<pose.Length;j++)pose[j]=rig.Joint(j);
    }
    int FirstChangedJoint(Wayfarer rig){
        int j=0;
        while(j<pose.Length&&pose[j].Equals(rig.Joint(j)))j++;
        return j;
    }
    void CheckMoment(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig,Mode mode,bool sameView,bool held=true){
        float expected=mode==Mode.Fixed?0:mark;
        Playback(nav.held==held&&nav.mode==mode&&nav.elapsed==expected&&f.time==clock,
            $"{mode} at {expected} clock {clock} hold {held} / got {nav.mode} {nav.elapsed} clock {f.time} hold {nav.held}");
        var origin=nav.studio?Vector3.zero:Wayfarer.TrackHome;
        if(mode==Mode.Action)origin+=rig.transform.rotation*Wayfarer.Along(Wayfarer.Root(mark));
        Playback(rig.transform.position==origin&&rig.transform.lossyScale==Vector3.one,"root or world scale");
        int j=FirstChangedJoint(rig);
        Playback(j==pose.Length,"joint matrix "+j);
        Playback(rig.performing&&face.Equals(rig.expression),"expression");
        if(sameView)Playback(SameView(cam,shot),"camera drift");
        if(mode==Mode.Action){
            var head=cam.WorldToViewportPoint(rig.Absolute(Wayfarer.Head));
            Playback(head.z>0&&head.x>.05f&&head.x<.95f&&head.y>.08f&&head.y<.93f,"head offscreen "+head);
        }
    }
    void CheckAspect(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig){
        var mode=nav.mode;bool held=nav.held;
        stage=mode+(held?" paused resize":" idle resize");
        try{
            cam.aspect=16f/9f;nav.Tick(0);
            float wide=cam.fieldOfView;
            cam.aspect=9f/16f;nav.Tick(held?frame:0);
            Playback(cam.fieldOfView>wide+1&&Mathf.Abs(cam.fieldOfView-CurrentRun.Frame(cam,wide))<.001f,"portrait FOV");
            Playback(cam.transform.position==shot.eye&&Quaternion.Angle(cam.transform.rotation,shot.rotation)<.1f,"camera moved on resize");
            CheckMoment(nav,cam,f,rig,mode,false,held);
        }finally{
            cam.ResetAspect();nav.Tick(0);
        }
        Playback(SameView(cam,shot),"landscape FOV did not return");
    }
    void PauseAt(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig,Mode mode,float time){
        stage=mode==Mode.Action?"M action":"C glide";
        if(mode==Mode.Action)nav.BeginAction();else nav.BeginGlide();
        Playback(nav.mode==mode&&!nav.held&&nav.elapsed==0,"start");
        nav.Seek(time-frame);
        Vector3 eye=cam.transform.position,root=rig.transform.position;
        nav.Tick(frame);
        Remember(nav,cam,f,rig);
        Playback(Mathf.Approximately(mark,time)&&Mathf.Approximately(clock,7.55f+time),"advance one frame");
        Playback(cam.transform.position!=eye&&!cam.orthographic,"moving camera");
        Playback(mode==Mode.Action?rig.transform.position!=root&&rig.expression.y>.5f:rig.transform.position==root,"subject motion");
        stage=mode+" pause";
        nav.FreezeMotion(true);nav.Tick(frame);
        CheckMoment(nav,cam,f,rig,mode,true);
        stage=mode+" step back";
        nav.FreezeMotion(false);nav.Scrub(-frame);
        Playback(nav.held&&Mathf.Approximately(nav.elapsed,time-frame)&&Mathf.Approximately(f.time,clock-frame),"clock");
        Playback(cam.transform.position==eye&&rig.transform.position==root,"camera or root");
        stage=mode+" step forward";
        nav.Scrub(frame);
        CheckMoment(nav,cam,f,rig,mode,true);
        CheckAspect(nav,cam,f,rig);
    }
    void FinishAndReset(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig,float limit){
        stage=nav.mode+" to idle";
        nav.FreezeMotion(false);nav.Seek(limit-.5f*frame);nav.Tick(frame);
        Playback(nav.elapsed==limit&&!nav.held&&Mathf.Approximately(f.time,7.55f+limit+.5f*frame),"end clamp and frame remainder");
        var view=new GalleryWalk.Seat("",cam);
        var left=rig.Absolute(Wayfarer.Minus+2);var right=rig.Absolute(Wayfarer.Plus+2);
        var head=rig.Joint(Wayfarer.Head);
        for(int n=0;n<30;n++)nav.Tick(frame);
        Playback(nav.elapsed==limit&&Mathf.Abs(f.time-(7.55f+limit+1+.5f*frame))<.00001f&&
            rig.performing&&!head.Equals(rig.Joint(Wayfarer.Head)),"idle breathing or clock");
        Playback(SameView(cam,view)&&rig.Absolute(Wayfarer.Minus+2)==left&&rig.Absolute(Wayfarer.Plus+2)==right,"camera or feet drift");
        var mode=nav.mode;
        Remember(nav,cam,f,rig);
        CheckAspect(nav,cam,f,rig);
        stage=mode+" idle step";
        nav.FreezeMotion(true);nav.Tick(frame);
        Playback(f.time==clock&&nav.elapsed==limit,"pause");
        nav.Scrub(-frame);
        Playback(nav.elapsed==limit&&Mathf.Approximately(f.time,clock-frame),"reverse");
        nav.Scrub(frame);
        CheckMoment(nav,cam,f,rig,mode,true);
        stage=mode+" Home";nav.Choose(0);
        Playback(nav.mode==Mode.Fixed&&nav.index==0&&nav.elapsed==0&&SameView(cam,nav.views[0]),"entry camera");
        Playback(rig.performing&&rig.transform.position==Wayfarer.TrackHome&&f.time==clock&&
            (Vector3)Shader.GetGlobalVector("_TravelerFoot")==Wayfarer.TrackHome,"immediate idle, root or foot shader");
        Remember(nav,cam,f,rig);
        nav.Tick(0);
        CheckMoment(nav,cam,f,rig,Mode.Fixed,true);
    }
    const float gesturePeak=2.1f;
    void GestureCheck(bool valid,string detail){gestureChecks++;Check(valid,detail);}
    void VerifyGesture(GalleryWalk nav,Focus f,Wayfarer rig){
        GestureCheck(nav.mode==Mode.Gesture&&nav.held&&nav.elapsed==mark&&f.time==clock,"playhead or pause");
        GestureCheck(rig.transform.position==(nav.studio?Vector3.zero:Wayfarer.TrackHome)&&
            rig.transform.lossyScale==Vector3.one,"footprint or scale");
        int j=FirstChangedJoint(rig);
        GestureCheck(j==pose.Length,"joint matrix "+j);
        GestureCheck(rig.performing&&rig.expression.Equals(face)&&blush>.1f&&rig.blush==blush,"face or blush");
    }
    void HoldGesture(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig){
        stage="G from fixed close-up";
        nav.Choose(3);f.time=7.55f;nav.Tick(0);f.Apply();
        var view=new GalleryWalk.Seat("",cam);
        float left=rig.Local(Wayfarer.Minus+6).y,right=rig.Local(Wayfarer.Plus+6).y;
        GestureCheck(nav.mode==Mode.Fixed&&rig.performing&&rig.blush==0,"idle blush");
        nav.BeginGesture();
        GestureCheck(nav.mode==Mode.Gesture&&!nav.held&&nav.elapsed==0&&f.time==7.55f&&rig.blush==0,"start");
        GestureCheck(nav.index==3&&SameView(cam,view)&&rig.transform.position==Wayfarer.TrackHome,"start camera or root");
        nav.Seek(gesturePeak-frame);nav.Tick(frame);nav.FreezeMotion(true);
        Remember(nav,cam,f,rig);
        GestureCheck(mark==gesturePeak&&Mathf.Approximately(clock,7.55f+gesturePeak)&&blush>.1f,"peak blush or clock");
        GestureCheck(rig.Local(Wayfarer.Minus+6).y>left+.02f&&rig.Local(Wayfarer.Plus+6).y>right+.02f,"both paws must rise");
        nav.Tick(frame);
        GestureCheck(nav.elapsed==mark&&f.time==clock&&FirstChangedJoint(rig)==pose.Length&&rig.blush==blush,"pause");
        nav.FreezeMotion(false);nav.Scrub(-frame);
        GestureCheck(nav.held&&Mathf.Approximately(nav.elapsed,mark-frame)&&Mathf.Approximately(f.time,clock-frame),"step back");
        nav.Scrub(frame);
        GestureCheck(nav.index==3&&SameView(cam,view),"camera moved during gesture");
        VerifyGesture(nav,f,rig);
    }
    void ReplayGesture(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig){
        stage="G replay in Study";
        nav.BeginGlide();
        GestureCheck(nav.mode==Mode.Gesture&&nav.held&&nav.elapsed==mark&&rig.blush==blush,"C interrupted studio");
        nav.Turn(22,4);
        var orbit=new GalleryWalk.Seat("",cam);
        nav.BeginGesture();
        GestureCheck(nav.mode==Mode.Gesture&&!nav.held&&nav.elapsed==0&&f.time==clock&&rig.blush==0,"restart");
        nav.Seek(gesturePeak);nav.FreezeMotion(true);
        GestureCheck(SameView(cam,orbit)&&FirstChangedJoint(rig)==pose.Length&&rig.expression.Equals(face)&&
            rig.blush==blush,"replay pose or manual orbit");
        Remember(nav,cam,f,rig);
    }
    void FinishGesture(GalleryWalk nav,Camera cam,Focus f,Wayfarer rig){
        stage="G Home and path changes";
        nav.Choose(0);
        GestureCheck(nav.mode==Mode.Fixed&&rig.performing&&rig.blush==0&&SameView(cam,nav.views[0]),"Home during gesture");
        nav.BeginGesture();nav.Seek(gesturePeak);
        nav.BeginAction();nav.Seek(3.55f);
        GestureCheck(nav.mode==Mode.Action&&rig.transform.position!=Wayfarer.TrackHome&&rig.blush==0,"G to M");
        nav.BeginGesture();
        GestureCheck(nav.mode==Mode.Gesture&&SameView(cam,nav.views[0])&&rig.transform.position==Wayfarer.TrackHome,"M to G");
        nav.Seek(gesturePeak);
        GestureCheck(rig.blush>.1f&&SameView(cam,nav.views[0])&&rig.transform.position==Wayfarer.TrackHome,"M tracking leaked");
        nav.BeginGlide();nav.Seek(12.75f);
        GestureCheck(nav.mode==Mode.Glide&&!SameView(cam,nav.views[0])&&rig.blush==0,"G to C");
        nav.BeginGesture();
        GestureCheck(nav.mode==Mode.Gesture&&SameView(cam,nav.views[0])&&rig.transform.position==Wayfarer.TrackHome,"C to G");
        stage="G to idle";
        float start=f.time,limit=Wayfarer.GestureDuration;
        nav.Seek(gesturePeak);
        float left=rig.Local(Wayfarer.Minus+6).y,right=rig.Local(Wayfarer.Plus+6).y;
        nav.Seek(limit-.5f*frame);nav.Tick(frame);
        GestureCheck(nav.elapsed==limit&&Mathf.Approximately(f.time,start+limit+.5f*frame)&&rig.blush==0,"end clamp or blush");
        GestureCheck(rig.Local(Wayfarer.Minus+6).y<left-.02f&&rig.Local(Wayfarer.Plus+6).y<right-.02f,"both paws must lower");
        Remember(nav,cam,f,rig);
        nav.Scrub(-frame);
        GestureCheck(nav.held&&nav.elapsed<limit,"reverse across end");
        nav.Scrub(frame);
        GestureCheck(f.time==clock&&nav.elapsed==limit&&FirstChangedJoint(rig)==pose.Length&&rig.blush==0,"forward across end");
        nav.FreezeMotion(false);
        for(int i=0;i<30;i++)nav.Tick(frame);
        GestureCheck(rig.performing&&rig.blush==0&&!pose[Wayfarer.Head].Equals(rig.Joint(Wayfarer.Head))&&
            Mathf.Approximately(f.time,clock+1),"idle breathing or blush");
        GestureCheck(SameView(cam,nav.views[0])&&rig.transform.position==Wayfarer.TrackHome,"idle camera or root");
        // Replay G mid-blink, then repeat from a fixed camera.
        nav.Seek(limit+2.30f);
        Remember(nav,cam,f,rig);
        GestureCheck(face.x>.95f&&blush==0,"idle blink before second G");
        nav.BeginGesture();
        GestureCheck(rig.expression.Equals(face)&&FirstChangedJoint(rig)==pose.Length&&clock==f.time&&rig.blush==0,
            "second G cut the idle blink or breath");
        nav.Seek(.108f); Remember(nav,cam,f,rig);
        nav.Seek(.22f); nav.Seek(.108f);
        GestureCheck(FirstChangedJoint(rig)==pose.Length&&rig.expression.Equals(face)&&rig.blush==0,"non-seekable G start");
        nav.Choose(0);
        GestureCheck(nav.mode==Mode.Fixed&&nav.elapsed==0&&rig.performing&&rig.blush==0,"Home after gesture");
        nav.FreezeMotion(false);
        nav.Tick(.053f);
        Remember(nav,cam,f,rig);
        nav.BeginGesture();
        GestureCheck(FirstChangedJoint(rig)==pose.Length&&rig.expression.Equals(face)&&f.time==clock&&rig.blush==0,
            "first G cut the idle pose");
        nav.Choose(0);
    }
    void Packed(Camera cam,string name,int w,int h,bool capture){
        stage="packed "+name;
        var target=cam.targetTexture;
        var active=RenderTexture.active;
        var tmp=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var tex=new Texture2D(w,h,TextureFormat.RGBAFloat,false,true);
        try{
            cam.targetTexture=tmp;cam.aspect=(float)w/h;
            cam.Render();
            RenderTexture.active=tmp;
            tex.ReadPixels(new Rect(0,0,w,h),0,0,false);tex.Apply();
            var px=tex.GetRawTextureData<Color>();
            int broken=0,white=0;
            float peak=0;
            for(int i=0;i<px.Length;i++){
                var p=px[i];
                if(!float.IsFinite(p.r+p.g+p.b)||p.maxColorComponent>6||(p.r>.94f&&p.b>.94f&&p.g<.03f))broken++;
                if(p.r>.99f&&p.g>.99f&&p.b>.99f)white++;
                peak=Mathf.Max(peak,p.maxColorComponent);
            }
            bool packed=tmp.format==RenderTextureFormat.RGB111110Float&&tmp.antiAliasing==4;
            Check(packed&&broken==0&&white<=px.Length/20&&peak>=.12f,"HDR format or pixels");
            Debug.Log("ORIGIN hdr "+name+" "+w+"x"+h+" "+tmp.graphicsFormat+" x"+tmp.antiAliasing+" peak "+peak+" bad "+broken+" white "+white);
            if(capture){
                var png=new Texture2D(w,h,TextureFormat.RGBA32,false);
                var pixels=png.GetRawTextureData<Color32>();
                for(int i=0;i<px.Length;i++)pixels[i]=px[i].gamma;
                png.Apply();
                File.WriteAllBytes(Path.Combine(folder,"hdr-"+name+".png"),png.EncodeToPNG());
                Destroy(png);
            }
        }finally{
            cam.targetTexture=target;cam.ResetAspect();RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(tmp);Destroy(tex);
        }
    }
    void Save(Camera camera,string frame,int w,int h){
        stage="frame "+frame;
        var tmp=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB,4);
        var target=camera.targetTexture;
        var active=RenderTexture.active;
        var snap=new Texture2D(w,h,TextureFormat.RGB24,false);
        try{
            camera.targetTexture=tmp;camera.aspect=(float)w/h;
            camera.Render();camera.Render();
            RenderTexture.active=tmp;
            snap.ReadPixels(new Rect(0,0,w,h),0,0,false);snap.Apply();
            var rgb=snap.GetRawTextureData<byte>();
            int tonal=0,broken=0;
            for(int i=3;i<rgb.Length-3;i+=3){
                if(Math.Abs(rgb[i+1]-rgb[i-2])>13)tonal++;
                if(rgb[i]>=247&&rgb[i+2]>=247&&rgb[i+1]<17)broken++;
            }
            Check(tonal>=300&&broken<=64,"PNG edges or invalid pixels");
            File.WriteAllBytes(Path.Combine(folder,frame+".png"),snap.EncodeToPNG());
            Debug.Log("ORIGIN player frame "+frame+" / "+tonal+" edges / "+broken+" invalid");
        }finally{
            camera.targetTexture=target;camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(tmp);Destroy(snap);
        }
    }
}
#endif

