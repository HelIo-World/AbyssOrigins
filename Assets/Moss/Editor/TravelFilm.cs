using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

public static partial class LayerReview {
    readonly struct Leg {
        public readonly int id,hero,frames;
        public readonly float face,from,to,pitch,climb,walk,range,x,z;
        public readonly bool sprint;
        // x,z optional coordinates within the tree house in metres from the door.
        public Leg(int site,int hero,int frames,float face,float pan,float tilt,float rise,float seconds=0,bool sprint=false,float range=4.16f,float x=0,float z=-100){
            id=site;this.hero=hero;this.frames=frames;this.face=face;from=face-pan*.5f;to=face+pan*.5f;
            pitch=tilt;climb=rise;this.range=range;walk=seconds;this.sprint=sprint;this.x=x;this.z=z;
        }
    }
    static Leg[] Itinerary()=>new Leg[]{
        new(0,1,96,-3,12,12,-17,4,true),
        new(1,1,114,-86,29,8,22,.87f),
        new(2,2,77,-91,-26,4,-6,1.76f),
        new(3,0,78,-77,22,0,-11,1.51f),
        new(4,0,70,-64,19,6,-12,1.69f),
        new(5,2,112,-55,-38,8,-19,1.24f),
        new(6,1,74,-26,22,4,-10,2.3f,true),
        new(7,1,98,90,-25,10,-13,3.5f),
        new(8,0,95,90,16,-8,-3,3.9f,true,4.48f),
        new(8,0,135,90,0,-10,13,4.5f,true,3.09f,0,-5.89f),
        new(8,0,131,36,-74,4,3,0,false,2.39f,0,3.55f),
        new(8,0,102,89,-21,7,-2,2.21f,false,3.78f,0,17.8f),
        new(9,2,81,64,24,7,-16,2.72f,true),
        new(10,2,103,-4,29,23,-21,4,true),
        new(11,1,97,75,-26,10,-20,2.3f),
        new(12,1,74,-63,-24,3,-12,1.5f),
        new(13,2,75,56,25,4,-13,2.75f,true),
        new(14,2,111,-10,36,7,-10,3.5f,true,3.49f),
        new(15,0,104,-64,34,7,-20,3.6f),
        new(16,1,89,-91,15,0,-5,2.95f,true),
        new(17,1,148,-49,45,11,-11,4.93f,true,4.5f),
        new(18,2,87,-38,-24,3,-16,2.11f),
        new(19,2,102,-1,18,8,-17,3.4f,true),
        new(20,1,89,-17,-31,6,-17,3.1f,true),
        new(21,1,81,8,20,-1,-10,3,true),
        new(22,0,88,-50,-32,10,-12,2.36f),
        new(23,0,107,70,29,8,-12,2.6f,true),
        new(24,2,87,-45,-32,6,-16,2.93f,true),
        new(25,2,114,-70,-25,4,17,1.18f),
        new(26,1,138,-99,41,19,-20,.93f,false,4.38f)
    };
    static void StartLeg(GalleryWalk g,in Leg leg){
        Land(g,leg.id,leg.hero);
        var p=Stop(leg.id);
        float s=Book[leg.id].s;
        if(leg.z>-90){
            p=Local(Door,Hut,leg.x,leg.z);
            var soil=new FourthGround(s);
            p.y=soil.Height(p.x,p.z);
        }
        g.Surveying(p,s,Yaw(s)+leg.face,leg.pitch,leg.range);
        Fill(g);
        // Establish the new framing before recording. No movement or world
        // travel between shots is included in the time of the following shot.
        g.Drive(default,false,new Vector2(leg.from-leg.face,.001f),0,0);
        for(int n=0;n<7;n++)g.Drive(default,false,default,0,1f/30);
        Fill(g);
    }
    static void StepLeg(GalleryWalk g,in Leg leg,int frame){
        float u=Ease((frame+1f)/leg.frames)-Ease(frame/(float)leg.frames);
        var orbit=new Vector2((leg.to-leg.from)*u,leg.climb*u);
        float yaw=(Yaw(Book[leg.id].s)+leg.face-g.Bearing-orbit.x)*Deg2Rad;
        var stick=frame<leg.walk*30?new Vector2(Sin(yaw),Cos(yaw)):default;
        g.Drive(stick,leg.sprint,orbit,0,1f/30);
    }
    public static void Journey(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.016f);
        try{
            var plan=Itinerary();
            string cuts=Studio.flag("CUTS","all");
            if(cuts!="all")plan=Array.ConvertAll(cuts.Split(','),s=>plan[int.Parse(s)]);
            var records=new List<string>{"frame\tcount\tsite\tdepth\tlabel\thero"};
            int length=0;
            foreach(var row in plan){
                var b=Book[row.id];
                records.Add($"{length}\t{row.frames}\t{row.id}\t{b.depth}\t{b.label}\t{row.hero}");
                length+=row.frames;
            }
            File.WriteAllLines(Studio.proof+"/route.tsv",records);
            if(Studio.flag("FILM","0")!="1"){
                int at=0;
                for(int k=0;k<plan.Length;k+=5){
                    int start=k;
                    Plate.Print(cam,"walk-"+(k/5),528,297,3,Min(5,plan.Length-k),i=>{
                        var row=plan[start+i/3];int j=i%3;
                        if(j==0){StartLeg(g,row);at=0;}
                        int end=j==2?row.frames:j==1?row.frames/2:2;
                        while(at<end)StepLeg(g,row,at++);
                    });
                }
                return;
            }
            int cut=0,frame=0;
            int width=int.Parse(Studio.flag("WIDTH","1440"));
            string destination=Path.GetFullPath(Studio.proof+"/Descent.mp4");
            LookStudy.Record(cam,Studio.flag("ENCODER"),destination,width,width*9/16,length,n=>{
                var row=plan[cut];
                if(frame==0){Debug.Log("TRAVERSE cut "+cut+" / "+Book[row.id].label);StartLeg(g,row);}
                StepLeg(g,row,frame++);
                if(frame==row.frames){cut++;frame=0;}
            });
            Debug.Log($"TRAVERSE {length} frames at 30fps / {destination}");
        }finally{g.ReturnToGarden();}
    }
}
