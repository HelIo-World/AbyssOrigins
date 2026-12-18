using UnityEngine;
using System;
using System.IO;
using static UnityEngine.Mathf;

public sealed partial class OrbitRig {
    public float raw,soft,goal,lim,farFree,middleFree,shortestFree,edge,nowFree,avoidance;
    public OrbitResize.Reading Probe => new OrbitResize.Reading {
        pivot=saved.pivot,arm=arm,pitch=tilt,lift=lift,yaw=Yaw,fov=lens.fieldOfView,eye=lens.eye,down=lens.aim.down,
        raw=raw,soft=soft,lim=lim,goal=goal,ahead=farFree,mid=middleFree,least=shortestFree,edge=edge,now=nowFree,avoidance=avoidance
    };
}

public static partial class OrbitResize {
    public struct Reading {
        public Vector3 pivot,eye;
        public float arm,pitch,lift,yaw,fov,down,raw,soft,goal,lim,ahead,mid,least,edge,now,avoidance;
        public Vector3 Vec(float rise){
            float a=(pitch+rise)*Deg2Rad;
            return new Vector3(-Sin(yaw*Deg2Rad)*Cos(a),Sin(a),-Cos(yaw*Deg2Rad)*Cos(a));
        }
    }
    struct Measure {
        public int frame,seed,group,k,j;
        public Vector3 feet;
        public Reading before,after;
        public float step,turn,manual,move,pivot,lift,rad,tilt;
    }
    static Measure[] log=new Measure[207360];
    static int peak=0,peakTurn=0;
    static void Observe(int frame,int seed,int group,int k,int j,Vector3 feet,Reading before,Reading after,float step){
        Vector3 old=before.eye-before.pivot;
        Vector3 user=after.Vec(before.lift)*before.arm;
        Vector3 auto=after.Vec(after.lift)*before.arm;
        var m=new Measure{
            frame=frame,seed=seed,group=group,k=k,j=j,feet=feet,before=before,after=after,
            pivot=Vector3.Distance(before.pivot,after.pivot),step=step,
            turn=DeltaAngle(before.yaw,after.yaw),manual=Vector3.Distance(old,user),
            move=Vector3.Distance(before.eye,after.pivot+user),
            lift=Vector3.Distance(user,auto),rad=after.arm-before.arm,
            tilt=Abs(before.down-after.down)
        };
        log[frame]=m;
        if(step>log[peak].step)peak=frame;
        if(m.tilt>log[peakTurn].tilt)peakTurn=frame;
    }

    static void Report(){
        Console.WriteLine($"peak {peak} turn {peakTurn}");
        using var dest=new StreamWriter("Proof/OrbitPeak/"+Environment.GetEnvironmentVariable("ORBIT_RUN")+".csv");
        dest.WriteLine("frame,seed,group,k,j,x,y,z,step,turn,manual,pivot,manual_pivot,lift_step,radial,tilt_step,yaw,pitch,lift,view,arm,raw,soft,limit,goal,ahead,mid,least,edge,free,avoidance,eyeX,eyeY,eyeZ,pivotX,pivotY,pivotZ");
        using var path=new BinaryWriter(File.Create("Proof/OrbitPeak/"+Environment.GetEnvironmentVariable("ORBIT_RUN")+"-path.bin"));
        foreach(var m in log){
            path.Write(m.after.eye.x);path.Write(m.after.eye.y);path.Write(m.after.eye.z);
            path.Write(m.after.down);path.Write(m.after.fov);path.Write(m.after.arm);path.Write(m.step);
            path.Write(m.after.raw);path.Write(m.after.soft);path.Write(m.after.lim);
            path.Write(m.after.goal);path.Write(m.after.lift);path.Write(m.after.pitch);path.Write(m.after.yaw);
            if(Math.Abs(m.frame-24376)>48&&Math.Abs(m.frame-peak)>48&&Math.Abs(m.frame-peakTurn)>24&&m.step<.275f&&m.tilt<6f)continue;
            var a=m.after;
            dest.WriteLine($"{m.frame},{m.seed},{m.group},{m.k},{m.j},{m.feet.x:R},{m.feet.y:R},{m.feet.z:R},{m.step:R},{m.turn:R},{m.manual:R},{m.pivot:R},{m.move:R},{m.lift:R},{m.rad:R},{m.tilt:R},{a.yaw:R},{a.pitch:R},{a.lift:R},{a.down:R},{a.arm:R},{a.raw:R},{a.soft:R},{a.lim:R},{a.goal:R},{a.ahead:R},{a.mid:R},{a.least:R},{a.edge:R},{a.now:R},{a.avoidance:R},{a.eye.x:R},{a.eye.y:R},{a.eye.z:R},{a.pivot.x:R},{a.pivot.y:R},{a.pivot.z:R}");
            if(m.frame==peak||m.frame==peakTurn)
                Console.WriteLine($"frame {m.frame} seed {m.seed} group {m.group} k {m.k} j {m.j}: step {m.step:F6} angle {m.tilt:F4} yaw change {m.turn:F4} manual {m.manual:F6} pivot {m.pivot:F6} manual_pivot {m.move:F6} lift {m.lift:F6} radial {m.rad:F6}, arm {a.arm:F5} raw {a.raw:F5} soft {a.soft:F5} limit {a.lim:F5} goal {a.goal:F5}");
        }
    }
}
