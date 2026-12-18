using System;
using System.Collections.Generic;
using UnityEngine;
using static System.Math;

static class Migration {
    static int tested,flights;
    static float maxSpin,maxJump,maxSpeed,near=999;
    static void Check(bool ok,string reason){
        if(!ok)throw new Exception(reason);
        tested++;
    }
    static void Flock(in FourthFlight.Loft loft){
        Check(loft.count>=2&&loft.count<=4,"Incorrect group.");
        var prev=new FourthFlight.Flyer[loft.count];
        for(int j=0;j<900;j++){
            float t=j/24f;
            for(int n=0;n<loft.count;n++){
                var f=FourthFlight.Bird(in loft,n,t);
                float r=(float)Sqrt(f.at.x*f.at.x+f.at.z*f.at.z);
                Check(r>80&&r<145,"Bird crossed shaft edge.");
                Check(Abs(f.at.y-loft.center.y)<4.1,"Bird height.");
                float speed=f.heading.magnitude;
                Check(speed>1.13f&&speed<10.1f,"Bird speed.");
                Check(Abs(f.bank)<57,"Roll.");
                maxSpin=Max(maxSpin,Abs(f.bank));
                maxSpeed=Max(maxSpeed,speed);
                if(j>0){
                    var last=prev[n];
                    var step=f.at-last.at;
                    maxJump=Max(maxJump,step.magnitude);
                    Check(step.magnitude<.44f&&Vector3.Dot(step.normalized,f.heading.normalized)>.995,"Clock continuity.");
                }
                for(int k=0;k<n;k++){
                    float d=Vector3.Distance(prev[k].at,f.at);near=Min(near,d);
                    Check(d>2.15,"Birds collided.");
                }
                prev[n]=f;
            }
        }
        flights++;
    }
    // Test all pairs in the same tier after applying lateral and climbing
    // detours. Adjacent tiers have a separate all-phase test in Skylanes.
    static void Mixed(){
        float d=999;
        int pairs=0;
        for(int layer=-24;layer<=34;layer++)for(int k=0;k<FourthFlight.Sectors;k++){
            if(!FourthFlight.TryLoft(layer,k,out var a))continue;
            for(int ds=1;ds<=8;ds++){
                if(!FourthFlight.TryLoft(layer,(k+ds)%FourthFlight.Sectors,out var b))continue;
                if(ds==8 && k>=8)continue;
                if((a.center-b.center).sqrMagnitude>72*72)continue;
                pairs++;
                for(int n=0;n<600;n++){
                    float time=n*.75f;
                    for(int i=0;i<a.count;i++){
                        var u=FourthFlight.Bird(in a,i,time).at;
                        for(int j=0;j<b.count;j++){
                            var v=FourthFlight.Bird(in b,j,time).at;
                            d=Min(d,(v-u).sqrMagnitude);
                            tested++;
                        }
                    }
                }
            }
        }
        Check(d>2.15f*2.15f,"Neighboring flocks collided.");
        Console.WriteLine($"{pairs} neighboring flight pairs. Closest approach {Sqrt(d):F3} m.");
    }
    static void Export(){
        using(var f=new System.IO.StreamWriter("Proof/LayersFlora/FlightSeeds.tsv",false,new System.Text.UTF8Encoding(false))){
            for(int tier=-24;tier<=34;tier++)for(int k=0;k<FourthFlight.Sectors;k++){
                if(!FourthFlight.SeedLoft(tier,k,out var a))continue;
                var p=a.center;var r=a.outward;
                f.WriteLine(FormattableString.Invariant($"{tier}\t{k}\t{a.count}\t{p.x:R}\t{p.y:R}\t{p.z:R}\t{r.x:R}\t{r.z:R}\t{a.longAxis:R}\t{a.shortAxis:R}\t{a.phase:R}"));
            }
        }
    }
    public static void Main(){
        Export();
        Mixed();
        for(int y=-30;y<=36;y++)for(int k=0;k<FourthFlight.Sectors;k++){
            if(!FourthFlight.TryLoft(y,k,out var loft))continue;
            Flock(in loft);
        }
        Console.WriteLine($"{flights} flocks across 16 sectors, max {maxSpeed:F2} m/s, {maxSpin:F1} degrees, minimum separation {near:F2} m.");
        int groups=0;float gap=100;
        for(int x=-17;x<18;x++)for(int z=-17;z<18;z++){
            foreach(int k in new[]{0,1,5,6,8,9,10})Check(FourthFlight.Drift(x,z,k)==0,"Wrong biome.");
            int n=FourthFlight.Drift(x,z,7);
            if(n>0)groups++;
            for(int i=0;i<n;i++)for(int j=0;j<300;j++){
                var q=FourthFlight.Hover(x,z,i,-57.62f,j/15f);
                for(int k=0;k<i;k++) {
                    var h=FourthFlight.Hover(x,z,k,-57.62f,j/15f);
                    gap=Min(gap,(q.at-h.at).sqrMagnitude);tested++;
                }
                Check(Abs(q.at.x-(x*4+2))<.98f&&Abs(q.at.z-(z*4+2))<.98f,"Outside checked plateau.");
                Check(q.at.y>-57.42&&q.at.y<-56.35,"Height of hovering insect.");
                Check(q.heading.sqrMagnitude>.008f,"Stopped in flight.");
            }
        }
        Check(gap>.27f*.27f,"Leafwing orbits overlapped.");
        Console.WriteLine($"Insect separation {Sqrt(gap):F3} m.");
        Console.WriteLine($"{groups}/1225 flower field cells with leafwings. {tested} point checks passed.");
    }
}