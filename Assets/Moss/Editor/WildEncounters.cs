using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
using static FaunaKind;

// Scout and film the actual mobile population in Dawn. No separate animal
// poses, fixed display inhabitants, or extra lights. Camera lenses only.
public static partial class LayerReview {
    readonly struct Glimpse {
        public readonly int bar,site,member,hero;
        public readonly FaunaKind kind;
        public readonly float start,near,far,face,pan,lift,rise,angle,lead,altitude;
        public Glimpse(int bar,int site,FaunaKind kind,int member,float start,float near,float far,
            float face,float pan,float lift,float rise=0,float angle=36,float lead=0,float altitude=0,int hero=1){
            this.bar=bar;this.site=site;this.member=member;this.kind=kind;
            this.start=start;this.near=near;this.far=far;this.face=face;this.pan=pan;
            this.lift=lift;this.rise=rise;this.angle=angle;this.lead=lead;this.altitude=altitude;this.hero=hero;
        }
    }
    // Frame of the downbeat in the scored 48 kHz performance at 30 fps.
    static readonly int[] downbeats={0,75,149,223,301,375,447,520,596,667,737,808,882,954,1025,1097,1174,1245,1315,1384,1452,1520,1590,1660,1736,1809,1883,1957,2029,2100,2170,2240,2315,2384,2452,2521,2588,2654,2721,2789,2858,2925,2991,3056,3121,3188,3255,3324,3399,3476,3554,3631,3711,3786,3860,3934,4006,4079,4150,4221,4298,4374,4452,4531,4611};
    static Glimpse[] Glimpses()=>new Glimpse[]{
        new(0,0,Ribbon,0,0,23,17,238,26,19,12,38),
        new(2,0,Ribbon,0,14.68f,20,18,144,66,-10,22,37),
        new(4,1,Hammer,-2,5,1.11f,3.4f,-88,18,5,23,hero:2),
        new(6,1,Hammer,1,19.1f,6.5f,8.7f,68,11,22,6,36),
        new(8,2,Squid,-1,1,9.4f,7.84f,56,26,29,14,42,hero:2),
        new(10,2,Squid,1,4.1f,2.48f,1.89f,126,-36,43,-12,33,hero:2),
        new(12,3,Bear,0,6,4.6f,3.71f,127,-39,27,-16),
        new(14,3,Bear,0,6,2.34f,2.26f,17,50,13,-10,39),
        new(16,4,Piercer,-2,4,6.18f,3.98f,-24,22,5,-4),
        new(19,4,Piercer,0,9,7.17f,4.39f,-74,50,13,-3,36,.42f),
        new(21,5,Piercer,0,7.2f,5.38f,8.4f,312,49,6,15,39),
        new(24,19,Bear,0,4,5.9f,4.8f,-129,37,24,-15,42,hero:0),
        new(27,19,Bear,0,3,2.98f,2.5f,-156,89,6,8,38,hero:0),
        new(29,10,Demon,-1,6,12.76f,8.9f,136,-32,55,-20,58),
        new(32,10,Demon,1,11,4.15f,2.04f,116,21,56,-28,34),
        new(34,10,Demon,6,14,1.95f,2.59f,-29,17,21,9,34),
        new(36,17,Mimic,-2,1,5.39f,3.014f,-44,21,17,-11,hero:2),
        new(39,17,Mimic,1,19,1.46f,.942f,28,34,16,-22,36,hero:2),
        new(41,17,Mimic,2,6.8f,.97f,1.12f,80,48,12,-16,36,hero:2),
        new(44,19,Bear,0,0,5,3.3f,174,-41,6,17),
        new(46,19,Bear,0,13,2.19f,2.5f,47,12,9,-4,38),
        new(48,1,Hammer,1,11,9,13,35,-29,41,11,36),
        new(50,1,Hammer,0,19,8,11,78,34,16,-27,41),
        new(52,26,Hama,-1,7,19,13,98,17,33,-9,42,hero:2),
        new(55,26,Hama,0,5,5.25f,4.57f,-107,48,17,-8,33,hero:2),
        new(57,26,Hama,5,21,3.45f,4.68f,34,14,20,-3,35,hero:2),
        new(60,26,Hama,1,13,4.91f,19,-11,89,13,18,40,hero:0)
    };
    static int AnimalIndex(Wildlife w,FaunaKind kind,int member){
        for(int j=0;j<w.Count;j++)if(w.Animal(j).species==kind&&member--==0)return j;
        throw new InvalidDataException("Cannot frame "+kind+" "+member);
    }
    static Vector3 SquidPoint(int i,float t){
        var c=Surface(Eggs)-Out(Eggs)*8.42f-Vector3.up*.45f;
        if(i<0)return c;
        var brood=Shader.GetGlobalVector("_KazuraBrood");
        float time=t*brood.w+brood.z;
        float u=(i<5?.62f+1.249f*i:1.114f+2.094f*(i-5))+(i<5?.193f:-.261f)*time+
            .094f*(Sin(i*.827f+time*.781f)-Sin(i*.827f));
        return c+(i<5?3.482f:1.826f)*(Along(Eggs)*Sin(u)-Out(Eggs)*(.842f*Cos(u)));
    }
    static Vector3 Subject(GalleryWalk g,in Glimpse take){
        if(take.kind==Squid)return SquidPoint(take.member,g.GetComponent<Focus>().time);
        var w=g.Landscape.Fauna;
        int index=AnimalIndex(w,take.kind,Max(0,take.member));
        ref readonly var a=ref w.Animal(index);
        if(take.member<0)return a.anchor+Vector3.up*(take.kind==Mimic?.5f:0f);
        float y=a.species switch{Piercer=>1.15f,Bear=>.505f,Mimic=>.054f,Ribbon=>.01f,Hammer=>.04f,_=>0f};
        float z=a.species switch{Piercer=>.08f,Bear=>.054f,Ribbon=>-.75f,Demon=>-.091f,_=>0f};
        return a.at+a.size*((z+take.lead)*a.head+y*Vector3.up);
    }
    static void CaptureField(GalleryWalk g,Camera eye,in Glimpse row,int frame,int duration){
        int s=Book[row.site].s;
        if(row.member==-2){
            var leg=new Leg(row.site,row.hero,duration,row.face,row.pan,row.lift,row.rise,row.near,false,row.far);
            if(frame==0){
                g.GetComponent<Focus>().time=row.start;
                StartLeg(g,leg);
            }
            if(frame==0&&row.kind==Piercer){
                // Start a few paces uphill so the visitor can see it at rest.
                var p=Surface(s-1.36f);
                g.Surveying(p,s-1.36f,Yaw(s)+row.face-row.pan*.5f+9.3f,row.lift,row.far);
                for(int n=0;n<46;n++)g.Drive(default,false,default,0,1f/30);
                Fill(g);
            }
            StepLeg(g,leg,frame);
            if(row.kind==Piercer)MeasureEncounter(g,frame);
            return;
        }
        if(frame==0){
            g.GetComponent<Focus>().time=row.start;
            Land(g,row.site,row.hero);
            if(row.kind==Piercer&&row.site==4){
                var p=Surface(s+2.93f,-1.54f);
                var inhabitants=g.Landscape.Fauna;
                var toward=inhabitants.Animal(AnimalIndex(inhabitants,Piercer,0)).at-p;
                g.Surveying(p,s+2.93f,Atan2(toward.x,toward.z)*Rad2Deg,row.lift,row.near);
                for(int n=0;n<48;n++)g.Drive(default,false,default,0,1f/30);
                Fill(g);
            }
        }
        g.Drive(default,false,default,0,1f/30);
        var look=Subject(g,row)+Vector3.up*row.altitude;
        float f=(frame+.5f)/duration;
        float pan=.4f*f+.6f*Ease(f);
        float radius=Lerp(row.near,row.far,pan);
        var d=Quaternion.Euler(-row.lift-row.rise*pan,Yaw(s)+row.face+row.pan*pan,0)*Vector3.forward;
        if(row.kind==Piercer && row.site==4){
            var w=g.Landscape.Fauna;
            ref readonly var a=ref w.Animal(AnimalIndex(w,Piercer,0));
            // Arc along the lit flank. The aim shifts from the entire animal
            // towards the sensory plate as the camera pushes in.
            MeasureEncounter(g,frame);
            var visitor=g.Traveler.Position-a.at;
            float baseAngle=Atan2(visitor.x,visitor.z)*Rad2Deg;
            d=Quaternion.Euler(-row.lift-row.rise*pan,baseAngle+row.face+row.pan*pan,0)*Vector3.forward;
            look+=a.head*pan*.552f+Vector3.up*(.226f-.386f*pan);
        }
        eye.fieldOfView=row.angle;
        eye.transform.position=look+radius*d;
        eye.transform.LookAt(look,Vector3.up);
        g.Landscape.View(g.Traveler.Position,g.GetComponent<Focus>().time);
    }
    static void MeasureEncounter(GalleryWalk g,int frame){
        if(frame%30!=0)return;
        var w=g.Landscape.Fauna;
        ref readonly var a=ref w.Animal(AnimalIndex(w,Piercer,0));
        var d=Vector3.ProjectOnPlane(g.Traveler.Position-a.at,Vector3.up);
        Debug.Log($"WILD range frame={frame} distance={d.magnitude:F2} watch={a.cycle.w:F2} heading={Vector3.Dot(d.normalized,a.head):F2} available={a.scent.w:F2}");
    }
    public static void WildlifeFilm(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        WildSeed.SetForSurvey(uint.Parse(Studio.flag("SEED","713481")));
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.016f);
        var all=Glimpses();
        var shots=new List<int>();
        string cuts=Studio.flag("CUTS","all");
        if(cuts=="all"){ for(int i=0;i<all.Length;i++)shots.Add(i); }
        else foreach(string s in cuts.Split(','))shots.Add(int.Parse(s));
        int Frames(int i)=>downbeats[i+1<all.Length?all[i+1].bar:64]-downbeats[all[i].bar];
        int length=0;
        var list=new List<string>{"cut\tframe\tcount\tstation\tspecies"};
        foreach(int i in shots){
            var a=all[i];
            list.Add($"{i}\t{length}\t{Frames(i)}\t{Book[a.site].label}\t{a.kind}");
            length+=Frames(i);
        }
        File.WriteAllLines(Studio.proof+"/encounters.tsv",list);
        try{
            int width=int.Parse(Studio.flag("WIDTH","1536"));
            int frame=0;
            if(Studio.flag("FILM","0")=="1"){
                int clip=0;
                string path=Path.GetFullPath(Studio.proof+"/Encounters.mp4");
                LookStudy.Record(cam,Studio.flag("ENCODER"),path,width,width*9/16,length,n=>{
                    int i=shots[clip];
                    if(frame==0)Debug.Log("WILD cut "+i+" / "+all[i].kind);
                    CaptureField(g,cam,all[i],frame++,Frames(i));
                    if(frame==Frames(i)){frame=0;clip++;}
                });
                Debug.Log($"WILD {length} frames at 30fps / {path}");
            }else if(Studio.flag("FILM","0")=="2"){
                var times=Array.ConvertAll(Studio.flag("AT","50").Split(','),int.Parse);
                int index=0;
                if(times.Length>1&&times.Length!=shots.Count)throw new InvalidDataException("One time per wildlife shot");
                foreach(int i in shots){
                    int still=times.Length==1?times[0]:times[index++];
                    int j=0;
                    Plate.Print(cam,"Species-"+i.ToString("00"),width,width*9/16,1,1,n=>{
                        while(j<=Min(Frames(i)-1,Frames(i)*still/100))CaptureField(g,cam,all[i],j++,Frames(i));
                    });
                }
            }else{
                const int rowCount=4;
                for(int k=0;k<shots.Count;k+=rowCount){
                    int start=k;
                    Plate.Print(cam,"field-"+(k/rowCount),480,270,3,Min(rowCount,shots.Count-k),n=>{
                        int i=shots[start+n/3];int part=n%3;
                        if(part==0)frame=0;
                        int end=part==0?2:part==1?Frames(i)/2:Frames(i);
                        while(frame<end)CaptureField(g,cam,all[i],frame++,Frames(i));
                    },true);
                }
            }
        }finally{g.ReturnToGarden();}
    }
}
