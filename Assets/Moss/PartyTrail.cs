using UnityEngine;
using static UnityEngine.Mathf;

// One motor per party member, in the same unwrapped section of the spiral.
// Keep scene objects out of this state: the outing survives a trip to Study.
public sealed class PartyTrail {
    public const float RecallRange=8f;
    const int N=GalleryWalk.Members;
    const float Spacing=.115f;
    readonly TrailGround ground;
    readonly TrailMotor[] motors=new TrailMotor[N];
    readonly Vector3[] trail=new Vector3[96];
    readonly Companion[] friends=new Companion[N];
    struct Companion {
        public Vector3 goal,expected;
        public float clock,blocked;
        public bool walking,holdPosition,wing;
    }
    int first,count,left;
    Vector3 heading;
    public int Leader {get;private set;}
    public int Recalls {get;private set;}
    public TrailMotor this[int i]=>motors[i];
    TrailMotor Lead=>motors[Leader];
    Vector3 Right=>new(heading.z,0,-heading.x);

    public PartyTrail(TrailGround ground,int hero,TrailMotor current){
        this.ground=ground;
        for(int i=0;i<N;i++){
            motors[i]=i==hero?current:new TrailMotor(ground);
            motors[i].Scale=GalleryWalk.TravelScale(i);
        }
    }
    static Vector3 Flat(Vector3 d){d.y=0;return d;}
    static Vector3 Forward(float yaw)=>new(Sin(yaw*Deg2Rad),0,Cos(yaw*Deg2Rad));
    int Other(int id)=>3-Leader-id;
    void Restart(int hero){
        Leader=hero;
        heading=Forward(Lead.Yaw);
        count=1;first=0;trail[0]=Lead.Position;
        for(int i=0;i<N;i++)friends[i]=default;
    }
    // A gap is not part of the trail. Let Follow test every companion's
    // real position on the new ground and recall by the usual rules.
    internal void ResumeOnFoot()=>Restart(Leader);
    public void Arrive(int hero){
        Restart(hero);
        left=(hero+1)%N;
        Place(left,false);
        Place(Other(left),true);
    }
    internal void TakeLead(int hero){
        if(Leader==hero)return;
        Restart(hero);
        left=(hero+1)%N;
        // Match the nearer sides, and don't shuffle the whole party just
        // because the player passed control while standing still.
        if(Vector3.Dot(this[left].Position-this[Other(left)].Position,Right)>0)left=Other(left);
        for(int i=0;i<N;i++)if(i!=hero){
            friends[i].goal=this[i].Position;
            friends[i].holdPosition=true;
        }
    }
    // Ground.CanStand is horizontal. Also reject height discontinuities,
    // e.g. the deck above the bank beside the stairs.
    bool Clear(Vector3 a,Vector3 b){
        float d=Flat(b-a).magnitude;
        int n=Max(1,CeilToInt(d/.12f));
        float h=a.y,limit=.10f+1.15f*d/n;
        for(int i=1;i<=n;i++){
            var p=Vector3.LerpUnclamped(a,b,(float)i/n);
            if(!ground.CanStand(p))return false;
            float next=ground.Height(p);
            if(Abs(next-h)>limit)return false;
            h=next;
        }
        return Abs(h-b.y)<.16f;
    }
    internal bool CanPanFrom(Vector3 previous)=>Vector3.Distance(previous,Lead.Position)<3.6f&&Clear(previous,Lead.Position);
    bool Landing(Vector3 point,out Vector3 feet){
        feet=point;
        if(!ground.CanStand(point))return false;
        feet.y=ground.Height(point);
        return Abs(Lead.Position.y-feet.y)<1.95f&&Clear(Lead.Position,feet);
    }
    Vector3 Wing(int id)=>Right*(id==left?-.94f:.97f)-heading*(id==left?.77f:1.01f);
    void Place(int id,bool avoidOther){
        var origin=Lead.Position;
        var preferred=Wing(id);
        var best=origin;
        float score=-1;
        // Try the open side first, then the trail axis and the other
        // directions. Include forward space for dead ends on narrow paths.
        for(int ring=0;ring<5;ring++){
            float radius=ring==0?preferred.magnitude:ring==1?.87f:ring==2?1.79f:ring==3?.57f:.32f;
            for(int j=ring==0?-2:0;j<24;j++){
                Vector3 offset=j==-2?preferred:j==-1?-heading*(id==left?.91f:1.81f):
                    Forward(Lead.Yaw+180+(j%2==0?1:-1)*((j+1)/2)*15)*radius;
                var candidate=origin+offset;
                float gap=avoidOther?Flat(candidate-this[Other(id)].Position).magnitude:10;
                float quality=Min(.77f,Min(gap,radius));
                if(quality<=score||!Landing(candidate,out var stand))continue;
                best=stand;score=quality;
                if(score>=.77f)break;
            }
            if(score>=.77f)break;
        }
        this[id].Reset(best,Lead.Yaw);
        friends[id]=new Companion{goal=best,expected=best,clock=.035f*id};
    }
    Vector3 Sample(int i)=>trail[(first+i)%trail.Length];
    internal void Track(float dt){
        var p=Lead.Position;
        var delta=Flat(p-trail[first]);
        if(delta.sqrMagnitude>=Spacing*Spacing){
            first=(first+trail.Length-1)%trail.Length;
            trail[first]=p;
            count=Min(count+1,trail.Length);
        }
        if(Lead.Velocity.sqrMagnitude>.025f){
            float yaw=Atan2(heading.x,heading.z)*Rad2Deg;
            float turn=Abs(DeltaAngle(yaw,Lead.Yaw));
            heading=turn>105f?Forward(Lead.Yaw):
                Forward(MoveTowardsAngle(yaw,Lead.Yaw,Min(300*dt,turn*(1-Exp(-9f*dt)))));
            // When the group reverses the old right flank is now the
            // left flank. Reassign the wings instead of crossing the path.
            if(Vector3.Dot(this[left].Position-this[Other(left)].Position,Right)>.45f){
                left=Other(left);
                friends[left].clock=friends[Other(left)].clock=0;
            }
        }
    }
    // Retain distance along the actual walk, not a straight offset through
    // a corner. At the start of a walk the history may not be long enough.
    Vector3 Behind(float back,out int index){
        Vector3 last=Lead.Position;
        for(int i=0;i<count;i++){
            var p=Sample(i);
            float d=Flat(last-p).magnitude;
            if(d>=back){index=i;return Vector3.Lerp(last,p,back/d);}
            last=p;back-=d;
        }
        index=count;
        if(Landing(last-heading*back,out var extension))return extension;
        return last;
    }
    bool Plan(int id,Vector3 from,out Vector3 goal,out bool wing){
        var p=Lead.Position;
        // On open ground walk slightly out of step, leaving the player's
        // sight line clear. At a bank/door both use one file.
        wing=Landing(p+Wing(id),out goal)&&Clear(from,goal);
        if(wing)return true;
        Vector3 line=Behind(id==left?.91f:1.81f,out int index);
        if(Clear(from,line)){
            goal=line;
            return true;
        }
        // Look ahead only as far as a walkable chord permits. Check the
        // connection back to the leader, too, after doubling back.
        var last=line;
        for(int i=index;i<count;i++){
            var sample=Sample(i);
            if(!Clear(last,sample))break;
            if(Clear(from,sample)){goal=sample;return true;}
            last=sample;
        }
        // A companion can be in front of the leader after a hand-off.
        // Wait on the near side of a turn if the player is already close.
        if(!Clear(from,p))return false;
        var delta=Flat(from-p);
        goal=delta.sqrMagnitude<.82f?from:p+delta.normalized*.83f;
        goal.y=ground.Height(goal);
        return true;
    }

    // A true result asks the caller to discard stale planted feet and
    // cloth inertia. Never move the controlled actor to recover a follower.
    public bool Follow(int id,float dt,out float turn){
        var m=this[id];
        ref Companion f=ref friends[id];
        float before=m.Yaw;
        turn=0;
        var from=m.Position;
        Vector3 toLeader=Flat(Lead.Position-from);
        bool lost=(Lead.Position-from).sqrMagnitude>RecallRange*RecallRange;
        f.clock-=dt;
        if(!lost&&(f.clock<=0||from!=f.expected)){
            f.clock=.075f;
            lost=!ground.CanStand(from)||Abs(ground.Height(from)-from.y)>.28f||!Plan(id,from,out f.goal,out f.wing);
        }
        if(lost||f.blocked>1.05f){
            Place(id,true);
            Recalls++;
            return true;
        }
        float speed=Lead.Velocity.magnitude;
        if(speed>.08f)f.holdPosition=false;
        // Test chords at a lower rate, but move the open-ground target
        // every frame so a straight run never pulses at the probe frequency.
        var delta=f.wing?toLeader+Wing(id):Flat(f.goal-from);
        if(f.holdPosition&&toLeader.sqrMagnitude>.49f&&toLeader.sqrMagnitude<6.25f)delta=default;
        // Anticipate an about-face without pushing or deflecting the player.
        Vector3 side=Right*(id==left?-1:1);
        // A new leader may be to one side of both companions. Round their
        // back shoulder before crossing their lane, even at walking pace.
        float across=Vector3.Dot(toLeader,Right);
        float rear=Vector3.Dot(toLeader,heading);
        if(rear<.82f&&rear> -1.7f&&Abs(across)<1.65f&&delta.sqrMagnitude>.01f){
            Vector3 outward=Abs(across)<.11f?side:across<0?Right:-Right;
            float width=Sqrt(Max(0,.81f-Min(.81f,Max(0,rear)*Max(0,rear))));
            if(Vector3.Dot(delta,outward)<width-Abs(across)){
                var route=toLeader+outward*.93f-heading*.87f;
                if(ground.CanStand(from+route.normalized*.24f))delta=route;
            }
        }
        Vector3 between=Flat(from-this[Other(id)].Position);
        float gap=between.magnitude;
        if(gap<.9f){
            var outward=gap>.01f?between/gap:side;
            float inward=Vector3.Dot(delta,outward);
            float correction=Max(0,(.74f-gap)*1.8f-inward);
            delta+=outward*correction*SmoothStep(0,1,InverseLerp(.9f,.63f,gap));
        }
        var soon=toLeader+Lead.Velocity*.29f;
        if(soon.sqrMagnitude<.77f*.77f){
            var avoid=Vector3.Dot(toLeader,Right)>0?-Right:Right;
            if(Abs(Vector3.Dot(toLeader,Right))<.05f)avoid=side;
            delta+=avoid*(.77f-soon.magnitude)*1.65f;
        }
        float dist=delta.magnitude;
        if(dist>(speed>.15f?.19f:.37f))f.walking=true;
        if(dist<.105f)f.walking=false;
        float desired=f.walking?Min(2.95f,Min(dist*6f,speed+2.35f*Max(0,dist-.26f))):0;
        if(f.walking)desired=Max(desired,Min(.61f,dist*3.5f));
        Vector3 v=delta.normalized*desired;
        m.Follow(new Vector2(v.x,v.z),dt);
        f.expected=m.Position;
        turn=DeltaAngle(before,m.Yaw);
        // Allow a full pivot and normal braking before treating a failed
        // slide against a concave bank as a disconnected path.
        bool stuck=desired>.5f&&m.Velocity.sqrMagnitude<.025f&&toLeader.sqrMagnitude>2.1f*2.1f;
        f.blocked=stuck?f.blocked+dt:0;
        return false;
    }
}
