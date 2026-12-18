using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using static Studio;
using static UnityEngine.Mathf;
public static partial class Plate {
    static readonly float[] actionFrames={0,.528f,.939f,1.29f,1.902f,2.445f,3.38f,4.107f,5.24f,5.911f,6.604f,7.86f};
    static void AimLine(StreamWriter writer,Camera c,int n,float t){
        var a=c.transform.position;var b=c.transform.forward;
        writer.WriteLine(FormattableString.Invariant($"{n},{t:F6},{a.x:F6},{a.y:F6},{a.z:F6},{b.x:F6},{b.y:F6},{b.z:F6},{c.fieldOfView:F4}"));
    }
    static void VerifyIdle(Wayfarer rig,Focus f,bool atEnd,string stage){
        // Snapshot before any Tick or render. Compare with an independent
        // evaluation of the expected idle on the same rig and terrain.
        if(!rig.performing)throw new InvalidDataException(stage+" lost its pose");
        var pose=new Matrix4x4[Wayfarer.Count];
        for(int j=0;j<pose.Length;j++)pose[j]=rig.Joint(j);
        var face=rig.expression;
        rig.Idle(f.time-7.55f-(atEnd?Wayfarer.Duration:0f),atEnd);
        for(int j=0;j<pose.Length;j++)if(!pose[j].Equals(rig.Joint(j)))
            throw new InvalidDataException(stage+" idle mismatch at joint "+j);
        if(!face.Equals(rig.expression))throw new InvalidDataException(stage+" expression");
    }
    static void CheckTail(GalleryWalk g,Wayfarer rig,bool action){
        var f=g.GetComponent<Focus>();var home=rig.transform.position;
        const float step=1f/30f;
        float limit=action?Wayfarer.Duration:CurrentRun.Seconds;
        if(action)g.BeginAction();else g.BeginGlide();
        string label=(g.studio?"Study ":"Dawn ")+g.mode;
        g.Seek(limit-.5f*step);g.Tick(step);
        float clock=f.time;
        if(g.elapsed!=limit||Abs(clock-(7.55f+limit+.5f*step))>.00001f)
            throw new InvalidDataException(label+" lost fractional frame");
        VerifyIdle(rig,f,action,label+" first idle");
        g.Scrub(-step);
        if(!g.held||g.elapsed>=limit)throw new InvalidDataException(label+" reverse across end");
        g.Scrub(step);
        if(f.time!=clock||g.elapsed!=limit)throw new InvalidDataException(label+" forward across end");
        g.FreezeMotion(false);
        for(int i=0;i<30;i++)g.Tick(step);
        VerifyIdle(rig,f,action,label+" tail");
        clock=f.time;
        g.FreezeMotion(true);g.Tick(step);
        if(f.time!=clock)throw new InvalidDataException(label+" frozen tail");
        g.Scrub(-step);
        if(g.elapsed!=limit||Abs(f.time-(clock-step))>.00001f)throw new InvalidDataException(label+" tail step");
        g.Scrub(step);
        if(f.time!=clock)throw new InvalidDataException(label+" tail drift");
        VerifyIdle(rig,f,action,label+" replay");
        g.Choose(0);
        if(g.mode!=GalleryWalk.Presentation.Fixed||rig.transform.position!=home||f.time!=clock||
            (Vector3)Shader.GetGlobalVector("_TravelerFoot")!=home)throw new InvalidDataException(label+" Home");
        VerifyIdle(rig,f,false,label+" Home");
        Debug.Log("ORIGIN tail "+label+" / "+Wayfarer.Count+" joints / idle, step, Home");
    }
    static void CheckPath(GalleryWalk g,BinaryWriter writer,StreamWriter shot,bool studio){
        var rig=Rig(g);
        var c=g.GetComponent<Camera>();
        float low=1f,high=0;
        float apex=0;
        g.BeginAction();
        for(int i=0;i<=501;i++){
            float t=Min(i/60f,Wayfarer.Duration);
            g.Seek(t);
            if(!studio)AimLine(shot,c,i,t);
            var a=rig.Absolute(4);
            if(Vector3.Distance(a,rig.joints[4].position)>.00001f||rig.highestMiss>.00025f)
                throw new InvalidDataException("Transform validation "+i);
            var vp=c.WorldToViewportPoint(a);
            low=Min(low,vp.y);high=Max(high,vp.y);
            if(vp.z<.28||vp.x<.05||vp.x>.95||vp.y<.08||vp.y>.93)
                throw new InvalidDataException("Head offscreen "+i+" "+vp);
            apex=Max(apex,(rig.Local(11)-rig.Local(25)).magnitude);
            for(int j=0;j<Wayfarer.Count;j++){
                var m=rig.Joint(j);
                for(int k=0;k<16;k++)writer.Write(m[k]);
            }
            for(int j=0;j<4;j++)writer.Write(rig.expression[j]);
        }
        g.Seek(3.35f);Vector3 before=rig.Absolute(4);var old=c.transform.position;
        var time=g.elapsed;g.FreezeMotion(true);
        g.Tick(1f/30f);
        if(g.elapsed!=time||rig.Absolute(4)!=before||c.transform.position!=old)throw new Exception("Freeze failed");
        g.Scrub(-1f/30f);g.Scrub(1f/30f);
        if(Vector3.Distance(rig.Absolute(4),before)>.000001f)throw new Exception("Scrub drift");
        g.FreezeMotion(false);g.Choose(0);
        if(g.mode!=GalleryWalk.Presentation.Fixed)throw new Exception("Camera did not reset");
        VerifyIdle(rig,g.GetComponent<Focus>(),false,"mid-action Home");
        CheckTail(g,rig,true);
        if(!studio)CheckTail(g,rig,false);
        Debug.Log("ORIGIN seek x502 "+studio+" head y "+low+" to "+high+" max split "+apex);
    }
    public static void Continuity(){
        Begin();if(!Application.isBatchMode)throw new InvalidOperationException();
        byte[] source=null;
        foreach(bool studio in new[]{false,true}){
            var g=Opening.Check(studio);
            var c=g.GetComponent<Camera>();
            var f=c.GetComponent<Focus>();
            var rig=Rig(g);
            var at=rig.transform.position;
            using(var path=new MemoryStream()){
                using(var writer=new BinaryWriter(path))
                using(var shot=new StreamWriter(Path.Combine(proof,(studio?"room":"follow")+".csv")))
                    CheckPath(g,writer,shot,studio);
                var data=path.ToArray();
                if(!studio)source=data;
                else {
                    if(source.Length!=data.Length)throw new InvalidDataException();
                    for(int i=0;i<data.Length;i++)if(source[i]!=data[i])throw new Exception("Rig diverged at "+i);
                    Debug.Log("ORIGIN identical "+data.Length+" bytes across action");
                }
            }
            if(rig.transform.position!=at)throw new InvalidDataException("Failed to restore root");
            g.BeginAction();
            Print(c,studio?"body":"walk",studio?344:542,studio?509:319,studio?4:3,studio?3:4,j=>{
                g.Seek(actionFrames[j]);
            });
            if(!studio){
                Print(c,"pass",1390,761,1,1,j=>g.Seek(3.55f));
                Print(c,"look",1390,761,1,1,j=>g.Seek(7.09f));
                g.BeginGlide();
                Print(c,"glide",484,270,3,5,j=>g.Seek((j+.47f)*2f));
                Print(c,"curl",592,320,2,2,j=>g.Seek(3.95f+.522f*j));
                using var tour=new StreamWriter(Path.Combine(proof,"current.csv"));
                for(int j=0;j<=1800;j++){
                    float t=j/60f;g.Seek(t);AimLine(tour,c,j,t);
                }
            }else{
                Record(rig);
                Record(rig,"idle-",1);
                Record(rig,"end-",2);
                rig.Sample(Wayfarer.Duration);
                var last=new Vector3[Wayfarer.Count];
                for(int n=0;n<last.Length;n++)last[n]=rig.Local(n);
                rig.Idle(0,true);float seam=0;
                for(int n=0;n<last.Length;n++)seam=Max(seam,Vector3.Distance(last[n],rig.Local(n)));
                Debug.Log("ORIGIN junction "+seam);
                if(seam>.0001f)throw new InvalidDataException("Action/idle transition "+seam);
                g.Choose(6);
                Print(c,"gaze",452,390,3,2,j=>{rig.Sample(new[]{.044f,.48f,.54f,1.27f,2.63f,6.04f}[j]);f.Apply();});
                g.Choose(0);
                f.material=false;f.thickness=0;f.Apply();
                Print(c,"clay",364,539,3,2,j=>{
                    rig.Sample(j<3?1.939f:2.461f);
                    Aim(c,new[]{0f,-42f,-90f,90f,133f,180f}[j],0,.604f,1.339f);f.Apply();
                });
            }
            g.Choose(0);rig.Unpose();
        }
        Opening.Check(false);
    }
}

