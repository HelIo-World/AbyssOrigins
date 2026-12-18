using UnityEngine;
using System.IO;
using System;
using System.Globalization;
using static UnityEngine.Mathf;

public static class RegTrack {
    const string path="Proof/Reg/";
    sealed class Slope:IPartyGround {
        public float Height(Vector3 w)=>.12f*Sin(w.z*1.461f)+.12f*w.x+.029f*Sin(7.1f*w.z+2.41f*w.x);
    }
    static Vector3[] binding=new Vector3[RegMotion.Count];
    static int[] parents=new int[RegMotion.Count];
    static float worstContact,worstLength,minSpace,worstHead,lowestHead,peakToe,highestStep;
    static float[] statistic=new float[RegMotion.Count];
    static int frames;
    static void Save(BinaryWriter dst,RegMotion solver){
        dst.Write(solver.features.x);dst.Write(solver.features.y);
        dst.Write(solver.features.z);dst.Write(solver.features.w);
        dst.Write(solver.cycle);dst.Write(solver.clock);
        foreach(var p in new[]{solver.footLeft,solver.footRight}){dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);}
        foreach(var m in solver.palette){
            for(int r=0;r<3;r++)for(int col=0;col<4;col++)dst.Write(m[r,col]);
        }
    }
    static void Validate(RegMotion solver,Vector3[] last){
        frames++;
        worstContact=Max(worstContact,Max(solver.errLeft,solver.errRight));
        minSpace=Min(minSpace,solver.footRight.x-solver.footLeft.x);
        peakToe=Max(peakToe,Max(solver.footLeft.y,solver.footRight.y));
        worstHead=Max(worstHead,solver.point[4].y);
        lowestHead=Min(lowestHead,solver.point[4].y);
        for(int i=0;i<RegMotion.Count;i++){
            var j=solver.point[i];
            if(float.IsNaN(j.x+j.y+j.z))throw new ArithmeticException("Invalid bone "+i);
            int p=solver.parent[i];
            // The two seam anchors on each side follow the raised shoulder.
            if(p>=0&&i!=2&&i!=13&&i!=19&&i!=33&&i!=34&&i!=37&&i!=38){
                float gap=Abs((j-solver.point[p]).magnitude-(binding[i]-binding[p]).magnitude);
                worstLength=Max(worstLength,gap);
            }
            float step=(j-last[i]).magnitude;
            if(last[i].y!=0)statistic[i]=Max(statistic[i],step);
            last[i]=j;
        }
    }
    static void Record(string tag,int n,float speed,bool greeting=false,bool slope=false,bool steering=false,float scale=1f,bool cut=false){
        worstContact=worstLength=worstHead=peakToe=highestStep=0;
        minSpace=lowestHead=10;
        Array.Clear(statistic,0,statistic.Length);
        RegMotion r=new RegMotion(binding,parents);
        Vector3[] last=new Vector3[RegMotion.Count];
        r.Reset();
        IPartyGround test=slope?new Slope():null;
        Vector3 root=Vector3.zero;
        float yaw=0;
        using(var file=File.Create(path+tag+".track"))
        using(var dst=new BinaryWriter(file))
        using(var pathFile=File.Create(path+tag+".path"))
        using(var pos=new BinaryWriter(pathFile)){
            for(int j=0;j<n;j++){
                float t=j/60f;
                float v=speed;
                float turn=0;
                if(steering){
                    v*=Clamp01(t*.94f)*Clamp01(4.9f-t);
                    turn=Clamp(450f*Cos(t*2.78f),-420,420);
                    yaw+=turn/60;
                }
                Quaternion q=new Quaternion(0,Sin(yaw*.5f*Deg2Rad),0,Cos(yaw*.5f*Deg2Rad));
                Vector3 velocity=q*Vector3.back*(v*scale);
                if(j>0)root+=velocity/60;
                if(test!=null)root.y=test.Height(root);
                float w=cut?Clamp01(1-(t-1.76f)/.27f):(greeting?1:0);
                r.Advance(j==0?0:1/60f,root,q,velocity,turn,test,greeting?t:-1,w,scale);
                Save(dst,r);Validate(r,last);
                pos.Write(root.x);pos.Write(root.y);pos.Write(root.z);
                pos.Write(q.y);pos.Write(q.w);pos.Write(scale);
                pos.Write(r.air.x);pos.Write(r.air.y);pos.Write(slope?1f:0f);
                pos.Write(v);pos.Write(turn);pos.Write(t);
            }
        }
        foreach(float v in statistic)highestStep=Max(highestStep,v);
        Console.WriteLine("{0} {1} frames  sole error {2:F3} mm,  leg gap {3:F2} mm,  joint error {4:F3} mm,  head {5:F3}..{6:F3},  lift {7:F3},  peak step {8:F4} (joint {9})",
              tag,n,worstContact*1000,minSpace*1000,worstLength*1000,lowestHead,worstHead,peakToe,highestStep,Array.IndexOf(statistic,highestStep));
        if(worstContact>.001f||worstLength>.00002f||minSpace<.14f)
            throw new InvalidDataException("Contact or length check failed: "+tag);
    }
    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using(var src=new BinaryReader(File.OpenRead(path+"joints.bin"))){
            for(int i=0;i<binding.Length;i++){
                binding[i]=new Vector3(src.ReadSingle(),src.ReadSingle(),src.ReadSingle());
                parents[i]=src.ReadInt32();
            }
        }
        Record("still",600,0);
        Record("hello",266,0,true);
        Record("amble",187,.82f);
        Record("sprint",192,1.55f);
        Record("hillside",322,1.55f,false,true);
        Record("pivot",361,1.55f,false,true,true);
        Record("small",187,.82f,scale:.75f);
        Record("dash",192,1.55f,scale:.75f);
        Record("bank",361,1.55f,false,true,true,.75f);
        Record("ramp",322,1.55f,false,true,false,.75f);
        Record("cut",217,.82f,true,true,true,.75f,true);
        Console.WriteLine("Reg pivots and contacts verified: "+frames+" frames");
    }
}
