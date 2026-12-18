using UnityEngine;

// Per world object, never per sort slot. A short handover in game seconds
// also covers changes caused by screen coverage, streaming and the art budget.
// Screen-door patterns are complementary and reversible at every phase.
public struct DetailBlend {
    public const string Property="_DetailPair";
    int from,to,stamp;
    float phase,when;
    public static float Weight(float t){
        return Mathf.Clamp(Mathf.SmoothStep(0f,1f,t),.00025f,.99975f);
    }
    public bool Carries(int level,int frame,float now){
        return stamp!=0&&stamp+1==frame&&now>=when&&now-when<=.24f&&(from==level||to==level);
    }
    public void Settle(int next){
        from=to=next;
        phase=0;
    }
    // Return the signed sample fraction for the requested level. Draw the
    // companion with the opposite sign. Zero is the common, single draw.
    public float Select(int next,int frame,float now,out int other,float seconds=.37f){
        float dt=now-when;
        other=next;
        if(stamp==0||stamp+1!=frame||dt<0||dt>.24f||dt==0&&next!=from&&next!=to)
            Settle(next);
        stamp=frame;
        when=now;
        if(next!=from&&next!=to){
            if(phase>.5f)from=to;
            to=next;
            phase=0;
        }
        if(from==to)return 0;
        bool forward=next==to;
        phase+=(forward?dt:-dt)/seconds;
        if(phase>=1||phase<=0){
            Settle(next);
            return 0;
        }
        other=forward?from:to;
        return forward?Weight(phase):-Weight(phase);
    }
    // A short range fade also softens the last silhouette, where there
    // is no cheaper level to receive its coverage.
    public static float Fringe(float distanceSquared,float limit){
        if(distanceSquared<=.7569f*limit*limit)return 0;
        float x=(limit-Mathf.Sqrt(distanceSquared))/(.13f*limit);
        return Weight(x);
    }
}
