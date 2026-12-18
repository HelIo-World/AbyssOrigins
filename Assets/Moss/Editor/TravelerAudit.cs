using System;
using System.IO;
using UnityEngine;
using static Studio;
using static UnityEngine.Mathf;

public static partial class Plate{
    // Compare projected size alone with a cap based on prominence in frame.
    // The camera and the action still advance exactly as in GalleryWalk.
    static int PixelRule(float px,int last){
        if(px>=(last==0?482:523))return 0;
        if(px>=(last==1?195:217))return 1;
        return 2;
    }
    static void ScreenRoute(GalleryWalk g,int w,int h,bool move,StreamWriter summary){
        var cam=g.GetComponent<Camera>();var rig=Rig(g);
        var detail=rig.GetComponent<TravelerDetail>();
        var planes=new Plane[6];
        var title=(move?"walk":"tour")+"-"+w+"x"+h;
        if(move)g.BeginAction();else g.BeginGlide();
        using var tests=new Delta(cam,w,h,title);
        int edge=Min(w,h);
        int a=-1,b=-1,cutA=0,cutB=0,impact=0,count=0,visible=0;
        float smallest=float.MaxValue,largest=0;
        for(int k=0;k<=(move?501:1800);k++){
            g.Seek(k/60f);
            float px=detail.Pixels(cam);
            int la=PixelRule(px,a);
            int lb=TravelerDetail.SelectLevel(px,edge,b);
            GeometryUtility.CalculateFrustumPlanes(cam,planes);
            if(GeometryUtility.TestPlanesAABB(planes,rig.body.bounds)){
                visible++;
                smallest=Min(smallest,px);largest=Max(largest,px);
                if(la!=lb)impact++;
                if(k!=0&&(a!=la||b!=lb)){
                    if(a!=la)cutA++;
                    if(b!=lb)cutB++;
                    tests.Compare(title+"-old-"+k,i=>detail.test=i==0?a:la);
                    tests.Compare(title+"-cap-"+k,i=>detail.test=i==0?b:lb);
                    detail.test=-1;
                    if(detail.shown!=lb)throw new InvalidDataException("Body LOD mismatch");
                    Debug.Log("ORIGIN visible exchange "+title+" / "+k+" / "+px+" / "+a+"->"+la+" / "+b+"->"+lb);
                }
            }
            a=la;b=lb;count++;
        }
        if(cutB>0||visible<1)throw new InvalidDataException(title+" contains a visible LOD change");
        summary.WriteLine(FormattableString.Invariant($"{title},{count},{visible},{smallest:F3},{largest:F3},{cutA},{cutB},{impact}"));
    }
    public static void ScaleStudy(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline cameras only");
        Begin();
        var g=Opening.Check(false);var cam=g.GetComponent<Camera>();
        // Check both transitions and the dead band independent of the paths.
        foreach(int edge in new[]{1,100,540,720,1080,1440,2160,4320}){
            int up=2,down=0,u=0,d=0;
            for(int i=0;i<=1000;i++){
                int a=TravelerDetail.SelectLevel(i,edge,up),b=TravelerDetail.SelectLevel(1000-i,edge,down);
                if(a>up||b<down)throw new InvalidDataException("Level ordering");
                if(a!=up){u++;if(TravelerDetail.SelectLevel(i-1,edge,a)!=a)throw new InvalidDataException("Upper dead band");}
                if(b!=down){d++;if(TravelerDetail.SelectLevel(1001-i,edge,b)!=b)throw new InvalidDataException("Lower dead band");}
                up=a;down=b;
            }
            if(u!=2||d!=2||up!=0||down!=2)throw new InvalidDataException("Unreachable rig detail");
        }
        using(var writer=new StreamWriter(Path.Combine(proof,"RouteLevels.csv"))){
            writer.WriteLine("route,samples,potentially_visible,min_px,max_px,pixel_switches,scaled_switches,affected_samples");
            foreach(var dim in new[]{(960,540),(1280,720),(1424,750),(1920,1080),(2560,1440),(900,1000)}){
                ScreenRoute(g,dim.Item1,dim.Item2,false,writer);
                ScreenRoute(g,dim.Item1,dim.Item2,true,writer);
            }
        }
        var detail=Rig(g).GetComponent<TravelerDetail>();
        foreach(int h in new[]{720,1080}){
            int w=h*16/9;
            using var cost=new Gauge.Measure(cam,proof,w,h,4,10,7,5,"Resolution"+h);
            foreach(int shot in new[]{0,1}){
                if(shot==0){g.Choose(0);g.BeginGlide();g.Seek(0);g.Choose(0);}
                else{g.BeginGlide();g.Seek(1.126f);}
                foreach(int level in new[]{1,0,0,1}){
                    detail.test=level;
                    cost.Probe(shot==0?"bank":"approach",level==0?"close":"walk");
                }
                detail.test=-1;
            }
        }
        Opening.Check(false);
    }
}
