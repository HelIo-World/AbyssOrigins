using UnityEngine;
using static UnityEngine.Mathf;

public sealed partial class GalleryWalk {
    // The sign of the blend distinguishes a release in progress from a cue.
    // Both travel with the other outing state when switching rooms.
    void AdvanceGreeting(float dt,bool hasDirection,bool stopped){
        if(dt<=0)return;
        ref float t=ref outing.greet;
        ref float w=ref outing.blend;
        const float edge=.19f;
        const float end=Wayfarer.GestureDuration;
        if(t==0){
            // Holding a movement key takes precedence. When G coincides with
            // braking, let the trailing foot settle before lifting the paws.
            if(hasDirection){t=-1;w=0;return;}
            if(!stopped||(!guest&&(!actor.LeftPlanted||!actor.RightPlanted)))return;
        }
        if(hasDirection||w<0){
            // Cross-fading a raised paw straight down cuts through the lock.
            // Retrace the lift or finish the drop along its authored arc. Only
            // blend into a stride very close to the neutral end of that arc.
            float target=t<end*.5f?0:end;
            // Re-evaluate the braking curve across a long draw. Advancing
            // once at the initial speed can skip both the slowdown and blend.
            int count=Max(1,CeilToInt(dt*60));
            for(int i=0;i<count && t!=target;i++){
                float distance=Abs(target-t);
                float rate=Lerp(1.15f,6.2f,SmoothStep(0,1,InverseLerp(edge,.46f,distance)));
                t=MoveTowards(t,target,dt/count*rate);
            }
            w=-Clamp01(Abs(target-t)/edge);
        }else{
            t=Min(end,t+dt);
            w=Clamp01(Min(t,end-t)/edge);
        }
        if(w==0)t=-1;
    }
}

public sealed partial class Wayfarer {
    public void RambleGesture(float time,float weight){
        if(weight==0)return;
        var face=expression;
        float uphill=(rotation[0]*Vector3.right).y;
        float bank=Asin(Clamp(uphill,-1,1))*Rad2Deg;
        float raised=Ease(.48f,1.22f,Min(time,GestureDuration-time));
        var left=footL;
        var right=footR;
        var miss=highestMiss;
        for(int i=0;i<Count;i++){
            leadShift[i]=joints[i].localPosition;
            leadTurn[i]=joints[i].localRotation;
        }
        Gesture(time);
        // Gesture is also used by the independent, seekable studio action.
        // Its neutral lower body must not overwrite the trail's support data.
        footL=left;footR=right;highestMiss=miss;
        float w=SmoothStep(0,1,Abs(weight));
        for(int i=0;i<Count;i++){
            // Keep the solved footprint, cuff deformation and tail clearance.
            bool lower=i==0||i==7||i==8||i>=37||i>=Minus&&i<Minus+3||i>=Plus&&i<Plus+3;
            float amount=lower?0:w;
            Vector3 link=bind[i]-(parents[i]>=0?bind[parents[i]]:Vector3.zero);
            var goal=joints[i].localRotation;
            // The uphill hip rises independently of the rib cage. Gently
            // level the greeting after the paws leave the sash, and carry
            // the uphill pendant forward so it clears the side pocket.
            if(i==1)goal=Quaternion.Euler(0,0,-.72f*bank*raised)*goal;
            if(i==Minus+10||i==Plus+10){
                float high=Clamp01((i==Minus+10?-uphill:uphill)/.17f);
                goal=Quaternion.Euler(3.75f*high*raised,0,0)*goal;
            }
            Set(i,Quaternion.Slerp(leadTurn[i],goal,amount),
                  Vector3.Lerp(leadShift[i],joints[i].localPosition,amount)-link);
        }
        Send(Vector4.Lerp(face,expression,w),w*blush);
    }
}
