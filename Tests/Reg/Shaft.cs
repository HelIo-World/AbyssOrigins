// Feed the production gait with world-space samples of the shaft, not a
// stepped terrain proxy. Samples are independent stations, not a speed test.
using UnityEngine;
using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using static UnityEngine.Mathf;
public static class RegShaft {
    const string PathOut="Proof/Reg/";
    const float Scale=.75f;
    sealed class Relief:IPartyGround {
        public float near;
        public float Height(Vector3 p){
            float station=Descent.At(p.x,p.z,near);
            var c=Descent.Cross(station);
            return Descent.Rise(station,Sqrt(p.x*p.x+p.z*p.z)-c.r,c);
        }
    }
    struct Tap {
        public Vector3 p;
        public byte a,b;
        public float t;
    }
    static Tap[] Load(){
        string path="Assets/Moss/Reg/Mesh/TravelerRegHill";
        using var mesh=new BinaryReader(File.OpenRead(path+".meshbin"));
        using var skin=new BinaryReader(File.OpenRead(path+"Binding.bytes"));
        mesh.BaseStream.Position=4;int n=mesh.ReadInt32();
        mesh.BaseStream.Position=12;int stride=mesh.ReadInt32();
        var taps=new List<Tap>();
        for(int i=0;i<n;i++){
            mesh.BaseStream.Position=16+i*stride;
            var v=new Tap{p=new Vector3(mesh.ReadSingle(),mesh.ReadSingle(),mesh.ReadSingle())};
            if(v.p.y>.0146f)continue;
            mesh.BaseStream.Position=16+i*stride+32;
            if(mesh.ReadUInt16()!=0x5040)continue;
            skin.BaseStream.Position=44+i*16;
            v.a=skin.ReadByte();v.b=skin.ReadByte();
            skin.ReadUInt16();
            v.t=1f-skin.ReadByte()/255f;
            taps.Add(v);
        }
        if(taps.Count<50)throw new InvalidDataException("No soles");
        return taps.ToArray();
    }
    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        var bind=new Vector3[RegMotion.Count];
        var parents=new int[RegMotion.Count];
        using var src=new BinaryReader(File.OpenRead(PathOut+"joints.bin"));
        for(int i=0;i<bind.Length;i++){
            bind[i]=new Vector3(src.ReadSingle(),src.ReadSingle(),src.ReadSingle());
            parents[i]=src.ReadInt32();
        }
        Tap[] sole=Load();
        var r=new RegMotion(bind,parents);
        Relief g=new Relief();
        using var tab=new BinaryWriter(File.Create(PathOut+"ShaftSamples.bin"));
        float maxRadius=0,station=0,worst=0,at=0,ik=0,inner=2;
        for(int k=0;k<=Descent.Length*2;k++){
            float s=k*.5f;g.near=s;
            var c=Descent.Cross(s);
            if(c.h+c.r>maxRadius){maxRadius=c.h+c.r;station=s;}
            float u=.682f*Sin(.0189f*s);
            Vector3 anchor=Descent.Surface(s,u);
            Vector3 tangent=Descent.Surface(s+.23f,u)-Descent.Surface(s-.23f,u);
            float yaw=Atan2(-tangent.x,-tangent.z);
            float v=(k%512<256?.82f:1.55f)*Scale;
            Quaternion facing=new Quaternion(0,Sin(yaw*.5f),0,Cos(yaw*.5f));
            r.Advance(1/60f,anchor,facing,facing*Vector3.back*v,0,g,-1,0,Scale);
            float l=100,h=100,a=-1,b=1;
            foreach(var q in sole){
                Vector3 p=r.palette[q.a].MultiplyPoint3x4(q.p);
                if(q.t>0)p+=(r.palette[q.b].MultiplyPoint3x4(q.p)-p)*q.t;
                Vector3 w=anchor+facing*(p*Scale);
                float gap=w.y-g.Height(w);
                if(q.p.x<0){l=Min(l,gap);a=Max(a,p.x);}
                else {h=Min(h,gap);b=Min(b,p.x);}
            }
            inner=Min(inner,(b-a)*Scale);
            l-=r.air.x*Scale;h-=r.air.y*Scale;
            float delta=Max(Abs(l),Abs(h));
            if(delta>worst){worst=delta;at=s;}
            ik=Max(ik,Max(r.errLeft,r.errRight));
            tab.Write(s);tab.Write(c.r);tab.Write(c.l);tab.Write(c.h);tab.Write(c.y);
            tab.Write(l*1000);tab.Write(h*1000);tab.Write((b-a)*Scale*1000);
        }
        Console.WriteLine("{0} positions × {1} vertices. Radius {2:F2} at {3}. Worst sole {4:F3} mm at {5}, IK {6:F3} mm, gap {7:F3} mm",Descent.Length*2+1,sole.Length,maxRadius,station,1000*worst,at,1000*ik,1000*inner);
        if(ik>.001||inner<.02||worst>.01)throw new InvalidDataException("Shaft contact");
    }
}
