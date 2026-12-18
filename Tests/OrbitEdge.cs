using System;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// Minimal host for the original 20-second FootpathTake. The request
// transform mirrors GalleryWalk.Drive and the heading update in OrbitRig.
public sealed class Focus{public float time;}
public sealed class GalleryWalk{
    public readonly TrailGround ground;
    public readonly TrailMotor motor;
    public float angle;
    public Vector2 command;
    public bool sprint;
    public GalleryWalk(TrailGround g){ground=g;motor=new TrailMotor(g);}
    public T GetComponent<T>() where T:new()=>new T();
    public void Choose(int i){}
    public void BeginGesture(){}
    public void Explore(float yaw){angle=Repeat(yaw,360);motor.Reset(TrailGround.Spawn,yaw);}
    public void Drive(Vector2 move,bool run,Vector2 orbit,float zoom,float seconds){
        float heading=(angle+orbit.x)*Deg2Rad;
        float s=Sin(heading),c=Cos(heading);
        command=new Vector2(move.x*c+move.y*s,move.y*c-move.x*s);
        sprint=run;
        motor.Step(command,run,seconds);
        angle=Repeat(angle+orbit.x,360);
    }
}

public static class OrbitEdge {
    const string Folder="Proof/OrbitEdge/";
    static readonly TrailGround g=new TrailGround();
    static Vector2 Dir(float angle)=>new Vector2(Sin(angle*Deg2Rad),Cos(angle*Deg2Rad));

    static void Check(bool valid,string text){if(!valid)throw new InvalidDataException(text);}

    static void Audit(string name){
        int reversals=0,last=0,starts=0,lastStill=0;
        float sum=0,drift=0;
        var room=new GalleryWalk(g);FootpathTake.Begin(room);
        var m=room.motor;
        float from=0,previousSpeed=0;
        Vector3 start=default;
        using var csv=new StreamWriter(Folder+name+"-take.csv");
        csv.WriteLine("frame,x,z,heading,sprint,yaw,speed,gap,nYaw,tangent,along,vx,vz");
        for(int i=0;i<FootpathTake.Frames;i++){
            FootpathTake.Advance(room,i);
            Vector2 p=new Vector2(m.Position.x,m.Position.z);
            Vector2 n=g.Normal(p);
            float gap=g.Clearance(p.x,p.y);
            float heading=room.angle;
            float aim=Atan2(n.x,n.y)*Rad2Deg;
            float tangent=room.command.x*n.y-room.command.y*n.x;
            float along=Vector2.Dot(room.command,n);
            float speed=m.Velocity.magnitude;
            csv.WriteLine($"{i},{p.x:R},{p.y:R},{heading:R},{(room.sprint?1:0)},{m.Yaw:R},{speed:R},{gap:R},{aim:R},{tangent:R},{along:R},{m.Velocity.x:R},{m.Velocity.z:R}");
            Check(gap>=0,"Outside ground at "+i);
            if(i==760)start=m.Position;
            if(i>=760&&i<=990){
                float delta=DeltaAngle(from,m.Yaw);
                if(Abs(delta)>.05f){
                    int sign=delta>0?1:-1;
                    if(sign*last<0)reversals++;
                    last=sign;
                    sum+=Abs(delta);
                }
                if(previousSpeed==0&&speed>0)starts++;
                if(i<=960)drift=Max(drift,(m.Position-start).magnitude);
                if(starts==0)lastStill=i;
            }
            previousSpeed=speed;from=m.Yaw;
        }
        Console.WriteLine($"Frames 760..990, direction reversals {reversals}, cumulative {sum:F2} degrees, starts {starts}, first motion {lastStill+1}, excursion through 960 {drift*1000:F2} mm.");
        Check(reversals==0&&starts==1&&drift==0&&lastStill>=960&&lastStill<990,"Corner oscillation or failed escape");
    }

    static void Contacts(){
        int count=0;
        float worst=0,least=99;
        Vector2 p=new Vector2(-1.47022f,1.43587f);
        Vector3 feet=new Vector3(p.x,g.Height(p.x,p.y),p.y);
        Vector2 normal=g.Normal(p);
        float head=Atan2(-normal.x,-normal.y)*Rad2Deg;
        var m=new TrailMotor(g);
        Check(g.CanStand(feet),"Test contact is no longer valid");
        using var csv=new StreamWriter(Folder+"contact.csv");
        csv.WriteLine("hz,run,side,drift_m,slide_m,escape_projection_m");
        foreach(int rate in new[]{20,24,30,45,60,72,90,120,144,240})
        foreach(bool run in new[]{false,true})
        foreach(int side in new[]{-1,1}){
            float dt=1f/rate;
            m.Reset(feet,head);
            void Tick(float direction){
                float old=m.Yaw;
                m.Step(Dir(direction),run,dt);
                Check(g.CanStand(m.Position)&&Abs(DeltaAngle(m.Yaw,old))<=dt*TrailMotor.TurnRate+.004f,"Invalid contact step");
            }
            // A gentle pan crosses the old 11% threshold. While the player
            // keeps pushing into the wall this must not kick off a new slide.
            float drift=0;
            for(int i=0;i<=3*rate;i++){
                float facing=head+side*12*SmoothStep(0,1,InverseLerp(.25f,2,i*dt));
                Tick(facing);
                drift=Max(drift,(m.Position-feet).magnitude);
                Check(Abs(DeltaAngle(m.Yaw,facing))<.002f,"Swing toward tangent at "+rate);
            }
            Check(drift<.00001f,"Prolonged wall creep at "+rate);
            worst=Max(worst,drift);
            for(int i=0;i<rate*3/4;i++)Tick(head+side*64);
            float slide=(m.Position-feet).magnitude;
            Check(slide>.03f,"No lateral movement at "+rate);
            // An abrupt change can be smaller than the held-push release
            // angle. A fresh press after release or reset can be smaller still.
            for(int test=0;test<3;test++){
                m.Reset(feet,head);
                for(int i=0;i<rate/4;i++)Tick(head);
                if(test==1)m.Step(default,run,dt);
                if(test==2)m.Reset(feet,head);
                float turn=side*(test==0?10:7);
                float peak=0;
                for(int i=0;i<CeilToInt(.08f*rate);i++){
                    Tick(head+turn);
                    peak=Max(peak,Abs(DeltaAngle(head,m.Yaw)));
                }
                Check(peak>Abs(turn)+2,"Press or reset retained stale contact at "+rate+"/"+test);
            }
            // A fresh input should leave the wall without a cooldown.
            m.Reset(feet,head);
            for(int i=0;i<rate/2;i++)Tick(head);
            for(int i=0;i<rate;i++)Tick(head+180);
            float away=Vector3.Dot(m.Position-feet,new Vector3(normal.x,0,normal.y));
            least=Min(least,away);
            Check(away>.25f,"Turn out blocked at "+rate);
            csv.WriteLine($"{rate},{(run?1:0)},{side},{drift:R},{slide:R},{away:R}");
            count++;
        }
        Console.WriteLine($"Contact {count} cases, 20..240 Hz, max drift {worst*1000:F3} mm, least retreat {least:F3} m.");
    }
    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        Audit("after");
        Contacts();
        new OrbitEdgePose(g).Audit("after");
    }
}
