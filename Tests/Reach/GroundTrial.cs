using System;
using System.Diagnostics;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

public static class GroundTrial {
    static TerracesShape part=new TerracesShape();
    static Dictionary<int,int> visited=new Dictionary<int,int>();
    static TerracesShape other=new TerracesShape();
    static float delta=1e4f;
    static int fails;
    class Report {
        public readonly int level;
        public int tiles,largest,triangles,tallest;
        public int flipped,flatWedge,badV,edges,adjoining;
        public double elapsed,worstTime;
        public float badAt,maxDelta,at,offset,highest;
        public int count;
        public double sum2;
        public List<float> stats=new List<float>();
        public Report(int k){level=k;}
        void Bad(string issue,int cell,int q){
            if(fails++<14)Console.WriteLine("! "+issue+" in "+cell+" level "+level+" v "+q);
        }
        public void Record(int sector){
            var watch=Stopwatch.StartNew();
            part.Cook(sector,level);
            double t=watch.Elapsed.TotalMilliseconds;elapsed+=t;
            if(t>worstTime){worstTime=t;tallest=sector;}
            largest=Max(part.Nv,largest);triangles+=part.Nt/3;tiles++;
            var v=part.V;
            for(int i=0;i<part.Nv;i++){
                float len=v[i].n.sqrMagnitude;
                if(!(len>.999&&len<1.001&&v[i].p.sqrMagnitude<1e8)){badV++;Bad("nonfinite",sector,i);}
            }
            for(int i=0;i<part.Nt;i+=3){
                int o=part.T[i],x=part.T[i+1],y=part.T[i+2];
                var a=v[o];var b=v[x];var c=v[y];
                var norm=Vector3.Cross(b.p-a.p,c.p-a.p);
                if(norm.sqrMagnitude<1e-14){flatWedge++;Bad("flat",sector,o);}
                if(a.bed.z>.199f||b.bed.z>.199f||c.bed.z>.199f)continue;
                if(norm.y<0){flipped++;Bad("reversed top",sector,o);}
                Vector3 mid=(a.p+b.p+c.p)/3;
                float s=At(mid.x,mid.z,a.bed.x);Strip f=Cross(s);
                float u=Sqrt(mid.x*mid.x+mid.z*mid.z)-f.r;
                float expected=Rise(s,u,f);
                if(Abs(s-Field)<72)expected-=.87f*Fade(-.87f,.81f,BrookField.Edge(mid.x,mid.z));
                float d=Abs(expected-mid.y);
                if(d>maxDelta){maxDelta=d;at=s;offset=u;}
                if(Abs(u)<1.5f)highest=Max(highest,d);
                if((i%21)==0)stats.Add(d);
                sum2+=d*d;count++;
            }
            if(part.First.s==0||part.First.s==Ford+10.5f)return;
            
            other.Cook(sector-1,4);
            var r=other.Final;
            if(r.Width!=part.First.Width)Bad("seam count",sector,0);
            for(int i=0;i<r.Width;i++){
                var a=v[i];var b=other.V[r.begin+i];
                float e=(a.n-b.n).sqrMagnitude;
                if((a.p-b.p).sqrMagnitude>0||(a.bed-b.bed).sqrMagnitude>0||e>0){
                    edges++;badAt=Max(e,badAt);Bad("seam position / normals",sector,i);
                }
                adjoining++;
            }
        }
        public void Print(){
            stats.Sort();
            float at95=stats[(int)(.95*stats.Count)],at99=stats[(int)(.99*stats.Count)];
            Console.WriteLine("LOD {0} sectors {1} max V {2} avg tri {3:F0}, mean {4:F3}ms peak {5:F3} at {6}.",
                level,tiles,largest,triangles/tiles,elapsed/tiles,worstTime,tallest*16);
            Console.WriteLine("Normals {0}, flipped {1}, zero {2}, seam failures {3}/{4}, diff {5}.",
                badV,flipped,flatWedge,edges,adjoining,badAt);
            Console.WriteLine("Top {0} centroids. RMS {1:F5} m, P95 {2:F5}, P99 {3:F5}, worst {4:F5} at ({5:F3}, {6:F3}), on centre {7:F5}.",
                count,Math.Sqrt(sum2/count),at95,at99,maxDelta,at,offset,highest);
        }
    }
    public static int Main(string[] args){
        BrookField.Load();
        bool all=args.Length>0&&args[0]=="all";
        for(int j=0;j<Length-1024;j++)delta=Min(delta,Depth(j+1024)-Depth(j));
        Console.WriteLine("Vertical gap >= "+delta);
        foreach(var stop in Book) {
            int start=Clamp(stop.s/16,0,TerracesShape.Count-1);
            visited[start]=1;
            if(start>0)visited[start-1]=1;
            if(start<TerracesShape.Count-1)visited[start+1]=1;
        }
        part.Cook(1,0);
        for(int k=0;k<=TerracesShape.Last;k++){
            var r=new Report(k);
            for(int cell=0;cell<TerracesShape.Count;cell++)if(all||visited.ContainsKey(cell))r.Record(cell);
            r.Print();
        }
        return fails==0?0:1;
    }
}
