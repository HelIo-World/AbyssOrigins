using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;

public static partial class Plate {
    // Independent of the stills. Deterministic starts across the entire
    // walkable bank, including changes of mind during turns and stops.
    // The matrix stream is sparse. The CSV identifies each source sample.
    public static void RamblePressure()=>RambleRoutes(false);
    public static void RambleCliff()=>RambleRoutes(true);

    static void RambleRoutes(bool cliff){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        Begin();
        var rig=Rig(Opening.Check(false));
        var ground=new TrailGround();
        var motor=new TrailMotor(ground);
        var random=new System.Random(cliff?72759:1027);
        float Bearing()=>-180+360*(float)random.NextDouble();
        int[] rates={30,60,72,120,144};
        int trips=cliff?20:90,frames=cliff?840:320;
        int saved=0;
        float drop=0,drift=0,narrow=1,miss=0;
        using var data=new MemoryStream();
        using var output=new BinaryWriter(data);
        using var csv=new StreamWriter(Path.Combine(proof,"ramble.csv"));
        csv.WriteLine("frame,course,t,x,y,z,yaw,speed,left,right,liftL,liftR,ankleLx,ankleLy,ankleLz,ankleRx,ankleRy,ankleRz,ik,slip,sourceFrame,hz");
        // Reserve course IDs 0..2 for Ramble's fixed clips. No uniform time
        // base can represent this sparse stream; CSV t and hz are authoritative.
        output.Write(0);output.Write(Wayfarer.Count);output.Write(1f);
        for(int trip=0;trip<trips;trip++){
            Vector3 point;
            int attempts=0;
            do{
                if(++attempts>5000)throw new InvalidDataException("No valid walking origin");
                point=new Vector3(-13.9f+16.2f*(float)random.NextDouble(),0,-8.5f+14.6f*(float)random.NextDouble());
            }while(!ground.CanStand(point));
            int hz=cliff?60:rates[trip%rates.Length];
            float dt=1f/hz;
            float yaw=0;
            if(cliff){
                // Pick steep traversable sites facing uphill, across the bank
                // or downhill. Exercise the whole idle loop, then repeated taps.
                float best=0;
                for(int k=0;k<1600;k++){
                    var x=new Vector3(-13.9f+16.2f*(float)random.NextDouble(),0,-8.5f+14.6f*(float)random.NextDouble());
                    if(!ground.CanStand(x))continue;
                    float dx=ground.Height(x.x+.1f,x.z)-ground.Height(x.x-.1f,x.z);
                    float dz=ground.Height(x.x,x.z+.1f)-ground.Height(x.x,x.z-.1f);
                    float slope=dx*dx+dz*dz;
                    if(slope>best){best=slope;point=x;yaw=Atan2(dx,dz)*Rad2Deg+90*(trip%4);}
                }
            }else yaw=Bearing();
            motor.Reset(!cliff&&trip<10?TrailGround.Spawn:point,yaw);
            rig.ResetRoam();
            bool run=trip%3!=2;
            var pinL=Vector3.zero;
            var pinR=Vector3.zero;
            bool heldL=false,heldR=false;
            for(int i=0;i<frames;i++){
                float previous=motor.Yaw;
                bool resting;
                if(cliff){
                    if(i%21==7)yaw+=Bearing();
                    if(i%17==9)run=!run;
                    resting=trip<12||i<60||i%21>=7||i>620;
                }else{
                    if(i%74==32)yaw+=Bearing();
                    if(i%127==30)run=!run;
                    resting=i%153<13||i>=frames-120;
                }
                var move=resting?Vector2.zero:new Vector2(Sin(yaw*Deg2Rad),Cos(yaw*Deg2Rad));
                motor.Step(move,run,dt);
                Vector3 at=motor.Position;
                rig.transform.SetPositionAndRotation(at,Quaternion.Euler(0,motor.Yaw+180,0));
                rig.Roam(dt,motor.Velocity,DeltaAngle(previous,motor.Yaw)/dt,ground);
                var l=rig.Local(11);var r=rig.Local(25);
                float hip=rig.bind[0].y-rig.Local(0).y;
                float roll=Abs(Asin(rig.Joint(0)[1,0])*Rad2Deg);
                float compression=Max(l.y-rig.Local(9).y,r.y-rig.Local(23).y)+.281f;
                float spread=Max(Abs(l.z),Abs(r.z));
                if(!heldL||!rig.LeftPlanted)pinL=rig.Absolute(11);
                if(!heldR||!rig.RightPlanted)pinR=rig.Absolute(25);
                heldL=rig.LeftPlanted;heldR=rig.RightPlanted;
                float slip=Max(Vector3.Distance(pinL,rig.Absolute(11)),Vector3.Distance(pinR,rig.Absolute(25)));
                float width=Vector3.Distance(l,r);
                drop=Max(drop,hip);drift=Max(drift,slip);
                narrow=Min(narrow,width);miss=Max(miss,rig.highestMiss);
                if(!float.IsFinite(hip+roll+compression+slip+width+rig.highestMiss)||rig.blush!=0)
                    throw new InvalidDataException("Invalid pose at "+trip+"/"+i);
                if(i==frames-1&&(!heldL||!heldR))throw new InvalidDataException("Unsettled feet on route "+trip);
                bool extremum=hip>.04f||compression>.065f||spread>.139f||width<.145f||roll>9.85f&&i%4==0;
                bool sample=cliff
                    ?i%23==0||i==1||((i%11==2||i%11==3)&&trip>=12&&i<650)
                    :i%73==0||(i<frames-80&&extremum);
                if(!sample)continue;
                PawFrame(rig,output);
                csv.WriteLine(FormattableString.Invariant($"{saved},{trip+3},{(i+1)*dt:R},{at.x:R},{at.y:R},{at.z:R},{rig.transform.eulerAngles.y:R},{motor.Velocity.magnitude:R},{(heldL?1:0)},{(heldR?1:0)},{rig.footL.lift:R},{rig.footR.lift:R},{l.x:R},{l.y:R},{l.z:R},{r.x:R},{r.y:R},{r.z:R},{rig.highestMiss:R},{slip:R},{i},{hz}"));
                saved++;
            }
        }
        data.Position=0;output.Write(saved);output.Flush();
        File.WriteAllBytes(Path.Combine(proof,"ramble-poses.bin"),data.ToArray());
        Debug.Log("ORIGIN ramble "+(cliff?"cliff ":"stress ")+trips*frames+" frames / "+trips+" routes / "+saved+
            " mesh samples, max IK miss "+miss+", drift "+drift+", narrowest "+narrow+", deepest "+drop);
        if(miss>.00025f||drift>.00025f||narrow<.11f||drop>.08f)
            throw new InvalidDataException("Ramble pressure test, see ramble.csv");
    }
}
