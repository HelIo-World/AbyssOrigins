using System;
using System.Diagnostics;
using UnityEngine;
using static System.Math;
using static Descent;

// Exercise the production soil and the production stream together.
// Half a station per step is faster than ordinary play; orientation, paths
// and the turns around the shaft are still the game's original coordinates.
public static class Traverse {
    static readonly FourthGround soil=new FourthGround(0);
    static readonly FourthBeds garden=new FourthBeds();
    static readonly Vector4[][] cache=new Vector4[FourthBeds.Max][];
    static readonly int[] districts=new int[11];
    static readonly FourthBeds.Batch batch=new FourthBeds.Batch();
    static readonly int[] sequence=new int[FourthBeds.Max*FourthBeds.Block];
    static long writes,calls,checks,bad;
    static int pass,batches,samples,nearPlates,nearHanging;
    static void Capture(int i,int n,Vector4[] rows){
        if(cache[i]==null)cache[i]=new Vector4[FourthBeds.Block];
        int count=(n+1)*(n+1);
        Array.Copy(rows,cache[i],count);
        for(int j=0;j<count;j++)districts[(int)rows[j].z]++;
        batch.Push(i,n,rows);
        writes++;
    }
    static int Advance(Vector3 p){
        int budget=garden.PlotCount==0?11000:2540;
        batch.count=0;
        garden.Tick(p,soil,Capture,budget);
        pass++;
        if(batch.count!=0)batches++;
        samples+=batch.count;
        for(int n=0;n<batch.count;n++){
            var v=batch.points[n];
            int key=(int)v.w;
            if(key<0||key>=sequence.Length||sequence[key]==pass)throw new Exception("Bad scatter slot.");
            sequence[key]=pass;
            var q=cache[key/FourthBeds.Block][key%FourthBeds.Block];
            if(q.w>.5f){
                var slot=key/FourthBeds.Block;
                ref var cell=ref garden.tiles[slot];
                int index=key%FourthBeds.Block,size=cell.divisions+1;
                var x=4*cell.x+(4f*(index%size))/cell.divisions;
                var z=4*cell.z+(4f*(index/size))/cell.divisions;
                float s=At(x,z,soil.Station);
                if(!Mycelium(s,1.79f))throw new Exception("Spore mark outside a colony at "+s);
                if(Abs(s-Plates)<76)nearPlates++;else nearHanging++;
            }
            if(v.x!=q.x||v.y!=q.y||v.z!=q.z||2*(v.w-key)!=q.w)throw new Exception("Mismatched soil update.");
        }
        calls+=garden.Calls;
        if(garden.Calls>budget+FourthBeds.Block)throw new Exception("Submission too large.");
        return garden.Calls;
    }
    static void Validate(Vector3 p){
        // Compare the cached nearest 3 by 3 plots to the exact soil at
        // the same world-point. Include empty plots, water and cliff edges.
        int x0=(int)Floor(p.x/4),z0=(int)Floor(p.z/4);
        for(int z=z0-1;z<=z0+1;z++)for(int x=x0-1;x<=x0+1;x++){
            int slot=FourthBeds.Index(x,z);
            ref var tile=ref garden.tiles[slot];
            if(!tile.Owns(x,z)||tile.divisions!=16)throw new Exception("Near plot under-resolved at "+soil.Station);
            for(int v=0;v<=16;v+=4)for(int u=0;u<=16;u+=4){
                int layer=soil.Soil(x*4+u*.25f,z*4+v*.25f,out float y,out float fertility);
                Vector4 sample=tile.sites==0?Vector4.zero:cache[slot][v*17+u];
                bool empty=layer==0||fertility<=0||Abs(y-p.y)>80;
                bool error=empty?sample.z!=0:
                    (int)sample.z!=layer||Abs(sample.x-y)>.0004f||Abs(sample.y-fertility)>.0004f;
                checks++;
                if(error&&++bad<5)Console.WriteLine("Gap {0} {1}/{2} y={3:F3}/{4:F3}",soil.Station,layer,sample.z,y,sample.x);
            }
        }
    }
    public static void Main(){
        var clock=Stopwatch.StartNew();
        int peak=0,busiest=0,busiestAt=0,idle=0,visits=0,slots=0,budget=0;
        float inner=float.MaxValue,minAt=0;
        for(int k=0;k<=Length*2;k++){
            float s=k*.5f;
            Vector3 p=Surface(s);
            soil.Follow(p);
            if(Abs(s-soil.Station)>.005f)throw new Exception("Wrong spiral.");
            var strip=Cross(s);
            if(p.y>=-1124&&strip.r-strip.l<inner){inner=strip.r-strip.l;minAt=s;}
            int n=Advance(p);
            if(k==0){
                while(!garden.Settled&&++budget<20)Advance(p);
                if(!garden.Settled)throw new Exception("Never populated.");
            }
            if(n==0)idle++;
            if(n>peak)peak=n;
            if(busiest<garden.PlotCount){busiest=garden.PlotCount;busiestAt=k;}
            for(int j=0;j<garden.PlotCount;j++){
                ref var t=ref garden.tiles[garden.around[j]];
                if(t.sites==0)throw new Exception("Empty upload.");
                if(t.flight>0)visits++;
                slots++;
            }
            if((k&3)==0)Validate(p);
        }
        Console.WriteLine("Route {0}, warm frames {1}, no query frames {2}, peak {3}",Length,budget+1,idle,peak);
        Console.WriteLine("Queries {0} uploads {1}, average {2:F1} active plots, peak {3} at {4:F1}",calls,writes,
            slots/(Length*2f+1),busiest,busiestAt*.5);
        Console.WriteLine("District samples {0} / flights {1}",string.Join(",",districts),visits);
        Console.WriteLine("Minimum inner radius {0:F3} at {1:F2}",inner,minAt);
        Console.WriteLine("Independent reprobes {0}, invalid {1}, total {2:F1}s",checks,bad,clock.Elapsed.TotalSeconds);
        Console.WriteLine("Uploads {0} instead of {1}, unique writes {2}, batch maximum {3}",batches,writes,samples,batch.points.Length);
        if(bad>0||inner<95.5f)throw new Exception("Ground agreement.");
        // The sealed crystal gallery must never send any fertile samples.
        if(districts[5]!=0)throw new Exception("Vegetation in the crystal cave.");
        for(int i=1;i<=10;i++)if(i!=5&&districts[i]==0)throw new Exception("No area "+i);
        Console.WriteLine("Spore corners, Plates {0} and Hanging {1}; bare gallery {2}",nearPlates,nearHanging,districts[5]);
        if(nearPlates==0||nearHanging==0)throw new Exception("Empty fungus pocket.");
    }
}