using UnityEngine;
using static UnityEngine.Mathf;

// A record of movement intent, not a camera rail or a root-position track.
// Both Editor inspections and the standalone proof exercise the production
// controller with the same relative stick and orbit increments a player uses.
public static class FootpathTake {
    public const int Hz=60, Frames=20*Hz;
    public const float Step=1f/Hz;
    static float Ease(float t,float l,float r)=>SmoothStep(0,1,InverseLerp(l,r,t));
    static Vector3 Arc(float t){
        float cross=Ease(t,3.66f,6.69f),shore=Ease(t,12.07f,14.5f);
        float end=Ease(t,15.92f,19.83f);
        return new Vector3(178*cross-21*shore-148*end,
            -5*cross+9*Ease(t,9.3f,11.6f)-4*end,
            3*Ease(t,5.2f,7)-4*Ease(t,8.9f,10.9f)+1.5f*end);
    }
    public static void Begin(GalleryWalk room){
        room.Choose(0);
        room.GetComponent<Focus>().time=7.55f;
        room.Explore(-20f);
    }
    public static void Advance(GalleryWalk room,int n){
        float t=n*Step;
        Vector3 pan=Arc(t+Step)-Arc(t);
        bool go=t>=.48f&&t<4.44f||t>=9.82f&&t<16.75f;
        bool sprint=t>=2.46f&&t<4.44f||t>=10.82f&&t<14.21f;
        if(n==327)room.BeginGesture();
        room.Drive(go?Vector2.up:Vector2.zero,sprint,new Vector2(pan.x,pan.y),pan.z,Step);
    }
}
