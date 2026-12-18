using System;
using System.IO;
using UnityEngine;
using static Descent;

// Fixed placement reference for the Blender bank extension. The renderer
// receives only transformed meshes; it never needs to query terrain here.
public static class Banks {
    public static int Main(){
        const string root="Art/LayersFlora/";
        int count=0;
        using(var f=new BinaryWriter(File.Create(root+"InnerShore.bin"))){
            for(int k=0;k<=Length*2;k++){
                float s=k*.5f;
                var a=Cross(s);
                f.Write(a.y);f.Write(a.r);f.Write(a.r-a.l);
                f.Write(Zone(s));
            }
        }
        using(var f=new StreamWriter(root+"InnerSites.tsv",false,new System.Text.UTF8Encoding(false))){
            for(int i=0;i<Cells;i++)foreach(var a in new Boughs(i).plants){
                if(a.p.y< -1280)continue;
                if(a.p.x*a.p.x+a.p.z*a.p.z>228*228)continue;
                f.WriteLine(FormattableString.Invariant($"{a.name}\t{a.p.x:R}\t{a.p.y:R}\t{a.p.z:R}\t{a.yaw:R}\t{a.size:R}"));
                count++;
            }
        }
        Console.WriteLine($"{Length*2+1} samples and {count} landmarks.");
        return 0;
    }
}
// Outside the editor, Mono cannot enter UnityEngine's native Euler call.
// This local adapter only implements Descent and Boughs' Y-axis rotation.
public readonly struct Quaternion {
    readonly UnityEngine.Quaternion value;
    Quaternion(float y){
        double a=y*Math.PI/360;
        value=new UnityEngine.Quaternion(0,(float)Math.Sin(a),0,(float)Math.Cos(a));
    }
    public static Quaternion Euler(float x,float y,float z) {
        if(x!=0||z!=0)throw new ArgumentException("Only yaw is supported.");
        return new Quaternion(y);
    }
    public static Vector3 operator *(Quaternion a,Vector3 b)=>a.value*b;
    public static implicit operator UnityEngine.Quaternion(Quaternion a)=>a.value;
}