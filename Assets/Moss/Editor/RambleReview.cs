using System;
using System.IO;
using System.Linq;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;

// Batch-only capture from the actual scene instances. Uses the same matrix
// stream as ArmCheck, plus world transforms for mesh-to-triangle contacts.
public static partial class Plate {
    public static void Ramble(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch cameras only");
        Begin();
        var dawn=Opening.Check(false);
        // Loading a scene invalidates native TextAsset data views in the editor.
        var ground=new TrailGround();
        var first=RambleRun(Rig(dawn),ground,true);
        if(flag("RAMBLE_SHEETS","1")!="0")RambleBank(dawn,ground);
        var study=Opening.Check(true);
        ground=new TrailGround();
        var second=RambleRun(Rig(study),ground,false);
        if(!first.SequenceEqual(second))throw new InvalidDataException("Ramble Dawn/Study pose mismatch");
        Debug.Log("ORIGIN ramble matching Dawn + Study "+first.Length+" bytes");
        if(flag("RAMBLE_SHEETS","1")!="0")RambleSheets(study,ground);
        Opening.Check(false);
    }

    // First course crosses the 23 degree bank at walking speed, accelerates,
    // brakes, reverses, turns and settles. Second course runs the same bank
    // and turns without waiting for the run to finish. Third is a level floor.
    const int RambleRate=60, RambleFrames=541;
    static void RambleTick(Wayfarer rig,TrailMotor motor,TrailGround ground,int course,int i){
        const float dt=1f/RambleRate;
        if(i==0){
            motor.Reset(TrailGround.Spawn,180);
            rig.ResetRoam();
        }
        float yaw=motor.Yaw;
        Vector2 move=Vector2.zero;
        bool run=false;
        if(course==1){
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
        if(i>0)motor.Step(move,run,dt);
        var at=motor.Position;
        if(course==2)at.y=0;
        rig.transform.SetPositionAndRotation(at,Quaternion.Euler(0,motor.Yaw+180,0));
        rig.Roam(i==0?0:dt,motor.Velocity,DeltaAngle(yaw,motor.Yaw)/dt,course==2?null:ground);
    }

    static byte[] RambleRun(Wayfarer rig,TrailGround ground,bool save){
        var motor=new TrailMotor(ground);
        using var data=new MemoryStream();
        using var dst=new BinaryWriter(data);
        using var csv=save?new StreamWriter(Path.Combine(proof,"ramble.csv")):null;
        csv?.WriteLine("frame,course,t,x,y,z,yaw,speed,left,right,liftL,liftR,ankleLx,ankleLy,ankleLz,ankleRx,ankleRy,ankleRz,ik,slip");
        dst.Write(RambleFrames*3);dst.Write(Wayfarer.Count);dst.Write((float)RambleRate);
        float slip=0,miss=0,narrow=1,drop=0,travel=0;
        var previousL=Vector3.zero;
        var previousR=Vector3.zero;
        int steps=0,flight=0,walkFlight=0;
        var pins=new Vector3[4];var planted=new bool[2];
        for(int j=0;j<3;j++)for(int i=0;i<RambleFrames;i++){
            RambleTick(rig,motor,ground,j,i);
            PawFrame(rig,dst);
            if(rig.blush!=0)throw new InvalidDataException("Unrequested blush");
            float drift=0;
            for(int s=0;s<2;s++){
                int bone=(s==0?Wayfarer.Minus:Wayfarer.Plus)+2;
                bool loaded=s==0?rig.LeftPlanted:rig.RightPlanted;
                Vector3 ankle=rig.Absolute(bone);
                Vector3 pad=rig.transform.TransformPoint(rig.At(bone,rig.bind[bone]+new Vector3(0,-.06f,-.081f)));
                if(i>0&&planted[s]&&loaded){
                    drift=Max(drift,Max(Vector3.Distance(ankle,pins[s*2]),Vector3.Distance(pad,pins[s*2+1])));
                }else{
                    if(i>0&&loaded)steps++;
                    pins[s*2]=ankle;pins[s*2+1]=pad;
                }
                planted[s]=loaded;
            }
            if(!planted[0]&&!planted[1]){
                flight++;
                if(j==2&&i>=32&&i<=108)walkFlight++;
            }
            var l=rig.Local(Wayfarer.Minus+2);var r=rig.Local(Wayfarer.Plus+2);
            if(i>0)travel=Max(travel,Max(Vector3.Distance(l,previousL),Vector3.Distance(r,previousR)));
            previousL=l;previousR=r;
            var p=rig.transform.position;
            slip=Max(slip,drift);
            miss=Max(miss,rig.highestMiss);
            narrow=Min(narrow,Vector3.Distance(l,r));
            drop=Max(drop,rig.bind[0].y-rig.Local(0).y);
            if(csv!=null)csv.WriteLine(FormattableString.Invariant($"{j*RambleFrames+i},{j},{(float)i/RambleRate:F6},{p.x:R},{p.y:R},{p.z:R},{rig.transform.eulerAngles.y:R},{motor.Velocity.magnitude:R},{(planted[0]?1:0)},{(planted[1]?1:0)},{rig.footL.lift:R},{rig.footR.lift:R},{l.x:R},{l.y:R},{l.z:R},{r.x:R},{r.y:R},{r.z:R},{rig.highestMiss:R},{drift:R}"));
            if(i==RambleFrames-1 && (!planted[0]||!planted[1]))
                throw new InvalidDataException("Foot not settled at end of course "+j);
        }
        dst.Flush();
        var bytes=data.ToArray();
        if(save)File.WriteAllBytes(Path.Combine(proof,"ramble-poses.bin"),bytes);
        Debug.Log("ORIGIN ramble steps "+steps+", flight "+flight+", level walk flight "+walkFlight+
            ", max IK miss "+miss+", support drift "+slip+", narrowest "+narrow+", deepest "+drop+", max local foot step "+travel);
        if(miss>.00025f||slip>.00025f||steps<45||flight==0||walkFlight!=0||narrow<.103f||travel>.07f)
            throw new InvalidDataException("Ramble contact regression, see ramble.csv");
        return bytes;
    }

    static void RambleBank(GalleryWalk nav,TrailGround ground){
        var rig=Rig(nav);
        var c=nav.GetComponent<Camera>();
        var focus=nav.GetComponent<Focus>();
        var motor=new TrailMotor(ground);
        int[] frames={51,72,90,112,137,169};
        void Photo(string plate){
            int frame=-1;
            Print(c,plate,592,392,3,2,n=>{
                for(;frame<frames[n];)RambleTick(rig,motor,ground,0,++frame);
                Vector3 p=rig.transform.position;
                Aim(c,64,10,p.y+.261f,.746f,1.06f,p.x,p.z);
                focus.Apply();
            });
        }
        Photo("ramble-bank");
        var plants=Planting.active;
        if(plants==null)return;
        bool grasses=plants.grasses,blossoms=plants.blossoms;
        try{
            plants.grasses=plants.blossoms=false;
            Photo("ramble-bank-no-plants");
        }finally{
            plants.grasses=grasses;
            plants.blossoms=blossoms;
        }
    }

    // Optional two-plate comparison. Alternate only the near-ground plants
    // in this diagnostic, restoring them even if the camera throws.
    public static void RambleSurface(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch cameras only");
        Begin();
        var nav=Opening.Check(false);
        RambleBank(nav,new TrailGround());
    }

    static void RambleSheets(GalleryWalk nav,TrailGround ground){
        var rig=Rig(nav);
        var c=nav.GetComponent<Camera>();
        var focus=nav.GetComponent<Focus>();
        var motor=new TrailMotor(ground);
        int[] frames={38,45,51,57,130,137,144,151,217,265,284,300};
        foreach(bool close in new[]{false,true}){
            int frame=-1;
            Print(c,close?"ramble-feet":"ramble-body",close?440:344,close?324:512,4,3,n=>{
                for(;frame<frames[n];)RambleTick(rig,motor,ground,0,++frame);
                Vector3 p=rig.transform.position;
                float yaw=-rig.transform.eulerAngles.y;
                float angle=close?-62f:new[]{0,-39,-90,145}[n%4];
                Aim(c,yaw+angle,close?5:0,p.y+(close?.191f:.59f),close?.522f:1.407f,0,p.x,p.z);
                focus.Apply();
            });
        }
        // Constant side camera on a level floor. One complete stride per row.
        int[] samples={37,42,46,51,55,60,138,142,146,150,154,158};
        int cursor=-1;
        Print(c,"ramble-sequence",314,478,6,2,n=>{
            for(;cursor<samples[n];)RambleTick(rig,motor,ground,2,++cursor);
            Vector3 p=rig.transform.position;
            Aim(c,-82,0,p.y+.595f,1.369f,0,p.x,p.z);
            focus.Apply();
        });
    }
}
