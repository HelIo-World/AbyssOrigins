using System;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

public static partial class WalkSurvey{
    static int Main(string[] args)=>Execute(args.Length>0?args[0]:"quick")==0?0:1;

    // Full travel in both directions without resetting or snapping between
    // checkpoints. Each motor substep is the normal 120 Hz integration.
    static void Through(int id,int dir,int runNumber,bool camera=false,bool group=false){
        float s0=dir>0?2:Length-2,goal=dir>0?Length-2:2;
        string code=$"hero{id}."+(dir>0?"descent":"ascent")+(camera?".camera":"")+(group?".party":"");
        Console.WriteLine($"Starting {code}");
        using var path=new StreamWriter(Output+code+".tsv");
        path.WriteLine("stop\tstation\tposition\tsimSeconds\tmetres\tminGap\tmaxCrossTrack\tmaxGrade\tmaxTurn");
        Place(id,s0,Surface(s0),Yaw(s0)+(dir>0?0:180));
        fixtures=new Ornaments();
        var party=group?new PartyTrail(ground,id,motor):null;
        party?.Arrive(id);
        float farthest=0;
        float dt=group ? .05f :.1f,stall=0,track=0,rate=0,elapsed=0;
        int k=dir>0?0:End;
        for(int frame=0;frame<340000;frame++){
            float s=ground.Station;
            var f=Cross(s);
            var p=motor.Position;
            float u=Sqrt(p.x*p.x+p.z*p.z)-f.r;
            track=Max(track,Abs(u));
            Check(track<=.85f,$"left road ({u:F3})");
            if(k>=0&&k<Book.Length&&(dir*(s-Book[k].s)>=-.22f||k==0&&s<=2.15f||k==End&&s>=Length-2.15f)){
                Check(Abs(9000-p.y-Book[k].depth)<.16f,"bad site height "+k);
                path.WriteLine($"{k}\t{s:F3}\t{Row(p)}\t{elapsed:F2}\t{distance:F3}\t{gap:F4}\t{track:F3}\t{stepPitch:F4}\t{rate:F2}");
                path.Flush();
                k+=dir;
            }
            if(dir*(goal-s)<.12f)break;
            if(Abs(s-Ford)<11)Check(Abs(p.y-1405)<.002f,"ford elevation");
            var d=Surface(Clamp(s+dir*.66f,1,Length-1))-p;
            float face=Aim(d);
            float aim=DeltaAngle(orbit.Yaw,face);
            float yaw=motor.Yaw;
            ShotTag="through";
            if(camera){
                StepInput(Vector2.up,true,dt,new Vector2(aim,0));
            }
            else{
                StepInput(new Vector2(Sin(aim*Deg2Rad),Cos(aim*Deg2Rad)),true,dt,default,0,false);
            }
            if(group){
                party.Track(dt);
                for(int other=0;other<GalleryWalk.Members;other++)if(other!=id){
                    if(party.Follow(other,dt,out _))
                        Console.WriteLine($"Recovery: {code} companion {other}, s={s:F2}");
                    var teammate=party[other].Position;
                    farthest=Max(farthest,(teammate-motor.Position).magnitude);
                    Check(farthest<=PartyTrail.RecallRange+.1f,"squad separation");
                    Check(ground.CanStand(teammate),"companion outside walkable surface");
                }
            }
            rate=Max(rate,Abs(DeltaAngle(yaw,motor.Yaw))/dt);
            stall=dir*(ground.Station-s)>.008f?0:stall+dt;
            Check(stall<1.1f,"stalled");
            elapsed=(frame+1)*dt;
        }
        Check(k<0||k>End,$"missed site {k}");
        Check(Abs(ground.Station-goal)<.3f,"finish distance");
        for(int i=0;i<4;i++)StepInput(default,false,.1f,default,0,camera);
        Check(motor.Velocity.sqrMagnitude<.001f,"motor did not stop");
        if(group){
            Console.WriteLine($"{code} max team range {farthest:F3} m, recoveries {party.Recalls}");
            Check(party.Recalls==0,"teleport during uninterrupted travel");
        }
        stops+=Book.Length;
    }
    static void Riders(bool camera=false){
        for(int id=0;id<3;id++)for(int dir=1;dir>=-1;dir-=2){
            int n=2*id+(dir==1?0:1);
            Region($"hero{id}."+(dir>0?"descent":"ascent"),()=>Through(id,dir,n,camera));
        }
    }
    static void Passages(){
        for(int id=0;id<3;id++){
            for(int speed=0;speed<2;speed++){
                bool run=speed==1;
                Region($"shelter.hero{id}.{speed}",()=>Hall(id,run,true));
                Region($"ford.hero{id}.{speed}",()=>Water(id,run,true));
                Region($"spring.hero{id}.{speed}",()=>Springs(id,run));
            }
            Region($"cave.north.hero{id}",()=>Portals(id));
        }
    }
    static void Sites(){
        for(int k=0;k<Book.Length;k++)for(int id=0;id<3;id++)
            Region($"site.{k:D2}.hero{id}",()=>Site(id,k,108));
    }
    static void SheltersAlongRoute(){
        // Probe the width of the actual supporting strip, including all
        // newly planted feet and the quarter-metre shoulder allowance.
        float reserve=999,at=0;
        var soil=new FourthGround(2);
        for(int i=16;i<(Length-2)*8;i++){
            float s=i*.125f;
            var p=Surface(s);
            soil.Follow(p);
            float w=soil.Clearance(p.x,p.z);
            if(w<reserve){reserve=w;at=s;}
        }
        Console.WriteLine($"Narrowest main line s={at:F3}, remaining clearance={reserve:F3}");
        Check(reserve>.24f,"Tight road at "+at);
        int blocked=0;foreach(int id in Shelves){
            float s=Abs(id);
            var a=Cross(s);
            float width=Sign(id)*(id>0?a.h:a.l);
            soil.Locate(s);
            for(int j=0;j<=48;j++){
                var p=Surface(s,width*(.76f*j/48));
                if(!soil.CanStand(p)){Console.WriteLine("Blocked landing "+s+" offset="+(width*.76f*j/48));blocked++;break;}
            }
        }
        Check(blocked==0,"Blocked landings "+blocked);Console.WriteLine($"Verified {Shelves.Length} lateral outlooks");
    }
    static void FollowNeedle(int id,int from,bool run){
        int s=from==3?Bath:Hut;
        Vector3 p=from switch{
            0=>Local(Door,Hut,.2f,21.35f),1=>Local(Door,Hut,5.5f,3.55f),
            2=>Local(Door,Hut,-2.38f,3.55f),_=>BathOrigin
        };
        var soil=new FourthGround(s);
        p.y=soil.Height(p.x,p.z);
        Place(id,s,p,Yaw(s)+90);
        ShotTag="needle";
        // Grove to trail covers 44m plus six turns. Allow the shortest stride
        // its walking time, but stop immediately for a prolonged obstruction.
        float idle=0;
        for(int i=0;i<2400;i++){
            p=motor.Position;
            float desired=Aim(ground.TowardDescent(p)-p);
            float diff=DeltaAngle(orbit.Yaw,desired),turn=Clamp(diff,-3.5f,3.5f);
            StepInput(Abs(diff-turn)<10?Vector2.up:Vector2.zero,run,1f/30,new Vector2(turn,0));
            idle=Flat(p,motor.Position)<.0001f?idle+1f/30:0;
            if(idle>2.8f)break;
            if(ground.Station>s+4&&Flat(p,Surface(ground.Station))<4)return;
        }
        var q=Inside(p,s,s==Bath?BathOrigin:Door);
        Check(false,$"compass failed at {q.x:F2}, {q.y:F2}");
    }
    static void Extended(string mode){
        switch(mode){
            case "guide":
                for(int h=0;h<3;h++)for(int f=0;f<4;f++)for(int speed=0;speed<2;speed++)
                    Region($"needle.{h}.{f}.{speed}",()=>FollowNeedle(h,f,speed!=0));
                return;
            case "rims":Region("rims",SheltersAlongRoute);return;
            case "mini":
                Region("tiny",()=>Site(0,0,6));
                Region("hut",()=>Hall(0,false,false));
                Region("spring",()=>Springs(1,true));return;
            case "repro":Repro();return;
            case "press":RunStress();return;
            case "swings":CameraStress();return;
            case "quick":Compact();return;
            case "party":
                for(int role=0;role<GalleryWalk.Members;role++)for(int dir=1;dir>=-1;dir-=2)
                    Region($"party.{role}.{dir}",()=>Through(role,dir,0,false,true));
                return;
            case "main":Riders();return;
            case "sites":Sites();return;
            case "passages":Passages();return;
            case "lens":Region("continuous",()=>Through(0,1,0,true));return;
            case "all":Sites();Passages();Riders();return;
            default:throw new ArgumentException(mode);
        }
    }
}
