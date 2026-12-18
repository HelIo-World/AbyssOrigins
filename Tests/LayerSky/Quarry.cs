using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static FaultWall;

public static class Quarry {
    const string OUT="Proof/LayerSky/";
    static void Emit(BinaryWriter dst,FaultCarving a){
        dst.Write(a.p.Count);dst.Write(a.faces.Count/3);
        for(int i=0;i<a.p.Count;i++){
            Vector3 p=a.p[i],n=a.n[i];
            Vector4 q=a.lift[i];Vector2 u=a.grain[i];
            if(float.IsNaN(n.x+n.y+n.z+p.x+p.y+p.z+q.x+q.y+q.z+q.w+u.x+u.y)||Abs(n.magnitude-1)>.005f)throw new InvalidDataException("Invalid normal "+i+" kind "+p.z);
            dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);
            dst.Write(n.x);dst.Write(n.y);dst.Write(n.z);
            dst.Write(q.x);dst.Write(q.y);dst.Write(q.z);dst.Write(q.w);
            dst.Write(u.x);dst.Write(u.y);
        }
        foreach(int i in a.faces){
            if(i>=a.p.Count||i<0)throw new InvalidDataException("Index outside mesh");
            dst.Write(i);
        }
    }
    static void Emit(BinaryWriter dst,Lode a){
        dst.Write(a.p.Count);dst.Write(a.faces.Count/3);
        for(int i=0;i<a.p.Count;i++){
            Vector3 p=a.p[i],n=a.n[i];
            Vector4 q=a.grain[i];Vector2 u=a.tint[i];
            if(float.IsNaN(n.x+n.y+n.z+p.x+p.y+p.z+q.x+q.y+q.z+q.w+u.x+u.y)||Abs(n.magnitude-1)>.005f)throw new InvalidDataException("Invalid normal "+i+" kind "+p.z);
            dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);
            dst.Write(n.x);dst.Write(n.y);dst.Write(n.z);
            dst.Write(q.x);dst.Write(q.y);dst.Write(q.z);dst.Write(q.w);
            dst.Write(u.x);dst.Write(u.y);
            Vector3 v=a.anchor.Count>0?a.anchor[i]:Vector3.zero;
            dst.Write(v.x);dst.Write(v.y);dst.Write(v.z);
        }
        foreach(int i in a.faces){
            if(i>=a.p.Count||i<0)throw new InvalidDataException("Index outside mesh");
            dst.Write(i);
        }
    }
    public static void Main(){
        using(var sheets=new BinaryWriter(File.Create(OUT+"Lower.bin"))){
            for(int j=0;j<LowerAbyss.Levels*2;j++)Emit(sheets,new Lode(j%LowerAbyss.Levels,j>=LowerAbyss.Levels));
        }
        var grid=FaultRelief.Map();
        float lo=1e3f,hi=0;
        using(var tab=new BinaryWriter(File.Create(OUT+"FaultField.bin")))
        foreach(var p in grid){
            tab.Write(p.r);tab.Write(p.g);tab.Write(p.b);tab.Write(p.a);
            lo=Min(lo,p.r);hi=Max(hi,p.r);
            if(p.g+8>p.r)throw new InvalidDataException("No clearance");
        }
        Console.WriteLine("Fault field "+MapX+" by "+MapY+" radial "+lo+".."+hi);
        using(var travel=new BinaryWriter(File.Create(OUT+"FaultTravel.bin")))
        using(var tab=new BinaryWriter(File.Create(OUT+"FaultTemplates.bin"))){
            Emit(tab,new FaultCarving(-1,0,0));
            for(int i=0;i<Regions;i++)for(int j=0;j<Variants;j++){
                Console.Write("Region "+i+" #"+j);
                var tiers=FaultCarving.Tiers(i,j);
                for(int k=0;k<3;k++){
                    var a=tiers[k];
                    foreach(var v in a.travel){travel.Write(v.x);travel.Write(v.y);}
                    Emit(tab,a);
                    Console.Write("  "+a.Count);
                }
                Console.WriteLine();
            }
        }
        using(var tab=new BinaryWriter(File.Create(OUT+"FaultPath.bin"))){
            for(int i=0;i<=2*Descent.Length;i++){
                float s=i*.5f;var c=Descent.Cross(s);
                tab.Write(s);tab.Write(c.r);tab.Write(c.y);tab.Write(c.l);tab.Write(c.h);
            }
        }
    }
}
