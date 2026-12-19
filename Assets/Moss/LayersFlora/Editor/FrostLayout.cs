using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// No runtime placement or per-point soil work. Pillar trim is attached
// only to surfaces present in both Boughs meshes and inside the hull.
// Larger shelves occupy the inaccessible band outside the inner cliff.
// Flakes in walkable space are flush with the surface and avoid the trail.
public sealed class FrostLayout {
    static readonly Vector3 Y=Vector3.up;
    readonly Boughs[] lots=new Boughs[Cells];
    readonly Dictionary<string,List<Seat>> sockets=new();
    readonly List<Vector3> recent=new(84);
    readonly List<float> radii=new(84);
    readonly Action<Boughs.Plant,Matrix4x4,int> trace;
    readonly BinaryWriter writer;
    int index,seed;
    float Random()=>Random01(unchecked(++seed),6227);
    float Range(float lo,float hi)=>lo+(hi-lo)*Random();
    Boughs Lot(int cell)=>lots[cell]??(lots[cell]=new Boughs(cell));
    float Room(int cell,Vector3 p) {
        float d=3;
        for(int k=-1;k<=1;k++)d=Lot(cell+k).Space(p.x,p.z,d);
        return d;
    }
    static float Radius(Vector3 p)=>Sqrt(p.x*p.x+p.z*p.z);
    static float Height(Vector3 p,float station,out float u,out float lip){
        float t=At(p.x,p.z,station);
        var a=Cross(t);
        u=Radius(p)-a.r;
        lip=u+a.l;
        return Rise(t,u,a);
    }
    static float Height(Vector3 p,float station)=>Height(p,station,out _,out _);
    // Front can have any yaw. Derive a right-handed X axis at runtime
    // instead of serializing Unity-specific Quaternion or native data.
    static Vector3 Facing(float degrees){
        float a=degrees*Deg2Rad;
        return new Vector3(Sin(a),0,Cos(a));
    }
    static Vector3 Right(Vector3 forward)=>new Vector3(forward.z,0,-forward.x);
    readonly struct Seat {
        public readonly float theta,d,y,size;
        public Seat(string[] row){
            theta=Value(row[1]);d=Value(row[2]);y=Value(row[3]);size=Value(row[4]);
        }
        static float Value(string txt)=>float.Parse(txt,CultureInfo.InvariantCulture);
    }
    FrostLayout(string table,BinaryWriter output,Action<Boughs.Plant,Matrix4x4,int> observer){
        trace=observer;
        writer=output;
        foreach(string text in File.ReadLines(table)){
            string[] f=text.Split('\t');
            if(f.Length<5)continue;
            if(!sockets.TryGetValue(f[0],out var options))sockets[f[0]]=options=new List<Seat>();
            options.Add(new Seat(f));
        }
        if(sockets.Count<4)throw new InvalidDataException("Missing cold shell sockets.");
    }
    public static byte[] Make(string table,Action<Boughs.Plant,Matrix4x4,int> observer=null) {
        using var stream=new MemoryStream(670000);
        using var w=new BinaryWriter(stream);
        var b=new FrostLayout(table,w,observer);
        w.Write(0x53454349); // ICES, grouped by terrain sector
        for(int n=ColdStart/Step;n*Step<ShoreStart;n++){
            if(n*Step>=ColdEnd&&(n+1)*Step<=ForestStart)continue;
            w.Write((ushort)n);
            long len=stream.Position;
            w.Write((ushort)0);
            int start=b.index;
            b.Place(n);
            int count=b.index-start;
            if(count>170)throw new InvalidDataException("Cold bank density overflow.");
            long end=stream.Position;
            stream.Position=len;
            w.Write((ushort)count);
            stream.Position=end;
        }
        return stream.ToArray();
    }
    static int Area(float s){
        if(Abs(s-Jets)<29)return -1;
        return Zone(s) switch{6=>0,8=>1,9=>2,_=>-1};
    }
    static float Density(float s,int area){
        if(area<0)return 0;
        // Exposed ridges alternate with wind shadows below the stone forest.
        float h=area==0?Near(s,Blue,42,97):area==1?Near(s,Bones,67,151):Near(s,FrostRib,73,296);
        float shelter=Noise(s*.0331f,area+.126f);
        float baseRate=area==0?.881f:area==1?.695f:.323f+.25f*Fade(Curtain-68,FrostRib-382,s);
        if(area==2)baseRate*=1-Near(s,Jets,62,226);
        return Max(h,Clamp01(baseRate+shelter*.5f));
    }
    bool Separate(Vector3 p,float radius){
        for(int i=recent.Count-1;i>=0;i--){
            float d=radius+radii[i];
            if((recent[i]-p).sqrMagnitude<d*d)return false;
        }
        recent.Add(p);radii.Add(radius);
        return true;
    }
    void Write(Vector3 p){
        writer.Write(p.x);writer.Write(p.y);writer.Write(p.z);
    }
    void Add(int role,Vector3 p,Vector3 x,float scaleY,Vector3 z){
        writer.Write((byte)role);
        Write(p);Write(x);writer.Write(scaleY);Write(z);
        index++;
    }
    void Place(int n){
        float start=n*Step;
        recent.Clear();radii.Clear();
        int pattern=ArtCell(n);
        seed=pattern*6323+11;
        foreach(var item in Lot(n).plants){
            if(!sockets.TryGetValue(item.name,out var options))continue;
            float s=At(item.p.x,item.p.z,start+16);
            int a=Area(s);
            if(a<0||Random()>Density(s,a))continue;
            float u=Radius(item.p)-Cross(s).r;
            Vector3 toward=Out(s)*(u>0?-1:1);
            var pose=Ornaments.Planted(item,n);
            int count=item.anchor?4:item.name=="Slate"?2:3;
            for(int k=0;k<count;k++){
                int best=-1;
                float pick=.19f;
                for(int j=0;j<29;j++){
                    int b=Min((int)(Random()*options.Count),options.Count-1);
                    Seat seat=options[b];
                    float face=Vector3.Dot(toward,pose.MultiplyVector(Facing(seat.theta)))/item.size;
                    if(face<.057f)continue;
                    float merit=.184f*face+.321f*Random()+.175f*seat.size-.045f*Abs(1.55f-seat.y*item.size);
                    if(merit<pick)continue;
                    pick=merit; best=b;
                }
                if(best<0)continue;
                Seat q=options[best];
                Vector3 radial=Facing(q.theta);
                Vector3 z=pose.MultiplyVector(radial)/item.size;
                Vector3 p=pose.MultiplyPoint3x4(radial*q.d+Y*q.y);
                float width=Min(q.size*item.size,Range(.79f,1.38f)*(k==0?1:.864f));
                if(width<.35f||width<.48f*item.size||p.y-Height(p,s)<.17f+.17f*width)continue;
                float av=Abs(Radius(p)-Cross(At(p.x,p.z,s)).r);
                var x=Right(z);
                if(av<1.86f+width*.63f||!Embedded(n,p,x*width,z*width)||!Separate(p,width*.49f))continue;
                Add(a,p,x*width,width*Range(.886f,1.151f),z*width);
                trace?.Invoke(item,pose,index-1);
            }
        }
        seed=pattern*2231+19;
        for(float d=Range(1.18f,3.07f);d<30.7f;){
            float s=start+d;
            int a=Area(s);
            float density=Density(s,a);
            if(a<0||Random()>density){d+=Range(1.72f,4.19f);continue;}
            int group=Random()<.3f?1:Random()<.6f?2:3;
            for(int j=0;j<group&&d<30.7f;j++){
                s=start+d;
                if(Area(s)!=a)break;
                float scale=Range(.714f,1.367f)*(j==0?1:.821f);
                if(Lip(n,s,a,scale))d+=Range(1.617f,1.849f)*scale;
                else d+=Range(.66f,1.716f);
            }
            d+=Range(.883f,4.771f);
        }
        seed=pattern*6241+947;
        for(int j=0;j<37;j++){
            float s=start+Range(.61f,31.39f);
            int a=Area(s);
            if(a<0||Random()>Density(s,a))continue;
            var span=Cross(s);
            bool right=Random()<.47f;
            float width=Min(right?span.h:span.l,7.36f)-.743f;
            if(width<2.36f)continue;
            float u=Range(2.31f,width)*(right?1:-1);
            float angle=Yaw(s)+Range(-88,88);
            int group=Random()<.57f?1:2;
            for(int k=0;k<group;k++){
                float r=s+.398f*k;
                Trail(n,r,u+Range(-.071f,.071f),a,angle+Range(-17,17));
            }
        }
    }
    // The visible parent can be mirrored, stretched, tilted and settled.
    // Re-test its entire trim envelope against the actual static blockers.
    bool Embedded(int n,Vector3 p,Vector3 x,Vector3 z){
        for(int i=-2;i<=2;i++)for(int j=-1;j<=1;j++){
            var v=p+x*(.225f*i)+z*(j>0?.421f:j*.228f);
            if(Lot(n).Space(v.x,v.z,2)>-.119f)return false;
        }
        return true;
    }
    static Vector3 Edge(float s)=>Surface(s,-Cross(s).l+.049f);
    bool Lip(int n,float s,int a,float scale){
        Vector3 p=Edge(s);
        if(Room(n,p)<.931f*scale||Cross(s).l<2.36f)return false;
        Vector3 along=Edge(s+.49f)-Edge(s-.49f);
        float m=Radius(along);
        if(m<.51f||Abs(along.y)>.65f*m)return false;
        Vector3 x=along/m;
        // X points downhill, Z out into the abyss, Y stays plumb.
        Vector3 z=new Vector3(-x.z,0,x.x);
        if(Vector3.Dot(z,Out(s))>-.28f)return false;
        float dz=scale*Range(.733f,1.041f);
        x*=scale;z*=dz;
        // Reject outliers instead of crossing the rim on tight reversals.
        for(int k=-5;k<=5;k++){
            Vector3 v=p+x*(k*.178f);
            float y=Height(v,s,out _,out float front);
            if(front<-.047f||front>.139f||Abs(v.y-y)>.12f*scale+.022f)return false;
            Height(v-z*.226f,s,out _,out float back);
            if(back>.427f)return false;
        }
        if(!Separate(p,scale*.61f))return false;
        p.y-=.012f*scale;
        Add(a+3,p,x,scale*Range(.837f,1.224f),z);
        return true;
    }
    void Trail(int n,float s,float u,int a,float yaw){
        Vector3 p=Surface(s,u);
        float width=Range(.51f,1.094f);
        if(Room(n,p)<.497f*width+.042f)return;
        Vector3 z=Facing(yaw),x=Right(z);
        x.y=(Height(p+x*.232f,s)-Height(p-x*.232f,s))/.464f;
        z.y=(Height(p+z*.156f,s)-Height(p-z*.156f,s))/.312f;
        if(Abs(x.y)>.53f||Abs(z.y)>.53f)return;
        x*=width;z*=Range(.717f,1.28f);
        p.y-=.005f;
        // Check the interior as well as the corners. A narrow depression
        // can pass underneath an otherwise well seated tilted slab.
        for(int j=-5;j<=5;j++){
            for(int k=-2;k<=2;k++){
                Vector3 v=p+x*(j*.088f)+z*(k*.097f);
                float dh=v.y-Height(v,s,out float ax,out _);
                if(Abs(ax)<1.71f||dh>.006f||dh<-.018f)return;
            }
        }
        if(Separate(p,width*.369f))Add(a+6,p,x,Range(.581f,.754f),z);
    }
}