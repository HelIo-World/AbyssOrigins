using System;
using System.IO;
using UnityEngine;
using static Studio;
using static UnityEngine.Mathf;

public static partial class Plate {
    // The same call path as F, G and a direction press. No emulated keys.
    // Save every transition frame, thinning only the settled portions.
    public static void RambleGreeting(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        Begin();
        var nav=Opening.Check(false);
        var rig=Rig(nav);
        var g=new TrailGround();
        const int rate=60;
        const float dt=1f/rate;
        int[] interrupt={16,43,97,132,173,238,268,320};
        Vector3[] roots={TrailGround.Spawn,new Vector3(-13.5642147f,0,-3.4416215f),
            new Vector3(-13.549305f,0,-3.665814f),new Vector3(-12.785044f,0,-6.2981944f)};
        float[] bearing={180,-103,168,0};
        // Exact outdoor samples with an unobstructed inspection camera.
        // The top row is the ascent. The bottom row starts with movement.
        int[] stillAt={0,19,39,59,79,96,97,103,109,114,120,127};
        var stills=flag("RAMBLE_SHEETS","1")!="0"?new Wayfarer.PauseFrame[stillAt.Length]:null;
        int saved=0,total=0;
        float peak=0,pawStep=0;
        using var data=new MemoryStream();
        using var bin=new BinaryWriter(data);
        using var csv=new StreamWriter(Path.Combine(proof,"ramble.csv"));
        csv.WriteLine("frame,course,t,x,y,z,yaw,speed,left,right,liftL,liftR,ankleLx,ankleLy,ankleLz,ankleRx,ankleRy,ankleRz,ik,slip,sourceFrame,hz,active,blush");
        bin.Write(0);bin.Write(Wayfarer.Count);bin.Write(1f);
        for(int j=0;j<interrupt.Length;j++){
            bool braking=j==interrupt.Length-1;
            int key=braking?0:j%roots.Length;
            if(!g.CanStand(roots[key]))throw new InvalidDataException("Invalid greeting position "+key);
            nav.Explore(bearing[key]);
            var motor=nav.Traveler;
            motor.Reset(roots[key],bearing[key]);
            rig.ResetRoam();
            for(int i=0;i<24;i++)nav.Drive(Vector2.zero,false,Vector2.zero,0,dt);
            if(braking){
                // A held direction keeps priority. Release and press again
                // while still moving to queue the gesture through braking.
                for(int i=0;i<29;i++)nav.Drive(Vector2.up,true,Vector2.zero,0,dt);
                nav.BeginGesture();
                nav.Drive(Vector2.up,true,Vector2.zero,0,dt);
                if(nav.Greeting||motor.Velocity.magnitude<1.25f)
                    throw new InvalidDataException("Greeting interrupted held movement");
            }
            nav.BeginGesture();
            if(!nav.Greeting)throw new InvalidDataException("Gesture did not start");
            var pawL=rig.Local(15);var pawR=rig.Local(29);
            bool smiled=false;
            Vector3 left=Vector3.zero,right=Vector3.zero;
            bool heldL=false,heldR=false;
            int cancel=interrupt[j];
            for(int i=0;i<cancel+92;i++){
                var stick=i<cancel||i>=cancel+49?Vector2.zero:j%2==0?Vector2.up:Vector2.right;
                nav.Drive(stick,j%3==1,Vector2.zero,0,dt);
                pawStep=Max(pawStep,Max(Vector3.Distance(pawL,rig.Local(15)),Vector3.Distance(pawR,rig.Local(29))));
                pawL=rig.Local(15);pawR=rig.Local(29);
                smiled|=rig.blush>.5f;
                if(!heldL||!rig.LeftPlanted)left=rig.Absolute(11);
                if(!heldR||!rig.RightPlanted)right=rig.Absolute(25);
                heldL=rig.LeftPlanted;heldR=rig.RightPlanted;
                float drift=Max(Vector3.Distance(left,rig.Absolute(11)),Vector3.Distance(right,rig.Absolute(25)));
                peak=Max(peak,drift);
                total++;
                if(!nav.Greeting&&rig.blush!=0)throw new InvalidDataException("Unexpected blush on release");
                if(stills!=null&&j==2){
                    int id=Array.IndexOf(stillAt,i);
                    if(id>=0)stills[id]=rig.TakeFrame();
                }
                if((i<cancel-2||i>cancel+46)&&i%9!=0)continue;
                PawFrame(rig,bin);
                var l=rig.Local(11);var r=rig.Local(25);var p=motor.Position;
                csv.WriteLine(FormattableString.Invariant($"{saved},{j+3},{(i+1)*dt:R},{p.x:R},{p.y:R},{p.z:R},{rig.transform.eulerAngles.y:R},{motor.Velocity.magnitude:R},{(heldL?1:0)},{(heldR?1:0)},{rig.footL.lift:R},{rig.footR.lift:R},{l.x:R},{l.y:R},{l.z:R},{r.x:R},{r.y:R},{r.z:R},{rig.highestMiss:R},{drift:R},{i},{rate},{(nav.Greeting?1:0)},{rig.blush:R}"));
                saved++;
            }
            if(braking&&!smiled)throw new InvalidDataException("No greeting after braking");
            if(nav.Greeting||!heldL||!heldR)throw new InvalidDataException("Incomplete greeting or unsettled stance "+j);
        }
        data.Position=0;bin.Write(saved);bin.Flush();
        File.WriteAllBytes(Path.Combine(proof,"ramble-poses.bin"),data.ToArray());
        Debug.Log("ORIGIN ramble greeting "+total+" frames / "+saved+" mesh poses, drift "+peak+", max local paw step "+pawStep);
        if(pawStep>.115f)throw new InvalidDataException("Discontinuous paw on release");
        if(peak>.00025f)throw new InvalidDataException("Greeting changed the stance");
        if(stills!=null){
            var study=Opening.Check(true);
            var subject=Rig(study);
            var c=study.GetComponent<Camera>();
            var focus=study.GetComponent<Focus>();
            Print(c,"ramble-greeting",314,478,6,2,n=>{
                subject.ShowFrame(stills[n]);
                var p=subject.transform.position;
                Aim(c,-26,0,p.y+.59f,1.407f,0,p.x,p.z);
                focus.Apply();
            });
            Opening.Check(false);
        }
    }
}
