using static Studio;
using System.IO;
public static partial class Plate {
    public static void PawFirst(){Install();PawMotion();PawQuick();}
    public static void PawMotion(){
        Begin();
        var rig=Rig(Opening.Check(true));
        Record(rig);Record(rig,"idle-",1);Record(rig,"end-",2);
    }
    public static void PawVerify(){Install();PawMotion();Paws();}
    public static void PawReview(){Continuity();Paws();FineGesture();}
    public static void FineGesture(){
        Begin();
        var rig=Rig(Opening.Check(true));
        // Five extra samples per regular tick throughout the lifting and
        // lowering passages nearest the side locks.
        foreach(bool lower in new[]{false,true}){
            float from=lower?3.4f:0;
            using var dst=new BinaryWriter(File.Create(Path.Combine(proof,(lower?"lower-":"raise-")+"poses.bin")));
            dst.Write(401);dst.Write(Wayfarer.Count);dst.Write(500f);
            for(int i=0;i<=400;i++){
                rig.Gesture(from+i*.002f);
                PawFrame(rig,dst);
                if(rig.blush!=0 && (!lower || i>105))throw new InvalidDataException("Cheek tint outside greeting");
            }
        }
        // 12 idle phases including both full blinks, a crest, a trough,
        // ear movement and the loop seam. The shared motion starts at .180 s.
        float[] phases={.35f,.78f,1.75f,2.22f,2.3f,2.925f,4.21f,4.56f,5.1f,6.12f,7.5f,8.9f};
        using(var dst=new BinaryWriter(File.Create(Path.Combine(proof,"cue-poses.bin")))){
            dst.Write(phases.Length*90);dst.Write(Wayfarer.Count);dst.Write(500f);
            foreach(float phase in phases){
                rig.Idle(phase);
                var start=rig.expression;
                for(int i=0;i<90;i++){
                    rig.CueGesture(i*.002f,phase);
                    if(rig.blush!=0 || (i==0&&!start.Equals(rig.expression)))
                        throw new InvalidDataException("Cue did not preserve unflushed idle expression");
                    PawFrame(rig,dst);
                }
            }
            UnityEngine.Debug.Log("ORIGIN G 12 idle phases / 1080 lead-in poses");
        }
        Opening.Check(false);
    }
}
