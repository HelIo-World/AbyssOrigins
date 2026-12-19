using System.IO;
using UnityEngine;

// Offscreen only. All the plates use the same actors, clouds, camera and
// wind phase within a row. Only expedition time advances.
public static partial class LayerReview {
    static void CheckHours(){
        var clock=new ExpeditionClock();
        Need(clock.Minute==480&&clock.Day==1,"Start hour");
        for(int i=0;i<48;i++){
            clock.Tick(60);
            Need(clock.Minute==(480+30*(i+1))%1440,"Rate");
        }
        Need(clock.Day==2,"Midnight");
        for(int j=0;j<4;j++){
            clock.Tick(720);
            Need(clock.Minute==(480+360*(j+1))%1440,"Hour drift");
        }
        var c=new ExpeditionClock();
        foreach(int minute in new[]{720,990,1170,1380,345,480}){
            c.NextLight();
            Need(c.Minute==minute,"Preview");
        }
        var last=c.Spectrum(1);
        for(int i=0;i<2880;i++){
            c.Tick(1);var now=c.Spectrum(1);
            Need((now-last).magnitude<.032f,"Abrupt transition");last=now;
        }
        Debug.Log("DIURNAL rate day rollover preview steps and continuity OK");
    }
    static void DialReviewMinute(GalleryWalk g,int minute){
        var clock=g.Trip.Clock;
        var delta=minute*2.0-clock.Hour*120.0;
        if(delta<-.02)delta+=2880;
        g.StepSun(System.Math.Max(0,delta+.001));
        Need(clock.Minute==minute,"Clock target "+minute);
    }
    public static void Hours(){
        CheckHours();
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.013f);
        const int w=1440,h=810;
        void Row(string name,params int[] minutes){
            if(g.OnLayer)Fill(g);
            foreach(int k in minutes){
                DialReviewMinute(g,k);
                g.Tick(0);
                var label=name+"-"+(k/60).ToString("00")+(k%60).ToString("00");
                Plate.Print(cam,label,w,h,1,1,_=>g.PaintStatus(new Vector2(-20,-20),w,h));
                Debug.Log("DIURNAL "+label+" "+Shader.GetGlobalVector("_DayCycle"));
            }
        }
        g.FreezeMotion(true);g.StepSun(240);
        Need(g.Trip.Clock.Minute==480,"Pause");g.FreezeMotion(false);
        Row("brook",345,480,720,990,1170,1380);
        Land(g,5,1);Need(g.Trip.Clock.Minute==1380,"Map travel");
        Row("goblet",345,480,720,990,1170,1380);
        Land(g,8,2);Row("home",720,1170,1380);
        Land(g,14,0);Row("cave",720,1380);
        Land(g,17,2);Row("flowers",345,720,1170,1380);
        Land(g,26,1);Row("sea",720,1380);
        Debug.Log("DIURNAL finished");
    }

    // One unbroken solar day per view. Only time-of-day is accelerated.
    // Keep the party, water, particles, wind and controller at real speed.
    public static void DayFilm(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.016f);
        const int rate=30,w=1600,h=900;
        void Roll(string name,int duration,bool field){
            DialReviewMinute(g,300);
            int frames=duration*rate;
            var path=Path.GetFullPath(Path.Combine(Studio.proof,name+".mp4"));
            double step=(double)ExpeditionClock.DaySeconds/frames;
            LookStudy.Record(cam,Studio.flag("ENCODER"),path,w,h,frames+1,i=>{
                if(i>0)g.StepSun(step);
                g.Tick(1f/rate);
                if(field)g.PaintStatus(new Vector2(-10,-10),w,h);
            },"",rate);
            Need(g.Trip.Clock.Minute==300,"Day length "+g.Trip.Clock.Hour);
            Debug.Log("DIURNAL film "+path);
        }
        Roll("Spring",24,false);
        Land(g,17,2);
        Roll("Meadow",24,true);
        Land(g,5,1);
        foreach(int minute in new[]{345,480,720,990,1170,1380}){
            DialReviewMinute(g,minute);
            g.Tick(0);
            Plate.Print(cam,"goblet-"+(minute/60).ToString("00")+(minute%60).ToString("00"),
                w,h,1,1,_=>g.PaintStatus(new Vector2(-20,-20),w,h));
        }
    }
}
