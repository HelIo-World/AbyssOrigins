using System;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using static Studio;

// Batch-only stills and contact data for the shared Dawn / Study traveler.
// Plates are read left to right, then top to bottom. No prefab or scene writes.
public static partial class Plate {
    static readonly float[] pawAngles={0,-37,-90,90,142,180};
    const float PawPeak=2.1f, PawClock=7.55f;

    public static void Paws()=>PawSession(false);
    public static void PawQuick()=>PawSession(true);

    static void PawSession(bool quick){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline cameras only");
        Begin();
        byte[] garden=null;
        if(!quick){
            var dawn=Opening.Check(false);
            garden=PawRecord(Rig(dawn),null);
            PawSheets(dawn,false);
        }
        var study=Opening.Check(true);
        PawRecord(Rig(study),garden,true);
        PawSheets(study,quick);
        if(!quick)Opening.Check(false);
        Debug.Log("ORIGIN paws "+(quick?"quick Study":"Dawn / Study")+" complete "+proof);
    }

    // The external file uses the exact Record / ContactSweep layout. Blush is
    // compared separately so it never shifts the next sample's first matrix.
    static void PawFrame(Wayfarer rig,BinaryWriter dst){
        if(!rig.performing||!float.IsFinite(rig.blush))throw new InvalidDataException("Missing paw pose");
        for(int j=0;j<Wayfarer.Count;j++){
            var m=rig.Joint(j);
            var p=rig.transform.InverseTransformPoint(rig.joints[j].position);
            if(Vector3.Distance(p,rig.Local(j))>.00001f)throw new InvalidDataException("Paw hierarchy drift "+j);
            for(int row=0;row<3;row++)for(int col=0;col<4;col++){
                float v=m[row,col];
                if(!float.IsFinite(v))throw new InvalidDataException("Non-finite paw joint "+j);
                dst.Write(v);
            }
        }
        for(int k=0;k<4;k++){
            float v=rig.expression[k];
            if(!float.IsFinite(v))throw new InvalidDataException("Non-finite expression");
            dst.Write(v);
        }
    }
    static byte[] PawRecord(Wayfarer rig,byte[] garden,bool save=false){
        const int count=421;
        const float rate=100f;
        if(Mathf.Abs(Wayfarer.GestureDuration-(count-1)/rate)>.00001f)
            throw new InvalidDataException("Expected a 4.2 s gesture");
        using var pose=new MemoryStream();
        using var dst=new BinaryWriter(pose);
        using var verification=new MemoryStream();
        using var check=new BinaryWriter(verification);
        var csv=new StringBuilder("s,left_track_m,right_track_m,left_lift_m,right_lift_m,left_x_m,right_x_m,miss_m\n");
        var root=rig.transform.position;
        rig.Idle(0f);
        if(rig.blush!=0f)throw new InvalidDataException("Unexpected idle blush");
        PawFrame(rig,check);
        check.Write(rig.blush);
        dst.Write(count);dst.Write(Wayfarer.Count);dst.Write(rate);
        // G stays at the saved origin, half way along the walking test strip.
        float station=Wayfarer.Length*.5f;
        for(int i=0;i<count;i++){
            float t=i/rate;
            rig.Gesture(t);
            if(rig.transform.position!=root)throw new InvalidDataException("Gesture moved the scene root at "+i);
            PawFrame(rig,dst);
            check.Write(rig.blush);
            var left=rig.Local(Wayfarer.Minus+2);
            var right=rig.Local(Wayfarer.Plus+2);
            csv.AppendLine(FormattableString.Invariant($"{t:F3},{station-left.z:F6},{station-right.z:F6},{rig.footL.lift:F6},{rig.footR.lift:F6},{left.x:F6},{right.x:F6},{rig.highestMiss:F8}"));
            if(i==210)Debug.Log("ORIGIN G 2.10 s blush "+rig.blush+" expression "+rig.expression);
        }
        dst.Flush();
        if(pose.Length!=12L+count*(Wayfarer.Count*12+4)*sizeof(float))
            throw new InvalidDataException("Invalid gesture stride");
        var data=pose.ToArray();
        check.Write(data);check.Flush();
        var result=verification.ToArray();
        if(garden!=null){
            if(!garden.SequenceEqual(result))throw new InvalidDataException("Dawn / Study differ in idle or gesture");
            Debug.Log("ORIGIN matching idle + 421 gesture samples, joints + expression + blush");
        }
        if(save){
            File.WriteAllBytes(Path.Combine(proof,"gesture-poses.bin"),data);
            File.WriteAllText(Path.Combine(proof,"gesture-contacts.csv"),csv.ToString(),new UTF8Encoding(false));
            Debug.Log("ORIGIN G poses "+count+" x 100 Hz / "+data.Length+" bytes");
        }
        return result;
    }

    static void PawPose(Wayfarer rig,bool peak){
        if(peak)rig.Gesture(PawPeak);else rig.Idle(0f);
    }
    static void PawSheets(GalleryWalk g,bool quick){
        var rig=Rig(g);
        var cam=g.GetComponent<Camera>();
        var f=g.GetComponent<Focus>();
        var at=rig.transform.position;
        float yaw=Vector3.SignedAngle(Vector3.back,rig.transform.rotation*Vector3.back,Vector3.down);
        bool material=f.material,held=g.held;
        float thickness=f.thickness,clock=f.time;
        string prefix=quick?"quick-":"";
        g.FreezeMotion(true);
        f.time=PawClock;
        try{
            foreach(bool peak in new[]{false,true}){
                string pose=prefix+(peak?"gesture-":"idle-");
                void Full(int i){
                    PawPose(rig,peak);
                    // The standing origin differs from M at 1.92 s. Keep both
                    // lateral cameras at the same radius, inside the bank rocks.
                    Aim(cam,yaw+pawAngles[i],g.studio?0f:9f,at.y+.605f,1.392f,g.studio?0f:1.78f,at.x,at.z);
                    f.Apply();
                }
                int w=quick?264:528,h=quick?400:800;
                f.material=material;f.thickness=thickness;
                Print(cam,pose+(g.studio?"studio":"garden"),w,h,3,2,Full);
                if(g.studio){
                    f.material=false;f.thickness=0;
                    Print(cam,pose+"clay",w,h,3,2,Full);
                }
            }
            if(!g.studio||quick)return;
            f.material=material;f.thickness=thickness;
            var crop=PawCrop(rig);
            float[] angles={-37f,0f,-90f};
            Print(cam,"elbow-paws",648,540,3,2,i=>{
                PawPose(rig,i>=3);
                Aim(cam,yaw+angles[i%3],0f,at.y+crop.center,crop.extent,0f,at.x,at.z);
                f.Apply();
            });
            // 0.00, 0.30, ..., 4.20 s. Center cell is the 2.10 s hold.
            Print(cam,"gesture-sequence",376,520,5,3,i=>{
                rig.Gesture(i*30/100f);
                Aim(cam,yaw-28f,0,at.y+.605f,1.392f,0,at.x,at.z);
                f.Apply();
            });
            // Columns: idle / G. Rows: front / three-quarter. Fixed light and clock.
            Print(cam,"gesture-face",642,462,2,2,i=>{
                PawPose(rig,i%2==1);
                Aim(cam,yaw+(i<2?0f:-37f),0,at.y+.766f,.332f,0,at.x,at.z);
                f.Apply();
            });
        }finally{
            f.material=material;f.thickness=thickness;f.time=clock;
            rig.Idle(0f);g.Choose(0);g.FreezeMotion(held);f.Apply();
        }
    }

    // Imported meshes discard CPU data. Use their source streams and the same
    // four skin influences as Pose.hlsl. Arm vertices have no lid/lip targets.
    // Take a common envelope so changing pose cannot silently change the scale.
    static (float center,float extent) PawCrop(Wayfarer rig){
        var mesh=File.ReadAllBytes(baseDir+"Models/Traveler.meshbin");
        var skin=File.ReadAllBytes(baseDir+"Models/TravelerBinding.bytes");
        int count=BitConverter.ToInt32(mesh,4);
        if(count!=rig.GetComponent<TravelerDetail>().close.vertexCount||BitConverter.ToInt32(mesh,12)!=40||
           skin.Length!=44+count*16||BitConverter.ToInt32(skin,4)!=count)
            throw new InvalidDataException("Paw framing source differs from the imported traveler");
        float low=float.PositiveInfinity,high=float.NegativeInfinity,radius=0;
        bool Arm(int j)=>j>=Wayfarer.Minus+3&&j<=Wayfarer.Minus+6||j>=Wayfarer.Plus+3&&j<=Wayfarer.Plus+6;
        foreach(bool peak in new[]{false,true}){
            PawPose(rig,peak);
            for(int i=0;i<count;i++){
                int b=44+16*i;
                bool arm=false;
                for(int j=0;j<4;j++)if(skin[b+4+j]!=0&&Arm(skin[b+j]))arm=true;
                if(!arm)continue;
                int o=16+40*i;
                var p=new Vector3(BitConverter.ToSingle(mesh,o),BitConverter.ToSingle(mesh,o+4),BitConverter.ToSingle(mesh,o+8));
                var v=Vector3.zero;
                for(int j=0;j<4;j++)if(skin[b+4+j]!=0)
                    v+=rig.Joint(skin[b+j]).MultiplyPoint3x4(p)*(skin[b+4+j]/255f);
                low=Mathf.Min(low,v.y);high=Mathf.Max(high,v.y);
                radius=Mathf.Max(radius,Mathf.Sqrt(v.x*v.x+v.z*v.z));
            }
        }
        if(!float.IsFinite(low+high+radius)||low>=high)throw new InvalidDataException("Invalid arm envelope");
        float extent=Mathf.Max(high-low+.108f,(2*radius+.092f)/(648f/540f));
        Debug.Log("ORIGIN elbow / claws y "+low+" to "+high+" radius "+radius+" extent "+extent);
        return ((low+high)*.5f,extent);
    }
}
