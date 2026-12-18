// Offline camera adapter. The actual OrbitRig owns the trajectory and FOV.
// UnityEngine's vectors and Mathf still come from the installed CoreModule.
using System;
using System.IO;
using System.Globalization;
using UnityEngine;

public struct Quaternion {
    public float down,yaw;
    public static Quaternion Euler(float x,float y,float z){
        if(z!=0)throw new InvalidDataException("Unexpected roll");
        return new Quaternion{down=x,yaw=y};
    }
}
public sealed class Camera {
    public float aspect,fieldOfView,nearClipPlane=.04f;
    public bool orthographic;
    public Camera transform=>this;
    public Vector3 eye;
    public Quaternion aim;
    public void SetPositionAndRotation(Vector3 p,Quaternion q){eye=p;aim=q;}
}

public static class OrbitPose {
    // Recorded course 2 is the flat-floor studio control. Courses above 2
    // are independent stress samples, so never interpolate between them.
    public static void Main(string[] args){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        var ground=new TrailGround();
        var lens=new Camera();
        var rig=new OrbitRig(lens,ground);
        string path="Proof/"+args[0]+"/ramble";
        string[] rows=File.ReadAllLines(path+".csv");
        using var pose=new BinaryReader(File.OpenRead(path+"-poses.bin"));
        int count=pose.ReadInt32(),bones=pose.ReadInt32();
        float rate=pose.ReadSingle();
        if(count+1!=rows.Length||bones!=41||!(rate>0))throw new InvalidDataException("Invalid ramble capture");
        using var log=new StreamWriter("Proof/OrbitSurvey/"+args[0]+"-lens.csv");
        log.WriteLine("frame,preset,x,y,z,yaw,down,fov,aspect,face_m");
        var shots=new[]{
            // offset yaw, manual elevation, sweep deg/s, scroll, aspect
            (0f,12f,0f,0f,16f/9),
            (50f,-13f,90f,12f,16f/9),
            (0f,52f,-108f,12f,32f/9),
            (140f,-7f,-100f,12f,9f/16),
            (235f,19f,82f,-12f,16f/9)
        };
        for(int j=0;j<shots.Length;j++){
            (float offset,float down,float spin,float zoom,float aspect)=shots[j];
            lens.aspect=aspect;
            int last=-1;
            Vector3 prev=default;
            for(int i=0;i<count;i++){
                var cols=rows[i+1].Split(',');
                int route=int.Parse(cols[1]);
                if(route==2)continue;
                var feet=new Vector3(float.Parse(cols[3]),float.Parse(cols[4]),float.Parse(cols[5]));
                float facing=float.Parse(cols[6])-180;
                if(int.Parse(cols[0])!=i||!ground.CanStand(feet)||Mathf.Abs(ground.Height(feet.x,feet.z)-feet.y)>.0001f)
                    throw new InvalidDataException("Capture and terrain differ at "+i);
                if(last!=route||route>2){
                    rig.Reset(feet,facing+offset);
                    rig.Step(feet,default,facing,new Vector2(0,down-12),zoom,.2f);
                    for(int settle=0;settle<12;settle++)rig.Step(feet,default,facing,default,0,.1f);
                }else{
                    rig.Step(feet,(feet-prev)*rate,facing,new Vector2(spin/rate,0),0,1/rate);
                }
                prev=feet;last=route;
                Vector3 e=lens.eye,d=feet+.785f*Vector3.up-e;
                if(!(lens.fieldOfView>44.9f&&lens.fieldOfView<105f))throw new InvalidDataException("Invalid FOV "+j+" / "+i);
                if(lens.orthographic||ground.CameraDistance(e,d.normalized,d.magnitude,.04f)<d.magnitude-.001f)
                    throw new InvalidDataException("Blocked face "+j+" / "+i);
                log.WriteLine($"{i},{j},{e.x:R},{e.y:R},{e.z:R},{lens.aim.yaw:R},{lens.aim.down:R},{lens.fieldOfView:R},{lens.aspect:R},{d.magnitude:R}");
            }
        }
    }
}
