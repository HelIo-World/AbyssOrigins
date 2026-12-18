using System;
using System.Threading;
using System.Diagnostics;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using static TerracesShape;

public sealed class StreamTrail {
    readonly int[] faces=new int[Count],vertices=new int[Count];
    readonly TerracesLoader ground;
    int tris,verts,largest,peak,total,instant;
    double worstWait,worstFirst,avgWait,firstTotal;
    void Issue(TerracesShape data){
        int i=data.Cell;
        tris+=data.Nt/3-faces[i];verts+=data.Nv-vertices[i];
        faces[i]=data.Nt/3;vertices[i]=data.Nv;
        largest=Max(largest,tris);peak=Max(peak,verts);
        total++;
    }
    void Clear(int i){
        tris-=faces[i];verts-=vertices[i];
        faces[i]=vertices[i]=0;
    }
    StreamTrail(){ground=new TerracesLoader(Issue,Clear);}
    void Seek(float s,bool settle,float far=420){
        Vector3 p=Surface(s);
        var watch=Stopwatch.StartNew();
        ground.Update(p,s,far);
        var t=watch.Elapsed.TotalMilliseconds;
        int centre=Min(Count-1,(int)(s/Span));
        for(int i=Max(0,centre-1);i<=Min(Count-1,centre+1);i++){
            float arc=Max(0,Abs((i+.5f)*Span-s)-.5f*Span);
            if(arc<=4&&ground.Current(i)<0)throw new InvalidOperationException("Cold hole");
            if(arc<=4&&ground.Current(i)>1)throw new InvalidOperationException("Coarse boot");
        }
        if(!settle)return;
        instant++;
        firstTotal+=t;
        worstFirst=Math.Max(t,worstFirst);
        while(!ground.Settled){
            if(watch.Elapsed.TotalSeconds>25)throw new TimeoutException("Left "+ground.Waiting);
            Thread.Sleep(2);
            ground.Update(p,s,far);
        }
        int cells=0,near=0;
        for(int i=0;i<Count;i++){
            var state=ground.Current(i);
            if(state!=ground.Desired(i))throw new InvalidOperationException("Stale LOD");
            if(state<0)continue;
            if(faces[i]==0)throw new InvalidOperationException("Missing hill");
            cells++;if(state==0)near++;
        }
        if(cells!=ground.Active||near==0)throw new InvalidOperationException("Active count");
        double full=watch.Elapsed.TotalMilliseconds;
        avgWait+=full;worstWait=Math.Max(worstWait,full);
        Console.WriteLine("s {0,6:F0}, live {1,3}, tier-0 {2}, tris {3,6}, V {4,6}, first {5,6:F1}ms full {6,7:F1}ms",s,cells,near,tris,verts,t,full);
    }
    void Run(){
        try{
            for(int i=0;i<27;i++)Seek(Book[i].s,true);
            for(int i=0;i<54;i++){
                float s=Book[(i*17+3)%27].s;
                Seek(s,false,190+i%7*37);
            }
            for(int i=-57;i<=57;i++){
                Seek(Ford+i*1.7f,false,175);
                Thread.Sleep(1);
            }
            Seek(Ford+97,true,175);
            Seek(Hut,true,272);
            Console.WriteLine($"{instant} settles; cold avg {firstTotal/instant:F2} peak {worstFirst:F2}ms, warm avg {avgWait/instant:F2} peak {worstWait:F2}ms");
            Console.WriteLine($"{total} uploads, {ground.Immediate} startup, {ground.Rejected} retired. peak {peak} vertices {largest} triangles, {(peak*40+largest*6)/1048576.0:F2} MiB mesh.");
            if(ground.Uploads!=total)throw new InvalidOperationException("Upload count");
            Seek(Bath,false);
        }finally{
            ground.Dispose();ground.Dispose();
        }
    }
    public static void Main(){BrookField.Load();new StreamTrail().Run();}
}
