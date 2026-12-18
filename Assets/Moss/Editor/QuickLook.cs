using System;
using System.Globalization;
using System.Linq;
using UnityEngine;
using static Studio;

// Local visual iteration only. Use the actual room and rig without rebuilding
// scenes or serializing any changes. Columns are angles, rows are seconds.
public static partial class Plate {
    public static void QuickLook(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var part=flag("PART","Face");
        var motion=flag("MOTION","Idle");
        bool garden=flag("GARDEN","0")=="1";
        float[] Values(string key,string fallback,int max,float lo,float hi){
            var values=flag(key,fallback).Split(',').Select(v=>float.Parse(v,CultureInfo.InvariantCulture)).ToArray();
            if(values.Length>max||values.Any(v=>!float.IsFinite(v)||v<lo||v>hi))
                throw new ArgumentException(key);
            return values;
        }
        float limit=motion switch{
            "Idle"=>3600f, "G"=>Wayfarer.GestureDuration, "M"=>Wayfarer.Duration,
            _=>throw new ArgumentException(motion)
        };
        var times=Values("AT","0",6,0,limit);
        var angles=Values("ANGLES","0,-37",6,-360,360);
        var (center,extent,w,h)=part switch{
            "Face"=>(.766f,.412f,600,444),
            "Arms"=>(.467f,.706f,600,522),
            "Body"=>(.605f,1.392f,456,672),
            _=>throw new ArgumentException(part)
        };
        Begin();
        var room=Opening.Check(!garden);
        var cam=room.GetComponent<Camera>();
        var focus=cam.GetComponent<Focus>();
        var rig=Rig(room);
        float clock=focus.time;
        float yaw=Vector3.SignedAngle(Vector3.back,rig.transform.rotation*Vector3.back,Vector3.down);
        if(motion=="M")room.BeginAction();
        if(motion=="G")room.BeginGesture();
        Print(cam,"quick",w,h,angles.Length,times.Length,i=>{
            float t=times[i/angles.Length];
            if(motion=="Idle"){rig.Idle(t);focus.time=clock+t;}
            else room.Seek(t);
            var at=rig.transform.position;
            Aim(cam,yaw+angles[i%angles.Length],garden?7:0,at.y+center,extent,garden?1.86f:0,at.x,at.z);
            focus.Apply();
        });
        Debug.Log($"ORIGIN quick {part} {motion} {angles.Length*times.Length} views, garden={garden}");
    }
}
