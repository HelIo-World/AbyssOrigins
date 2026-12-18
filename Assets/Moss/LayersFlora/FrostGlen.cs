using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// A read-only placement stream, compacted once, in the same 32 m bands as
// the shelf. Only a few visible bands are traversed. Cull() has no Unity
// native dependencies, which permits checking it against the whole route.
public sealed class FrostGlen {
    public const int Budget=50000, Roles=9;
    const int Capacity=232;
    public readonly struct Mark {
        public readonly int kind;
        public readonly Vector3 p,x,z;
        public readonly float y;
        static Vector3 Point(BinaryReader r)=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        public Mark(BinaryReader r){
            kind=r.ReadByte();p=Point(r);x=Point(r);y=r.ReadSingle();z=Point(r);
        }
        public Matrix4x4 Pose(){
            Matrix4x4 a=default;
            a.m00=x.x;a.m10=x.y;a.m20=x.z;
            a.m11=y;
            a.m02=z.x;a.m12=z.y;a.m22=z.z;
            a.m03=p.x;a.m13=p.y;a.m23=p.z;
            a.m33=1;
            return a;
        }
    }
    struct Section {
        public int begin,end;
        public Vector3 center;
        public float radius;
    }
    struct Candidate {
        public int item,model,index;
        public float d,priority;
    }
    readonly Section[] bands;
    public readonly Mark[] marks;
    readonly int[] active=new int[Roles*2];
    readonly int[] faces;
    readonly bool[] near;
    readonly DetailBlend[] phases;
    readonly float[][] coverage=new float[Roles*2][];
    MaterialPropertyBlock pair;
    int frame;
    public int Blends{get;private set;}
    public int Instant{get;private set;}
    readonly Candidate[] candidates=new Candidate[Capacity];
    readonly Matrix4x4[][] transforms;
    public int Triangles {get;private set;}
    public int Count {get;private set;}
    public int Draws {get;private set;}
    readonly FourthPlants book;
    static int[] Counts(Mesh[] pieces){
        var result=new int[Roles*2];
        for(int i=0;i<result.Length;i++)result[i]=(int)pieces[i].GetIndexCount(0)/3;
        return result;
    }
    public FrostGlen(FourthPlants source):this(source.frost,Counts(source.rime)){
        book=source;
    }
    public FrostGlen(byte[] placement,int[] counts){
        faces=counts;
        using var r=new BinaryReader(new MemoryStream(placement,false));
        if(r.ReadInt32()!=0x53454349)throw new InvalidDataException("Rebuild ice banks.");
        int nb=0,nm=0;
        while(r.BaseStream.Position<placement.Length){
            r.ReadUInt16();int count=r.ReadUInt16();
            nb++;nm+=count;r.BaseStream.Seek(41*count,SeekOrigin.Current);
        }
        r.BaseStream.Position=4;
        marks=new Mark[nm];bands=new Section[nb];near=new bool[nm];phases=new DetailBlend[nm];
        int k=0;
        for(int i=0;i<nb;i++){
            r.ReadUInt16();int count=r.ReadUInt16();
            if(count==0)continue;
            Vector3 low=Vector3.one*1e6f,high=-low;
            ref Section s=ref bands[i];
            s.begin=k;s.end=k+count;
            for(;k<s.end;k++){
                marks[k]=new Mark(r);
                low=Vector3.Min(low,marks[k].p);
                high=Vector3.Max(high,marks[k].p);
            }
            s.center=(low+high)*.5f;
            s.radius=(high-low).magnitude*.5f+2.6f;
        }
        transforms=new Matrix4x4[Roles*2][];
        for(int i=0;i<Roles*2;i++){
            transforms[i]=new Matrix4x4[Capacity];
            coverage[i]=new float[Capacity];
        }
    }
    static bool Seen(Plane[] planes,Vector3 p,float radius){
        if(planes==null)return true;
        for(int k=0;k<6;k++)
            if(planes[k].GetDistanceToPoint(p)<-radius)return false;
        return true;
    }
    // Prioritise the largest nearby silhouettes. Retain the previous LOD
    // over a short overlap. GPU work and instanced draw calls stay capped.
    public void Cull(Vector3 eye,Plane[] planes,float time=0){
        frame++;Blends=Instant=0;
        Array.Clear(active,0,active.Length);
        int queued=0;
        Triangles=Draws=Count=0;
        for(int s=0;s<bands.Length;s++){
            ref Section band=ref bands[s];
            float r=band.radius+54;
            if(band.begin==band.end||Abs(eye.y-band.center.y)>r||
               (eye-band.center).sqrMagnitude>r*r||!Seen(planes,band.center,band.radius))continue;
            for(int k=band.begin;k<band.end;k++){
                ref readonly Mark m=ref marks[k];
                int mode=m.kind/3;
                float d=(eye-m.p).sqrMagnitude;
                float extent=mode==0?.85f:mode==1?1.82f:.61f;
                float end=mode==0?39:mode==1?54:17;
                if(d>end*end||!Seen(planes,m.p,extent*m.y+.37f))continue;
                float priority=d/(.19f+m.x.sqrMagnitude*(mode==0?1.05f:mode==1?2.07f:.633f));
                int j=queued;
                if(j==Capacity&&priority>=candidates[j-1].priority)continue;
                if(j<Capacity)queued++;
                while(j>0&&priority<candidates[j-1].priority){
                    if(j<Capacity)candidates[j]=candidates[j-1];
                    j--;
                }
                candidates[j]=new Candidate{item=k,d=d,priority=priority};
            }
        }
        // First reserve far levels, then spend remaining triangles close up.
        int n=0,reserve=0;
        for(;n<queued;n++){
            ref readonly Mark m=ref marks[candidates[n].item];
            int cost=faces[m.kind*2+1];
            if(reserve+cost>Budget-11111)break;
            reserve+=cost;
        }
        for(int i=0;i<n;i++){
            ref Candidate candidate=ref candidates[i];
            candidate.model=-1;
            int k=candidate.item;
            ref readonly Mark m=ref marks[k];
            int a=m.kind*2;
            int extra=faces[a]-faces[a+1];
            float distance=m.kind<3?9.7f:m.kind<6?13.7f:4.9f;
            float limit=distance*(near[k]?1.12f:.937f);
            bool fine=candidate.d<limit*limit&&reserve+extra<=Budget;
            near[k]=fine;
            if(fine)reserve+=extra;
            else a++;
            if(active[a]==0&&Draws>=6){
                a^=1;
                if(active[a]==0||Triangles+faces[a]>Budget)continue;
            }
            if(Triangles+faces[a]>Budget)continue;
            if(active[a]==0)Draws++;
            Triangles+=faces[a];
            Count++;
            candidate.model=a;
            candidate.index=active[a];
            transforms[a][active[a]++]=m.Pose();
        }
        // Allocate overlaps after reserving the complete set of visible
        // silhouettes. The six-draw ceiling also applies during handover.
        for(int i=0;i<n;i++){
            ref Candidate c=ref candidates[i];
            int band=c.model;
            if(band<0)continue;
            ref DetailBlend phase=ref phases[c.item];
            int kind=band/2;
            float mixed=phase.Select(band,frame,time,out int other,.31f);
            if(mixed!=0){
                if((active[other]!=0||Draws<6)&&Triangles+faces[other]<=Budget){
                    if(active[other]==0)Draws++;
                    Triangles+=faces[other];
                    coverage[other][active[other]]=-mixed;
                    transforms[other][active[other]++]=transforms[band][c.index];
                    Blends++;
                }else{phase.Settle(band);mixed=0;Instant++;}
            }
            coverage[band][c.index]=mixed!=0?mixed:DetailBlend.Fringe(c.d,kind<3?39:kind<6?54:17);
        }
    }
    public void Draw(ref RenderParams draw,Vector3 eye,Plane[] planes,float time){
        Cull(eye,planes,time);
        if(Count==0)return;
        var p=draw;
        p.material=book.rimePaint;
        pair??=new MaterialPropertyBlock();
        p.matProps=pair;
        p.shadowCastingMode=ShadowCastingMode.Off;
        for(int i=0;i<active.Length;i++)if(active[i]>0){
            pair.SetFloatArray(DetailBlend.Property,coverage[i]);
            Graphics.RenderMeshInstanced(in p,book.rime[i],0,transforms[i],active[i]);
        }
    }
}