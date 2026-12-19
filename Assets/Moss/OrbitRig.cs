using UnityEngine;
using static UnityEngine.Mathf;

// A manual orbit around the existing traveler. The player owns azimuth and
// zoom. Hills can lift the arm or shorten it, but never change those inputs.
public sealed class OrbitRig {
    Camera lens;
    Boom saved;
    Vector3 lastFeet;
    bool framed;
    float framedAspect,framedNear;
    readonly TrailGround ground;
    const float Home=3.14f, Chest=.725f, Inclination=12f;
    const float Closest=2.02f, Farthest=4.84f, Ceiling=86f;
    const float LookAhead=.197f;
    public float Height {get;set;}=1.21f;
    static readonly float[] climb={8,23,46,67,99};
    float tilt, requested, range, lift, arm;
    float FarLimit=>ground is FourthGround soil&&soil.Perch.HasValue?6.85f:Farthest;
    Vector3 anchor, lead;
    public float Yaw {get;private set;}

    public OrbitRig(Camera lens, TrailGround ground){
        this.lens=lens;
        this.ground=ground;
    }

    // Room changes may already have destroyed the previous camera. All
    // composition data is local to the arm, including the hand-off mid-zoom.
    public void Rebind(Camera camera){
        if(camera==null)throw new System.ArgumentNullException(nameof(camera));
        lens=camera;
        if(!framed)return;
        Compose(saved,lastFeet,Projection());
    }

    // Paused and unfocused frames skip Step. Refit the parked shot only
    // when projection changes, without advancing the spring or actor clock.
    public void RefreshViewport(){
        if(framed&&(lens.aspect!=framedAspect||lens.nearClipPlane!=framedNear))
            Rebind(lens);
    }

    bool returning,gradeAssist;
    Vector3 previousFocus;
    float pan;
    public void Handoff(Vector3 feet,bool glide){
        // Preserve the player's bearing, elevation and requested zoom.
        // Start from the last *rendered* pivot on another quick switch.
        previousFocus=lastFeet;
        pan=glide&&framed?.32f:0;
        if(pan>0)return;
        lead=default;
        anchor=feet;
        Frame(feet,0,true,default,default);
    }

    public void Reset(Vector3 feet,float yaw,float pitch=Inclination,float distance=Home){
        pan=0;
        float arrivalPitch=Clamp(pitch,-13,64);
        returning=Abs(arrivalPitch-Inclination)>.01f;
        gradeAssist=ground is FourthGround;
        Yaw=Repeat(yaw,360);
        tilt=arrivalPitch;
        range=requested=arm=Clamp(distance,Closest,FarLimit);
        lift=0;
        lead=Vector3.zero;
        anchor=feet;
        Frame(feet,0,true,default,default);
    }

    static float Ease(float rate,float dt)=>1f-Exp(-rate*dt);

    // Stay above the head immediately behind the leader in a tight lane.
    // Reuse the existing grade assist so manual pitch always has priority.
    float ClearancePitch(PartyTrail team,float yaw){
        if(team==null||!gradeAssist)return 0;
        Vector3 pivot=team[team.Leader].Position;
        if(ground.Clearance(pivot.x,pivot.z)>.65f)return 0;
        Vector3 look=new(Sin(yaw*Deg2Rad),0,Cos(yaw*Deg2Rad));
        Vector3 right=new(look.z,0,-look.x);
        float pitch=0;
        for(int id=0;id<GalleryWalk.Members;id++){
            if(id==team.Leader)continue;
            var d=team[id].Position-pivot;
            float back=-Vector3.Dot(d,look);
            if(back<.35f||back>range+.2f)continue;
            float weight=SmoothStep(1,0,InverseLerp(.20f,.58f,Abs(Vector3.Dot(d,right))));
            float angle=Atan2(d.y+GalleryWalk.HeightFor(id)-.32f,back)*Rad2Deg;
            pitch=Max(pitch,weight*Min(36f,angle));
        }
        return pitch;
    }

    public void Step(Vector3 feet,Vector3 velocity,float facingYaw,Vector2 orbitDegrees,float zoom,float dt,PartyTrail team=null){
        // Input is displacement since the previous frame, not degrees/sec.
        Yaw=Repeat(Yaw+orbitDegrees.x,360);
        // Look up at tall arrivals. Lower gently when setting out, yielding
        // to the first manual pitch and never steering the player's heading.
        if(Abs(orbitDegrees.y)>.0001f)gradeAssist=returning=false;
        if((returning||gradeAssist)&&velocity.sqrMagnitude>.012f){
            float horizonPitch=Inclination;
            if(gradeAssist&&ground is FourthGround slope)horizonPitch+=slope.RoadPitch(Yaw);
            if(gradeAssist)horizonPitch=Max(horizonPitch,ClearancePitch(team,Yaw));
            tilt=Lerp(tilt,horizonPitch,Ease(returning?1.9f:3.2f,Clamp(dt,0,.16f)));
            if(Abs(tilt-horizonPitch)<.03f)returning=false;
        }
        tilt=Clamp(tilt+orbitDegrees.y,-13,64);
        dt=Clamp(dt,0,.2f);
        requested=Clamp(requested*Exp(-.129f*Clamp(zoom,-12,12)),Closest,FarLimit);
        // A fast wheel can report several ticks together. Clear() ends at
        // range, so a single jump in that limit would bypass SetLength's
        // speed cap even on open ground. Real contacts still stop at once.
        float eased=Lerp(range,requested,Ease(14,dt));
        range=Max(eased,range-10f*dt);

        // Do not inherit head bob or the rotation of the character's root.
        // A short lead in the direction of travel makes starts and stops soft.
        velocity.y=0;
        lead=Vector3.Lerp(lead,Vector3.ClampMagnitude(velocity*.095f,.174f),Ease(8,dt));
        if(pan>0){
            pan=Max(0,pan-dt);
            feet=Vector3.Lerp(feet,previousFocus,SmoothStep(0,1,pan/.32f));
        }
        var before=anchor;
        anchor=Vector3.Lerp(anchor,feet,Ease(20,dt));
        anchor.y=Lerp(before.y,feet.y,Ease(10,dt));
        float horizon=dt>0?Min(1f/dt,120)*LookAhead:0;
        var turn=new Vector2(Clamp(orbitDegrees.x*horizon,-22,22),Clamp(orbitDegrees.y*horizon,-18,18));
        var travel=Vector3.ClampMagnitude(velocity*LookAhead,.365f);
        if(travel.sqrMagnitude>.000004f&&!ground.CanStand(feet+travel)){
            // The actor will stop at the bank. Never start the preview inside it.
            float low=0,high=1;
            for(int j=0;j<3;j++){
                float u=(low+high)*.5f;
                if(ground.CanStand(feet+travel*u))low=u;
                else high=u;
            }
            travel*=low;
        }
        Frame(feet,dt,false,turn,travel);
    }

    readonly struct Boom {
        public readonly Vector3 pivot,back;
        public readonly float pitch;
        public Boom(Vector3 pivot,float yaw,float pitch){
            this.pivot=pivot;
            this.pitch=pitch;
            float y=yaw*Deg2Rad;
            back=new Vector3(-Sin(y),0,-Cos(y));
        }
        public Vector3 Direction(float rise){
            float a=Deg2Rad*Min(Ceiling,pitch+rise);
            return back*Cos(a)+Vector3.up*Sin(a);
        }
    }

    float Clear(Boom ray,float radius,float rise=0){
        const float skin=.022f;
        float hit=ground.CameraDistance(ray.pivot,ray.Direction(rise),range+skin,radius);
        return Clamp(hit-skin,0,range);
    }

    // Ascend only far enough to see over a bank. The search always starts
    // at the manual elevation, so it settles to the same solution at rest.
    float Threshold=2.43f;
    float Evade(Boom ray,float radius,float free,out float best){
        best=free;
        if(free>=Threshold)return 0;
        float low=0, high=0;
        foreach(float step in climb){
            float delta=Min(Ceiling-ray.pitch,step);
            float d=Clear(ray,radius,delta);
            if(d>best){high=delta;best=d;}
            if(d>=Threshold){
                float mid=(low+delta)*.5f;
                float m=Clear(ray,radius,mid);
                if(m>=Threshold){high=mid;best=m;}
                break;
            }
            if(ray.pitch+delta>=Ceiling)break;
            low=delta;
        }
        // Passing under a branch can be preferable to swinging all the way
        // over it for only a few extra centimetres of clearance.
        if(free>1.18f&&Min(Threshold,best)-free<.00014f*high*high){best=free;return 0;}
        return high;
    }

    float Projection(){
        framedAspect=lens.aspect;
        framedNear=lens.nearClipPlane;
        return .414214f*Max(1f,.78f/Max(.42f,framedAspect));
    }
    float Corner(float tangent)=>framedNear*Sqrt(1+tangent*tangent*(1+framedAspect*framedAspect));

    void Frame(Vector3 feet,float dt,bool reset,Vector2 turn,Vector3 travel){
        Threshold=Min(range-.015f,ground.FramingDistance(feet));
        float tangent=Projection();
        // The arm only needs room for normal zoom. A close-up can use a
        // wider FOV at the eye, checked separately after fitting the actor.
        float radius=Max(.145f,Corner(tangent*1.44f)+.018f);
        float corner=Corner(1.28f);
        var offset=Vector3.ClampMagnitude(anchor+lead-feet,.084f);
        anchor=feet+offset-lead;
        var pivot=feet+Vector3.up*Chest+offset;

        // Preview two points along the turn. A thin branch can fall between
        // the current and final sightlines, especially on a long zoom.
        var now=new Boom(pivot,Yaw,tilt);
        var next=new Boom(pivot+travel,Yaw+turn.x,Clamp(tilt+turn.y,-13,64));
        var mid=new Boom(pivot+travel*.5f,Yaw+turn.x*.5f,.5f*(tilt+next.pitch));
        bool moving=Abs(turn.x)+Abs(turn.y)>.01f||travel.sqrMagnitude>.000004f;
        float free=Clear(now,radius);
        float future=moving?Clear(next,radius+.024f):free;
        float middle=moving?Clear(mid,radius+.015f):free;
        float ahead=Min(middle,future);
        float shortest=Min(free,ahead);
        var blocked=ahead<free?(middle<future?mid:next):now;
        float avoid=Evade(blocked,radius,shortest,out float best);
        float target=avoid*SmoothStep(0,1,Clamp01((Threshold-shortest)/.13f));
        float previous=lift;
        float ease=Ease(target>lift?12:5,dt);
        lift=reset?target:MoveTowards(lift,Lerp(lift,target,ease),(target>lift?186:144)*dt);
        lift=Min(lift,Ceiling-tilt);
        if(lift<.05f)lift=0;
        float clear=lift==0?free:Clear(now,radius,lift);

        // Check the actual interpolated view, not just the destination.
        if((moving||offset.sqrMagnitude>.000016f)&&clear<arm-.17f&&lift<Ceiling-tilt){
            float up=Min(Ceiling-tilt,Max(previous,lift+2.8f));
            float d=Clear(now,radius,up);
            if(d>clear+.2f){lift=up;clear=d;}
        }
        if(clear<.58f){
            if(ahead<free)avoid=Evade(now,radius,free,out best);
            if(best>clear+.05f){lift=avoid;clear=best;}
        }
        if(moving&&lift>0)
            ahead=Min(Clear(next,radius+.025f,lift),Clear(mid,radius+.018f,lift));
        SetLength(now,clear,moving?ahead:clear,radius,corner,target,dt,moving||offset.sqrMagnitude>.000016f,reset);
        saved=now;lastFeet=feet;framed=true;
        Compose(now,feet,tangent);
    }

    void SetLength(Boom now,float clear,float ahead,float radius,float corner,float target,float dt,bool moving,bool reset){
        // A wider sweep eases into contact near tangencies. The inner limit
        // always protects the lens even after a sudden change in direction.
        float steep=SmoothStep(0,1,Max(InverseLerp(10,21,lift),InverseLerp(25,45,tilt)));
        float relaxed=Lerp(range,Min(range,2.48f),SmoothStep(0,1,InverseLerp(12,62,lift)));
        if(relaxed>1.18f&&clear>1.18f){
            float edge=Clear(now,radius+.119f,lift);
            float narrow=SmoothStep(1,0,InverseLerp(.87f,1.07f,edge));
            float reserve=Max(Lerp(2.35f,1.25f,Max(steep,narrow)),edge+.095f);
            if(edge>.2f)relaxed=Min(relaxed,reserve);
        }
        float safe=Min(clear,relaxed);
        if(reset){arm=safe;return;}
        safe=Min(safe,Max(Lerp(1.55f,1.02f,steep),ahead));
        bool urgent=ahead<1.12f&&target>24;
        float rate=safe>=arm?(moving?6:9):urgent?17:10;
        float speed=safe>=arm?6:Min(urgent?16:12,Lerp(16,10,InverseLerp(3.05f,4f,arm)));
        float next=MoveTowards(arm,Lerp(arm,safe,Ease(rate,dt)),speed*dt);
        if(moving&&next>clear+.1f&&corner+.012f<radius){
            // Keep enough travel in reserve for the next frame if a steep
            // bank is already in the outer sweep. Never relax the inner limit.
            if(urgent)next=Min(next,Max(arm-speed*dt,clear+speed*dt));
            clear=Clear(now,Max(corner+.012f,.102f),lift);
        }
        arm=Min(clear,next);
    }

    void Fit(Boom now,Vector3 eye,Vector3 feet,float normal,out float tangent,out float view){
        // Leave room for the path at walking distance. By a wall, fit both
        // the feet and the tips of the ears using their actual angular span.
        float bias=5.55f*SmoothStep(0,1,InverseLerp(Closest,3.78f,arm));
        tangent=normal*Clamp(1.94f/Max(arm,.1f),1f,1.44f);
        view=tilt+lift-bias;
        if(arm<2.45f){
            float x=Max(.001f,Vector3.Dot(eye-feet,now.back));
            // Radial support of the current model at the toe, skirt and ear.
            // The centre line alone cuts off the near foot on grazing views.
            float y=eye.y-feet.y;
            // Include a downhill planted foot and a forward stride.
            float bottom=Max(Atan2(y+.031f,x-.213f),Atan2(y-.103f,x-.351f));
            float top=Atan2(y-Height,x+(y>Height?.223f:-.223f));
            tangent=Max(tangent,Min(1.28f,Tan(.5f*(bottom-top))/.94f));
            float halfFrame=Atan(.94f*tangent);
            float middle=.5f*(bottom+top);
            float radius=Max(0,halfFrame-.5f*(bottom-top));
            view=Min(Ceiling,Clamp(view*Deg2Rad,middle-radius,middle+radius)*Rad2Deg);
        }
    }
    void Compose(Boom now,Vector3 feet,float normal){
        var eye=now.pivot+now.Direction(lift)*arm;
        Fit(now,eye,feet,normal,out float tangent,out float view);
        // A new lens may be wider than the previous sweep. Only move it if
        // its actual near plane is at risk. Sweeping the largest possible
        // close-up all the way from the chest catches distant slopes even
        // with an unobstructed 45 degree shot.
        float corner=Corner(tangent);
        if(corner>.102f&&ground.CameraDistance(eye,-now.Direction(view-now.pitch),.01f,corner)<.0099f){
            float radius=Corner(1.28f)+.018f;
            float safe=Clear(now,radius,lift);
            float rise=Evade(now,radius,Clear(now,radius),out float best);
            if(best>safe){lift=rise;safe=best;}
            arm=Min(arm,safe);
            eye=now.pivot+now.Direction(lift)*arm;
            Fit(now,eye,feet,normal,out tangent,out view);
        }
        lens.orthographic=false;
        lens.fieldOfView=2*Rad2Deg*Atan(tangent);
        lens.transform.SetPositionAndRotation(eye,Quaternion.Euler(view,Yaw,0));
    }
}
