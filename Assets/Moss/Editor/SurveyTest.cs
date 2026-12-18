using System;
using UnityEngine;
using static Descent;
using static Studio;
using static UnityEngine.Mathf;
public static class SurveyTest {
    public static void Ice(){
        Begin();
        LayerSkyBuild.DeadCrystal();
        LayersFloraBuild.Build();
        LayerSkyBuild.HollowLook();
        LayersFloraBuild.FrostLook();
    }
    public static void Interior(){
        Begin();
        LayerSkyBuild.Build();
        LayersFloraBuild.Build();
        LayersFloraBuild.ForestLook();
        LayersFloraBuild.BankLook();
        LayersFloraBuild.CascadeLook();
        LayersFloraBuild.Look();
        LayerSkyBuild.WallLook();
        LayerSkyBuild.LowerLook();
        GobletBuild.Grove();
        Geometry();
    }
    public static void Banks(){
        Begin();
        GobletBuild.Look();
        LayerSkyBuild.Build();
        LayersFloraBuild.Build();
        LayersFloraBuild.ForestLook();
        LayerSkyBuild.WallLook();
    }
    public static void Proof(){
        RayTest.First();
        LayerSkyBuild.Look();
        LayersFloraBuild.Look();
        GobletBuild.Look();
        Geometry();
    }
    public static void Geometry(){
        Begin();
        var g=new FourthGround(0);
        float worst=0,steep=0,margin=99;
        int blocked=0;
        Vector3 prev=Surface(1);
        float length=0;
        for(int i=10;i<Length*10-10;i++){
            float s=i*.1f;
            Vector3 p=Surface(s);
            g.Follow(p);
            float h=g.Clearance(p.x,p.z);
            if(h<0&&blocked++<6)Debug.LogError("REACH centre blocked "+s+" "+h);
            margin=Min(margin,h);
            float z=g.Height(p.x,p.z);
            worst=Max(worst,Abs(z-p.y));
            if(!float.IsFinite(z)||Abs(s-g.Station)>.01f) throw new Exception("REACH branch error at "+s);
            var delta=p-prev;length+=delta.magnitude;
            steep=Max(steep,Abs(delta.y)/Max(.001f,new Vector2(delta.x,delta.z).magnitude));
            prev=p;
        }
        Debug.Log($"REACH descent {length:F2}m, margin {margin:F4}, height error {worst:F6}, grade {steep:F4}, blocked {blocked}");
        for(int i=0;i<=End;i++){
            var a=Book[i];
            g=new FourthGround(a.s);
            Vector3 p=Stop(i);
            if(!g.CanStand(p))throw new Exception("REACH stop blocked "+a.english);
        }
        g=new FourthGround(Hut);
        int fails=0;
        foreach(var route in new[]{new[]{new Vector2(0,-14),new(0,-5.6f),new(0,0),new(0,4.2f),new(1.5f,5.69f),new(2.68f,6.95f),new(5.8f,10.3f),new(4,14),new(0,17),new(0,21.5f)},new[]{new Vector2(-2.52f,3.55f),new(5.5f,3.55f)}}){
            for(int i=0;i<route.Length-1;i++){
                for(int j=0;j<=128;j++){
                    Vector2 t=Vector2.Lerp(route[i],route[i+1],j/128f);
                    Vector3 p=Local(Door,Hut,t.x,t.y);
                    float h=g.Height(p.x,p.z);
                    if((!g.CanStand(p)||(Abs(prev.y-h)>.21f&&j>0))&&fails++<6) Debug.LogError($"REACH house block {t} h {h} prev {prev.y}, space {g.Clearance(p.x,p.z)}");
                    prev.y=h;
                }
            }
        }
        Debug.Log("REACH house obstructions "+fails);
        if(blocked>0||fails>0||worst>.018f)throw new Exception("REACH survey incomplete");
    }
}
