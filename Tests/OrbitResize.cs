using System;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// The production camera arm and terrain execute unchanged. No window,
// input, animation update or Unity Editor is needed.
public static partial class OrbitResize {
    const string Out="Proof/OrbitResize/";
    const float Landscape=16f/9,Portrait=9f/16,Tall=9f/21,Wide=32f/9;
    static readonly TrailGround ground=new TrailGround();
    static readonly float[] formats={Tall,Portrait,3f/4,1,4f/3,Landscape,21f/9,Wide,48f/9};
    static readonly (float yaw,float pitch)[] shots={(50,-13),(90,12),(270,-7),(0,54),(220,32)};
    static int inspections,rebinds,changes;
    static float shortest=100,low=1,high=0,maxEye,maxTurn;
    static void Need(bool ok,string what){if(!ok)throw new InvalidDataException(what);}

    static Vector3 Forward(Camera cam){
        float a=cam.aim.yaw*Deg2Rad,b=cam.aim.down*Deg2Rad;
        return new Vector3(Sin(a)*Cos(b),-Sin(b),Cos(a)*Cos(b));
    }
    static Vector3 Project(Camera cam,Vector3 p){
        var f=Forward(cam);
        var right=Vector3.Cross(Vector3.up,f).normalized;
        var up=Vector3.Cross(f,right);
        var d=p-cam.eye;
        float z=Vector3.Dot(f,d);
        float half=z*Tan(cam.fieldOfView*Deg2Rad*.5f);
        return new Vector3(.5f+.5f*Vector3.Dot(d,right)/(cam.aspect*half),.5f+.5f*Vector3.Dot(d,up)/half,z);
    }

    readonly struct Shot {
        public readonly Vector3 p;
        public readonly float yaw,pitch,fov,near;
        public Shot(Camera c){p=c.eye;yaw=c.aim.yaw;pitch=c.aim.down;fov=c.fieldOfView;near=c.nearClipPlane;}
        public void Compare(Camera c,string label,bool exact=true){
            float move=Vector3.Distance(c.eye,p);
            float turn=Abs(DeltaAngle(c.aim.yaw,yaw));
            maxEye=Max(maxEye,move);
            maxTurn=Max(maxTurn,turn);
            Need(move<.00001f&&turn<.0001f&&!c.orthographic&&near==c.nearClipPlane,label+" position or heading");
            if(exact)Need(Abs(pitch-c.aim.down)<.0001f&&Abs(fov-c.fieldOfView)<.0001f,label+" pitch or FOV");
        }
    }
    static void Inspect(Camera c,Vector3 feet){
        inspections++;
        Need(c.fieldOfView>44.9f&&c.fieldOfView<105f&&!c.orthographic,"Bad projection");
        float t=Tan(c.fieldOfView*Deg2Rad*.5f);
        float r=c.nearClipPlane*Sqrt(1+t*t*(1+c.aspect*c.aspect));
        var f=Forward(c);
        var who=feet+.785f*Vector3.up-c.eye;
        float len=who.magnitude;
        float near=ground.CameraDistance(c.eye,f,.01f,r);
        float face=ground.CameraDistance(c.eye,who.normalized,len,.04f);
        var heel=Project(c,feet);var tip=Project(c,feet+1.21f*Vector3.up);
        if(near<.0099f||face<len-.001f||heel.y<=0||tip.y>=1||heel.z<=.04f||tip.z<=.04f)
            throw new InvalidDataException($"Clip at {feet} / {c.aspect} near {near} face {face} / {len} y {heel.y}..{tip.y}");
        shortest=Min(shortest,len);low=Min(low,heel.y);high=Max(high,tip.y);
    }
    static void Resize(OrbitRig rig,Camera cam,float aspect){
        cam.aspect=aspect;
        rig.RefreshViewport();changes++;
    }
    static Camera Return(OrbitRig rig,Camera old,float aspect){
        // An unloaded camera cannot supply pose, aspect, or lens history.
        old.eye=new Vector3(float.NaN,float.NaN,float.NaN);
        old.fieldOfView=old.aspect=old.nearClipPlane=float.NaN;
        var next=new Camera{aspect=aspect,orthographic=true};
        rig.Rebind(next);rebinds++;
        return next;
    }

    static void Poses(string input){
        using var csv=new StreamReader("Proof/"+input+"/ramble.csv");
        csv.ReadLine();
        using var log=new StreamWriter(Out+input+"-lens.csv");
        log.WriteLine("frame,preset,x,y,z,yaw,wide_pitch,wide_fov,portrait_pitch,portrait_fov,tall_pitch,tall_fov");
        var cam=new Camera{aspect=Landscape};
        var rig=new OrbitRig(cam,ground);
        int count=0;
        while(!csv.EndOfStream){
            var row=csv.ReadLine().Split(',');
            if(int.Parse(row[1])==2)continue; // Synthetic level floor, outside the hill simulation.
            int frame=int.Parse(row[0]);
            var feet=new Vector3(float.Parse(row[3]),float.Parse(row[4]),float.Parse(row[5]));
            float facing=float.Parse(row[6])-180;
            Need(ground.CanStand(feet),"Invalid origin");
            for(int k=0;k<shots.Length;k++){
                var shot=shots[k];
                cam.aspect=Landscape;
                rig.Reset(feet,facing+shot.yaw);
                rig.Step(feet,default,facing,new Vector2(0,shot.pitch-12),12,.2f);
                for(int i=0;i<12;i++)rig.Step(feet,default,facing,default,0,.1f);
                var start=new Shot(cam);
                Resize(rig,cam,Portrait);
                start.Compare(cam,"Portrait",false);
                var narrow=new Shot(cam);
                Resize(rig,cam,Tall);
                start.Compare(cam,"Tall",false);
                var tall=new Shot(cam);
                cam=Return(rig,cam,Tall);
                tall.Compare(cam,"Study to tall");
                cam=Return(rig,cam,Landscape);
                start.Compare(cam,"Study to landscape");
                log.WriteLine($"{frame},{k},{start.p.x:R},{start.p.y:R},{start.p.z:R},{start.yaw:R},{start.pitch:R},{start.fov:R},{narrow.pitch:R},{narrow.fov:R},{tall.pitch:R},{tall.fov:R}");
                count++;
            }
        }
        Console.WriteLine($"{input}: {count} parked compositions, portrait, tall and two return lenses.");
    }

    static void Slopes(){
        var cam=new Camera{aspect=Landscape};
        var rig=new OrbitRig(cam,ground);
        var random=new System.Random(12918);
        using var log=new StreamWriter(Out+"slope.csv");
        log.WriteLine("station,x,y,z,yaw,pitch,zoom,move_m,angle_deg,fov_delta,roundtrip_m");
        int n=0;
        while(n<2048){
            float x=-14+16.5f*(float)random.NextDouble(),z=-8.6f+15*(float)random.NextDouble();
            float gap=ground.Clearance(x,z);
            if(gap<.001f||gap>.115f)continue;
            float yaw=(float)random.NextDouble()*360;
            float pitch=new[]{-13f,-9f,-4f,3f,12f,19f,35f,52f}[n%8];
            float zoom=new[]{-12f,0,12f}[n/8%3];
            var p=new Vector3(x,ground.Height(x,z),z);
            rig.Reset(p,yaw);
            rig.Step(p,default,yaw,new Vector2(0,pitch-12),zoom,.2f);
            for(int k=0;k<15;k++)rig.Step(p,default,yaw,default,0,.13f);
            var start=new Shot(cam);
            cam=Return(rig,cam,Wide);
            Inspect(cam,p);
            float move=Vector3.Distance(cam.eye,start.p),angle=Abs(cam.aim.down-start.pitch);
            float fov=Abs(cam.fieldOfView-start.fov);
            start.Compare(cam,"Wide return");
            foreach(float format in formats){
                Resize(rig,cam,format);Inspect(cam,p);
                start.Compare(cam,"Parked change",format>=.78f);
            }
            cam=Return(rig,cam,Landscape);
            start.Compare(cam,"Round trip");
            log.WriteLine($"{n},{x:R},{p.y:R},{z:R},{yaw:R},{pitch},{zoom},{move:R},{angle:R},{fov:R},{Vector3.Distance(cam.eye,start.p):R}");
            n++;
        }
        Console.WriteLine($"{n} bank stations within 115 mm of the standing boundary, {formats.Length} aspect ratios.");
    }

    static void Moving(int hz,float aspect,int groups){
        var cam=new Camera{aspect=Landscape};var match=new Camera{aspect=Landscape};
        var rig=new OrbitRig(cam,ground);var control=new OrbitRig(match,ground);
        var motor=new TrailMotor(ground);
        var sr=new System.Random(12918);
        int steps=0,pauses=0;
        float peakMove=0,peakAngle=0;
        for(int group=0;group<groups;group++){
            Vector3 feet;
            do{
                float x=-14+16.5f*(float)sr.NextDouble(),z=-8.6f+15*(float)sr.NextDouble();
                float gap=ground.Clearance(x,z);
                feet=gap>=.001f&&gap<.11f?new Vector3(x,ground.Height(x,z),z):default;
            }while(feet==Vector3.zero);
            float yaw=(float)sr.NextDouble()*360;
            float tilt=new[]{-13f,-7f,10f,32f,55f}[group%5],zoom=new[]{-12f,0,12f}[group/5%3];
            motor.Reset(feet,yaw);
            cam.aspect=match.aspect=Landscape;
            foreach(var arm in new[]{rig,control}){
                arm.Reset(feet,yaw);
                arm.Step(feet,default,yaw,new Vector2(0,tilt-12),zoom,.2f);
                for(int j=0;j<14;j++)arm.Step(feet,default,yaw,default,0,.1f);
            }
            float rate=60f/hz;
            for(int j=0;j<5*hz/2;j++){
                float phase=j*rate;
                float bearing=(yaw+phase*.78f+55f*Sin(group+.023f*phase))*Deg2Rad;
                if(group%3!=0)motor.Step(new Vector2(Sin(bearing),Cos(bearing)),true,1f/hz);
                feet=motor.Position;
                var prev=cam.eye;
                float old=cam.aim.down;
                var step=rate*(group%3==0?new Vector2(-1.9f,0):new Vector2(2.2f*Cos(phase*.022f),.8f*Sin(phase*.028f)));
                cam.aspect=match.aspect=phase<18?Landscape:aspect;
                float wheel=groups>=256?0:j==hz/2?-5:j==hz?8:0;
                rig.Step(feet,motor.Velocity,motor.Yaw,step,wheel,1f/hz);
                control.Step(feet,motor.Velocity,motor.Yaw,step,wheel,1f/hz);
                Inspect(cam,feet);
                var snapshot=new Shot(match);
                snapshot.Compare(cam,"After resume");
                float move=Vector3.Distance(prev,cam.eye),angle=Abs(old-cam.aim.down);
                peakMove=Max(peakMove,move);peakAngle=Max(peakAngle,angle);
                steps++;
                if((j+group)%19!=0)continue;
                pauses++;
                float narrow=(j+group)%2==0?Tall:Portrait;
                Resize(rig,cam,narrow);Inspect(cam,feet);snapshot.Compare(cam,"Pause",false);
                var held=new Shot(cam);
                for(int i=0;i<8;i++)rig.RefreshViewport();
                held.Compare(cam,"Repeated hold");
                cam=Return(rig,cam,Wide);Inspect(cam,feet);snapshot.Compare(cam,"Mid-zoom return",false);
                Resize(rig,cam,match.aspect);
                snapshot.Compare(cam,"Resume");
            }
        }
        Console.WriteLine($"Movement {hz} Hz aspect {aspect:F4}, {steps} steps, {pauses} pauses, max step {peakMove:F4} m / {peakAngle:F4} degrees.");
        if(groups>=256)Need(peakMove<.6f&&peakAngle<10,"Abrupt movement");
    }


    static void Wheel(){
        var cam=new Camera{aspect=Landscape};
        var rig=new OrbitRig(cam,ground);
        var feet=new Vector3(-2,ground.Height(-2,2.7f),2.7f);
        using var log=new StreamWriter(Out+"zoom.csv");
        log.WriteLine("hz,ticks,peak_m,start_distance_m,end_distance_m");
        foreach(int hz in new[]{24,30,60,120,144}){
            foreach(int ticks in new[]{1,2,8,12}){
                rig.Reset(feet,0);
                for(int f=0;f<hz*2;f++)rig.Step(feet,default,0,default,f==0?-12:0,1f/hz);
                var start=cam.eye;
                float high=0;
                for(int f=0;f<hz*2;f++){
                    var prev=cam.eye;
                    rig.Step(feet,default,0,default,f==0?ticks:0,1f/hz);
                    high=Max(high,Vector3.Distance(prev,cam.eye));
                }
                var pivot=feet+Vector3.up*.725f;
                float a=Vector3.Distance(start,pivot),b=Vector3.Distance(cam.eye,pivot);
                Need(high*hz<=10.01f&&Abs(b-Max(2.02f,a*Exp(-.129f*ticks)))<.00003f,"Wheel overshoot");
                if(ticks==1)Need(Abs(high-(a-b)*(1-Exp(-14f/hz)))<.00001f,"Single wheel notch changed");
                log.WriteLine($"{hz},{ticks},{high:F6},{a:F6},{b:F6}");
                if(hz==30)Console.WriteLine($"30 Hz wheel {ticks}, peak {high:F3} m / {high*hz:F1} m/s from {a:F3} to {b:F3}");
            }
        }
    }
    public static void Main(string[] args){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        if(args.Length>0&&args[0]=="pressure"){
            Console.WriteLine(Pressure(new Camera(),ground));
            return;
        }
        if(args.Length>0&&args[0]=="poses"){
            foreach(string input in new[]{"RamblePressure4","RambleGreeting2","Ramble07","RambleCliff4"})Poses(input);
        }else{
            Wheel();
            Slopes();
            Moving(60,Wide,256);
            foreach(int rate in new[]{30,60,120})Moving(rate,rate==30?Portrait:rate==60?Tall:48f/9,32);
        }
        Console.WriteLine($"{inspections} near-plane and face checks, {rebinds} lens returns, {changes} viewport changes, max parked eye delta {maxEye:F7} m / yaw {maxTurn:F7} degrees.");
        if(inspections!=0)Console.WriteLine($"Closest face {shortest:F3} m, feet low {low:F4}, ears high {high:F4}.");
    }
}
