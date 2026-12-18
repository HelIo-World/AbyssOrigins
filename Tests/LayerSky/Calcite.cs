using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

public static class Calcite {
    const string OUT="Proof/LayerSky/";
    static void Save(BinaryWriter dst,Geode a,int piece,int type){
        dst.Write(piece);dst.Write(type);dst.Write(a.points.Count);dst.Write(a.indices.Count/3);
        for(int i=0;i<a.points.Count;i++){
            var p=a.points[i];var n=a.normals[i];
            var q=a.brush[i];var b=a.pigment[i];
            var c=a.basepoint.Count==0?Vector3.zero:a.basepoint[i];
            if(float.IsNaN(p.x+p.y+p.z+n.x+n.y+n.z+q.x+q.y+q.z+q.w+b.x+b.y+b.z+b.w)||Abs(n.magnitude-1)>.002f)throw new InvalidDataException("Rib "+piece+" invalid at "+i);
            dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);dst.Write(n.x);dst.Write(n.y);dst.Write(n.z);
            dst.Write(q.x);dst.Write(q.y);dst.Write(q.z);dst.Write(q.w);
            dst.Write(b.x);dst.Write(b.y);dst.Write(b.z);dst.Write(b.w);
            dst.Write(c.x);dst.Write(c.y);dst.Write(c.z);
        }
        foreach(int i in a.indices){
            if(i>=a.points.Count||i<0)throw new InvalidDataException("Broken indices in sector "+piece);
            dst.Write(i);
        }
    }
    public static void Main(){
        int lo=0,mid=0,air=0;
        var crust=Geode.SurveyCrust();
        using(var dst=new BinaryWriter(File.Create(OUT+"Hollow.bin"))){
            for(int i=0;i<Hollow.Count;i++)for(int j=0;j<3;j++){
                if(j==2&&!Hollow.Shaft(i))continue;
                var a=j==0?crust[i]:new Geode(i,j);
                Save(dst,a,i,j);
                int count=a.indices.Count/3;
                if(j==0)lo+=count;else if(j==1)mid+=count;else air+=count;
            }
        }
        Console.WriteLine("ORIGIN raw cave {0} crust {1} jewellery {2} shafts",lo,mid,air);
        using(var dst=new BinaryWriter(File.Create(OUT+"Shoulders.bin"))){
            float[] ledge={.0f,.059f,.131f,.331f,.621f,.95f,1.399f,2.08f,2.91f,3.72f,4.59f};
            float[] rays={.145f,.169f,.264f};
            for(int i=-(Hollow.Span+3)*4;i<=(Hollow.Span+3)*4;i++){
                float s=Cave+i*.25f;
                var v=Cross(s);
                for(int side=-1;side<=1;side+=2)foreach(float radius in rays){
                    float clip=side<0?-v.l:v.h;
                    float edge=0,interior=2;
                    for(int j=0;j<12;j++){
                        float d=(edge+interior)*.5f;
                        float x=clip-d*side;
                        if(Hollow.Clips(s,x,Rise(s,x,v)+.79f,radius))edge=d;
                        else interior=d;
                    }
                    foreach(float du in ledge){
                        float gap=interior+du;
                        float u=clip-gap*side;
                        var p=Surface(s,u);
                        float low=p.y+radius,upper=p.y+6;
                        for(int j=0;j<12;j++){
                            float a=(low+upper)*.5f;
                            if(Hollow.Clips(s,u,a,radius))upper=a;else low=a;
                        }
                        dst.Write(s);dst.Write((float)side);dst.Write(gap);dst.Write(radius);
                        dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);dst.Write(low);
                    }
                }
            }
        }
        using(var dst=new BinaryWriter(File.Create(OUT+"Underpass.bin"))){
            for(int i=-Hollow.Span*4;i<=Hollow.Span*4;i++){
                float s=Cave+i*.25f;
                var v=Cross(s);
                dst.Write(s);dst.Write(v.r);dst.Write(v.y);dst.Write(v.l);dst.Write(v.h);
                for(int j=0;j<=128;j++){
                    float u=Lerp(-v.l,v.h,j/128f);
                    var p=Surface(s,u);
                    dst.Write(p.x);dst.Write(p.y);dst.Write(p.z);
                    if(Min(u+v.l,v.h-u)>=.49f&&Hollow.Clips(s,u,p.y+1.37f,.132f))throw new InvalidDataException("Clip radius at "+s+","+j);
                }
            }
        }
    }
}
