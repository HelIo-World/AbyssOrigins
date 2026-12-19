using UnityEngine;
using static UnityEngine.Mathf;
using RNG=System.Random;

public static partial class LayerSkyBuild {
    const float Tau=PI*2;
    static float Cove(float theta,float at,float spread){
        float d=Cos(theta-at)-1;
        return Exp(d/(spread*spread));
    }
    // Plan the mouth from the lowest walk facing toward -X. Two uneven
    // brows in front, flatter ledges on the far rim, with a gap between
    // the brows to see the falling water as far as its foot.
    static float Lip(float th) {
        return 49+4.1f*Cos(4*th-.442f)+2.6f*Sin(7*th+1.372f)
            +5*Cove(th,.52f,.225f)-3.10f*Cove(th,-.366f,.157f)
            +11.54f*Cove(th,.067f,.112f)+3.14f*Cove(th,.139f,.068f)+6.6f*Cove(th,1.74f,.167f)
            +1.78f*Sin(12*th+1.93f)+.78f*Cos(24*th-.34f)+.42f*Cos(29*th-.623f);
    }
    static float Crown(float th) {
        return .213f*Sin(3*th+.323f)+.155f*Cos(8*th)+.133f*Sin(13*th+.61f)
               +.068f*Sin(19*th+.74f)+1.66f*Cove(th,.321f,.146f)
               +1.18f*Cove(th,-.313f,.216f)-1.14f*Cove(th,.066f,.116f)
               +.55f*Cove(th,.715f,.229f);
    }
    // A vertical section of a single surface. Each ring records its arc
    // coordinate, so the silk brush follows the bend with no polar smear.
    static readonly Vector2[] Escarpment={
        new Vector2(-49,-42), new Vector2(-36,-42),new Vector2(-17,-41),new Vector2(-11.6f,-36.8f),
        new Vector2(-9.41f,-28),new Vector2(-7.97f,-21.9f),new Vector2(-6.83f,-16.31f),
        new Vector2(-5.84f,-11.4f),new Vector2(-4.76f,-7.28f),new Vector2(-3.98f,-4.90f),
        new Vector2(-3.24f,-3.16f),new Vector2(-2.55f,-2.02f),new Vector2(-1.94f,-1.26f),
        new Vector2(-1.38f,-.77f),new Vector2(-.78f,-.443f),new Vector2(0,-.184f),
        new Vector2(.89f,-.036f),new Vector2(1.81f,.027f),new Vector2(2.92f,.052f),
        new Vector2(4.11f,.024f),new Vector2(5.49f,.011f),new Vector2(7.14f,0),
        new Vector2(9.23f,0),new Vector2(12,0),new Vector2(15.3f,0),
        new Vector2(19.3f,0),new Vector2(23.75f,0),new Vector2(28.91f,0)
    };
    static Vector3 Pole(float a,float y,float radius) => new Vector3(Cos(a)*radius,y,Sin(a)*radius);
    static void Shelf(Shape shell){
        const int count=352;
        float distance=0;
        for(int j=0;j<112;j++){
            // Beyond the eye's grazing angle the mesh can be sparse, but must
            // extend past the frustum even for an elevated oblique camera.
            float horizon=Max(0,j-54);
            Vector2 q=(j<Escarpment.Length)?Escarpment[j]:
                new Vector2(32.2f+3.8f*(j-Escarpment.Length)+.347f*horizon*horizon,0);
            if(j>0)distance+=j<Escarpment.Length?(q-Escarpment[j-1]).magnitude:3.80f;
            for(int k=0;k<=count;k++){
                float u=(float)k/count,theta=k==count?0:u*Tau;
                float crown=Exp(-.0105f*q.x*q.x);
                float r=49+q.x+(Lip(theta)-49)*Clamp01((q.x+49)*.035f)*(1-SmoothStep(0,1,(q.x-6)/78));
                float chutes=.806f*Sin(21*theta+.62f)+.287f*Sin(35*theta)+.204f*Cos(72*theta+.91f);
                r+=chutes*SmoothStep(0,1,-q.y*.223f);
                float h=j==0?q.y:q.y+Crown(theta)*crown;
                // Last station is a cap below the water. All points coincide,
                // down where the spray is entirely opaque.
                if(j==0)r=0;
                shell.Vertex(Pole(theta,h,r),new Vector4(u,distance,q.x,q.y));
                if(j>0&&k>0){
                    int i=shell.Count-1;
                    if(j==1)shell.Triangle(i-count-2,i,i-1);
                    else shell.Quad(i-count-2,i-count-1,i,i-1);
                }
            }
        }
    }
    static float Draw(RNG rng,float a,float b)=>a+(b-a)*(float)rng.NextDouble();
    static void Falls(Shape foam){
        const int count=144;
        for(int j=0;j<=102;j++){
            float h=j<32?-32+j*2.1f:35.2f+(j-32)*4.46f;
            float foot=Exp(-.041f*Max(0,h+13));
            float head=SmoothStep(0,1,(h-21)/184f);
            for(int k=0;k<=count;k++){
                float u=(float)k/count,theta=k==count?0:u*Tau;
                float baseFlute=.611f*Cos(7*theta+.03f*h)+.35f*Sin(11*theta+.37f)
                       +.43f*Cos(16*theta-.014f*h)+.14f*Sin(27*theta);
                float r=14.3f+foot*3.04f+head*5.81f+2.46f*Sin(3*theta+.183f)
                       +baseFlute*(1+.39f*foot)+.51f*Sin(2*theta+h*.044f);
                Vector3 p=Pole(theta,h,r);
                p.z+=3.98f*head;p.x+=head*7.4f;
                foam.Vertex(p,new Vector4(u,h,baseFlute,-1));
                if(j>0&&k>0) {
                    int i=foam.Count-1;
                    foam.Quad(i-count-2,i-1,i,i-count-1);
                }
            }
        }
        // Some of the water breaks away before it reaches the sea. A loose
        // apron of torn sheets opens out at the foot, curves back into the
        // main volume above, and leaves pockets of clear air in between.
        RNG sprayEdge=new RNG(38531);
        for(int i=0;i<37;i++){
            float yaw=Tau*(i+Draw(sprayEdge,.05f,.9f))/37;
            float span=Draw(sprayEdge,1.53f,4.74f);
            float strength=Draw(sprayEdge,.39f,1f);
            float seed=Draw(sprayEdge,.003f,.994f);
            float high=Draw(sprayEdge,74,210),low=Draw(sprayEdge,-20,-13);
            float bend=Draw(sprayEdge,-.29f,.21f);
            int start=foam.Count;
            const int rows=43,cols=5;
            for(int j=0;j<=rows;j++){
                float v=j/(float)rows,h=Lerp(low,high,.67f*v+.33f*v*v);
                float close=Exp(-.034f*Max(0,h+5));
                float head=SmoothStep(0,1,(h-21)/184f);
                float fan=.31f+.7f*close+.51f*strength;
                for(int k=0;k<cols;k++){
                    float a=(k-2)*.5f;
                    float theta=yaw+bend*close+a*span*fan/19f;
                    float shift=.973f*Sin(9.32f*seed+.061f*h)+.44f*Cos(.241f*h+a*.84f);
                    float r=12.1f+5.81f*head+2.46f*Sin(3*theta+.183f)+(.44f+2.28f*strength)*
                          (1.23f+1.61f*close)+(1-v)*3.32f*(1-a*a)+shift;
                    var p=Pole(theta,h,r);
                    p.z+=3.98f*head;p.x+=head*7.4f;
                    foam.Vertex(p,new Vector4(a,v,h,-2-seed));
                    if(j>0&&k>0){
                        int last=start+j*cols+k;
                        foam.Quad(last-cols-1,last-cols,last,last-1);
                    }
                }
            }
        }
        RNG rng=new RNG(7421403);
        // Water globules close to the lip, larger vapour plumes over the
        // central impact, plus horizontal eddies blown off the collapsed rim.
        for(int i=0;i<185;i++){
            float theta=Draw(rng,-PI,PI);
            bool near=i<74;
            float r=near?Lip(theta)+Draw(rng,-3.71f,-.987f):Draw(rng,10,27);
            float h=near?Crown(theta)+Draw(rng,-1.92f,-.78f):Draw(rng,-13.2f,-5.63f);
            float width=near?Draw(rng,2.08f,4.81f):Draw(rng,5.34f,12.89f);
            foam.Quad(Pole(theta,h,r),width,(near?1:2)+Draw(rng,.001f,.998f));
        }
        for(int i=0;i<96;i++){
            float th=Draw(rng,-PI,PI);
            foam.Quad(Pole(th,Draw(rng,.088f,1.71f),Draw(rng,63,163)),
              Draw(rng,4,22),3+Draw(rng,.001f,.998f));
        }
        // Fan the impact along a handful of unequal scallops. A coarse
        // ribbon describes the sheet, with drops separating at the crest.
        // Travel is evaluated on the GPU inside the existing vapour draw.
        RNG spray=new RNG(13472);
        for(int k=0;k<17;k++){
            float theta=Tau*(k+Draw(spray,-.25f,.25f))/17;
            float energy=Draw(spray,.50f,.99f);
            for(int j=0;j<4;j++){
                float yaw=theta+Draw(spray,-.123f,.123f);
                float launch=energy*Draw(spray,.73f,1f);
                float phase=Draw(spray,.002f,.994f);
                Vector3 root=Pole(yaw,-10.5f+Draw(spray,-1.3f,1.6f),Draw(spray,14.7f,18.9f));
                for(int n=0;n<=10;n++){
                    for(int side=-1;side<=1;side+=2)
                        foam.Vertex(root,new Vector4(side,n*.1f,launch,4+phase));
                    int p=foam.Count-1;
                    if(n!=0)foam.Quad(p-3,p-2,p,p-1);
                }
                for(int i=0;i<11;i++)
                    foam.Quad(Pole(yaw+Draw(spray,-.055f,.055f),root.y+Draw(spray,-.49f,.84f),root.magnitude*.838f),
                         launch*Draw(spray,.84f,1.06f),5+Draw(spray,.003f,.993f));
            }
        }
    }
    public static void BakeNarrows(){
        Tides();
        UnityEditor.AssetDatabase.SaveAssets();
    }
    // Allow a shoreline review without regenerating the world's sky library.
    public static void Surf(){
        if(!Application.isBatchMode)throw new System.InvalidOperationException();
        var foam=new Shape();Falls(foam);
        Piece("Vapour",foam.Finish(36));
        UnityEditor.AssetDatabase.SaveAssets();
        LayerReview.Check();
    }
    static partial void Tides() {
        Shape shell=new Shape(),foam=new Shape();
        Shelf(shell); Falls(foam);
        Piece("Tide",shell.Finish(.83f));
        Piece("Vapour",foam.Finish(36));
    }
}