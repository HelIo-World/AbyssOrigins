using System;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using System.Diagnostics;
using System.Collections.Generic;
public static class ColdCheck {
    const string Root="Proof/LayersFlora/";
    public static int Main(){
        byte[] layout;
        using(var recorder=new StreamWriter(Root+"ColdHosts.tsv",false,new System.Text.UTF8Encoding(false))){
            layout=FrostLayout.Make("Art/LayersFlora/Saddles.tsv",(h,m,index)=>recorder.WriteLine(FormattableString.Invariant($"{index}\t{h.name}\t{m.m00:R}\t{m.m01:R}\t{m.m02:R}\t{m.m03:R}\t{m.m10:R}\t{m.m11:R}\t{m.m12:R}\t{m.m13:R}\t{m.m20:R}\t{m.m21:R}\t{m.m22:R}\t{m.m23:R}")));
        }
        File.WriteAllBytes(Root+"ColdLayout.bin",layout);
        using var r=new BinaryReader(new MemoryStream(layout));
        if(r.ReadInt32()!=0x53454349)throw new Exception("Bad header.");
        var counts=new int[9];
        var costs=new int[18];
        string[] names={"Pearl","Tiers","Hoar","Teeth","Ledge","Spines","Scales","Hearth","Fleece"};
        for(int k=0;k<18;k++){
            using var bin=new BinaryReader(File.OpenRead("Assets/Moss/LayersFlora/Mesh/"+names[k/2]+(k%2)+".meshbin"));
            bin.ReadInt32();bin.ReadInt32();
            costs[k]=bin.ReadInt32();
        }
        var core=new FrostGlen(layout,costs);
        Boughs[] lots=new Boughs[Cells];
        int index=0;
        float rim=-999,least=999,nearest=999,floating=-999,depth=-999,foul=-999;
        int f=0,x=0,flaws=0;
        float top=-999,near=-999;
        var pins=new List<Vector3>[9];
        for(int i=0;i<9;i++)pins[i]=new List<Vector3>();
        float burial=-999;
        int tested=0;
        foreach(string text in File.ReadLines(Root+"ColdPins.txt")){
            var a=text.Split(' ');
            float Read(int i)=>float.Parse(a[i],System.Globalization.CultureInfo.InvariantCulture);
            pins[int.Parse(a[0])].Add(new Vector3(Read(2),Read(3),Read(4)));
        }
        using var trace=new StreamWriter(Root+"ColdViews.tsv");
        while(r.BaseStream.Position<layout.Length){
            int id=r.ReadUInt16(),rows=r.ReadUInt16();
            for(int j=0;j<rows;j++,index++){
                int kind=r.ReadByte();r.BaseStream.Seek(40,SeekOrigin.Current);
                counts[kind]++;
                var m=core.marks[index];
                if(kind!=m.kind)throw new Exception("Corrupt roles");
                float s=At(m.p.x,m.p.z,id*32+16);
                float origin=Cross(s).r;
                float dist=Sqrt(m.p.x*m.p.x+m.p.z*m.p.z)-origin;
                float groundY=Rise(s,dist,Cross(s));
                float delta=m.p.y-groundY;
                if(Abs(s-Jets)<28)throw new Exception("Too close to hot vent.");
                if(Abs(s-Blue)<45||Abs(s-Bones)<55||Abs(s-FrostRib)<51)
                    trace.WriteLine(FormattableString.Invariant($"{index}\t{kind}\t{s:F2}\t{dist:F2}\t{delta:F2}\t{m.x.magnitude:F2}\t{m.p.x:F2}\t{m.p.y:F2}\t{m.p.z:F2}\t{m.z.x:F2}\t{m.z.z:F2}"));
                if(kind>=6){
                    foreach(Vector3 q in pins[kind]){
                        Vector3 pin=m.Pose().MultiplyPoint3x4(q);
                        float t=At(pin.x,pin.z,s);
                        var a=Cross(t);
                        float y=Rise(t,Sqrt(pin.x*pin.x+pin.z*pin.z)-a.r,a);
                        float gap=pin.y-y;
                        burial=Max(burial,gap);
                        tested++;
                    }
                }
                float worst=-999;
                int N=kind<3?4:kind<6?13:5;
                for(int k=-N;k<=N;k++){
                    for(int l=-1;l<=1;l++){
                        float side=kind<3?.45f:kind<6?.889f:.44f;
                        float z=kind<3?(l<0?-.228f:l*.421f):kind<6?(l<0?-.226f:l*.584f):l*.194f;
                        Vector3 v=m.p+m.x*(side*k/N)+m.z*z;
                        float u=At(v.x,v.z,s);
                        Strip a=Cross(u);
                        float q=Sqrt(v.x*v.x+v.z*v.z)-a.r;
                        float free=Min(q+a.l,a.h-q)-.49f;
                        if(kind<6){
                            int sector=(int)(u/32);
                            for(int h=sector-1;h<=sector+1;h++)
                                free=(lots[h]??=new Boughs(h)).Space(v.x,v.z,free);
                            worst=Max(free,worst);
                            if(kind<3)foul=Max(foul,free);else rim=Max(rim,free);
                        }else{
                            float dh=v.y-Rise(u,q,a);
                            if(dh>floating){floating=dh;f=index;}
                            depth=Max(depth,-dh);
                            // Full height includes the soft flower and grasses.
                            top=Max(top,dh+.041f*m.y);
                            near=Max(near,dh+.074f*m.y);
                            nearest=Min(nearest,Abs(q));
                        }
                    }
                }
                if(worst>.001f){flaws++;x=index;}
                least=Min(least,Abs(dist));
            }
        }
        Console.WriteLine("by parts "+string.Join(", ",counts));
        Console.WriteLine($"anchors worst clearance {foul:F4} m; inner rim {rim:F4} m; protrusions {flaws} at {x}.");
        Console.WriteLine($"flakes: closest to center {nearest:F3} m; high {floating:F4} at {f}; low {-depth:F4} m; exposed stone < {top:F4}, soft tips < {near:F4}");
        Console.WriteLine($"Verified {tested} flake and leaf roots on both levels; highest support vertex {burial:F5} m relative to bank.");
        int frames=0,draws=0,peak=0,peakS=0,visible=0,full=0,peakFull=0;double avg=0;
        var timer=Stopwatch.StartNew();
        Plane[] planes=new Plane[6];
        for(int s=ColdStart-22;s<ShoreStart+27;s++){
            if(s>ColdEnd+30&&s<ForestStart-55)continue;
            Vector3 pos=Surface(s)+Vector3.up*1.38f;
            core.Cull(pos,null);
            if(core.Triangles>peakFull){peakFull=core.Triangles;full=s;}
            for(int j=0;j<5;j++){
                float a=Angle(s)+PI*j*.417f;
                Vector3 look=new Vector3(Sin(a),-.28f,Cos(a)).normalized;
                Vector3 side=Vector3.Cross(Vector3.up,look).normalized,up=Vector3.Cross(look,side);
                planes[0]=new Plane(look*.976f+side,pos);
                planes[1]=new Plane(look*.976f-side,pos);
                planes[2]=new Plane(look*.584f+up,pos);
                planes[3]=new Plane(look*.584f-up,pos);
                planes[4]=new Plane(look,pos);
                planes[5]=new Plane(-look,pos+look*66);
                core.Cull(pos,planes);avg+=core.Triangles;
                if(core.Triangles>peak){peak=core.Triangles;peakS=s;}
                visible=Max(visible,core.Count);
                draws=Max(draws,core.Draws);
                frames++;
            }
        }
        Console.WriteLine($"{frames} views; avg {avg/frames:F0} tris, peak {peak} at {peakS} vs no frustum {peakFull} at {full}; up to {visible} objects and {draws} calls. {timer.Elapsed.TotalMilliseconds*1000/frames:F2} us incl. observer and extra 360 checks.");
        if(tested==0||burial>0||peak>FrostGlen.Budget||draws>6||flaws!=0||floating>.014f||top>.048f||nearest<1.66f)throw new Exception("Envelope breach.");
        Console.WriteLine("Cold shoulders and limits OK.");
        return 0;
    }
}