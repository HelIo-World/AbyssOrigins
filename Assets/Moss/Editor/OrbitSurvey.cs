using UnityEngine;
using static UnityEngine.Mathf;

// Independent survey moves. Coordinates are eye positions, not player routes.
// The final four deliberately expose edges of the authored backdrop.
public static class OrbitSurvey {
    public const float Seconds=3f;
    public const int ViewsPerSheet=4, EdgeStart=12;

    public readonly struct Crossing {
        public readonly string name;
        public readonly Vector3 start,end;
        public readonly float yawA,yawB,downA,downB,vertical;
        public Crossing(string name,float x,float y,float z,float sx,float sy,float sz,
                        float yawA,float yawB,float downA,float downB,float vertical){
            this.name=name;
            start=new Vector3(x,y,z);end=new Vector3(sx,sy,sz);
            this.yawA=yawA;this.yawB=yawB;
            this.downA=downA;this.downB=downB;this.vertical=vertical;
        }

        // An analytic shot can be evaluated at an arbitrary frame without
        // running a previous segment. Ease only the ends of the traverse.
        public void At(float phase,out Vector3 eye,out Vector3 forward){
            const float ease=.15f;
            float t=Clamp01(phase);
            float u=t<ease?t*t/(2*ease):t>1-ease?1-ease-(1-t)*(1-t)/(2*ease):t-.5f*ease;
            u/=1-ease;
            eye=Vector3.Lerp(start,end,u);
            float yaw=Deg2Rad*Lerp(yawA,yawB,u);
            float down=Deg2Rad*Lerp(downA,downB,u);
            forward=new Vector3(Sin(yaw)*Cos(down),-Sin(down),Cos(yaw)*Cos(down));
        }
    }

    public static readonly Crossing[] Paths={
        // South bend, west buttress, creek crossing and memorial.
        new Crossing("bend",0.35f,1.84f,-5.94f,-1.11f,1.69f,-6.95f,198f,232f,5f,3f,52f),
        new Crossing("west",-10.32f,2.68f,-6.36f,-12.68f,2.42f,-4.22f,318f,364f,-10f,-16f,55f),
        new Crossing("ford",-1.33f,1.88f,1.78f,-3.26f,2.13f,4.49f,70f,38f,6f,-3f,45f),
        new Crossing("shrine",-5.12f,2.66f,7.08f,-4.41f,2.74f,9.94f,222f,211f,-2f,5f,48f),
        // East view, stone stair, chamber and reverse over the valley.
        new Crossing("east",8.33f,2.61f,-3.91f,6.46f,3.01f,-0.85f,284f,315f,3f,6f,50f),
        new Crossing("stairs",7.98f,3.05f,7.61f,11.05f,4.05f,9.04f,48f,23f,-8f,-10f,48f),
        new Crossing("hollow",12.14f,4.95f,12.26f,13.17f,5.43f,14.16f,21f,10f,0f,-8f,49f),
        new Crossing("return",13.68f,5.74f,13.74f,12.18f,5.14f,11.98f,204f,224f,12f,10f,54f),
        // Spring, look downstream, high meadow and canopy.
        new Crossing("spring",-10.45f,3.32f,11.02f,-9.18f,3.09f,14.26f,11f,-17f,-3f,0f,48f),
        new Crossing("spray",-9.38f,1.87f,19.84f,-6.69f,2.44f,18.43f,129f,150f,2f,5f,53f),
        new Crossing("north",6.05f,6.45f,20.51f,4.29f,5.85f,19.21f,249f,217f,4f,12f,55f),
        new Crossing("canopy",-2.3f,9.26f,-5.95f,0.5f,8.45f,-3.4f,-7f,15f,-14f,-22f,57f),
        // Low sky at the west edge, north and south rim, deep mist.
        new Crossing("lip",-17.8f,9.16f,-4.1f,-16.2f,9.43f,-3.9f,-11f,11f,2f,-2f,50f),
        new Crossing("crest",-12.4f,15.29f,27.47f,-11.6f,15.53f,27.84f,322.5f,337.5f,3f,3f,54f),
        new Crossing("outer",-12.27f,17f,-10.66f,-11.73f,17.664f,-9.34f,298f,317f,5f,1f,53f),
        new Crossing("air",-6.111f,16.71f,-10.192f,-5.889f,16.806f,-9.808f,30f,45f,3f,3f,54f),
    };
}
