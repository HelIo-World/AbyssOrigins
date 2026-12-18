using System;
using UnityEngine;
using static System.Math;
sealed class Plots:IFourthSoil{
    readonly FourthBeds beds=new FourthBeds();
    public float lift;
    public bool wet;
    int calls,writes,frames;
    public int Soil(float x,float z,out float y,out float f){
        calls++;
        f=wet||x*x+z*z<3.12f?0:.85f;
        y=.15f*x-.06f*z+lift;
        return f<.1f?0:x>0?7:2;
    }
    public Vector3 Up(float x,float z)=>new Vector3(-.15f,1,.06f).normalized;
    void Push(int slot,int n,Vector4[] data){
        writes++;
        var t=beds.tiles[slot];
        if(t.Slot!=slot||t.sites==0||t.divisions!=n)throw new Exception("Incorrect data slot.");
        int start=0;
        for(int j=0;j<=n;j++)for(int i=0;i<=n;i++){
            float x=t.x*4+4f*i/n,z=t.z*4+4f*j/n;
            Vector4 v=data[start++];
            if(v.z<=0)continue;
            if(Abs(v.x-(.15f*x-.06f*z+lift))>.0001||v.z!=(x>0?7:2))throw new Exception("Height or stratum.");
            if(v.x>t.top||v.x<t.bottom)throw new Exception("Bounds.");
        }
    }
    readonly bool[] active=new bool[FourthBeds.Max];
    void Inspect(Vector3 f,int budget){
        frames++;
        writes=0;calls=0;
        beds.Tick(f,this,Push,budget);
        if(calls!=beds.Calls||writes!=beds.Changed||calls>budget+FourthBeds.Block-1)throw new Exception("Time slicing.");
        Array.Clear(active,0,active.Length);
        for(int i=0;i<beds.PlotCount;i++){
            int slot=beds.around[i];if(active[slot])throw new Exception("Duplicate plot.");
            active[slot]=true;
            var t=beds.tiles[slot];
            int dx=t.x-(int)Floor(f.x*.25f),dz=t.z-(int)Floor(f.z*.25f);
            if(dx*dx+dz*dz>400||t.Slot!=slot||Abs(t.focusY-f.y)>80)throw new Exception("Stale plot.");
        }
        foreach(var t in beds.tiles){
            if(t.divisions==0||t.sites==0)continue;
            int dx=t.x-(int)Floor(f.x*.25f),dz=t.z-(int)Floor(f.z*.25f);
            if(dx*dx+dz*dz<=400&&!active[t.Slot])throw new Exception("Missed plot.");
        }
    }
    void Run(){
        Vector3 f=new Vector3(-.03125f,0,-.0625f);
        const int budget=2540;
        int setup=0;
        do{
            Inspect(f,frames==0?11000:budget);setup+=calls;
        }while(!beds.Settled&&frames<150);
        if(!beds.Settled||!beds.HasGarden)throw new Exception("Cold start.");
        Console.WriteLine("First fill: {0} frames, {1} samples, {2} cells.",frames,setup,beds.PlotCount);
        int steady=0,updates=0;
        for(int i=0;i<4000;i++){
            Inspect(f,budget);
            if(i==0&&calls!=0)throw new Exception("Repeated queries.");
            if(calls!=0)updates++;
            steady+=calls;
            f.x+=.0375f;f.z-=.0275f;
        }
        Console.WriteLine("4000 moving ticks: {0} streamed frames, {1} queries ({2:0.0} per tick).",updates,steady,steady/4000f);
        lift=f.y=-480;
        Inspect(f,budget);
        if(calls==0)throw new Exception("Cannot change altitude.");
        for(int i=0;i<beds.PlotCount;i++)if(beds.tiles[beds.around[i]].top>f.y+80)throw new Exception("Old turn.");
        do{Inspect(f,budget);}while(!beds.Settled);
        lift=f.y=210;
        wet=true;
        do{Inspect(f,budget);}while(!beds.Settled);
        if(beds.PlotCount!=0)throw new Exception("Water plants.");
        // The same camera path may enter a new turn over many small frames.
        // This must recover even if the cached previous turn was all water.
        wet=false;
        for(int i=1;i<=162;i++){lift=f.y=210f-i*.5f;Inspect(f,budget);}
        do{Inspect(f,budget);}while(!beds.Settled);
        if(beds.PlotCount==0)throw new Exception("Previous water band never cleared.");
        for(int i=1;i<=180;i++){
            lift=f.y=129f-i*.5f;
            f.z-=.15f;
            Inspect(f,budget);
        }
        do{Inspect(f,budget);}while(!beds.Settled);
        Console.WriteLine("Dry/wet, negative coordinates, persistent residency, Y jumps, cumulative descent, no duplicate cells: PASS.");
    }
    static void Main()=>new Plots().Run();
}