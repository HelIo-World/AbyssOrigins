using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Input-only exercise for the production glade. It has no Update and never
// changes transforms. Capture and the opt-in player smoke test share it.
public sealed class WalkTheCreek {
    static readonly Vector2[] turns={
        new(-32,-2.31f),new(-27.7f,-4.31f),new(-24,-4.81f),new(-20,-4.92f),
        new(-17.35f,-5),new(-15.5f,-5.75f),new(-13,-8.25f),new(-11.64f,-9.02f),
        new(-8,-9.13f),new(-6.75f,-8.88f),new(-4.2f,-7.33f),new(-1.75f,-7.25f),
        new(-.5f,-6.25f),new(-.62f,-4.7f),new(-1.16f,-1.9f),new(-1.25f,-.05f)
    };
    public static Vector2 Where(GalleryWalk g){
        var p=g.Traveler.Position;
        return new Vector2(p.x-BrookField.X,p.z);
    }
    public static float ToFalls(GalleryWalk g)=>Vector2.Distance(Where(g),turns[turns.Length-1]);
    int leg;
    Vector2 Aim(Vector2 p,float range){
        Vector2 last=p;
        for(int i=leg;i<turns.Length;i++){
            var q=turns[i];
            if((q-last).magnitude>range)return last+(q-last).normalized*range;
            range-=(q-last).magnitude;
            last=q;
        }
        return last;
    }
    static void Stick(GalleryWalk g,Vector2 wish,float yaw,float pitch,float zoom,float dt){
        float turn=Clamp(DeltaAngle(g.Bearing,yaw)*(1-Exp(-4*dt)),-77*dt,77*dt);
        float a=(g.Bearing+turn)*Deg2Rad;
        Vector2 stick=new Vector2(wish.x*Cos(a)-wish.y*Sin(a),wish.x*Sin(a)+wish.y*Cos(a));
        g.Drive(stick,true,new Vector2(turn,pitch),zoom,dt);
    }
    public void Enter(GalleryWalk g,float dt){
        var p=Where(g);
        while(leg<turns.Length-1&&(turns[leg]-p).magnitude<.64f)leg++;
        float remain=ToFalls(g);
        var wish=(Aim(p,.85f)-p).normalized*Fade(.11f,.74f,remain);
        var aim=Aim(p,3.76f)-p;
        float bearing=Atan2(aim.x,aim.y)*Rad2Deg;
        bearing=LerpAngle(bearing,-24,Fade(5.88f,1.92f,remain));
        float pitch=(p.x< -30?1.75f:p.x< -22?.67f:p.x< -14?-.21f:0)*dt;
        Stick(g,wish,bearing,pitch,remain<3&&remain>.48f?.87f*dt:0,dt);
    }
    public void Exit(GalleryWalk g,float dt){
        // No inverse waypoints. Follow only the downhill compass, even in
        // the narrow gap between the creek and the big overhanging root.
        var p=g.Traveler.Position;
        float a=g.Bearing+g.DescentHeading();
        Stick(g,new Vector2(Sin(a*Deg2Rad),Cos(a*Deg2Rad)),a,0,0,dt);
    }
    public static bool BackOnTrail(GalleryWalk g){
        var p=g.Traveler.Position;
        return Where(g).x<-30&&Abs(new Vector2(p.x,p.z).magnitude-Cross(g.Station).r)<.91f&&g.Station>Field+6;
    }
}
