using UnityEngine;
using static UnityEngine.Mathf;
using static FaunaKind;

public sealed partial class Wildlife {
    static float Hermite(float a,float b,float t){return SmoothStep(0,1,InverseLerp(a,b,t));}
    static Vector3 Flat(Vector3 a){ a.y=0;return a; }
    static float Spin(Vector3 heading)=>Atan2(heading.x,heading.z)*Rad2Deg;
    static Vector3 Course(Vector3 a,Vector3 b,float vx,float vz){
        var v=a*vx+b*vz;
        return v.sqrMagnitude<.000001f?a:v.normalized;
    }
    float Wave(Vector3 p){
        Vector3 a=p-LayerSky.Narrows;
        return .081f*Sin(a.x*.156f+a.z*.043f+clock*.691f)+.029f*Cos(-.28f*a.x+.095f*a.z-.417f*clock)
                +.036f*Sin(.412f*a.x+.358f*a.z-.709f*clock);
    }
    void StepLife(ref Resident a){
        float dt=clock-a.previous;
        bool reset=!(dt>=0&&dt<=.34f);
        if(reset)dt=0;
        a.previous=clock;
        var kind=a.species;
        float time=clock+a.key;
        float u=a.initial+a.rate*clock;
        float distance=Vector3.Distance(traveler,a.anchor);
        float stimulus=1-Hermite(2,5,distance);
        if(kind==Piercer){
            // An actual approach, including the outer edge of the patrol.
            if(!reset)distance=Vector3.Distance(traveler,a.at);
            stimulus=1-Hermite(3.66f,8.09f,distance);
        }
        else if(kind==Bear)stimulus=1-Hermite(2.53f,4.24f,distance);
        else if(kind==Mimic)stimulus=1-Hermite(1.57f,4.583f,distance);
        if(reset)a.alert=stimulus;
        else a.alert=MoveTowards(a.alert,stimulus,dt*(stimulus>a.alert?2.09f:.83f));
        a.scent.y=0;
        a.scent.z=1;
        switch(kind){
            case Piercer:case Bear:
                Browse(ref a,u,time,dt,reset);
                break;
            case Hammer:case Ribbon:
                Soar(ref a,u,time);
                break;
            case Demon:case Hama:
                Swim(ref a,u,time);
                break;
            case Mimic:
                Flit(ref a,u,time);
                break;
        }
    }
    // Slide on a clearance arc instead of switching sides as someone walks
    // through the unperturbed patrol. Never step beyond the edge of the bank.
    Vector3 StandOff(in Resident a,Vector3 p,float dt,bool reset){
        float gap=2.992f*a.size+.43f;
        Vector3 last=reset?Vector3.zero:a.dodge;
        Vector3 drift=Vector3.MoveTowards(last,Vector3.zero,dt*.87f);
        Vector3 away=Flat(p+drift-traveler);
        if(away.sqrMagnitude>=gap*gap && drift.sqrMagnitude<1e-8f)return Vector3.zero;
        var dir=away.sqrMagnitude>.0001f?away.normalized:a.outward;
        float width=.865f*a.size;
        Vector3 near=Flat(traveler-p);
        // A near head-on approach biases the retreat to one shoulder,
        // allowing the visitor to pass without pushing it along the whole path.
        float angle=0;
        if(last.sqrMagnitude>.46f&&away.sqrMagnitude<gap*gap){
            float turn=Vector3.Cross(dir,drift).y;
            angle=Clamp01((last.magnitude-.65f)*.93f)*(Abs(turn)<.015f?(a.id%2==0?1:-1):Sign(turn))*dt*43;
        }
        for(int j=0;j<11;j++){
            float dodge=j==0?angle:((j+1)/2)*(j%2==1?23f:-23f);
            Vector3 aim=(j==0&&away.sqrMagnitude>=gap*gap)?drift:
                near+Quaternion.AngleAxis(dodge,Vector3.up)*dir*gap;
            Vector3 offset=reset?aim:Vector3.MoveTowards(last,aim,2.07f*dt);
            Vector3 q=p+offset;
            if(land.Clearance(q.x,q.z)>=width&&Abs(land.Height(q.x,q.z)-a.anchor.y)<.62f)return offset;
        }
        return last;
    }
    void Browse(ref Resident a,float u,float t,float dt,bool reset){
        bool large=a.species==Piercer;
        // A nonuniform step cycle. Near a stop the animal rests, lowers
        // its muzzle or listens, then transfers its weight into the turn.
        float walk=large?1-Hermite(.128f,.782f,a.alert):1;
        if(large){
            // Stop at the point of warning. On release resume the same step,
            // rather than sliding to where the route would have advanced.
            a.patrol=Repeat(reset?u:a.patrol+dt*a.rate*walk,2*PI);
            u=a.patrol;
        }
        float tracking=large?.948f:.839f;
        float step=u-tracking*Sin(u+.84f);
        float pace=walk*a.rate*(1f-tracking*Cos(u+.84f));
        float sn=Sin(step),cs=Cos(step);
        var p=a.anchor+(a.major*cs)*a.along+(a.minor*sn)*a.outward;
        Vector3 tangent=-a.major*sn*a.along+a.minor*cs*a.outward;
        var vel=pace*tangent;
        var delta=Flat(p-traveler);
        float separation=delta.magnitude;
        var old=a.dodge;
        Vector3 offset;
        if(large)offset=StandOff(a,p,dt,reset);
        else{
            float gap=.848f*a.size+.26f;
            Vector3 push=separation<gap?delta/Max(.01f,separation)*(gap-separation):Vector3.zero;
            if(separation<.001f)push=a.outward*gap;
            float urgency=separation<gap?6.3f:.85f;
            offset=reset?push:Vector3.MoveTowards(a.dodge,push,dt*urgency);
            if(offset.sqrMagnitude>.00001f){
                Vector3 test=p+offset;
                float keep=.417f*a.size;
                if(land.Clearance(test.x,test.z)<keep){
                    var slide=Vector3.Project(offset,a.along);
                    test=p+slide;
                    offset=land.Clearance(test.x,test.z)<keep?Vector3.zero:slide;
                }
            }
        }
        a.dodge=offset;
        if(dt>.00001f)vel+=Vector3.ClampMagnitude((offset-old)/dt,1.34f);
        p+=offset;
        p.y=land.Height(p.x,p.z);
        a.up=Vector3.Slerp(Vector3.up,land.Up(p.x,p.z),.953f);
        float heading=Spin(vel);
        float watch=Spin(-delta);
        if(large){
            Vector3 toVisitor=Flat(traveler-p);
            watch=toVisitor.sqrMagnitude>.01f?Spin(toVisitor):a.compass;
            // Free reach in local metres. Leave room for the traveler's coat.
            a.scent.w=Max(0,(toVisitor.magnitude-.43f)/a.size);
            // Keep the muzzle pointed at the visitor even when displaced backwards.
            heading=LerpAngle(Spin(tangent),watch,Hermite(.042f,.68f,a.alert));
        }
        float previousFacing=a.compass;
        float turnRate=large?Lerp(91,151,a.alert):167;
        a.compass=reset?heading:MoveTowardsAngle(a.compass,heading,turnRate*dt);
        var dir=Quaternion.Euler(0,a.compass,0)*Vector3.forward;
        a.head=Vector3.ProjectOnPlane(dir,a.up).normalized;
        a.at=p-a.up*.011f;
        float glance=Clamp(DeltaAngle(a.compass,watch)*Deg2Rad,-.529f,.529f);
        a.scent.y=glance*a.alert*(large?.82f:.69f);
        float speed=vel.magnitude/a.size;
        if(large){
            // Lifting the feet during an in-place turn gives the shoulders
            // weight. Reverse the stride when the heavy end is backing up.
            float pivot=dt>0?Mathf.Abs(DeltaAngle(previousFacing,a.compass))*Deg2Rad/dt:0;
            float shuffle=Max(speed,Min(.81f,pivot*.519f));
            float effort=Max(Hermite(.018f,.768f,speed),.673f*Hermite(.031f,1.37f,pivot));
            float direction=Vector3.Dot(vel,dir)<-.025f?-1:1;
            float feet=reset?effort:MoveTowards(a.cycle.z,effort,dt*5.67f);
            if(dt>0)a.phase=Repeat(a.phase+dt*2*PI*direction*shuffle/.835f,2*PI);
            a.cycle=new(t,a.phase,feet,a.alert);
        }else{
            if(dt>0)a.phase=Repeat(a.phase+dt*2*PI*speed/.541f,2*PI);
            a.cycle=new(t,a.phase,Hermite(.018f,.388f,speed),a.alert);
        }
    }
    void Flit(ref Resident a,float u,float t){
        float beat=u+.41f*Sin(t*1.622f);
        float stirring=Hermite(-.32f,.83f,Sin(.73f*t));
        float flying=Max(a.alert,stirring);
        // Hold on the bloom, unfold, then lift in uneven waves. The lower
        // legs should not slide around the roost during the folded phase.
        float x=Cos(beat)*a.major,y=Sin(beat)*a.minor;
        var p=a.anchor+(a.along*x+a.outward*y)*flying;
        var away=Flat(a.anchor-traveler);
        if(away.sqrMagnitude>.012f)a.dodge=away.normalized;
        p+=a.alert*(.51f+.117f*Cos(t))*a.dodge;
        float height=land.Height(p.x,p.z);
        p.y=height+.243f+.595f*stirring+.854f*a.alert+.092f*Sin(t*2.323f)*flying;
        a.head=Course(a.along,a.outward,-a.major*Sin(beat),a.minor*Cos(beat));
        a.bank=13.4f*Sin(t*1.729f)*flying;
        a.at=p;
        a.cycle=new(t,t*46.68f+2.6f*Sin(t*1.61f),flying,a.alert);
    }
    void Soar(ref Resident a,float u,float t){
        bool ribbon=a.species==Ribbon;
        float x=Cos(u),y=Sin(u);
        float high=ribbon?3.61f:1.79f;
        float h=high*Sin(2*u+a.key*.137f)+.37f*Sin(t*.93f);
        a.at=a.anchor+a.along*(a.major*x)+a.outward*(a.minor*y)+Vector3.up*h;
        Vector3 velocity=(a.outward*(a.minor*x)-a.along*(a.major*y))*a.rate;
        velocity.y=2*a.rate*high*Cos(2*u+a.key*.137f)+.344f*Cos(t*.93f);
        a.head=velocity.normalized;
        a.bank=Clamp(Atan2(a.major*a.minor*a.rate*a.rate*a.rate,9.81f*velocity.magnitude)*Rad2Deg,-34,34);
        float beat=Hermite(-.29f,.346f,Sin(t*1.389f+.26f*Sin(u)));
        a.cycle=new(t,t*10.23f+.291f*Sin(t*3),beat,0);
    }
    void Swim(ref Resident a,float u,float t){
        bool sea=a.species==Hama;
        float swim=u+(sea?.044f:.077f)*Sin(1.31f*t);
        var p=a.anchor+a.along*(a.major*Cos(swim))+a.outward*(a.minor*Sin(swim));
        var dir=Course(a.along,a.outward,-a.major*Sin(swim)*a.rate,a.minor*Cos(swim)*a.rate);
        float water=sea?a.anchor.y+Wave(p):a.inBrook?.00713f*p.z:a.anchor.y;
        float jump=SmoothStep(0,1,InverseLerp(.731f,.999f,Cos(1.256f*t)));
        float dive=Hermite(.67f,.985f,Sin(.884f*t));
        var avoid=Flat(p-traveler);
        float near=1-Hermite(.17f,1.39f,avoid.magnitude);
        if(!sea&&!a.inBrook)p+=.66f*near*avoid.normalized;
        p.y=water+a.size*(sea?.011f+.096f*Sin(t*2.11f)-.206f*dive:
            -.029f+.022f*Sin(4.287f*t)+.116f*jump-.123f*dive-.157f*near);
        if(!sea&&!a.inBrook){
            // Most of the school is below the film. The dorsal fin briefly
            // breaks the surface on a kick, and the head leads a dive.
            p.y+=a.size*(-.088f-.052f*Sin(.81f*t+1.14f)+.023f*jump);
            dir.y+=-.12f*Cos(.81f*t+1.14f)-.166f*Cos(.884f*t)*dive;
        }
        a.head=(dir+Vector3.up*((sea?.119f:.048f)*Cos(2.61f*t)-.143f*jump*Sin(1.256f*t))).normalized;
        a.at=p;
        a.bank=Sin(t*3.1f)*8.1f;
        a.cycle=new(t,(sea?4.4f:9.4f)*t+.41f*Sin(t*2.18f),1,near);
        a.scent.w=water;
    }
}