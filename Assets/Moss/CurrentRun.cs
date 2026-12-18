using UnityEngine;
using static UnityEngine.Mathf;

// Camera study of the existing clearing, entirely within its real geometry.
public static class CurrentRun {
    public const float Seconds=30.0f;
    struct Key{
        public Vector3 eye,target;
        public float fov;
        public Key(float x,float y,float z,float u,float v,float w,float angle){
            eye=new Vector3(x,y,z);target=new Vector3(u,v,w);fov=angle;
        }
    }
    static readonly Key[] path={
        new(.79f,1.86f,-3.52f,-.237f,1.46f,1.73f,40.5f),
        new(.149f,1.509f,-1.637f,-.845f,1.174f,.913f,42),
        new(.672f,1.516f,.344f,.211f,1.077f,3.45f,47),
        new(1.318f,.896f,2.48f,1.312f,.642f,5.684f,53),
        new(1.387f,.763f,4.632f,-.194f,.764f,7.343f,55),
        new(-.295f,1.021f,6.557f,-3.193f,1.412f,8.457f,52),
        new(-1.21f,1.31f,8.65f,-4.473f,2.181f,10.493f,49),
        new(-1.023f,1.579f,10.206f,-4.981f,2.548f,13.45f,49),
        new(.044f,1.684f,12.022f,-4.528f,2.613f,16.961f,48),
        new(.414f,1.134f,14.125f,-3.183f,1.943f,16.375f,45),
        new(-1.833f,.912f,16.073f,-6.66f,1.454f,18.572f,49),
        new(-4.18f,1.024f,17.277f,-9.452f,1.863f,20.328f,49),
        new(-6.42f,1.385f,18.843f,-10.604f,2.127f,20.749f,54),
        new(-8.55f,1.491f,19.42f,-10.757f,1.53f,20.864f,60),
        new(-9.53f,2.214f,18.703f,-10.922f,2.455f,20.973f,63),
        new(-8.1f,2.754f,16.863f,-10.634f,3.992f,21.141f,60)
    };
    static Vector3 S(Vector3 a,Vector3 b,Vector3 c,Vector3 d,float t){
        return .5f*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*(t*t*t));
    }
    public static float Frame(Camera lens,float vertical){
        return 2*Rad2Deg*Atan(Tan(vertical*Deg2Rad*.5f)*Max(1f,.94f/Max(.49f,lens.aspect)));
    }
    public static void View(Camera lens,float time){
        float tick=Clamp(time/Seconds,0,1);
        const float ease=.051f;
        float u=tick<ease?tick*tick/(2*ease):tick>1-ease?1-ease-(1-tick)*(1-tick)/(2*ease):tick-.5f*ease;
        float y=(path.Length-1)*u/(1-ease);
        int i=Clamp(FloorToInt(y),0,path.Length-2);float k=Clamp01(y-i);
        var a=path[Max(0,i-1)];var b=path[i];var c=path[i+1];var d=path[Min(path.Length-1,i+2)];
        Vector3 from=S(a.eye,b.eye,c.eye,d.eye,k);
        Vector3 bearing(Key pt)=>(pt.target-pt.eye).normalized;
        var dir=S(bearing(a),bearing(b),bearing(c),bearing(d),k);
        lens.transform.SetPositionAndRotation(from,Quaternion.LookRotation(dir,Vector3.up));
        lens.orthographic=false;
        float fov=.5f*(2*b.fov+(c.fov-a.fov)*k+
            (2*a.fov-5*b.fov+4*c.fov-d.fov)*k*k+(-a.fov+3*b.fov-3*c.fov+d.fov)*(k*k*k));
        lens.fieldOfView=Frame(lens,fov);
    }
}

