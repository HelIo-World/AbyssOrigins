using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

internal sealed partial class Geode {
    // Bake soft occlusion on both sides of the weathered shell. Each facet
    // subtends a small disk, and contributes only when it faces into the
    // receiver's hemisphere. The cell index covers adjacent stations too,
    // so touching bands share the same solution even across lit windows.
    const float Cell=6.7f;
    static int Bucket(int x,int y,int z)=> (x*1024 + y)*1024 + z;
    struct Disk {
        public Vector3 p,n;
        public float r2;
        public Disk(Vector3 p,Vector3 n,float r2){
            this.p=p;this.n=n;this.r2=r2;
        }
    }
    static void Gather(Geode g,Dictionary<int,List<Disk>> store){
        for(int j=0;j<g.indices.Count;j+=3){
            int ia=g.indices[j],ib=g.indices[j+1],ic=g.indices[j+2];
            var a=g.points[ia];var b=g.points[ib];var c=g.points[ic];
            var p=(a+b+c)*(1f/3);
            var normal=Vector3.Cross(b-a,c-a);
            float r2=.1591549431f*normal.magnitude;
            // Ignore sub-facet specks and far parts of the landward slope.
            if(r2<.003f||r2>7.32f)continue;
            int hash=Bucket(FloorToInt(p.x/Cell),FloorToInt(p.y/Cell),FloorToInt(p.z/Cell));
            if(!store.TryGetValue(hash,out var list)){
                list=new List<Disk>(32);store.Add(hash,list);
            }
            list.Add(new Disk(p,Unit(normal),r2));
        }
    }
    static void Occlusion(Geode g,Dictionary<int,List<Disk>> store){
        float inv=1/(Cell*Cell);
        int known=int.MinValue;
        var bins=new List<List<Disk>>(27);
        for(int i=0;i<g.points.Count;i++){
            Vector3 p=g.points[i],n=g.normals[i];
            int x0=FloorToInt(p.x/Cell),y0=FloorToInt(p.y/Cell),z0=FloorToInt(p.z/Cell);
            int key=Bucket(x0,y0,z0);
            if(known!=key){
                bins.Clear();known=key;
                for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++)for(int l=-1;l<=1;l++){
                    if(store.TryGetValue(key+Bucket(j,k,l),out var b))bins.Add(b);
                }
            }
            float shade=0;
            for(int t=0;t<bins.Count;t++){
                var b=bins[t];
                for(int j=0;j<b.Count;j++){
                    Disk disk=b[j];
                    float x=disk.p.x-p.x;
                    float y=disk.p.y-p.y;
                    float z=disk.p.z-p.z;
                    float h=n.x*x+n.y*y+n.z*z;
                    if(h<.017f)continue;
                    float d2=x*x+y*y+z*z;
                    if(d2>=Cell*Cell)continue;
                    float facing=Abs(x*disk.n.x+y*disk.n.y+z*disk.n.z);
                    float e=1-d2*inv;
                    float s=1/(.026f+d2+disk.r2);
                    shade+=e*e*facing*h*disk.r2*s*s;
                }
            }
            Vector4 pigment=g.pigment[i];
            pigment.w=.239f+.761f/(1+2.82f*shade);
            g.pigment[i]=pigment;
        }
    }
    public static Geode[] SurveyCrust(){
        var bands=new Geode[Hollow.Count];
        var store=new Dictionary<int,List<Disk>>(8800);
        for(int i=0;i<bands.Length;i++){
            bands[i]=new Geode(i,0);
            Gather(bands[i],store);
        }
        foreach(var b in bands)Occlusion(b,store);
        return bands;
    }
}
