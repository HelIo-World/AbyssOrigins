using UnityEngine;
using UnityEngine.SceneManagement;
using static UnityEngine.Mathf;

public partial class TrailGround : IPartyGround {
    public float Height(Vector3 world)=>Height(world.x,world.z);
}

public sealed partial class GalleryWalk {
    public const int Members=3;
    static readonly string[] names={"Nanachi","Reg","Riko"};
    // Only the character being examined travels between rooms. No second
    // animator, no re-sampling of transient secondary animation or gaze.
    readonly PartyActor[] guests=new PartyActor[Members];
    PartyActor guest;
    static PartyActor ferry;
    static int passenger;
    float lastGuestClock;
    Vector3 lastGuestRoot;
    Quaternion lastGuestRotation;
    public int Hero{get;private set;}
    public string Explorer=>names[Hero];
    public Transform CurrentActor=>guest?guest.transform:actor?actor.transform:null;
    public PartyActor Alternate=>guest;
    public static float WorldScale(int id)=>1f;
    public static float TravelScale(int id)=>id==1||id==2?.90f:1f;
    public static float HeightFor(int id)=>WorldScale(id)*(id==1?1.005f:id==2?1.032f:1.21f);
    public static float EyesFor(int id)=>WorldScale(id)*(id==1?.846f:id==2?.862f:.764f);
    public float ActorHeight=>HeightFor(Hero);
    public float EyeLevel=>EyesFor(Hero);
    public static string PartyPath(int k)=>"Party/"+names[k]+"/"+names[k];
    bool EnsureGuest(int k){
        if(k!=0&&!guests[k]){
            var prefab=Resources.Load<GameObject>(PartyPath(k));
            if(!prefab||!prefab.GetComponent<PartyActor>())return false;
            guests[k]=Instantiate(prefab).GetComponent<PartyActor>();
            guests[k].name=names[k];
            guests[k].transform.localScale=Vector3.one*WorldScale(k);
        }
        return true;
    }
    public bool SelectHero(int k){
        if(Pulling||!FindSubject()||k<0||k>=Members)return false;
        if(k==Hero)return true;
        CancelSense();
        if(!EnsureGuest(k))return false;
        if(Team!=null){
            PassControl(k);
            return true;
        }
        ActivateHero(k);
        if(guest){
            guest.ResetPose();
            SubmitGuest(0,Vector3.zero,0,-1,0);
        }else if(Exploring&&!studio){actor.ResetRoam();PoseOutdoor(0,0);}
        else if(!Exploring&&mode==Presentation.Fixed)IdleNow();
        if(studio)Choose(index);
        focus.Apply();
        return true;
    }
    void ActivateHero(int k){
        if(guest&&guest!=guests[k])guest.gameObject.SetActive(false);
        actor.gameObject.SetActive(k==0);
        Hero=k;
        guest=guests[k];
        if(guest)guest.gameObject.SetActive(true);
        var target=CurrentActor;
        focus.subject=target;
        target.SetPositionAndRotation(actor.transform.position,actor.transform.rotation);
        if(outing!=null&&outing.party==null){outing.orbit.Height=ActorHeight;outing.motor.Scale=TravelScale(Hero);}
        ReflectHero(target);
        RememberGuest();
    }
    void ReflectHero(Transform target){
        var water=GetComponent<Sunwell>();
        if(!studio&&water&&water.reflected!=null&&water.reflected.Length>=2){
            var detail=target.GetComponent<TravelerDetail>();
            if(detail)water.reflected[1]=detail.body;
        }
    }
    void RememberGuest(){
        lastGuestClock=focus.time;
        lastGuestRoot=actor.transform.position;
        lastGuestRotation=actor.transform.rotation;
    }
    void SubmitGuest(float dt,Vector3 velocity,float turn,float greet,float blend){
        guest.transform.SetPositionAndRotation(actor.transform.position,actor.transform.rotation);
        guest.Perform(dt,velocity,turn,Exploring&&!studio?outing.ground:null,greet,Abs(blend));
    }
    void VisitGuest(){
        if(!guest||Exploring||!actor)return;
        float dt=focus.time-lastGuestClock;
        if(Abs(dt)<.00001f)return;
        if(dt<0||dt>.15f){guest.ResetPose();dt=0;}
        var delta=actor.transform.position-lastGuestRoot;
        float turn=DeltaAngle(lastGuestRotation.eulerAngles.y,actor.transform.eulerAngles.y);
        float cue=mode==Presentation.Gesture&&elapsed<Wayfarer.GestureDuration?elapsed:-1;
        SubmitGuest(dt,dt>0?delta/dt:Vector3.zero,dt>0?turn/dt:0,cue,cue>=0?1:0);
        RememberGuest();
    }
    void SaveParty(){
        carried=Trip;
        ferry=guest;passenger=Hero;
        if(ferry)DontDestroyOnLoad(ferry.gameObject);
    }
    void RestoreParty(){
        if(carried!=null){Trip=carried;carried=null;}
        if(!ferry)return;
        guests[passenger]=ferry;
        SceneManager.MoveGameObjectToScene(ferry.gameObject,gameObject.scene);
        ActivateHero(passenger);
        ferry=null;passenger=0;
        // Awake already selected a seat before inheriting the playback.
        // Choosing it again calls StopPath and erases the carried pose.
        if(studio)FitPartyStudio();
        focus.Apply();
    }
    void FitPartyStudio(){
        if(!studio||Hero==0)return;
        float center=.5f*ActorHeight;
        pivotHeight=index<6?center:index==8?.559f:EyeLevel+(index==9?0:.017f);
        // Detail views follow the character's proportions, independent of pace.
        float framing=Hero==1?.75f:.78f;
        if(index==8)pivotHeight*=framing;
        float half=framing*(index<6?.764f:index==8?.437f:index==9?.11f:.272f);
        if(lens.orthographic)lens.orthographicSize=Max(half,half*.77f/Max(.28f,lens.aspect));
        transform.position=Vector3.up*pivotHeight-transform.forward*radius;
        if(mode==Presentation.Action)transform.position+=actor.transform.position-origin;
    }
}
