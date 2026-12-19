using System;
using UnityEngine;
using UnityEngine.SceneManagement;

// Input is sampled only in the focused player. No cursor lock, clipping or warping.
[RequireComponent(typeof(Camera)),DisallowMultipleComponent]
public sealed partial class GalleryWalk:MonoBehaviour{
    [Serializable] public struct Seat{
        public string title;
        public Vector3 eye;
        public Quaternion rotation;
        public float fov,halfHeight;
        public bool orthographic;
        public Seat(string name,Camera lens){
            title=name;eye=lens.transform.position;rotation=lens.transform.rotation;
            fov=lens.fieldOfView;halfHeight=lens.orthographicSize;orthographic=lens.orthographic;
        }
    }
    public Seat[] views;
    public bool studio;
    public int index{get;private set;}
    float pivotHeight,radius;
    float horizontal,tilt,framedAspect;
    bool paused;
    Focus focus;
    Camera lens;
    bool newJourney;
    void Awake(){
        newJourney=!studio&&!pending;
        focus=GetComponent<Focus>();lens=GetComponent<Camera>();
        Application.targetFrameRate=60;
        // The first control used to synchronously decompress ~25 MiB of
        // walkable geometry. Stage it alongside the first garden frame.
        if(!studio&&Application.isPlaying&&crossing==null)Resources.LoadAsync<TextAsset>("Trail");
        Choose(0);
        Inherit();
        RestoreParty();
        if(Team!=null)ShowTeam(true);
        RimMusic.Follow(this);
        BindBrook();
        ApplySun();
    }
    void Start(){
        // Never displace a party restored from Study. Fixed-camera batch
        // reviews own their setup. The route proof takes the live entrance.
        if(!newJourney||!Application.isPlaying)return;
        if(Application.isBatchMode&&Array.IndexOf(Environment.GetCommandLineArgs(),"-layerProof")<0)return;
        if(!SelectHero(1)||!VisitSite(RimRoute.Site))
            throw new InvalidOperationException("Could not land on the fault cup");
        BeginPrologue();
    }
    public void Choose(int number){
        if(views==null||views.Length==0)return;
        if(mode!=Presentation.Fixed&&!(Exploring&&studio))StopPath();
        if(!lens)lens=GetComponent<Camera>();
        index=(number%views.Length+views.Length)%views.Length;
        var v=views[index];
        lens.orthographic=v.orthographic;
        lens.fieldOfView=v.fov;
        lens.orthographicSize=v.halfHeight;
        transform.SetPositionAndRotation(v.eye,v.rotation);
        if(studio){
            Vector3 d=transform.forward;
            radius=-Vector3.Dot(new Vector3(v.eye.x,0,v.eye.z),new Vector3(d.x,0,d.z))/Mathf.Max(.0001f,d.x*d.x+d.z*d.z);
            pivotHeight=(v.eye+d*radius).y;
            tilt=-Mathf.Asin(d.y)*Mathf.Rad2Deg;
            horizontal=Mathf.Atan2(v.eye.x,-v.eye.z)*Mathf.Rad2Deg;
            FitHeldView();
        }
    }
    public void Turn(float yaw,float pitch){
        if(!studio)return;
        horizontal=Mathf.Repeat(horizontal+yaw,360);
        tilt=Mathf.Clamp(tilt+pitch,-48,63);
        Vector3 pivot=new Vector3(0,pivotHeight,0);
        Vector3 dir=Quaternion.Euler(tilt,-horizontal,0)*Vector3.back;
        transform.SetPositionAndRotation(pivot+dir*radius,Quaternion.LookRotation(-dir,Vector3.up));
        FitHeldView();
    }
    // A resize can happen while the clock is stopped or the dolly has ended.
    // Re-evaluate only the camera, keeping the actor and its idle phase intact.
    void FramePath(bool moved){
        if(mode!=Presentation.Action&&mode!=Presentation.Glide)return;
        if(!moved&&(studio||lens.aspect==framedAspect))return;
        if(studio)TrackStudio();
        else if(mode==Presentation.Action)Follow(elapsed);
        else CurrentRun.View(lens,elapsed);
        framedAspect=lens.aspect;
    }
    public void FreezeMotion(bool hold){paused=hold;pointer=default;}
    public void SwitchRooms(){
        if(SceneManager.sceneCountInBuildSettings<2)return;
        SaveParty();
        Transfer();
        SceneManager.LoadScene(studio?0:1);
    }
    void Update()=>WorldFrame();
}
