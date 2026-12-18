using UnityEngine;
using static UnityEngine.Mathf;

public sealed partial class Wayfarer {
    public const float GestureDuration=4.2f;

    // Long locks rest just inside the outline of the relaxed paws. As the
    // paws come forward they carry the strands out, then the pendants settle.
    void Fall(int k,int sign,float cover,float push,float lag,Vector3 root,Vector3 middle,Vector3 low,Vector3 end){
        float s=sign*cover;
        Set(k+9,Quaternion.Euler(root+new Vector3(6.3f*cover+push,0,-9.5f*s)));
        Set(k+10,Quaternion.Euler(middle+new Vector3(.3f*cover+push*.7f,0,-13.6f*s)));
        Set(k+11,Quaternion.Euler(low+new Vector3(-9.5f*cover-push*1.2f,0,6.74f*s+lag)));
        Set(k+12,Quaternion.Euler(end+new Vector3(4.1f*cover-push*.45f,0,16.36f*s-lag*.35f)));
    }

    readonly Vector3[] leadShift=new Vector3[Count];
    readonly Quaternion[] leadTurn=new Quaternion[Count];

    // Pose continuity for G pressed between breaths, even mid-blink. A late
    // entry or a room switch reconstructs the lead-in from the shared clock.
    public void CueGesture(float t,float phase){
        const float span=.18f;
        if(t>=span||phase<=.00001f){Gesture(t);return;}
        Idle(phase+t);
        if(t<=0)return;
        for(int i=0;i<Count;i++){
            leadShift[i]=joints[i].localPosition;
            leadTurn[i]=joints[i].localRotation;
        }
        Vector4 face=expression;
        Gesture(t);
        float w=Ease(0,span,t);
        for(int i=0;i<Count;i++){
            var link=bind[i]-(parents[i]>=0?bind[parents[i]]:Vector3.zero);
            Set(i,Quaternion.Slerp(leadTurn[i],joints[i].localRotation,w),
                Vector3.Lerp(leadShift[i],joints[i].localPosition,w)-link);
        }
        Send(Vector4.Lerp(face,expression,w));
    }

    // G is one voluntary greeting. Absolute sample time keeps scrubbing and
    // room changes identical. Endpoints meet the neutral pose without a cut.
    public void Gesture(float t){
        if(!Ready)return;
        t=Clamp(t,0,GestureDuration);
        if(t<=0 || t>=GestureDuration){Idle(0);return;}
        highestMiss=0;footL=footR=default;
        float hello=Range(.16f,1.65f,2.75f,4.07f,t);
        float lean=Range(.03f,1.45f,2.76f,4.193f,t);
        float breath=lean*Sin((t-1.4f)*3.4f);
        float nod=2.27f*Pulse(t,.704f,.685f,.743f)-2.81f*lean+1.13f*Pulse(t,3.293f,.53f,.79f);
        float tilt=3.1f*Range(.42f,1.93f,2.46f,3.76f,t);
        float blink=Max(Pulse(t,.608f,.084f,.129f,.032f),Pulse(t,3.214f,.079f,.146f,.022f));
        float smile=Range(.644f,1.663f,2.571f,3.743f,t);
        for(int i=0;i<Count;i++) {
            var turn=Quaternion.identity;Vector3 shift=default;
            if(i==2){
                turn=Quaternion.Euler(-.62f*lean+.194f*breath,1.15f*lean,0);
                shift=Vector3.up*(.00203f*lean+.00141f*breath);
            }
            if(i==3)turn=Quaternion.Euler(.36f*nod,0,tilt*.36f);
            if(i==4)turn=Quaternion.Euler(.64f*nod,.92f*lean,tilt*.64f);
            if(i==7)turn=Quaternion.Euler(0,2.5f*hello,1.91f*breath);
            if(i==8)turn=Quaternion.Euler(0,-1.57f*breath,3.63f*hello);
            int s=i<Plus?-1:1;
            int j=i-(s<0?Minus:Plus);
            if(j==7)turn=Quaternion.Euler(-1.72f*hello,0,-s*(3.37f*hello+.68f*breath));
            if(j==8)turn=Quaternion.Euler(-.87f*hello,0,-s*2.54f*Pulse(t,1.43f+.11f*s,.31f,.49f));
            if(j>=9 && j<=12)continue;
            Set(i,turn,shift);
        }
        for(int s=-1;s<=1;s+=2){
            float u=Range(.166f+s*.061f,1.643f+s*.073f,2.683f+s*.053f,3.927f+s*.051f,t);
            int k=s<0?Minus:Plus;
            // A small preparatory turn of the wrist actually leads the hair.
            float curl=Pulse(t,.323f+s*.024f,.273f,.351f)+Pulse(t,3.676f+s*.03f,.286f,.311f);
            Gather(k,s,u,breath,curl);
            TurnPadIn(k,s,1-Ease(.015f,.28f,u));
            float release=Range(.056f,.692f+s*.041f,3.473f+s*.047f,4.2f,t);
            float lag=s*(1.97f*Pulse(t,.776f,.245f,.33f)-1.15f*Pulse(t,1.192f,.26f,.393f)
                        +.53f*Pulse(t,1.59f,.24f,.46f)+.48f*breath
                        -1.61f*Pulse(t,3.944f,.168f,.241f));
            // As the outside nail passes beneath the lock, the tip of the
            // strand leads slightly. Release only once the wrist is inside.
            // The tilted head brings the left pendant closer to the pouch.
            // Let the lower lock hang clear without lifting the fringe.
            float clearance=(1.32f-.96f*s)*hello;
            Fall(k,s,1-release,9.34f*Sin(PI*release),lag,
                new Vector3(2.82f*lean,0,s*3.02f*lean-.72f*tilt),
                new Vector3(-1.88f*lean+clearance,0,s*1.35f*lean),
                new Vector3(.85f*breath,0,-s*3.47f*lean),
                new Vector3(2.07f*breath,0,-s*2.71f*lean));
        }
        Send(new Vector4(blink,1-smile,0,.063f*Pulse(t,.63f,.44f,.63f)),.71f*Range(.93f,1.976f,2.44f,3.61f,t));
    }

    // Targets live in the rib frame. The rounded forearm turns through a
    // rolling midpoint, spreading the bend across two spans of the same skin.
    void Gather(int k,int s,float u,float breath,float curl){
        Vector3 S=bind[k+4], E=bind[k+5], W=bind[k+6];
        var upper=Quaternion.FromToRotation(E-S,new Vector3(.388f*s,-.919f,-.147f));
        var bend=Quaternion.FromToRotation(W-S,new Vector3(-.126f*s,-.112f,-.98f));
        // Control roll as well as reach. Four nails describe a shallow arc
        // across the tip; the oval pad turns in toward the chest.
        var rest=Quaternion.LookRotation(new Vector3(.032f*s,-.0791f,-.03855f),new Vector3(-.589f*s,.15f,-.793f));
        var target=Quaternion.LookRotation(new Vector3(-.307f*s,.94f,.111f),new Vector3(-.46f*s,0,.91f));
        var palm=target*Quaternion.Inverse(rest);
        Vector3 e=new Vector3(.096f*s,.520f,-.085f);
        Vector3 wrist=new Vector3(.0635f*s,.563f+.0016f*breath,-.151f);
        var elbow=Vector3.Lerp(E,e,u)+Vector3.back*(.011f*Sin(PI*u));
        var turn=Quaternion.FromToRotation(W-E,wrist-e);
        var arc=Quaternion.Slerp(Quaternion.identity,turn,u)*(W-E)*Lerp(1,(wrist-e).magnitude/(W-E).magnitude,u);
        void Place(int i,Vector3 point,Quaternion q){
            int p=parents[i];
            var inv=Quaternion.Inverse(rotation[p]);
            Set(i,inv*rotation[2]*Quaternion.Slerp(Quaternion.identity,q,u),
                inv*(At(2,point)-position[p])-(bind[i]-bind[p]));
        }
        Place(k+4,Vector3.Lerp(S,new Vector3(.060f*s,.653f,-.025f),u),upper);
        Place(k+5,elbow,bend);
        // Lead with the inner edge of the paw, then present the knuckles.
        float tuck=Ease(0,.105f,u)*(1-Ease(.105f,.526f,u));
        var slip=new Vector3(-s*.011f,.0056f,0)*curl;
        Place(k+6,elbow+arc+new Vector3(-s*.016f,0,.009f)*tuck+slip,palm);
    }
}
