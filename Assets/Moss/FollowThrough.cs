using UnityEngine;
using static UnityEngine.Mathf;
public sealed partial class Wayfarer {
    // 120 Hz damped spring states, indexed by motion time. Evaluating late or
    // scrubbing backwards has exactly the same pose and costs only two reads.
    const int Rate=120;
    struct Springs{
        public Vector4 root,tip,ends;
        public float weight;
    }
    static Springs[] samples;
    static void Filter(ref Vector4 p,ref Vector4 v,Vector4 goal,float freq,float damping){
        v+=((goal-p)*(freq*freq)-v*(2*freq*damping))*(1f/Rate);
        p+=v*(1f/Rate);
    }
    static Springs Inertia(float t) {
        if(samples==null){
            samples=new Springs[CeilToInt(Duration*Rate)+2];
            Vector4 vel=Vector4.zero,vtip=Vector4.zero,vends=Vector4.zero;
            Springs s=default;
            for(int j=1;j<samples.Length;j++){
                float time=(float)j/Rate,p=PI*(time-Start)/Step;
                float step=Pace(time);
                Vector4 desire=new Vector4(Turning(time),Nod(time),Tilt(time),step*Sin(p));
                desire.y+=step*2.81f*Cos(2*p);
                Filter(ref s.root,ref vel,desire,19.2f,.586f);
                Filter(ref s.tip,ref vtip,s.root,14.61f,.61f);
                Filter(ref s.ends,ref vends,desire,11.55f,.722f);
                samples[j]=s;
            }
        }
        int i=FloorToInt(t*Rate);
        var a=samples[i];var b=samples[i+1];float u=t*Rate-i;
        return new Springs{root=Vector4.Lerp(a.root,b.root,u),tip=Vector4.Lerp(a.tip,b.tip,u),ends=Vector4.Lerp(a.ends,b.ends,u),weight=1};
    }
    void Feathers(float t,bool active){
        float step=Pace(t),phase=PI*(t-Start)/Step;
        float lean=Sin(phase)*step;
        float release=TravelWeight(t,0);
        var q=active?Inertia(t):default;
        float live=active?Range(0,.38f,Duration-.638f,Duration,t):0;
        float settle=1f-Ease(Duration-.293f,Duration,t);
        q.root*=settle;q.tip*=settle;q.ends*=settle;
        float h=Turning(t),p=Nod(t),r=Tilt(t);
        float wind=live*Sin(t*3.71f+.925f);
        float slow=live*Sin(t*2.13f-.25f);
        Set(5,Quaternion.Euler((q.ends.y*.23f+step*2.3f)*live,-3.255f*q.ends.w,-1.163f*q.tip.w));
        Set(6,Quaternion.Euler(live*(1.973f*step-.216f*q.tip.y),-2.445f*q.tip.w,1.167f*wind));
        float clear=Ease(-.008f,-.081f,footL.advance);
        Set(7,Quaternion.Euler(0,9f*release+11.5f*clear-3.64f*slow+2.6f*q.ends.w,3.437f*wind-3.1f*clear),
            Vector3.forward*(.017f*release+.032f*clear));
        Set(8,Quaternion.Euler(0,-4.234f*slow+6.18f*q.tip.w,3.584f*wind-1.312f*q.ends.y));
        for(int s=-1;s<=1;s+=2){
            int k=s<0?Minus:Plus;
            float flick=live*(s<0?Pulse(t,1.42f,.228f,.233f)-.56f*Pulse(t,1.727f,.138f,.253f):
                                  Pulse(t,5.762f,.16f,.23f)-.46f*Pulse(t,6.061f,.218f,.188f));
            Set(k+7,Quaternion.Euler(live*(q.root.y-p)*.61f+4.81f*flick+s*wind*.824f,0,
                live*(q.root.x-h)*.319f-5.64f*s*flick+1.181f*q.root.w));
            Set(k+8,Quaternion.Euler(live*(q.tip.y-q.root.y)*1.412f+4.372f*flick,-1.74f*slow,
                live*(q.tip.z-r)*.761f-4.189f*s*flick+q.tip.w*.87f));
            // A glance turns the roots with the head, while the pendants
            // trail almost vertically. Keep the strands in front of the arms.
            float drag=live*(q.root.x-h);
            float outward=s*(.43f*release+.58f*step);
            float plumb=-.675f*r+q.root.w*1.17f;
            float shelter=s*Max(0,s*(.52f*h+plumb))*.63f;
            float arc=Max(0,-s*Cos(phase))*step;
            // On the outside of a turn the lock lies on the forward side
            // of the wrist. Compensate the rearward shift of its root.
            float turn=live*Max(0,-s*h);
            // As the head tilts the inside strand would swing into the
            // sash. Relax its lower span forward, retaining a small gap.
            float inside=live*Max(0f,-s*r);
            Fall(k,s,1f,1.91f*release+2.54f*arc+.461f*turn,0,
                new Vector3(-live*.74f*p,-.601f*h,plumb-outward-shelter+drag*.31f-s*.101f*turn),
                new Vector3(q.ends.y*.274f+.48f*inside,-.257f*h+.15f*q.tip.x,
                    q.ends.w*.717f+.58f*wind+.56f*outward-.31f*drag+s*.38f*inside),
                new Vector3(q.ends.y*.218f+step*.77f,-.177f*q.ends.x,1.35f*slow+q.tip.w*1.34f),
                new Vector3(live*(q.tip.y-.84f*p)+2.36f*wind,-h*.314f,1.97f*q.tip.w));
            Set(k+13,Quaternion.Euler(-5.168f*live*Sin(phase-.533f)*step*s,0,-q.ends.w*2.416f));
        }
    }
}

