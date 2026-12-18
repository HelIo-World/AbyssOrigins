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
    Wayfarer actor;
    PartyActor guest;
    Transform lastSubject;
    public void Apply(){
        Shader.SetGlobalVector("_LayerMix",new Vector4(surfaces,portrait,atmosphere,wilds));
        Vector3 pivot=subject?subject.position:Vector3.zero;
        Vector3 right=subject?subject.right:Vector3.right;
        float enable=subject&&subject.gameObject.activeInHierarchy&&!studio?1:0;
        Shader.SetGlobalVector("_TravelerFoot",new Vector4(pivot.x,pivot.y,pivot.z,feet?enable:0));
        Shader.SetGlobalVector("_TravelerRight",new Vector4(right.x,right.y,right.z,incident?enable:0));
        if(lastSubject!=subject){
            lastSubject=subject;
            actor=subject?subject.GetComponent<Wayfarer>():null;
            guest=subject?subject.GetComponent<PartyActor>():null;
        }
        Vector3 left=new(-.089f,.06f,0),other=new(.089f,.06f,0);
        if(actor&&actor.performing){
            left=actor.Local(Wayfarer.Minus+2);other=actor.Local(Wayfarer.Plus+2);
        }
        if(guest){
            var soleOffset=new Vector3(0,.060f,.029f);
            left=guest.FootLeft*subject.lossyScale.x+soleOffset;other=guest.FootRight*subject.lossyScale.x+soleOffset;
        }
        Shader.SetGlobalVector("_PadL",new Vector4(left.x,left.z-.029f,left.y-.060f,0));
        Shader.SetGlobalVector("_PadR",new Vector4(other.x,other.z-.029f,other.y-.060f,0));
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
