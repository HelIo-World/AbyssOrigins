using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// The fracture is built in the ledge frame. z is depth into the wall.
// The small undercut above the pair is the only purchase for the cable.
internal sealed class FaultMouth : System.IDisposable {
    readonly GameObject hollow,screen,spray;
    readonly Mesh bank=new Mesh(),quad=new Mesh(),drops=new Mesh();
    readonly Material stone,veil;
    readonly List<Vector3> verts=new();
    readonly List<Color> paint=new();
    readonly List<int> index=new();
    readonly System.Random rng=new(2781);
    static Vector3 U=>Vector3.up;
    float Pick(float a,float b)=>Lerp(a,b,(float)rng.NextDouble());
    public static Vector3 Hold=>new(-.71f,2.14f,-.76f);
    static GameObject Build(string name,Mesh mesh,Material mat){
        var obj=new GameObject(name){hideFlags=HideFlags.DontSave};
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=obj.AddComponent<MeshRenderer>();
        r.sharedMaterial=mat;
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        r.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
        r.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
        return obj;
    }
    void Vertex(Vector3 v,Color c){verts.Add(v);paint.Add(c);}
    void Join(int a,int b,int n){
        for(int i=0;i<n;i++){
            int j=(i+1)%n;
            index.Add(a+i);index.Add(b+i);index.Add(b+j);
            index.Add(b+j);index.Add(a+j);index.Add(a+i);
        }
    }
    void Upload(Mesh mesh){
        mesh.Clear();
        mesh.SetVertices(verts);mesh.SetColors(paint);mesh.SetTriangles(index,0);
        mesh.RecalculateNormals();
        verts.Clear();paint.Clear();index.Clear();
    }
    static float Rock(Vector3 p)=>.52f*PerlinNoise(p.x+.39f*p.z+134,p.y-.41f*p.z+48)
        +.32f*PerlinNoise(p.x*3.71f-p.y+35,p.z*4.82f+p.y*2+75)
        +.16f*PerlinNoise(28+p.x*14+p.z*7,10+p.y*9+p.x);
    // Local pigment channels: light trapped in the fracture, iron and
    // mineral crust. Alpha zero is reserved for the landing droplets.
    static Color Pigment(float light,float iron=0,float crust=0)=>new(light,iron,crust,1);
    static float Step(float a,float b,float v)=>SmoothStep(0,1,InverseLerp(a,b,v));
    static float Fold(float a)=>Mathf.Sign(a)*Pow(Abs(a),.77f);
    // A faceted piece of bedding, with a broken bevel and a shear plane.
    void Slab(Vector3 center,Vector3 size,Quaternion q,Color tone,float shear=0){
        const int n=9;
        float a0=Pick(0,.66f);
        float cut=Pick(-.19f,.21f),tilt=Pick(-.23f,.28f);
        int start=verts.Count;
        for(int j=0;j<6;j++){
            float y=j switch{0=>-1,1=>-.84f,2=>-.41f,3=>.59f,4=>.87f,_=>1};
            float r=j switch{0=>0,1=>.71f,2=>1,3=>.94f,4=>.65f,_=>0};
            int row=verts.Count;
            for(int i=0;i<n;i++){
                float a=a0+i*(2*PI/n);
                float w=r*(.94f+.107f*Sin(3*a+2*a0)+Pick(-.085f,.096f));
                float x=Fold(Cos(a))*w,z=Fold(Sin(a))*w;
                var v=new Vector3(x+cut*y, y+x*shear+z*tilt+r*Pick(-.091f,.091f),z+tilt*y);
                var c=tone;
                c.r*=.83f+.21f*y+w*Pick(.018f,.32f);
                c.b*=Clamp01(.65f+.56f*y+z*-.2f);
                if(r>0||i==0)Vertex(center+q*Vector3.Scale(size,v),c);
            }
            if(j==0)continue;
            if(j>1&&j<5){Join(row-n,row,n);continue;}
            for(int i=0;i<n;i++){
                int d=(i+1)%n;
                if(j==1){index.Add(start);index.Add(row+i);index.Add(row+d);}
                else {index.Add(row);index.Add(row-n+d);index.Add(row-n+i);}
            }
        }
    }

    // The base wall bows around the shaft. The deeper section recedes
    // behind the first shelves. Keep the descent lane clear at x = 0.
    static float Wall(float x,float y){
        float d=Max(0,-y),back=Max(0,d-51);
        float seam=x+.148f*y+.8f*Sin(.13f*y);
        float ledges=PerlinNoise(85+seam*.135f,106+y*.049f)-.52f;
        float flake=PerlinNoise(13+.47f*seam,176+.174f*y)-.48f;
        float z=1.12f+.049f*d+.0062f*back*back-.00326f*x*x;
        z+=3.72f*ledges+1.16f*flake+.17f*Sin(3.36f*seam-.3f*y);
        return Lerp(Max(.42f,z),z,Step(2,6,Abs(x)))+10*Step(56,65,Abs(x))+7*Step(13,25,y);
    }
    // Recessed roots and a long train below each dark, upturned tooth.
    // Raised flutes run from the heel to the chipped tip.
    readonly List<Vector4> spurs=new();
    void Spur(float x,float y,float w,float reach,float lean,int n){
        float exposed=Step(1.8f,9,Abs(x))*(1-Step(51,92,-y));
        lean-=exposed*.256f;
        w*=1-.122f*exposed;
        spurs.Add(new(x,y,w,reach));
        float roll=Pick(.02f,2.6f),lift=Pick(.088f,.26f);
        float z=Wall(x,y),value=Pick(.73f,1.21f),ferric=Pick(.62f,1);
        int stages=n>12?16:n>7?7:4;
        for(int j=0;j<=stages;j++){
            int row=verts.Count;
            float t=j/(float)stages;
            float core=Pow(1-t,1.07f);
            float r=w*(.049f+.95f*core)*(.97f+.071f*Cos(13*t+roll));
            for(int i=0;i<n;i++){
                float a=roll+i*2*PI/n;
                float dy=Sin(a),dx=Cos(a);
                float ridge=(.88f+.124f*Sin(4*a+.25f)+.115f*Cos(3*a+roll));
                float chipping=.73f+.31f*ridge+.088f*Sin(9*a-2*t+roll)+Pick(-.17f,.15f);
                float radius=r*ridge*chipping;
                float u=x+radius*dx+lean*t*w;
                float v=y+radius*dy*(.996f+Max(0,-dy)*2.36f*core)+reach*t*(lift+.21f*t);
                float seat=Wall(u,v)+(.13f+.48f*w)*(1-t*3);
                float depth=Lerp(seat,z,Step(0,.63f,t))-reach*t+w*(.147f*Sin(2*a+t)*core+.079f*core*Sin(6*a-t*17));
                float glint=Step(-.08f,.89f,dy-.26f*dx)*Step(.035f,.34f,t);
                Vertex(new(u,v,depth),Pigment(value*(.54f+.26f*t+.16f*dy+.34f*glint+Pick(-.17f,.16f)),
                       ferric*(.84f+.16f*t),glint*.65f+.46f*t*t));
            }
            if(j>0)Join(row-n,row,n);
        }
        int peak=verts.Count;
        Vertex(new(x+w*lean,y+reach*(lift+.21f),z-reach-.061f*w),Pigment(value,ferric,.75f));
        for(int i=0;i<n;i++){
            index.Add(peak);index.Add(peak-n+(i+1)%n);index.Add(peak-n+i);
        }
    }

    // Bake soft contact shadows into the surrounding wall, elongated
    // down the fall line. Restrict each test to the tooth's own sector.
    void Occlude(int first,int last,int n){
        foreach(var v in spurs){
            float w=v.z;
            float x=v.x,y=v.y-1;
            int mid=RoundToInt(Atan2(y/(y>0?27f:138f),x/68)*n/(2*PI));
            int span=Min(n/2-1,4+CeilToInt((w+1)*110/Max(3,Abs(x)+Abs(y)*.48f)));
            for(int row=first;row<last;row+=n){
                for(int i=mid-span;i<=mid+span;i++){
                    int j=row+(i+n)%n;
                    Vector3 p=verts[j];
                    float t=(v.y-p.y)/Max(w,.442f*v.w);
                    if(t< -1.1f||t>6)continue;
                    float u=(p.x-x)/w-.26f*t;
                    if(Abs(u)>1.74f)continue;
                    float edge=u*u+.032f*t*t+Max(0,-t);
                    float dark=1-Step(.15f,1.67f,edge);
                    Color c=paint[j];
                    c.r=Max(.131f,c.r*(1-.88f*dark));
                    c.g+=.11f*dark;
                    paint[j]=c;
                }
            }
        }
        spurs.Clear();
    }

    void Carve(){
        const int n=160;
        // Follow one irregular continuous surface from inside the tunnel,
        // over the pale weathering edge and down the face of the shaft.
        for(int k=-44;k<=29;k++){
            int row=verts.Count;
            float depth=Max(0,-k/44f),flare=Max(0,k/29f);
            float z=7.4f*depth-.164f+1.36f*flare*flare;
            for(int i=0;i<n;i++){
                float a=i*(2*PI/n),x=Fold(Cos(a)),y=Fold(Sin(a));
                float above=Max(0,y);
                float crease=.047f*Sin(5*a+z*.8f)+.034f*Cos(11*a+.41f*z)+.018f*Sin(21*a-.78f*z);
                float r=1+crease+.059f*Sin(3*a-.65f)+.031f*Sin(8*a-1.43f);
                var p=new Vector3(x*(1.46f+2.41f*flare)*r,1.09f+y*(1.34f+2.21f*flare)*r,
                       z-.49f*above-.14f*Sin(3*a+.27f)-.14f*Sin(8*a+z));
                float noise=Rock(p*1.27f)-.47f;
                p+=new Vector3(x,y,-1.21f)*noise*(.53f+flare);
                p.x-=.126f*p.y+.17f*Sin(z*1.65f);
                p.z=Lerp(p.z,Wall(p.x,p.y),Step(.38f,1,flare));
                float weather=1-Step(.016f,.16f,Abs(k*.026f+.033f*Sin(8*a)));
                float pigment=.84f+.104f*Sin(24*a+2*z)+.72f*noise;
                Vertex(p,Pigment(pigment,.12f+noise*.57f,weather*.79f));
            }
            if(k>-44)Join(row-n,row,n);
        }
        int ring=verts.Count-n;
        for(int k=1;k<=116;k++){
            int row=verts.Count;
            float f=Pow(k/116f,1.36f);
            for(int i=0;i<n;i++){
                float a=i*(2*PI/n),u=Cos(a),v=Sin(a);
                var p=verts[ring+i]+new Vector3(68*f*u,f*v*(v<0?138:27),0);
                p.z=Wall(p.x,p.y);
                float cleavage=Rock(p*.223f);
                Vertex(p,Pigment(.62f+cleavage*.76f,cleavage*.32f,.032f));
            }
            Join(row-n,row,n);
        }

        int cliffEnd=verts.Count;
        Slab(new(0,1,6.93f),new(3,3,1.46f),Quaternion.identity,Pigment(.41f));
        // Bedding planes across the threshold. The foot strip remains flat.
        for(int j=0;j<=48;j++){
            for(int i=0;i<=48;i++){
                float x=(i-24)*.086f;
                float z=j*.145f-.27f-.063f*Sin(8*x)-.041f*Cos(17*x);
                float r=Rock(new Vector3(x,0,z)*2.4f)-.5f;
                float h=r*Lerp(.013f,.24f,Step(.60f,1.6f,Abs(x)));
                Vertex(new(x,h,z),Pigment(.84f+.54f*r,.12f,.45f*(1-Step(-.14f,.42f,z))));
                int q=verts.Count-1;
                if(i*j>0){index.Add(q-50);index.Add(q-49);index.Add(q);index.Add(q);index.Add(q-1);index.Add(q-50);}
            }
        }
        for(int i=0;i<25;i++){
            float x=(i-12)*.15f;
            Slab(new(x,-.83f,.32f),new(Pick(.19f,.43f),Pick(.71f,.84f),Pick(.49f,.79f)),
                 Quaternion.Euler(9,17,6),Pigment(.88f,.25f,.51f),.24f);
        }
        for(int i=0;i<192;i++){
            float a=Pick(-.22f,PI+.22f),x=Cos(a),y=Sin(a);
            float z=Pick(-.1f,5.11f);
            float r=Pick(.145f,.489f);
            float h=Pick(.34f,.855f);
            var v=new Vector3(x*1.60f-.19f*y,1.14f+y*1.53f,z-.5f*y);
            Slab(v,new(r,Min(h,(1.27f-.84f*y)),r*1.11f),
                 Quaternion.Euler(-12,Pick(-32,17),Pick(3,22)),Pigment(Pick(.53f,1.15f),Pick(.04f,.39f),.49f*(1-Step(0,.64f,z))),.35f);
        }
        for(int i=0;i<134;i++){
            float side=i%2==0?-1:1;
            float z=Pick(-.24f,4.92f),m=Pick(.005f,1);
            float r=.021f+m*m*.31f;
            float x=side*(Pick(.72f,1.5f)+r*1.26f);
            Slab(new(x,.033f,z),new(r,r*Pick(.46f,1.61f),r*1.32f),
                 Quaternion.Euler(-16,Pick(-62,13),17),Pigment(Pick(.62f,1.24f),.16f,.34f),.36f);
        }
        Slab(Hold+new Vector3(.019f,.50f,.16f),new(.49f,.51f,.48f),Quaternion.Euler(11,4,16),Pigment(.91f,.24f,.72f));
        Slab(Hold+new Vector3(.004f,.136f,0),new(.22f,.177f,.185f),Quaternion.Euler(-4,8,13),Pigment(.89f,.21f,.73f));

        // Clusters of unequal scale rather than rows. The keep-out strip
        // is shared by the anchor, the falling pair and the trailing camera.
        for(int i=0;i<603;i++){
            float x=Pick(-58,58),y=Pick(-104,21);
            float w=Pick(.39f,1.12f)*(i<59?1.65f:1);
            if(Abs(x)<2.44f+w*1.52f)continue;
            float lean=Pick(-.37f,.44f);
            Spur(x,y,w,w*Pick(1.68f,2.72f),lean,i<80?12:7);
            if(i%3==0)Spur(x+1.06f*w,y-.67f*w,.48f*w,w*1.49f,lean,7);
        }
        Spur(6.74f,-5.2f,1.37f,3.33f,-.36f,18);
        Spur(-6.57f,-8.15f,1.22f,3.12f,.14f,17);
        Spur(15.22f,-1.5f,1.65f,3.91f,.07f,17);
        for(int j=0;j<34;j++){
            float w=Pick(.30f,.85f);
            float x=Pick(-22,22);
            if(Abs(x)<2.3f)continue;
            Spur(x,Pick(-69,-20),w,1.86f*w,Pick(-.26f,.3f),9);
        }
        // Shorter points dot the near field. Their reach falls away under
        // the cable. Keep them embedded in the rock, well behind the line.
        for(int j=0;j<150;j++){
            float y=Pick(-65,-3.8f),x=Pick(-19,27);
            float w=Pick(.18f,.58f);
            if(Abs(x)<2.46f&&y>-21)continue;
            Spur(x,y,w,w*Pick(1.66f,2.91f),Pick(-.44f,.17f),8);
        }
        Occlude(ring,cliffEnd,n);
        // Pieces of the soft upper seam flake off in smaller scales at
        // the cave lip than the harder vertical slabs behind it.
        for(int i=0;i<252;i++){
            float a=Pick(-PI,PI),x=Fold(Cos(a)),y=Fold(Sin(a));
            if(y<-.52f&&Abs(x)<.68f)continue;
            var p=verts[ring-28*n+RoundToInt((a/(2*PI)+1)*n)%n];
            float r=Pick(.037f,.143f);
            p+=new Vector3(x,y,-.17f)*Pick(.026f,.135f);
            Slab(p,new(r,r*1.41f,r*1.34f),Quaternion.Euler(Pick(-27,20),20,Pick(-39,26)),
                Pigment(Pick(.42f,.97f),.13f,Pick(.21f,.98f)),.13f);
        }
        bank.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
        Upload(bank);
    }
    public FaultMouth(Camera cam,Vector3 shelf,Quaternion facing,Vector3 landing){
        stone=new Material(Resources.Load<Shader>("Rim/FaultStone"));
        veil=new Material(Resources.Load<Shader>("Rim/FaultLight"));
        var ink=Resources.Load<Material>("LayerSky/Fault");
        stone.SetTexture("_Bristles",ink.GetTexture("_Bristles"));
        stone.SetTexture("_SilkField",ink.GetTexture("_SilkField"));
        veil.SetTexture("_CloudVein",ink.GetTexture("_CloudVein"));
        Carve();
        hollow=Build("Fault • wet granite",bank,stone);
        hollow.transform.SetPositionAndRotation(shelf,facing);
        quad.vertices=new[]{new Vector3(-1,-1),new Vector3(-1,1),new Vector3(1,1),new Vector3(1,-1)};
        quad.triangles=new[]{0,1,2,0,2,3};
        screen=Build("Fault • light",quad,veil);
        screen.transform.SetParent(cam.transform,false);
        screen.transform.localPosition=Vector3.forward;
        drops.MarkDynamic();
        spray=Build("Fault • touchdown",drops,stone);
        spray.transform.SetPositionAndRotation(landing,facing);
        spray.SetActive(false);
    }
    public void Sample(float t){
        float dark=1-FaultBeat.E(0,.65f,t)+FaultBeat.E(FaultBeat.Duration-.84f,FaultBeat.Duration-.08f,t);
        veil.SetVector("_Beat",new(t,dark,1-FaultBeat.E(9.7f,13,t),FaultBeat.Pulse(11.8f,12.85f,14.8f,t)));
        float age=t-FaultBeat.Contact;
        bool splashing=age>=0&&age<1.53f;
        spray.SetActive(splashing);
        if(!splashing)return;
        for(int i=0;i<94;i++){
            bool second=i>=62;
            float s=age-(second?.93f:0)-.037f*(i%4);
            float a=i*2.39996f;
            Vector3 dir=new(Cos(a),0,Sin(a));
            float u=(second?.73f:1)*(.92f+1.04f*Abs(Sin(i*7.174f)));
            float h=s*(u*1.02f-4.91f*s);
            if(h<=0||s<0)continue;
            float r=(.004f+.008f*Abs(Sin(i*4.183f)))*Clamp01(h*28);
            Vector3 p=dir*(.096f+(.48f+u*.42f)*s)+U*h;
            if(second)p+=new Vector3(.34f,0,-.073f);
            else p.x+=.071f*(i%2==0?1:-1);
            int row=verts.Count;
            Vertex(p+U*r*1.21f,new(.72f,1.03f,.95f,0));
            for(int j=0;j<4;j++){
                float angle=j*PI*.5f;
                Vertex(p+new Vector3(Cos(angle),-.72f,Sin(angle))*r,new(.33f,.72f,.77f,0));
                index.Add(row);index.Add(row+1+j);index.Add(row+1+(j+1)%4);
            }
        }
        Upload(drops);
    }
    public void Dispose(){
        void Drop(Object value){
            if(!value)return;
            if(Application.isPlaying)Object.Destroy(value);else Object.DestroyImmediate(value);
        }
        foreach(var obj in new[]{hollow,screen,spray})if(obj){obj.SetActive(false);Drop(obj);}
        Drop(bank);Drop(quad);Drop(drops);Drop(stone);Drop(veil);
    }
}
