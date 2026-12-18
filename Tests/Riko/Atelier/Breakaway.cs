using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;

// Flat area with no obstructions. Simulate the real TrailMotor and greeting
// clock independently of the editor and hand the same pose to the skin test.
public sealed class TrailGround : IPartyGround {
    public static Vector3 Spawn => Vector3.zero;
    public bool CanStand(Vector3 p) => true;
    public float Height(float x,float z) => 0;
    public float Height(Vector3 world) => 0;
    public float Clearance(float x,float z) => 100;
    public Vector2 Normal(Vector2 p) => throw new InvalidOperationException("Unexpected obstacle");
}

public sealed partial class GalleryWalk {
    sealed class State {
        public float greet,blend;
        public bool LeftPlanted=>true;
        public bool RightPlanted=>true;
    }
    readonly State outing=new State(),actor=new State();
    bool guest=>true;
    public void Tick(float step,bool pressed,RikoMotion m,TrailMotor motor,IPartyGround flat,float previous) {
        if(outing.greet>=0)AdvanceGreeting(step,pressed,motor.Velocity.sqrMagnitude<.000001f);
        m.Sample(step,motor.Position,motor.Yaw+180,motor.Velocity,DeltaAngle(previous,motor.Yaw)/step,
                 flat,outing.greet,Abs(outing.blend),motor.Scale);
    }
    public bool Active=>outing.greet>=0;
}

public static class Breakaway {
    const string Folder="Proof/Riko/Atelier/";
    const int Bones=RikoMotion.Count;
    static readonly Vector3[] pins=new Vector3[Bones];
    static readonly int[] links=new int[Bones];
    static void Pose(BinaryWriter w,RikoMotion m,TrailMotor motor,float sample){
        w.Write(sample);w.Write(motor.Position.x);w.Write(motor.Position.y);w.Write(motor.Position.z);
        w.Write(motor.Yaw+180);w.Write(motor.Velocity.magnitude);
        w.Write(m.PlantedLeft?1f:0);w.Write(m.PlantedRight?1f:0);
        for(int k=0;k<4;k++)w.Write(m.Features[k]);
        for(int j=0;j<Bones;j++){
            Matrix4x4 mat=m.Palette[j];
            for(int a=0;a<3;a++)for(int b=0;b<4;b++){
                float value=mat[a,b];
                if(float.IsNaN(value)||float.IsInfinity(value))throw new InvalidDataException("Bad pose");
                w.Write(value);
            }
        }
    }
    static void Replay(int rate,float scale){
        var flat=new TrailGround();
        var motor=new TrailMotor(flat){Scale=scale};
        const int Takes=44;
        float step=1f/rate,worst=0,maxspeed=0,releaseTime=0,widestGap=0;
        int fastest=-1;
        bool save=rate==60;
        using var tape=save?new BinaryWriter(File.Create(Folder+(scale==1?"exits.pose":"exits_078.pose"))):null;
        float[] turns={0,-115,78,0,167,34,-47,0,92,-173,0,0,-64};
        for(int k=0;k<Takes;k++){
            var cue=new GalleryWalk();
            motor.Reset(Vector3.zero,180);
            var m=new RikoMotion(pins,links);
            m.Sample(0,Vector3.zero,360,Vector3.zero,0,flat,-1,0,scale);
            var hand=m.Pivots[RikoMotion.Positive+3];
            int cut=RoundToInt(k*(Wayfarer.GestureDuration-.034f)/(Takes-1)*rate);
            float heading=(180+turns[k%turns.Length])*Deg2Rad;
            var request=new Vector2(Sin(heading),Cos(heading));
            bool run=(k%4)!=0;
            for(int i=0;i<cut+rate;i++){
                bool press=i>=cut;
                float prev=motor.Yaw;
                motor.Step(press?request:Vector2.zero,run,step);
                cue.Tick(step,press,m,motor,flat,prev);
                float d=(m.Pivots[RikoMotion.Positive+3]-hand).magnitude;
                if(maxspeed<d*rate){maxspeed=d*rate;fastest=k;}
                hand=m.Pivots[RikoMotion.Positive+3];
                widestGap=Max(widestGap,d);
                worst=Max(worst,m.Error);
                if(cue.Active)releaseTime=Max(releaseTime,(i-cut+1)*step);
                if(save&&i>=cut-2)Pose(tape,m,motor,k*2+(i-cut)*step);
            }
            if(cue.Active)throw new InvalidOperationException($"Cue {k} did not end");
        }
        Console.WriteLine($"{Takes} interruptions at {rate}Hz scale {scale}. Longest release {releaseTime:F3}s, IK {worst:F7}, hand {maxspeed:F3} m/s at cut {fastest}, largest single-frame travel {1000*widestGap:F2} mm");
        if(worst>.00025f||releaseTime>.8f||maxspeed>4f) throw new InvalidOperationException("Interrupt did not settle");
    }
    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var file=new BinaryReader(File.OpenRead(Folder+"bind.bin"));
        for(int i=0;i<Bones;i++){
            links[i]=file.ReadInt32();
            pins[i]=new Vector3(file.ReadSingle(),file.ReadSingle(),file.ReadSingle());
        }
        foreach(int rate in new[]{60,24,120})foreach(float scale in new[]{.78f,1f})Replay(rate,scale);
    }
}