using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Security.Cryptography;
using UnityEngine;
using static UnityEngine.Mathf;

// Reproduce the movement inputs of RambleReview, RamblePressure and
// RambleGreeting before each Wayfarer.Roam call. Compare motion inputs,
// including every unsaved frame, not the skeleton or a new mesh render.
public sealed class OrbitEdgePose {
    readonly TrailGround g;
    readonly TrailMotor m;
    readonly Dictionary<(int,int),string[]> samples=new Dictionary<(int,int),string[]>();
    readonly MemoryStream stream=new MemoryStream();
    readonly BinaryWriter data;
    StreamWriter output;
    string tag;
    int saved,frames,checkedFrames,routes,seen;
    float peakPosition,peakYaw;
    public OrbitEdgePose(TrailGround ground){
        g=ground;m=new TrailMotor(g);data=new BinaryWriter(stream);
    }
    void Load(string name){
        tag=name;
        samples.Clear();seen=0;
        using var src=new StreamReader("Proof/"+name+"/ramble.csv");
        src.ReadLine();
        while(!src.EndOfStream){
            var fields=src.ReadLine().Split(',');
            int frame=fields.Length>20?int.Parse(fields[20]):int.Parse(fields[0])%541;
            samples.Add((int.Parse(fields[1]),frame),fields);
        }
    }
    void Save(int course,int i,float dt,float previous,bool level=false){
        var p=m.Position;if(level)p.y=0;
        var v=m.Velocity;
        data.Write(dt);data.Write(p.x);data.Write(p.y);data.Write(p.z);
        data.Write(v.x);data.Write(v.y);data.Write(v.z);
        data.Write(m.Yaw);data.Write(dt>0?DeltaAngle(previous,m.Yaw)/dt:0);
        frames++;checkedFrames++;
        if(!samples.TryGetValue((course,i),out var fields))return;
        saved++;seen++;
        float Field(int index)=>float.Parse(fields[index],CultureInfo.InvariantCulture);
        // Engine export and standalone Mono can round tiny turns differently.
        // The strict per-frame comparison uses the offline baseline hashes.
        peakPosition=Max(peakPosition,(new Vector3(Field(3),Field(4),Field(5))-p).magnitude);
        peakYaw=Max(peakYaw,Abs(DeltaAngle(Field(6),m.Yaw+180)));
        if(peakPosition>.002f||peakYaw>.03f||Abs(Field(7)-v.magnitude)>.0001f)
            throw new InvalidDataException($"Movement differs from recorded {tag} {course}/{i}");
    }
    void Finish(int course){
        data.Flush();
        using var sha=SHA256.Create();
        string hash=BitConverter.ToString(sha.ComputeHash(stream.ToArray())).Replace("-","");
        output.WriteLine($"{tag},{course},{frames},{hash}");
        stream.SetLength(0);frames=0;routes++;
    }
    void Done(){if(seen!=samples.Count)throw new InvalidDataException("Missing Ramble samples "+tag);}
    void Fixed(){
        Load("Ramble07");
        for(int j=0;j<3;j++){
            m.Reset(TrailGround.Spawn,180);
            for(int i=0;i<541;i++){
                float previous=m.Yaw;
                var move=Vector2.zero;bool run=false;
                if(j==1){
                    if(i>15&&i<=150)move=Vector2.down;
                    if(i>150&&i<=284)move=Vector2.up;
                    if(i>284&&i<=354)move=Vector2.left;
                    if(i>354&&i<=447)move=new Vector2(.73f,-.69f);
                    run=true;
                }else{
                    if(i>15&&i<=201){move=Vector2.down;run=i>108;}
                    if(i>249&&i<=369){move=Vector2.up;run=true;}
                    if(i>369&&i<=433)move=Vector2.left;
                    if(i>433&&i<=478)move=Vector2.down;
                }
                if(i>0)m.Step(move,run,1f/60);
                Save(j,i,i==0?0:1f/60,previous,j==2);
            }
            Finish(j);
        }
        Done();
    }
    void Pressure(bool cliff){
        Load(cliff?"RambleCliff4":"RamblePressure4");
        var random=new System.Random(cliff?72759:1027);
        float Bearing()=>-180+360*(float)random.NextDouble();
        Vector3 Point()=>new Vector3(-13.9f+16.2f*(float)random.NextDouble(),0,-8.5f+14.6f*(float)random.NextDouble());
        int[] rates={30,60,72,120,144};
        int trips=cliff?20:90,n=cliff?840:320;
        for(int trip=0;trip<trips;trip++){
            Vector3 p;
            do{p=Point();}while(!g.CanStand(p));
            float dt=1f/(cliff?60:rates[trip%rates.Length]),yaw=0;
            if(cliff){
                float best=0;
                for(int k=0;k<1600;k++){
                    var x=Point();
                    if(!g.CanStand(x))continue;
                    float dx=g.Height(x.x+.1f,x.z)-g.Height(x.x-.1f,x.z);
                    float dz=g.Height(x.x,x.z+.1f)-g.Height(x.x,x.z-.1f);
                    float slope=dx*dx+dz*dz;
                    if(slope>best){best=slope;p=x;yaw=Atan2(dx,dz)*Rad2Deg+90*(trip%4);}
                }
            }else yaw=Bearing();
            m.Reset(!cliff&&trip<10?TrailGround.Spawn:p,yaw);
            bool run=trip%3!=2;
            for(int i=0;i<n;i++){
                float previous=m.Yaw;
                bool resting;
                if(cliff){
                    if(i%21==7)yaw+=Bearing();
                    if(i%17==9)run=!run;
                    resting=trip<12||i<60||i%21>=7||i>620;
                }else{
                    if(i%74==32)yaw+=Bearing();
                    if(i%127==30)run=!run;
                    resting=i%153<13||i>=n-120;
                }
                m.Step(resting?Vector2.zero:new Vector2(Sin(yaw*Deg2Rad),Cos(yaw*Deg2Rad)),run,dt);
                Save(trip+3,i,dt,previous);
            }
            Finish(trip+3);
        }
        Done();
    }
    void Gesture(){
        Load("RambleGreeting2");
        int[] interrupt={16,43,97,132,173,238,268,320};
        Vector3[] roots={TrailGround.Spawn,new Vector3(-13.5642147f,0,-3.4416215f),
            new Vector3(-13.549305f,0,-3.665814f),new Vector3(-12.785044f,0,-6.2981944f)};
        float[] bearing={180,-103,168,0};
        for(int j=0;j<interrupt.Length;j++){
            bool braking=j==interrupt.Length-1;
            int k=braking?0:j%roots.Length;
            m.Reset(roots[k],bearing[k]);
            float a=Repeat(bearing[k],360)*Deg2Rad;
            var forward=new Vector2(Sin(a),Cos(a));
            var right=new Vector2(forward.y,-forward.x);
            for(int i=0;i<24;i++)m.Step(Vector2.zero,false,1f/60);
            if(braking)for(int i=0;i<30;i++)m.Step(forward,true,1f/60);
            int cancel=interrupt[j];
            for(int i=0;i<cancel+92;i++){
                float previous=m.Yaw;
                var move=i<cancel||i>=cancel+49?Vector2.zero:j%2==0?forward:right;
                m.Step(move,j%3==1,1f/60);
                Save(j+3,i,1f/60,previous);
            }
            Finish(j+3);
        }
        Done();
    }
    public void Audit(string name){
        using(output=new StreamWriter("Proof/OrbitEdge/"+name+"-poses.csv")){
            output.WriteLine("reference,course,frames,sha256_motion");
            Fixed();Pressure(false);Pressure(true);Gesture();
        }
        Console.WriteLine($"Ramble motion {routes} courses, {checkedFrames} frames, {saved} checked against exported poses. Peak position {peakPosition*1000:F3} mm and yaw {peakYaw:F4} degrees.");
    }
}
