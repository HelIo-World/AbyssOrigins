using System;
using System.IO;
using System.Collections.Generic;
using System.Diagnostics;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Independent checks against real near / far vertices AND interior points
// on long faces. Retain the outermost sample in each local cell, then take
// it through the renderer transform and the three actual game queries.
static class Crossings {
    static readonly string[] types={"Crooked","Spiral","Chute","Elder","Vault","Crystal","Slate","Spore","Lichen","Marker","Resting","Tide","Wave","Fossil"};
    static readonly FourthGround world=new(0);
    static StreamWriter log,holes;
    static bool brief;
    static long total,feet,lens,blocked,badCamera,side,plots,plants;
    static readonly int[] zones=new int[16];
    static int failures;
    static void Say(string line){Console.WriteLine(line);log.WriteLine(line);log.Flush();}
    static void Require(bool ok,string message){if(!ok&&failures++<9)Say("FAIL "+message);}
    static float Space(int page,Vector3 p,float gap){
        for(int i=Max(0,page-1);i<=Min(Cells-1,page+1);i++)gap=world.Lot(i).Space(p.x,p.z,gap);
        return gap;
    }
    static bool Hit(int page,Vector3 p){
        for(int i=Max(0,page-1);i<=Min(Cells-1,page+1);i++)if(world.Lot(i).Hits(p,.112f))return true;
        return false;
    }
    static Vector3[] SurfacePoints(string id){
        using var f=new BinaryReader(File.OpenRead("Assets/Moss/Goblet/Mesh/"+id+".meshbin"));
        if(f.ReadInt32()!=0x3148534d)throw new InvalidDataException(id);
        int n=f.ReadInt32(),faces=f.ReadInt32(),stride=f.ReadInt32();
        var points=new Dictionary<long,Vector3>();
        float factor=brief?2.3f:9;
        void Record(Vector3 p){
            if(p.y< -3.7f||p.y>10) return;
            long cell=FloorToInt(factor*p.x)+2048L*FloorToInt(factor*p.z)+4194304L*FloorToInt(factor*.82f*p.y);
            if(!points.TryGetValue(cell,out var q)||q.sqrMagnitude<p.sqrMagnitude)points[cell]=p;
        }
        var vertices=new Vector3[n];
        for(int i=0;i<n;i++){
            Vector3 p=vertices[i]=new(f.ReadSingle(),f.ReadSingle(),f.ReadSingle());
            f.BaseStream.Seek(stride-12,SeekOrigin.Current);
            Record(p);
        }
        for(int i=0;i<faces;i++){
            var a=vertices[f.ReadInt32()];var b=vertices[f.ReadInt32()];var c=vertices[f.ReadInt32()];
            float length=Max((a-b).sqrMagnitude,Max((b-c).sqrMagnitude,(a-c).sqrMagnitude));
            if(length<.031f)continue;
            Record((a+b+c)/3);
            if(!brief&&length>.11f){Record((a+b)*.5f);Record((b+c)*.5f);Record((a+c)*.5f);}
        }
        var result=new Vector3[points.Count];
        points.Values.CopyTo(result,0);
        return result;
    }
    static void Probe(string name,int detail){
        string id=detail==0?name:name+"Far";
        var pts=SurfacePoints(id);
        int count=0,off=0,moved=0,touched=0,contacts=0,clips=0,seen=0,worstPlot=-1;
        float worst=-999,closest=999,station=0;
        for(int page=0;page<Cells;page++){
            var lot=world.Lot(page);
            void One(Boughs.Plant p,bool satellite){
                if(p.name!=name)return;
                count++;
                if(satellite)off++;
                var m=Ornaments.Planted(p,page);
                float near=At(p.p.x,p.p.z,page*Step+Step*.5f);
                if(detail==0)zones[Zone(near)]++;
                int lost=0;
                foreach(var q in pts){
                    var v=m.MultiplyPoint3x4(q);
                    float t=At(v.x,v.z,near);
                    if(t<.75f||t>Length-.75f)continue;
                    var a=Cross(t);
                    float u=Sqrt(v.x*v.x+v.z*v.z)-a.r;
                    float gap=Min(a.l+u,a.h-u)-.49f;
                    if(gap<.015f)continue;
                    int cell=(int)(t/Step);
                    float ground=FourthGround.Sample(v.x,v.z,t,u,a);
                    float h=v.y-ground;
                    if(h<.102f||h>5.88f)continue;
                    if(Abs(page-cell)>1)moved++;
                    bool eye=true;
                    // Sparse rays above the walked body and every fifth
                    // shoulder. Feet check every sampled body contact.
                    if(h>1.68f||(contacts&3)==0){
                        seen++;eye=Hit(cell,v);
                        if(!eye)clips++;
                    }
                    if(h<=1.68f){
                        contacts++;
                        gap=Space(cell,v,gap);
                        if(Abs(u)<closest)closest=Abs(u);
                        if(gap>worst){worst=gap;station=t;worstPlot=page;}
                    }else gap=-1;
                    if(gap>=0||!eye){
                        if(lost++<3)holes.WriteLine($"{id}\t{page}\t{cell}\t{t:F3}\t{u:F3}\t{h:F3}\t{gap:F5}\t{eye}\t{v.x:F4}\t{v.y:F4}\t{v.z:F4}\t{satellite}");
                    }
                }
                if(lost>0)touched++;
            }
            foreach(var p in lot.plants)One(p,false);
            foreach(var p in lot.satellites)One(p,true);
        }
        long raw=(long)count*pts.Length;
        total+=raw;feet+=contacts;lens+=seen;blocked+=touched;badCamera+=clips;side+=moved;
        if(detail==0)plants+=count;
        holes.Flush();
        Say($"{id,-11} sites {count,5} incl. {off,4} trim   samples {raw,10} body {contacts,9} lens {seen,9}  worst {worst,8:F4} @ {station,9:F2} p{worstPlot}  inner {closest,5:F2}  escaped {touched} camera {clips} outside 3 plots {moved}");
        Require(touched==0&&clips==0,id+" misses");
    }
    static void Route(){
        float least=9,grade=0,width=999,off=0;
        var last=Surface(1);
        int rows=0,clear=0;
        var timer=Stopwatch.StartNew();
        for(int step=10;step<Length*10-10;step++){
            float s=.1f*step;
            var p=Surface(s);world.Follow(p);
            float gap=world.Clearance(p.x,p.z);
            Require(gap>=0,"center "+s+" "+gap);
            float y=world.Height(p.x,p.z);
            var d=p-last;last=p;
            grade=Max(grade,Abs(d.y)/Max(.001f,Sqrt(d.x*d.x+d.z*d.z)));
            least=Min(least,gap);
            off=Max(off,Abs(y-p.y));
            if(step%5==0){
                int page=(int)(s/Step);
                float all=2.6f;
                for(int i=-4;i<=4;i++) {
                    var q=Surface(s,i*.19f);
                    float k=Space(page,q,2);
                    all=Min(all,k);clear++;
                }
                width=Min(width,all);
                Require(all>0,"shoulder +-0.76 "+s+" "+all);
            }
            rows++;
        }
        timer.Stop();
        Say($"Travel {rows} center, gap >= {least:F4}, grade peak {grade:F4}, height error {off:F6}. {clear} +/-0.76m root lane probes min {width:F5}. {timer.Elapsed.TotalMilliseconds:F1} ms.");
        Require(off<.018f,"height");
        for(int i=0;i<Book.Length;i++){
            var p=Stop(i);
            var g=new FourthGround(Book[i].s);
            Require(g.CanStand(p),"stop "+i);
        }
        var home=new FourthGround(Hut);
        int traversed=0;
        float tight=99;
        foreach(var path in new[]{new[]{new Vector2(0,-14),new(0,-5.6f),new(0,0),new(0,4.2f),new(1.5f,5.69f),new(2.68f,6.95f),new(5.8f,10.3f),new(4,14),new(0,17),new(0,21.5f)},new[]{new Vector2(-2.52f,3.55f),new(5.5f,3.55f)}}){
            for(int i=1;i<path.Length;i++)for(int j=0;j<=128;j++){
                var v=Vector2.Lerp(path[i-1],path[i],j/128f);
                var p=Local(Door,Hut,v.x,v.y);
                float y=home.Height(p.x,p.z);
                Require(home.CanStand(p)&&(j==0||Abs(y-last.y)<=.21f),"home "+i+" "+j+" gap "+home.Clearance(p.x,p.z));
                tight=Min(tight,home.Clearance(p.x,p.z));
                last.y=y;traversed++;
            }
        }
        Say($"Stops {Book.Length}, home {traversed} including arch and bier, min {tight:F4} m.");
    }
    static int Main(string[] args){
        System.Threading.Thread.CurrentThread.CurrentCulture=System.Globalization.CultureInfo.InvariantCulture;
        brief=args[1]=="brief";
        using var info=new StreamWriter(Path.Combine(args[0],"Report.txt"));
        using var csv=new StreamWriter(Path.Combine(args[0],"Protrusions.tsv"));
        log=info;holes=csv;
        holes.WriteLine("model\towner\tcell\tstation\tlateral\theight\tgap\tcamera\tx\ty\tz\tsatellite");
        var watch=Stopwatch.StartNew();
        Route();
        foreach(string name in types)for(int level=0;level<2;level++)Probe(name,level);
        for(int i=0;i<Cells;i++)if(world.Lot(i).plants.Count>0)plots++;
        Say($"By zone: {string.Join(", ",zones)}");
        Say($"Plots {Cells} ({plots} populated), {plants} solids, {total} samples, {feet} body and {lens} camera probes, {blocked} failed LOD instances, {badCamera} camera misses, {side} beyond owner +/-1.");
        Say($"Elapsed {watch.Elapsed.TotalSeconds:F2} s in offline Mono; failures {failures}.");
        return failures>0?1:0;
    }
}
