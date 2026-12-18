using System;
using UnityEngine;
using static UnityEngine.Mathf;

// XZ travel in metres. 0 degrees faces +Z. The model's authored -Z forward
// is handled by its owner. Velocity is actual horizontal motion, after sliding.
public sealed class TrailMotor {
    public const float WalkSpeed=1.025f,RunSpeed=2.325f,TurnRate=420f;
    public const float Braking=18f;
    const float Acceleration=9f;
    public Vector3 Position {get; private set;}
    public Vector3 Velocity {get; private set;}
    public float Yaw {get; private set;}
    readonly TrailGround ground;
    public float Scale {get;set;}=1;
    float speed;
    Vector2 stoppedPush;

    public TrailMotor(TrailGround ground){
        this.ground=ground??throw new ArgumentNullException(nameof(ground));
        Reset(TrailGround.Spawn,180f);
    }
    public void Reset(Vector3 position,float yaw){
        if(!ground.CanStand(position))position=TrailGround.Spawn;
        position.y=ground.Height(position.x,position.z);
        Position=position;
        Yaw=Repeat(yaw,360f);
        Velocity=Vector3.zero;
        speed=0;
        stoppedPush=default;
    }
    public void Step(Vector2 worldMove,bool run,float dt)=>
        Advance(worldMove,Scale*(run?RunSpeed:WalkSpeed),dt);

    // The AI specifies a speed in metres/sec, including catch-up. It never
    // changes the player's scale, turn limits, braking or collision response.
    internal void Follow(Vector2 velocity,float dt)=>Advance(velocity.normalized,velocity.magnitude,dt);

    void Advance(Vector2 worldMove,float limit,float dt){
        if(!(dt>0))return;
        float wish=Clamp01(worldMove.magnitude);
        if(wish<.001f){
            stoppedPush=default;
            if(speed<=0){Velocity=Vector3.zero;return;}
            wish=0;
        }
        Vector2 input=wish>0?worldMove.normalized:Vector2.zero;
        // Even a slow frame cannot cross one 2 cm standing cell in a substep.
        dt=Min(dt,.25f);
        float desired=wish*limit;
        int count=Max(1,CeilToInt(dt*Max(120f,Max(speed,desired)/.02f)));
        float h=dt/count;
        Vector2 p=new Vector2(Position.x,Position.z),start=p;
        for(int i=0;i<count;i++)Integrate(ref p,input,desired,h);
        Vector2 travel=p-start;
        Velocity=new Vector3(travel.x/dt,0,travel.y/dt);
        Position=new Vector3(p.x,ground.Height(p.x,p.y),p.y);
    }
    void Integrate(ref Vector2 p,Vector2 input,float desired,float dt){
        float gap=ground.Clearance(p.x,p.y);
        if(desired>0){
            Vector2 blocked=default;
            if(gap<.055f){
                Vector2 n=ground.Normal(p);
                float into=Vector2.Dot(input,n);
                if(into<0){
                    // Ease from approach to tangent. Suppress creeping when
                    // pushing directly into a wall or the water's edge.
                    Vector2 tangent=input-n*into;
                    float approach=SmoothStep(0,1,InverseLerp(.002f,.055f,gap));
                    // Keep a live slide down to 11% lateral input. Once
                    // completely stopped, require 25%. Small normal changes
                    // or a slow pan must not repeatedly swing the target by
                    // nearly 90 degrees. A distinct new push releases at once.
                    bool held=Vector2.Dot(stoppedPush,input)>.99f;
                    float minimumSquared=held ? .25f*.25f : .0121f;
                    if(tangent.sqrMagnitude<minimumSquared)tangent=Vector2.zero;
                    Vector2 steer=Vector2.Lerp(tangent,input,approach);
                    desired*=steer.magnitude;
                    if(desired<.012f){
                        if(speed==0&&tangent==Vector2.zero)blocked=input;
                        desired=0;
                    }
                    if(steer.sqrMagnitude>.0001f)input=steer.normalized;
                }
            }
            stoppedPush=blocked;
            float aim=Atan2(input.x,input.y)*Rad2Deg;
            float error=DeltaAngle(Yaw,aim);
            // Brake on a reversal and turn in place. Smaller corrections
            // follow a curved path so the feet need not travel sideways.
            float speedLimit=SmoothStep(1,0,InverseLerp(4f,95f,Abs(error)));
            desired*=speedLimit;
            float step=Min(TurnRate,65f+Abs(error)*10f)*dt;
            Yaw=Repeat(Yaw+Clamp(error,-step,step),360f);
        }
        float next=MoveTowards(speed,desired,(desired>speed?Acceleration:Braking)*dt);
        float stride=.5f*(speed+next)*dt;
        speed=next;
        if(stride<=0)return;
        Vector2 move=new Vector2(Sin(Yaw*Deg2Rad),Cos(Yaw*Deg2Rad))*stride;
        Vector2 q=p+move;
        if(ground.Clearance(q.x,q.y)>=0){p=q;return;}
        // Keep the valid prefix up to the contact. Resolve the unspent
        // portion against the tangent and clip again at concave corners.
        Vector2 hit=Clip(p,q),normal=ground.Normal(hit);
        Vector2 tail=q-hit;
        Vector2 slide=tail-normal*Min(0,Vector2.Dot(tail,normal));
        // A tangent to the footprint-scale normal can still point a fraction
        // inward on a faceted edge. Resolve the endpoint out of that facet,
        // bounded by this step's budget. Otherwise one corner stops a slide.
        q=hit+slide;
        if(slide.sqrMagnitude>1e-10f){
            for(int i=0;i<3;i++){
                float d=ground.Clearance(q.x,q.y);
                if(d>=.0005f)break;
                q+=ground.Normal(q)*(.0006f-d);
            }
            q=p+Vector2.ClampMagnitude(q-p,stride);
        }
        if(ground.Clearance(q.x,q.y)<0)q=Clip(hit,q);
        speed=Min(speed,(q-p).magnitude/dt);
        p=q;
    }
    Vector2 Clip(Vector2 a,Vector2 b){
        for(int i=0;i<9;i++){
            Vector2 mid=(a+b)*.5f;
            if(ground.Clearance(mid.x,mid.y)<0)b=mid;
            else a=mid;
        }
        return a;
    }
}
