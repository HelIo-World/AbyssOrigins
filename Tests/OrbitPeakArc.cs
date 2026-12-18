using System;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// Sample the same bank, from nearby angular offsets, with the same yaw rate.
public static partial class OrbitResize {
    static (float peak,float deg,float jerk,float fov,float closest) TurnAt(int hz,int phase){
        float x=-9.473385f,z=-4.70452261f;
        var feet=new Vector3(x,ground.Height(x,z),z);
        var cam=new Camera{aspect=16f/9};
        var rig=new OrbitRig(cam,ground);
        float yaw=291.408783f+90f/hz*(phase/12f);
        rig.Reset(feet,yaw);
        rig.Step(feet,default,yaw,new Vector2(0,38),0,.2f);
        for(int i=0;i<20;i++)rig.Step(feet,default,yaw,default,0,.067f);
        float peak=0,deg=0,jerk=0,fov=0,closest=99;
        Vector3 velocity=default;
        for(int j=0;j<3*hz;j++){
            var p=cam.eye;var old=cam.aim.down;var angle=cam.fieldOfView;
            rig.Step(feet,default,yaw,new Vector2(90f/hz,0),0,1f/hz);
            Inspect(cam,feet);
            var now=cam.eye-p;
            peak=Max(peak,now.magnitude);
            deg=Max(deg,Abs(old-cam.aim.down));
            fov=Max(fov,Abs(angle-cam.fieldOfView));
            closest=Min(closest,Vector3.Distance(cam.eye,feet+.785f*Vector3.up));
            if(j>0)jerk=Max(jerk,Vector3.Distance(velocity,now));
            velocity=now;
        }
        return (peak,deg,jerk,fov,closest);
    }
    public static void Arc(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var writer=new StreamWriter(Out+"arc.csv");
        writer.WriteLine("hz,phase,peak_m,tilt,d2_m,fov,closest_m");
        foreach(int hz in new[]{24,30,48,50,60,72,90,120,144,165,240}){
            for(int i=0;i<12;i++){
                var r=TurnAt(hz,i);
                writer.WriteLine($"{hz},{i},{r.peak:R},{r.deg:R},{r.jerk:R},{r.fov:R},{r.closest:R}");
            }
        }
        Console.WriteLine($"Bank sweep {inspections} near-plane and face checks, closest face {shortest:F3} m, feet low {low:F4}, ears high {high:F4}.");
    }
}
