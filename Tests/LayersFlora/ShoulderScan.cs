using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

// A read-only report on the original hosts, independent of the bank plants.
// Project real mesh vertices onto the local traversable area. Sample near
// and far geometry after all per-plant adjustments; ignore low turf.
static class ShoulderScan {
    static readonly string[] species={"Crooked","Spiral","Slate","Chute","Crystal","Elder"};
    static readonly Boughs[] lots=new Boughs[Cells];
    static Boughs Plot(int n)=>lots[n]??(lots[n]=new Boughs(n));
    static List<Vector3> Samples(string name){
        using var f=new BinaryReader(File.OpenRead("Assets/Moss/Goblet/Mesh/"+name+".meshbin"));
        f.ReadInt32();int n=f.ReadInt32();f.ReadInt32();f.ReadInt32();
        var points=new Dictionary<int,Vector3>();
        for(int i=0;i<n;i++){
            Vector3 p=new Vector3(f.ReadSingle(),f.ReadSingle(),f.ReadSingle());
            f.BaseStream.Seek(28,SeekOrigin.Current);
            if(p.y<-.4f||p.y>4.65f)continue;
            int key=FloorToInt(9*p.x)+512*FloorToInt(9*p.z)+262144*FloorToInt(7*p.y);
            if(!points.TryGetValue(key,out var v)||v.sqrMagnitude<p.sqrMagnitude)points[key]=p;
        }
        return new List<Vector3>(points.Values);
    }
    public static int Main(){
        using var trace=new StreamWriter("Proof/LayersFlora/ShoulderSurvey.tsv");
        trace.WriteLine("model\tstation\tlat\theight\tclearance\tx\ty\tz\tindex");
        foreach(string name in species)for(int level=0;level<2;level++){
            string key=name+(level==0?"":"Far");
            var local=Samples(key);
            float maxGap=0,inner=999,station=0;
            int total=0,near=0,issues=0,large=0;
            for(int n=ColdStart/Step;n*Step<ShoreStart;n++){
                if(n*Step>=ColdEnd&&(n+1)*Step<=ForestStart)continue;
                int pidx=-1;
                foreach(var item in Plot(n).plants){
                    pidx++;
                    if(item.name!=name)continue;
                    var m=Ornaments.Planted(item,n);
                    float s=At(item.p.x,item.p.z,n*32+16);
                    int zone=Zone(s);
                    if(zone!=6&&zone!=8&&zone!=9)continue;
                    total++;
                    float gap=0,minSide=999;
                    Vector3 hit=default;
                    float above=0,at=0,ax=0;
                    foreach(var pt in local){
                        Vector3 v=m.MultiplyPoint3x4(pt);
                        float t=At(v.x,v.z,s);
                        var a=Cross(t);
                        float u=Sqrt(v.x*v.x+v.z*v.z)-a.r;
                        float free=Min(a.l+u,a.h-u)-.49f;
                        if(free<.015f)continue;
                        float h=v.y-Rise(t,u,a);
                        if(h<.145f||h>1.215f)continue;
                        int cell=(int)(t/32);
                        for(int i=cell-1;i<=cell+1&&free>.015f;i++)free=Plot(i).Space(v.x,v.z,free);
                        if(free<.015f)continue;
                        minSide=Min(minSide,Abs(u));
                        if(free>gap){gap=free;hit=v;above=h;at=t;ax=u;}
                    }
                    if(gap<=0)continue;
                    issues++;
                    if(gap>.2f)large++;
                    if(minSide<1.32f)near++;
                    if(minSide<inner){station=s;inner=minSide;}
                    maxGap=Max(maxGap,gap);
                    trace.WriteLine(FormattableString.Invariant($"{key}\t{at:F3}\t{ax:F3}\t{above:F3}\t{gap:F3}\t{hit.x:F3}\t{hit.y:F3}\t{hit.z:F3}\t{pidx}"));
                }
            }
            Console.WriteLine($"{key} {issues}/{total} extend > 15 mm, {large} > 20 cm; max {maxGap:F2} m, {near} within 1.32 m of center; nearest {inner:F2} at {station:F1}.");
        }
        return 0;
    }
}