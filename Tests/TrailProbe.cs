// Offline only. Keep production vector arithmetic and the complete runtime
// source. Replace only the Unity player resource/array loader in this process.
using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

public static class Resources {
    public static TextAsset Last;
    public static T Load<T>(string name) where T:TextAsset,new(){
        T asset=new T{bytes=File.ReadAllBytes("Assets/Resources/"+name+".bytes")};
        Last=asset;
        return asset;
    }
}
public class TextAsset {
    public byte[] bytes;
    public static implicit operator bool(TextAsset asset)=>asset!=null&&asset.bytes!=null;
    public NativeArray<T> GetData<T>() where T:unmanaged =>
        new NativeArray<T>((T[])(object)bytes,0,bytes.Length);
}
public readonly struct NativeArray<T> where T:unmanaged {
    readonly T[] raw;
    readonly int start;
    public readonly int Length;
    public T this[int i]=>raw[start+i];
    public NativeArray(T[] v,int offset,int count){raw=v;start=offset;Length=count;}
    public NativeArray<T> GetSubArray(int offset,int count)=>new NativeArray<T>(raw,start+offset,count);
    public unsafe NativeArray<U> Reinterpret<U>(int stride) where U:unmanaged {
        int n=sizeof(T)*Length;
        if(sizeof(T)!=stride||n%sizeof(U)!=0)throw new InvalidDataException();
        U[] copy=new U[n/sizeof(U)];
        fixed(T* src=raw)
        fixed(U* dst=copy)Buffer.MemoryCopy(src+start,dst,n,n);
        return new NativeArray<U>(copy,0,copy.Length);
    }
}

public static class TrailProbe {
    const string Output="Proof/TrailGround/";
    static readonly System.Random random=new System.Random(372013);
    static int assertions;
    static float Between(float a,float b)=>Lerp(a,b,(float)random.NextDouble());
    static void Check(bool valid,string name){
        if(!valid)throw new InvalidDataException(name);
        assertions++;
    }
    static Vector2 Dir(float angle)=>new Vector2(Sin(angle*Deg2Rad),Cos(angle*Deg2Rad));
    static Vector3 Point(TrailGround g){
        for(int i=0;i<2000;i++){
            float x=Between(-14,2.25f),z=Between(-8.6f,6.1f);
            if(g.Clearance(x,z)>=0)return new Vector3(x,g.Height(x,z),z);
        }
        throw new InvalidDataException("No valid sample");
    }
    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        TrailGround g=new TrailGround();
        TrailMotor m=new TrailMotor(g);
        Vector3 spawn=TrailGround.Spawn;
        Check(g.CanStand(spawn)&&Abs(g.Height(spawn.x,spawn.z)-spawn.y)<.00002f,"home mismatch");
        Resources.Last.bytes=null;
        Check(g.CanStand(spawn)&&Resources.Last.bytes!=null,"released source must rebind");
        Check(!g.CanStand(new Vector3(2.7f,0,0)),"water");
        Check(!g.CanStand(new Vector3(-7.9f,0,-1.8f)),"trunk");
        Check(!g.CanStand(new Vector3(-3.47f,0,-.17f)),"marker");
        Check(!g.CanStand(new Vector3(-3.8f,0,-3.3f)),"root");
        Check(!g.CanStand(new Vector3(-6.3f,0,-8f)),"steep face");
        Check(!g.CanStand(new Vector3(-20,0,-20)),"boundary");
        m.Reset(new Vector3(2.7f,1,0),90f);
        Check((m.Position-spawn).magnitude<.0001f,"invalid reset");
        Check(g.CameraDistance(spawn,Vector3.up,5,.18f)==0,"initial overlap");
        Check(g.CameraDistance(spawn+Vector3.up,Vector3.up,2,.14f)==2,"open sky");
        float direct=g.CameraDistance(spawn+Vector3.up,Vector3.down,2,.14f);
        Check(Abs(direct-.86f)<.001f,"vertical sweep");
        for(int f=0;f<4;f++){
            int hz=new[]{24,30,60,144}[f];
            foreach(bool run in new[]{false,true}){
                m.Reset(spawn,180);
                float target=run?TrailMotor.RunSpeed:TrailMotor.WalkSpeed;
                for(int i=0;i<hz*2;i++)m.Step(new Vector2(0,-2),run,1f/hz);
                Check(Abs(m.Velocity.magnitude-target)<.001f,"cruise speed");
                float expected=2*target-.5f*target*target/6f;
                Check(Abs(m.Position.z-spawn.z+expected)<.0004f,"acceleration");
                for(int i=0;i<hz;i++)m.Step(Vector2.zero,run,1f/hz);
                Check(m.Velocity==Vector3.zero,"braking");
                Check(Abs(m.Position.z-spawn.z+expected+.5f*target*target/10f)<.0006f,"stop distance");
                Vector3 at=m.Position;
                for(int i=0;i<hz/4;i++)m.Step(Vector2.up,run,1f/hz);
                Check((m.Position-at).magnitude<.03f,"reversal");
                for(int i=0;i<hz;i++)m.Step(Vector2.up,run,1f/hz);
                Check(Abs(DeltaAngle(m.Yaw,0))<.001f&&m.Position.z>at.z+.4f,"turn and advance");
                Console.WriteLine("rate {0} speed {1:F3} stopped at {2:F6} reversed to {3:F4}",hz,target,at.z,m.Position.z);
            }
        }
        foreach(int bearing in new[]{90,180,270,340}){
            m.Reset(spawn,bearing);
            Vector3 a=spawn,b=spawn;
            float gliding=0;
            for(int i=0;i<240;i++){
                Vector3 prev=m.Position;
                m.Step(Dir(bearing),true,1/60f);
                if(i==59)a=m.Position;
                if(i==119)b=m.Position;
                if(g.Clearance(prev.x,prev.z)<.02f)gliding+=(m.Position-prev).magnitude;
            }
            if(bearing==90)Check(gliding>.65f&&m.Position.x>.75f,"glance along slope");
            if(bearing==180)Check(m.Position.z< -5.95f,"downstream corridor");
            if(bearing==270)Check((m.Position-b).magnitude<.007f,"stationary at direct wall");
            if(bearing==340)Check(m.Position.z>5.05f&&m.Position.x< -3f,"upstream corridor");
            Console.WriteLine("slide {0}: 1s({1:F2},{2:F2}) 2s({3:F2},{4:F2}) 4s({5:F2},{6:F2}) wall {7:F3}",bearing,a.x,a.z,b.x,b.z,m.Position.x,m.Position.z,gliding);
        }
        using(var routeLog=new StreamWriter(Output+"routes.csv")){
            routeLog.WriteLine("path,frame,x,y,z,heading,speed,gap");
            int rate=60;
            void Trip(string title,float yaw,Vector2[] waypoints){
                m.Reset(spawn,yaw);
                int f=0;
                float length=0,closest=10f;
                foreach(Vector2 mark in waypoints){
                    int limit=12*rate;
                    while(limit-->0){
                        Vector3 p=m.Position;
                        Vector2 delta=mark-new Vector2(p.x,p.z);
                        if(delta.magnitude<.06f)break;
                        bool sprint=delta.magnitude>1.3f;
                        int octant=RoundToInt(Atan2(delta.x,delta.y)*4f/PI);
                        m.Step(Dir(octant*45),sprint,1f/rate);
                        Vector3 at=m.Position;
                        float gap=g.Clearance(at.x,at.z);
                        Check(gap>=0,"route escaped");
                        float dist=(at-p).magnitude;
                        Check(dist<1.8f/rate,"route skipped");
                        length+=dist;
                        closest=Min(closest,gap);
                        f++;
                        if(rate==60)routeLog.WriteLine("{0},{1},{2:R},{3:R},{4:R},{5:F3},{6:F3},{7:F6}",
                            title,f,at.x,at.y,at.z,m.Yaw,m.Velocity.magnitude,gap);
                    }
                    Check(limit>0,"stalled on "+title+" at "+rate+" Hz");
                }
                Console.WriteLine("route {0} at {1}Hz {2} frames {3:F2}m minimum {4:F4}",title,rate,f,length,closest);
            }
            foreach(int hz in new[]{24,30,60,120,144}){
                rate=hz;
                Trip("upstream",315,new[]{new Vector2(-2,.7f),new Vector2(-2,2.86f),
                    new Vector2(-2.28f,3.52f),new Vector2(-4.10f,5.30f)});
                Trip("water",145,new[]{new Vector2(-.8f,-.72f),new Vector2(-.72f,-1.16f),
                    new Vector2(.78f,-2.66f),new Vector2(1.1f,-2.76f),new Vector2(1.58f,-3.24f),
                    new Vector2(1.62f,-3.78f),new Vector2(2,-4.16f)});
                Trip("roots",180,new[]{new Vector2(-1.12f,-6.46f),new Vector2(-1.62f,-6.96f),
                    new Vector2(-5.42f,-6.9f),new Vector2(-5.9f,-7.16f),new Vector2(-6.4f,-7.16f),
                    new Vector2(-7.12f,-6.38f),new Vector2(-8.08f,-6.18f),new Vector2(-8.98f,-5.62f),
                    new Vector2(-10.62f,-5.62f),new Vector2(-11.22f,-5.38f),new Vector2(-12.5f,-4.1f)});
            }
        }
        float travel=0,maxSpeed=0,minGap=10,maxTilt=0;
        int frames=0;
        using(var log=new StreamWriter(Output+"movement.csv")){
            log.WriteLine("trip,frame,x,y,z,yaw,speed,gap");
            for(int trip=0;trip<128;trip++){
                Vector3 origin=trip<36?spawn:Point(g);
                float bearing=trip<36?trip*10:Between(-180,180);
                m.Reset(origin,bearing);
                float dt=new[]{1/24f,1/30f,1/60f,1/120f,.12f}[trip%5];
                for(int i=0;i<600;i++){
                    if(i>0&&i%105==0)bearing+=Between(-178,178);
                    Vector3 before=m.Position;
                    float y=m.Yaw;
                    m.Step(i%105>95?Vector2.zero:Dir(bearing),trip%3!=0,dt);
                    Vector3 p=m.Position;
                    float gap=g.Clearance(p.x,p.z);
                    minGap=Min(minGap,gap);
                    float diff=new Vector2(before.x-p.x,before.z-p.z).magnitude;
                    travel+=diff;
                    maxSpeed=Max(maxSpeed,m.Velocity.magnitude);
                    if(diff>.001f)maxTilt=Max(maxTilt,Atan2(Abs(p.y-before.y),diff)*Rad2Deg);
                    Check(g.CanStand(p),"inaccessible step");
                    Check(Abs(g.Height(p.x,p.z)-p.y)<.00001f,"height mismatch");
                    Check(Abs(DeltaAngle(m.Yaw,y))<=dt*TrailMotor.TurnRate+.004f,"turn bound");
                    Check(m.Velocity.magnitude<=TrailMotor.RunSpeed+.002f,"speed bound");
                    if(i%16==0)log.WriteLine("{0},{1},{2:R},{3:R},{4:R},{5:F4},{6:F4},{7:F6}",trip,i,p.x,p.y,p.z,m.Yaw,m.Velocity.magnitude,gap);
                    frames++;
                }
            }
        }
        Console.WriteLine("{0} frames total {1:F2}m max {2:F6}m/s slope {3:F4} deg gap {4:R}m",frames,travel,maxSpeed,maxTilt,minGap);
        Check(maxTilt<=27.05f,"slope bound");
        int hits=0;
        const int samples=2048;
        var eyes=new Vector3[samples];
        var dirs=new Vector3[samples];
        var radius=new float[samples];
        using(var log=new StreamWriter(Output+"casts.csv")){
            log.WriteLine("x,y,z,dx,dy,dz,radius,distance,ground");
            for(int i=0;i<samples;i++){
                Vector3 p=Point(g);
                Vector2 d=Dir(Between(-180,180));
                eyes[i]=p+Vector3.up*Between(.4f,1.17f);
                dirs[i]=new Vector3(d.x,Between(-1.4f,.85f),d.y).normalized;
                radius[i]=i%6==0?0:Between(.08f,.235f);
                float hit=g.CameraDistance(eyes[i],dirs[i],5,radius[i]);
                Check(hit>=0&&hit<=5,"distance bound");
                if(hit<5)hits++;
                log.WriteLine("{0:R},{1:R},{2:R},{3:R},{4:R},{5:R},{6:R},{7:R},{8:R}",
                              eyes[i].x,eyes[i].y,eyes[i].z,dirs[i].x,dirs[i].y,dirs[i].z,radius[i],hit,p.y);
            }
        }
        float sum=0;
        var timer=Stopwatch.StartNew();
        for(int pass=0;pass<10;pass++)
            for(int i=0;i<samples;i++)sum+=g.CameraDistance(eyes[i],dirs[i],5,radius[i]);
        timer.Stop();
        Console.WriteLine("Casts {0} hits {1} avg {2:F2}us",samples,hits,timer.Elapsed.TotalMilliseconds*1000/(10*samples));
        timer.Restart();
        for(int pass=0;pass<20;pass++)
            for(int i=0;i<samples;i++)sum+=g.Height(eyes[i].x,eyes[i].z);
        timer.Stop();
        Console.WriteLine("Heights avg {0:F2}us checksum {1:R}",timer.Elapsed.TotalMilliseconds*1000/(20*samples),sum);
        Console.WriteLine("Passed {0} assertions",assertions);
    }
}
