using System;
using System.IO;
using System.Collections.Generic;
using System.Diagnostics;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Exercise the real compiled motor against marker-free centrelines and both
// shoulders. For each solid bank, accelerate toward it, slide, then turn away.
// The boom probes isolate only Boughs.Hits, excluding cave shells and rooms.
static class Slides {
    static readonly FourthGround g=new(0);
    static readonly TrailMotor motor=new(g);
    static int tested,stops,glides,steps,blocks,shortened,queries,frames;
    static int invalid,pivot,stuck,nearContact,slow,needsTurn;
    static StreamWriter trail;
    static long total;
    static float deepest=99,hardest=999;
    static readonly int[] counts=new int[12];
    static readonly List<long> costs=new();
    static float Room(float s,Vector3 p){
        int n=Clamp((int)(s/Step),0,Cells-1);
        float gap=2;
        for(int i=Max(n-1,0);i<=Min(n+1,Cells-1);i++)gap=g.Lot(i).Space(p.x,p.z,gap);
        return gap;
    }
    static bool Clip(float station,Vector3 p){
        int cell=Clamp((int)(At(p.x,p.z,station)/Step),0,Cells-1);
        for(int i=Max(cell-1,0);i<=Min(cell+1,Cells-1);i++)if(g.Lot(i).Hits(p,.145f))return true;
        return false;
    }
    static void Boom(Vector3 feet,float s){
        Vector3 shoulder=feet+Vector3.up*.725f;
        for(int k=0;k<8;k++){
            float az=k*PI*.25f;
            var lateral=new Vector3(Cos(az),0,Sin(az));
            for(int p=0;p<2;p++){
                float a=(p==0?12:67)*Deg2Rad;
                var ray=lateral*Cos(a)+Vector3.up*Sin(a);
                const int count=39;
                var before=Stopwatch.GetTimestamp();
                for(int i=1;i<=count;i++){
                    var q=shoulder+ray*(4.862f*i/count);
                    queries++;
                    if(!Clip(s,q))continue;
                    shortened++;break;
                }
                long dt=Stopwatch.GetTimestamp()-before;
                costs.Add(dt);total+=dt;
            }
        }
        frames++;
    }
    static void Push(Vector3 start,float s,Vector2 axis,float angle){
        var along=new Vector2(-axis.y,axis.x);
        var forward=axis*Cos(angle)+along*Sin(angle);
        g.Follow(start);
        if(!g.CanStand(start))throw new Exception("Blocked before shoulder "+s);
        motor.Reset(start,Atan2(forward.x,forward.y)*Rad2Deg);
        tested++;
        float min=99;
        Vector3 touch=start,retreat=start;
        for(int j=0;j<81;j++){
            Vector2 wish=j<32?forward:j<49?axis*.31f+along*Sign(angle)*.85f:-axis;
            float dt=j==18?.124f:j%7==3?.049f:1f/30;
            motor.Step(wish,true,dt);
            var p=motor.Position;
            g.Follow(p);
            float space=g.Clearance(p.x,p.z);
            if(!float.IsFinite(space)||space<0)invalid++;
            if(j<49&&space<min){min=space;touch=p;}
            if(j%4==0&&Clip(g.Station,p+Vector3.up*.725f))pivot++;
            if(j==48){retreat=p;if((p-start).magnitude>.54f)glides++;}
            deepest=Min(deepest,space);
            steps++;
        }
        if(min<.055f){
            stops++;
            if((motor.Position-touch).magnitude<.08f)nearContact++;
            if((motor.Position-retreat).magnitude<.08f){
                slow++;
                Vector3 from=motor.Position;
                float clearance=g.Clearance(from.x,from.z);
                // Some shoulders lead to a pocket behind an outcrop. Test
                // every stick direction from the *actual* final position,
                // distinguishing a concave corner from an inescapable trap.
                float best=0;
                int bestDir=-1;
                float yaw=motor.Yaw;
                for(int dir=-1;dir<16&&best<.31f;dir++){
                    if(dir>=0){
                        motor.Reset(from,yaw);
                        g.Follow(from);
                    }
                    var wish=dir<0?-axis:new Vector2(Sin(dir*PI/8),Cos(dir*PI/8));
                    for(int k=0;k<36;k++){
                        motor.Step(wish,true,1f/30);
                        var p=motor.Position;
                        g.Follow(p);
                        if(!g.CanStand(p))invalid++;
                        if((p-from).magnitude>.31f)break;
                    }
                    float moved=(motor.Position-from).magnitude;
                    if(moved>best){best=moved;bestDir=dir;}
                }
                if(bestDir>=0)needsTurn++;
                if(best<.15f)stuck++;
                trail.WriteLine($"{s:F2}\t{angle:F3}\t{start.x:F5}\t{start.z:F5}\t{from.x:F5}\t{from.z:F5}\t{clearance:F5}\t{bestDir}\t{best:F5}");
            }
        }
    }
    static void Shoulder(float s,float side){
        var a=Cross(s);
        var radial=Out(s);
        var axis=new Vector2(radial.x*side,radial.z*side);
        float limit=(side<0?a.l:a.h)-.52f;
        float prev=0;
        for(float u=.5f;u<=limit;u+=.145f){
            var p=Surface(s,u*side);
            float h=g.Clearance(p.x,p.z);
            if(h>=0){prev=u;continue;}
            if(prev<.71f||Room(s,p)>.005f)break;
            blocks++;counts[Zone(s)]++;
            var begin=Surface(s,(prev-.49f)*side);
            hardest=Min(hardest,prev);
            Push(begin,s,axis,0);
            Push(begin,s,axis,.31f*side);
            Push(begin,s,axis,-.51f*side);
            break;
        }
    }
    static double Us(long ticks)=>ticks*(1e6/Stopwatch.Frequency);
    static int Main(string[] args){
        System.Threading.Thread.CurrentThread.CurrentCulture=System.Globalization.CultureInfo.InvariantCulture;
        using var diagnosis=new StreamWriter(Path.Combine(args[0],"MotionContacts.tsv"));
        trail=diagnosis;
        diagnosis.WriteLine("station\tangle\tspawnX\tspawnZ\tfinalX\tfinalZ\tgap\tstick\tescape");
        var t=Stopwatch.StartNew();
        for(int i=0;i<Cells;i++)for(int offset=3;offset<32;offset+=8){
            float s=i*Step+offset;
            var feet=Surface(s);g.Follow(feet);
            if(!g.CanStand(feet))throw new Exception("Blocked main "+s);
            Boom(feet,s);
            Shoulder(s,-1);Shoulder(s,1);
        }
        costs.Sort();
        double Q(double q)=>Us(costs[(int)(q*(costs.Count-1))]);
        var output=new[]{
            $"{Cells} cells; {blocks} solid approaches: {string.Join(", ",counts)} by zone. Narrowest start {hardest:F3} m from centre.",
            $"{tested} motor runs, {steps} mixed 30 Hz frames with spikes, {stops} contacts, {glides} moved >.54 m, {invalid} invalid steps, {pivot} clipped camera pivots, {nearContact} ended within 8 cm of deepest contact, {slow} reversed less than 8 cm in 1.1 s, {needsTurn} needed steering, {stuck} trapped over all directions. Minimum clearance {deepest:F6}.",
            $"{frames} stations, {costs.Count} independent 4.862 m booms (12/67 deg), {queries} positions sampled, {shortened} shortened by landmarks.",
            $"Boughs only: {Us(total)/costs.Count:F2} us mean, {Q(.5):F2} median, {Q(.95):F2} P95, {Q(.99):F2} P99 in offline Mono. Elapsed {t.Elapsed.TotalSeconds:F2}s."
        };
        File.WriteAllLines(Path.Combine(args[0],"Motion.txt"),output);
        foreach(string row in output)Console.WriteLine(row);
        return tested>0&&invalid==0&&pivot==0&&stuck==0?0:1;
    }
}
