using UnityEngine;
using static UnityEngine.Mathf;

// One history per member, independent of who carries the camera. Emit
// impulses in world space: moving feet can leave their waves behind.
internal sealed class WaterSteps {
    const int Slots=5,Party=3; // ShallowWake.hlsl
    static readonly int Marks=Shader.PropertyToID("_ShallowMarks");
    static readonly int Count=Shader.PropertyToID("_ShallowCount");
    static readonly int Flow=Shader.PropertyToID("_ShallowFlow");
    readonly Vector4[] upload=new Vector4[Party*Slots],drift=new Vector4[Party*Slots];
    readonly Vector2[] movement=new Vector2[Party*Slots];
    readonly Vector3[] centers=new Vector3[Party*Slots];
    readonly float[] starts=new float[Party*Slots];
    readonly bool[] soft=new bool[Party*Slots];
    struct Trail {
        public Transform actor;
        public Vector3 last;
        public float time,distance,beat;
        public bool leftUp,rightUp,alternate;
        public int head,count;
    }
    readonly Trail[] trails=new Trail[Party];

    void Emit(int id,Vector3 point,float time,bool gentle,Vector2 heading=default){
        ref var t=ref trails[id];
        int i=id*Slots+t.head;
        centers[i]=point;starts[i]=time;soft[i]=gentle;
        movement[i]=heading;
        t.head=(t.head+1)%Slots;
        t.count=Min(Slots,t.count+1);
        t.beat=time;
        t.distance=0;
    }
    static bool Touch(ref bool lifted,float h){
        if(h>.038f)lifted=true;
        if(!lifted||h>.021f)return false;
        lifted=false;
        return true;
    }
    // Soles are offsets from the root, in world axes.
    public void Sample(int id,Transform actor,Vector3 left,Vector3 right,float time){
        ref var t=ref trails[id];
        if(!actor||!actor.gameObject.activeInHierarchy){t=default;return;}
        Vector3 p=actor.position;
        float dt=time-t.time;
        Vector3 delta=p-t.last;
        if(actor!=t.actor||dt<0||dt>.45f||delta.sqrMagnitude>1.44f){
            // A recall or map jump is a new contact, never a long wake.
            t=new Trail{actor=actor,last=p,time=time,alternate=id==1};
            Emit(id,p,time-.31f-.184f*id,true);
            return;
        }
        if(dt==0)return; // Apply can run again in LateUpdate.
        t.time=time;t.last=p;
        bool l=Touch(ref t.leftUp,left.y),r=Touch(ref t.rightUp,right.y);
        float travel=new Vector2(delta.x,delta.z).magnitude;
        t.distance+=travel;
        float elapsed=time-t.beat;
        bool moving=travel>dt*.09f;
        if(moving&&elapsed>.14f&&((l||r)&&t.distance>.09f||t.distance>.69f)){
            // Cover a missed heel strike at low frame rates or while
            // running out of a vault with both soles above the water.
            bool useLeft=l||(!r&&t.alternate);
            Vector3 offset=useLeft?left:right;
            offset.y=0;
            var heading=Vector2.ClampMagnitude(new Vector2(delta.x,delta.z)/(dt*2f),1);
            Emit(id,p+Vector3.ClampMagnitude(offset,.42f),time,false,heading);
            t.alternate=!useLeft;
        }else if(!moving&&elapsed>.93f+.063f*id+(t.alternate?.076f:0f)){
            // A weight shift at rest stirs a much gentler wave.
            Vector3 offset=t.alternate?left:right;
            offset.y=0;
            Emit(id,p+offset*.54f,time,true);
            t.alternate=!t.alternate;
        }
    }
    public void Apply(float time,int members){
        int active=0;
        for(int id=0;id<Party;id++){
            ref var t=ref trails[id];
            if(id>=members){t=default;continue;}
            for(int k=0;k<t.count;k++){
                int i=id*Slots+k;
                float age=time-starts[i];
                if(age<0||age>=(soft[i]?1.86f:1.05f))continue;
                Vector3 p=centers[i];
                // Negative radii are quiet pulses. No second simulation clock.
                float radius=soft[i]?-(.105f+age*.507f):(.065f+age*(1.53f-.215f*age));
                drift[active]=new Vector4(movement[i].x,movement[i].y,starts[i]%11.73f,id);
                upload[active++]=new Vector4(p.x,p.y,p.z,radius);
            }
        }
        if(active>0){
            Shader.SetGlobalVectorArray(Marks,upload);
            Shader.SetGlobalVectorArray(Flow,drift);
        }
        Shader.SetGlobalFloat(Count,active);
    }
}
