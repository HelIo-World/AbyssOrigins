using UnityEngine;
[ExecuteAlways]
public class Focus:MonoBehaviour{
    public float thickness=1,shine=1,time=7.55f;
    public bool material=true,studio=true,finish=true;
    public Transform subject;
    public bool billow=true,incident=true,feet=true;
    [Range(0,1.6f)]public float strength=1;
    [Header("Layer controls")]
    [Range(0,1)] public float surfaces=1,portrait=1,atmosphere=1,wilds=1;
    [System.NonSerialized] public bool exploring;
    // Each set reads the same solved foot pose, regardless of who is
    // controlled. Cache the components across frames and clear on solo views.
    struct Contact {
        Wayfarer actor;
        PartyActor guest;
        Transform lastSubject;
        public Vector3 leftSole,rightSole;
        public float Write(Transform target,bool enabled,bool feet,bool incident,
                           string foot,string direction,string padL,string padR){
            Vector3 pivot=target?target.position:Vector3.zero;
            Vector3 right=target?target.right:Vector3.right;
            float enable=target&&target.gameObject.activeInHierarchy&&enabled?1:0;
            Shader.SetGlobalVector(foot,new Vector4(pivot.x,pivot.y,pivot.z,feet?enable:0));
            Shader.SetGlobalVector(direction,new Vector4(right.x,right.y,right.z,incident?enable:0));
            if(lastSubject!=target){
                lastSubject=target;
                actor=target?target.GetComponent<Wayfarer>():null;
                guest=target?target.GetComponent<PartyActor>():null;
            }
            Vector3 left=new(-.089f,.06f,0),other=new(.089f,.06f,0);
            if(actor&&actor.performing){
                left=actor.Local(Wayfarer.Minus+2);other=actor.Local(Wayfarer.Plus+2);
            }
            if(guest){
                var soleOffset=new Vector3(0,.060f,.029f);
                left=guest.FootLeft*target.lossyScale.x+soleOffset;other=guest.FootRight*target.lossyScale.x+soleOffset;
            }
            Shader.SetGlobalVector(padL,new Vector4(left.x,left.z-.029f,left.y-.060f,0));
            Shader.SetGlobalVector(padR,new Vector4(other.x,other.z-.029f,other.y-.060f,0));
            if(enable>0){
                var center=new Vector3(0,.06f,.029f);
                leftSole=target.rotation*(left-center);
                rightSole=target.rotation*(other-center);
            }
            return enable;
        }
    }
    Contact hero,one,two;
    readonly WaterSteps wakes=new();
    Transform companionA,companionB;
    internal Transform WalkerA=>companionA;
    internal Transform WalkerB=>companionB;
    int leader;
    public void Companions(Transform a=null,Transform b=null,int lead=0){
        companionA=a;companionB=b;leader=lead;
    }
    public void Apply(){
        Shader.SetGlobalVector("_LayerMix",new Vector4(surfaces,portrait,atmosphere,wilds));
        float enable=hero.Write(subject,!studio,feet,incident,"_TravelerFoot","_TravelerRight","_PadL","_PadR");
        bool together=exploring&&!studio&&companionA&&companionB;
        if(together){
            one.Write(companionA,true,feet,incident,"_WalkerA","_RightA","_PadAL","_PadAR");
            two.Write(companionB,true,feet,incident,"_WalkerB","_RightB","_PadBL","_PadBR");
        }else{
            Shader.SetGlobalVector("_WalkerA",Vector4.zero);
            Shader.SetGlobalVector("_WalkerB",Vector4.zero);
        }
        bool wading=exploring&&!studio&&feet;
        if(wading){
            wakes.Sample(together?leader:0,subject,hero.leftSole,hero.rightSole,time);
            if(together){
                wakes.Sample((leader+1)%3,companionA,one.leftSole,one.rightSole,time);
                wakes.Sample((leader+2)%3,companionB,two.leftSole,two.rightSole,time);
            }
        }
        wakes.Apply(time,wading?(together?3:1):0);
        Shader.SetGlobalFloat("_Breeze",billow?strength*enable:0);
        Shader.SetGlobalFloat("_Finish",finish?1:0);
        Shader.SetGlobalFloat("_Pen",thickness);
        Shader.SetGlobalFloat("_Gloss",shine);
        Shader.SetGlobalFloat("_Gallery",studio?1:0);
        Shader.SetGlobalFloat("_TrailView",exploring&&!studio?1:0);
        Shader.SetGlobalFloat("_Beauty",material?1:0);
        Shader.SetGlobalFloat("_MossTime",time);
    }
    void OnEnable(){Apply();}
    void LateUpdate(){Apply();}
}