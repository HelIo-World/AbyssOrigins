using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;
using static System.FormattableString;

// Compact visual and kinematic review, without rebuilding the scene or models.
public static class CreekTest {
    static void Check(bool ok,string issue){if(!ok)throw new InvalidDataException(issue);}
    public static void Walk(){
        if(!Application.isBatchMode)throw new Exception("Batch only");
        Begin();
        var room=Opening.Check(false);
        var camera=room.GetComponent<Camera>();
        var f=room.GetComponent<Focus>();
        var actor=f.subject.GetComponent<Wayfarer>();
        var origin=f.subject.position;
        var rotation=f.subject.rotation;
        var land=new TrailGround();
        var backdrop=OrbitBackdrop.Attach(camera);
        int n=0;
        var x0=origin;
        float way=0,peak=0,margin=1,nearest=100;
        int moving=0,greet=0;
        using var path=new StreamWriter(Path.Combine(proof,"walk.csv"));
        path.WriteLine("frame,x,y,z,yaw,velocity,boom,gap,eyeX,eyeY,eyeZ,FOV,heel,ear,blush");
        FootpathTake.Begin(room);
        void UpTo(int stop){
            while(n<stop){
                FootpathTake.Advance(room,n);
                var m=room.Traveler;
                var p=m.Position;
                var eye=camera.transform.position;
                var span=(p-x0).magnitude;
                way+=span;x0=p;
                float gap=land.Clearance(p.x,p.z);
                nearest=Min(nearest,gap);
                float height=camera.WorldToViewportPoint(p+Vector3.up*1.21f).y;
                float heel=camera.WorldToViewportPoint(p).y;
                margin=Min(margin,Min(1-height,heel));
                peak=Max(peak,m.Velocity.magnitude);
                if(m.Velocity.sqrMagnitude>.0004f)moving++;
                if(actor.blush>.01f)greet++;
                Check(room.Exploring&&room.held==false&&p==actor.transform.position&&gap>=0&&span<.032f,"movement "+n);
                Check(actor.highestMiss<.001f&&actor.performing&&actor.blush>=0&&(!room.Greeting?actor.blush==0:true),"pose "+n);
                Check(camera.fieldOfView>30&&camera.fieldOfView<108&&heel>.02f&&height<.98f,"composition "+n);
                var line=eye-actor.Absolute(Wayfarer.Head);
                float arm=line.magnitude;
                Check(land.CameraDistance(eye,-line.normalized,arm,.02f)>arm-.01f,"occlusion "+n);
                path.WriteLine(Invariant($"{n},{p.x:F4},{p.y:F4},{p.z:F4},{m.Yaw:F3},{m.Velocity.magnitude:F3},{arm:F3},{gap:F3},{eye.x:F3},{eye.y:F3},{eye.z:F3},{camera.fieldOfView:F2},{heel:F3},{height:F3},{actor.blush:F3}"));
                if(n==390||n==620){
                    var q=camera.transform.rotation;
                    room.FreezeMotion(true);
                    room.Drive(Vector2.down,true,new Vector2(5,4),3,.05f);
                    Check(eye==camera.transform.position&&q==camera.transform.rotation&&m.Position==p,"pause");
                    room.FreezeMotion(false);
                }
                n++;
            }
        }
        try{
            int[] shots={18,103,191,261,322,429,509,602,716,824,954,1112};
            for(int k=0;k<3;k++){
                int sheet=k;
                Plate.Print(camera,"walk-"+(k+1),832,468,2,2,j=>UpTo(shots[j+sheet*4]));
            }
            UpTo(FootpathTake.Frames);
            Debug.Log(Invariant($"ORIGIN Free controls {n} frames {way:F2} m / max {peak:F2} / moving {moving} / blush {greet} / min frame margin {margin:P2} / min bank {nearest:F3}"));
            Check(way>8&&peak>1.54f&&moving>440&&greet>45,"walk coverage");
            var qlast=actor.transform.rotation;
            room.Choose(0);
            Check(!room.Exploring&&!f.exploring&&f.subject.rotation==rotation&&f.subject.position==origin,"home");
            room.Explore();room.BeginAction();room.Seek(1.26f);
            Check(room.mode==GalleryWalk.Presentation.Action&&actor.transform.rotation==rotation,"M return");
            room.Explore();room.BeginGlide();room.Seek(4.65f);
            Check(room.mode==GalleryWalk.Presentation.Glide&&actor.transform.position==origin,"C return");
            room.Choose(0);
        }finally{if(backdrop)backdrop.Remove();}
        Debug.Log("ORIGIN Free walk complete");
    }
    public static void River(){
        Begin();
        var room=Opening.Check(false);
        var lens=room.GetComponent<Camera>();
        var f=room.GetComponent<Focus>();
        f.subject.gameObject.SetActive(false);
        var well=Sunwell.active;
        var sun=RenderSettings.sun;
        if(!sun)sun=UnityEngine.Object.FindAnyObjectByType<Light>();
        var old=sun.shadows;
        var path=OrbitSurvey.Paths[0];
        path.At(0,out var eye,out var look);
        lens.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(look));
        lens.fieldOfView=path.vertical;
        try{
            Plate.Print(lens,"bend",800,450,2,3,j=>{
                sun.shadows=j==3?LightShadows.None:old;
                well.reflect=j!=1;well.showReflection=j==2;
                well.air=j!=4;well.waves=j!=5;
                well.Apply();f.Apply();
            });
        }finally{sun.shadows=old;well.reflect=well.air=well.waves=true;well.showReflection=false;well.Apply();}
    }
    public static void Both(){River();Walk();}
}
