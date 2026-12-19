using UnityEngine;
using static UnityEngine.Mathf;
using static RimRoute;

public sealed partial class GalleryWalk {
    RimGarden rim;
    Passage haul;
    Leg reading;
    float noticeUntil;
    string notice;
    public bool Pulling=>haul!=null;
    public int Cup=>OnLayer?outing.cup:0;
    public int RimNode=>Origin(Cup,Station);
    public bool Observing=>OnLayer&&Hero==0&&rim!=null&&rim.Sensing;
    public float ObservedLoad=>Observing?reading.Cost:0;
    bool InReach=>OnLayer&&!studio&&Exploring&&rim!=null&&rim.Active&&!Pulling&&
        (Cup>0||NearDoor(RimNode,Traveler.Position,Station));
    void CancelSense(){rim?.ClearSight();reading=default;}
    void ResetCrossing(){
        if(outing!=null){
            outing.cup=0;
            if(outing.ground is FourthGround soil)soil.Perch=null;
        }
        returning?.Reset();
        CancelSense();haul=null;rim?.Stow();
        notice=null;noticeUntil=0;
    }
    void ShowCups(){
        if((Station<RimRoute.Start-165||Station>End+165)&&Cup==0&&!Pulling){
            if(rim!=null)rim.Active=false;
            return;
        }
        rim??=new RimGarden();
        rim.Active=true;
        rim.Detail(Pulling?CurrentActor.position:outing.motor.Position,focus.time);
        if(rim.Sensing&&(!InReach||Hero!=0||reading.from!=RimNode))CancelSense();
    }
    const float AimRadius=.16f; // fraction of the viewport height
    bool InSight(Leg path,out Vector2 at){
        Vector3 v=lens.WorldToViewportPoint(path.Target);
        at=new Vector2(v.x,v.y);
        return v.z>.06f&&v.x>.008f&&v.y>.008f&&v.x<.992f&&v.y<.992f;
    }
    bool CanPick(Leg path)=>InReach&&Allowed(RimNode,path,Hero,Traveler.Position,Station);
    // Score by distance to the optical centre. Keep the hit circle round
    // across aspect ratios and use the same result for the halo and E.
    Leg CenteredRim(){
        Leg picked=default;
        if(!InReach||chartHidden||paused||MapOpen)return picked;
        float best=AimRadius*AimRadius;
        foreach(var p in Edges)if(CanPick(p)&&InSight(p,out var at)){
            float dx=(at.x-.5f)*lens.aspect,dy=at.y-.5f;
            float d=dx*dx+dy*dy;
            if(d<best){best=d;picked=p;}
        }
        return picked;
    }
    public bool InteractWithRim(){
        var link=CenteredRim();
        if(!link.Valid)return false;
        pointer=default;
        if(Hero==0){
            if(Observing&&reading.to==link.to){CancelSense();return true;}
            reading=link;
            rim.Sense(link,focus.time);
            notice=null;
            return true;
        }
        if(Hero!=1)return false;
        CancelSense();
        outing.greet=-1;outing.blend=0;
        haul=new Passage(this,link);
        return true;
    }
    // Wind-up, release, tension, rim contact, then the trailing steps.
    const float Draw=.40f,Fire=.36f,Stand=2.30f;
    public float ClimbTime=>haul==null?float.NegativeInfinity:haul.time-haul.grab;
    public float CastTime=>haul==null?float.NegativeInfinity:haul.time-haul.run-Draw;
    sealed class Passage {
        public readonly Leg link;
        public readonly Vector3 take,eye,inward,hang,plant;
        public readonly Quaternion face,view;
        public readonly float fov,grab,yaw,inYaw,side,run,liftoff,landingYaw,landingPitch,landingRange,stand,strideYaw;
        public float time;
        public Vector3 release;
        public bool fired;
        public Passage(GalleryWalk g,Leg route){
            link=route;
            eye=g.transform.position;view=g.transform.rotation;fov=g.lens.fieldOfView;
            take=g.Member(1).position;face=g.Member(1).rotation;
            inward=link.Inward;
            float gap=Shore(link.to)?.336f:.284f;
            hang=link.Target-inward*gap-Vector3.up*.778f;
            plant=LaunchPoint(route,take);
            if(Shore(link.from))plant.y=g.outing.ground.Height(plant.x,plant.z);
            float dist=Vector3.Distance(take,plant);
            run=dist>.025f?.23f+dist/3.35f:0;
            liftoff=run+Draw+Fire;
            grab=liftoff+Max(2.04f,.75f+Vector3.Distance(plant,hang)/11.42f);
            yaw=YawOf(hang-take);inYaw=YawOf(inward);
            float offset=DeltaAngle(inYaw,yaw);
            FrameLanding(link,out landingYaw,out landingPitch,out landingRange);
            strideYaw=YawOf(link.B-link.Target);
            stand=Stand+Max(0,Vector3.Distance(link.B,link.Target)-3.2f)/3.86f;
            float exit=DeltaAngle(inYaw,landingYaw);
            // Keep the camera on one shoulder across flight and contact.
            // On oblique approaches the safe side of the wall takes priority.
            float preferred=Abs(offset)>55?offset:offset+exit;
            side=inYaw+(preferred>0?1:-1)*65;
        }
    }
    // For a downhill throw, step up to the last patch from which a
    // straight wrist-to-lip shot clears the takeoff bank. Never loft it.
    static Vector3 LaunchPoint(Leg edge,Vector3 take){
        // The wide basin needs a run-up even for the nearly level exit.
        if(edge.Target.y>=take.y-(edge.from==Basin?0f:1f))return take;
        var center=Shore(edge.from)?Vector3.zero:Seat(edge.from);
        var d=Vector3.ProjectOnPlane(edge.Target-take,Vector3.up);
        float lo=0,hi=1;
        for(int k=0;k<12;k++){
            float f=(lo+hi)*.5f;
            var p=take+d*f;p.y=center.y;
            bool above;
            if(Shore(edge.from)){
                var bank=Descent.Cross(Descent.At(p.x,p.z,StationAt(edge.from)));
                above=p.magnitude>bank.r-bank.l-.26f;
            }else above=(p-center).magnitude<11.46f*Scale(edge.from);
            if(above)lo=f;else hi=f;
        }
        float slope=(take.y-edge.Target.y+.71f)/Max(1,(1-hi)*d.magnitude);
        float last=Clamp(.49f/slope,.83f,2.3f);
        float walk=hi*d.magnitude-last;
        return walk>.08f?take+d.normalized*walk:take;
    }
    static float Curve(float a,float b,float t)=>SmoothStep(0,1,InverseLerp(a,b,t));
    void SetCup(int node){
        var soil=(FourthGround)outing.ground;
        bool bank=Shore(node);
        soil.Perch=bank?(Vector3?)null:Seat(node);
        soil.PerchRadius=bank?0:WalkRadius(node);
        soil.Locate(StationAt(node));
        outing.cup=bank?0:node;
    }
    void AtLip(Passage crossing){
        var leg=crossing.link;
        SetCup(leg.to);
        var yaw=crossing.landingYaw;
        outing.motor.Reset(leg.B,yaw);
        Team.ResumeOnFoot();
        layer.BeforeOrbit(outing.motor.Position,focus.time);
        // Both followers are still where they were when the hand left.
        // Follow detects the gap and uses the normal safe-place search.
        PoseOutdoor(1f/60,0);
        outing.orbit.Reset(outing.motor.Position,yaw,crossing.landingPitch,crossing.landingRange);
        Trip.Cross(leg.Cost);
        if(leg.to==Low&&!Trip.Shell){
            Trip.Shell=true;
            notice="获得遗物   ·   回音螺";
        }else if(leg.to==Return)notice="下岸   ·   巨人之杯";
        else if(leg.to==Mouth)notice="支路   ·   回坡";
        else if(leg.Cost>0)notice=Trip[0].Ward<=0&&Trip[2].Ward<=0?"诅咒耐受耗尽":"承受上升负荷";
        else notice=null;
        noticeUntil=outing.clock+2.35f;
        rim.Stow();pointer=default;
    }
    void Winch(float dt){
        var a=haul;var edge=a.link;
        a.time+=dt;
        elapsed=outing.clock+=dt;focus.time+=dt;
        float m=ClimbTime,shot=CastTime,flight=a.time-a.liftoff;
        float t=InverseLerp(a.liftoff,a.grab,a.time);
        float wind=Sin(PI*t)*(1-Curve(.64f,1,t));
        // Match the closing velocity on both sides of first contact.
        // The shoulder takes the horizontal load while the hips settle below it.
        float catchSpeed=.46f;
        float downSpeed=.91f;
        float lift=Curve(.136f,1.14f,m);
        float brace=Curve(-.54f,.026f,m)*(1-Curve(.51f,.91f,m));
        float reach=Curve(-.275f,-.018f,shot)*(1-Curve(.76f,1.035f,m));
        float reel=Clamp01(shot/Fire)*(1-Curve(.715f,.923f,m));
        float gather=Curve(-Draw,-.185f,shot)*(1-Curve(-.19f,.055f,shot));
        float crouch=Curve(.12f,.31f,shot)*(1-Curve(.31f,.465f,shot));
        var up=Vector3.up;
        var body=Member(1);
        var previous=body.position;
        var next=a.landingYaw;
        float bankStation=StationAt(edge.to);
        var yaw=LerpAngle(a.yaw,a.inYaw,Curve(.49f,.916f,t));
        yaw=LerpAngle(yaw,a.strideYaw,Curve(1.029f,1.54f,m));
        yaw=LerpAngle(yaw,next,Curve(a.stand-.68f,a.stand,m));
        var turn=Quaternion.Slerp(a.face,Quaternion.Euler(0,yaw+180,0),Curve(0,.28f,a.time));
        Vector3 feet;
        if(a.time<a.run){
            // A short acceleration and braking ramp with a steady stride in between.
            float x=a.time,span=a.run,r=Min(span*.44f,.20f);
            float dist=x<r?x*x/(2*r):x>span-r?span-r-(span-x)*(span-x)/(2*r):x-r*.5f;
            feet=Vector3.Lerp(a.take,a.plant,dist/(span-r));
            feet.y=outing.ground.Height(feet.x,feet.z);
        }else if(m<0){
            // The hand has a straight trajectory. The body swings underneath
            // it, turns into the wall and still has downward speed at contact.
            // Bleed off most of the speed while there is still space for
            // the feet to swing through. The reel ends with zero acceleration.
            float r=1-t;
            float u=1-r*r*r*(1+2.625f*t+2.42f*t*t);
            float arc=Sin(PI*t)*r*r*2.45f*(1.53f+.156f*Max(0,a.plant.y-a.hang.y));
            float sweep=Curve(.31f,.66f,t)*(-m)*(catchSpeed+.54f*Curve(0,1,-m));
            var drift=Vector3.Cross(up,a.inward)*(edge.from%2==0?.34f:-.30f);
            feet=Vector3.Lerp(a.plant,a.hang,u)+drift*wind*wind
                -a.inward*sweep
                +up*(arc-.061f*gather-.081f*crouch-m*downSpeed*Exp(-m*m/.365f)*Curve(.33f,.70f,t));
        }else{
            // Catch the load, pivot on the planted hand and vault one knee
            // over the edge before transferring weight to the lead boot.
            float step=Curve(.55f,1.10f,m);
            float length=a.stand-1.07f;
            float elapsedStep=Clamp(m-.99f,0,length);
            const float ease=.38f;
            float run=(elapsedStep<ease?.5f*elapsedStep*elapsedStep/ease:
                elapsedStep>length-ease?length-ease-.5f*(length-elapsedStep)*(length-elapsedStep)/ease:
                elapsedStep-.5f*ease)/(length-ease);
            var rim=edge.Target+a.inward*.196f;
            feet=Vector3.Lerp(Vector3.Lerp(a.hang,rim,step),edge.B,run);
            float ground=Lerp(edge.Target.y,edge.B.y,run);
            if(Shore(edge.to)){
                float uRock=Vector3.Dot(feet,Descent.Out(bankStation))-Descent.Cross(bankStation).r;
                float width=Descent.Cross(bankStation).l;
                ground=Lerp(edge.Target.y,Descent.Surface(bankStation,Max(-width,uRock)).y,Curve(.55f,1.04f,m));
            }
            float sink=m*Exp(-m*m/.049f);
            feet+=a.inward*(catchSpeed*m*Exp(-m*m/.033f));
            feet.y=Lerp(a.hang.y,ground,lift)-downSpeed*sink+.079f*Sin(PI*lift)
                -.055f*Curve(.99f,1.126f,m)*(1-Curve(1.13f,1.38f,m));
        }
        body.SetPositionAndRotation(feet,turn);
        actor.Roam(dt,Vector3.zero,0,outing.ground);
        guests[2].Perform(dt,Vector3.zero,0,outing.ground,-1,0);
        Vector3 velocity=(m>1.055f||a.time<a.run)&&dt>0?Vector3.ProjectOnPlane(feet-previous,up)/dt:default;
        var hand=(ExpeditionActor)guests[1];
        var palm=edge.Target+up*.024f+Vector3.Cross(up,a.inward)*.079f;
        var ledge=edge.Target;
        if(Shore(edge.to)&&m>.32f){
            float x=Vector3.Dot(ledge,Descent.Out(bankStation))-Descent.Cross(bankStation).r+.175f;
            ledge.y=Lerp(ledge.y,Descent.Surface(bankStation,Max(-Descent.Cross(bankStation).l,x)).y,Curve(.553f,.912f,m));
        }
        var cuff=hand.Haul(palm,ledge,reach,brace,gather,crouch,t,flight,m,velocity,dt);
        // Lock the shot's origin once. Recoil and the crouch move only
        // the cuff, never the flying palm off its original straight line.
        if(shot>=0&&!a.fired){a.fired=true;a.release=cuff;}
        var tip=Vector3.Lerp(shot>=0&&flight<0?a.release:cuff,palm,reel);
        hand.ReachPalm(cuff,tip,reel);
        rim.Sling(cuff,tip);

        float swing=Curve(.015f,.71f,a.time);
        float close=Curve(.45f,.866f,t);
        float leave=Curve(.90f,a.stand,m);
        float sign=DeltaAngle(a.yaw,a.side)>0?1:-1;
        // The inside of the lower approach is also a safe place for a
        // follower. Keep their hat clear of Reg's casting hand.
        float launchView=sign*(edge.Rise>0?7:14);
        float shoulder=Lerp(launchView,sign*47,Curve(0,.45f,t));
        float side=LerpAngle(a.yaw+shoulder,a.side,close);
        float az=LerpAngle(side,next,leave);
        float castPitch=Clamp(ViewPitch((edge.Target-a.plant).normalized)+3,1,32);
        float cruise=Lerp(castPitch,edge.Rise>0?9:21,Curve(0,.54f,t));
        float tilt=Lerp(Lerp(cruise,9,close),a.landingPitch,leave);
        var pivot=feet+up*(.725f+.064f*brace+.05f*(gather+crouch))+Quaternion.Euler(0,a.yaw,0)*Vector3.forward*(.37f*wind);
        float range=Lerp(Lerp(3.56f+wind*.18f,2.48f,close),a.landingRange,leave);
        var eye=pivot+Quaternion.Euler(tilt,az,0)*Vector3.back*range;
        var look=Quaternion.Euler(tilt-Lerp(5.55f,2.7f,close*(1-leave)),az,0);
        lens.fieldOfView=Lerp(a.fov,45+wind*4,swing);
        transform.SetPositionAndRotation(Vector3.Lerp(a.eye+feet-a.take,eye,swing),Quaternion.Slerp(a.view,look,swing));
        if(m>=a.stand){
            AtLip(a);
            haul=null;
        }
        focus.Apply();
        FrameLandscape();
    }
}
