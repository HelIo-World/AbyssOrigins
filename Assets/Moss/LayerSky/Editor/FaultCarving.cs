using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Authored in a local cliff frame. +X follows the wall, +Y points upward,
// +Z projects into the void. The GPU converts the anchor to the actual
// eroded radius. Small branches share their parent's anchor and random seed.
public sealed class FaultCarving {
    const float Tau=PI*2;
    const int Back=0,Tooth=1,Grit=2,Root=3,Frond=4,Lichen=5,Blade=6,
        Ice=7,Rind=8,Chalk=9,Trail=10,Bud=11,Needle=12,Gateway=13;
    public readonly List<Vector3> p=new List<Vector3>(),n=new List<Vector3>();
    public readonly List<Vector4> lift=new List<Vector4>();
    public readonly List<Vector2> grain=new List<Vector2>();
    public readonly List<int> faces=new List<int>();
    // Clusters survive as a unit while their attachment family is present.
    // When a detail class omits one, fold it back under the slab before that
    // cut. Each vertex in an attachment family gets exactly the same timing.
    public readonly List<Vector2> travel=new List<Vector2>();
    public static FaultCarving[] Tiers(int region,int type) {
        var result=new FaultCarving[3];
        var keys=new HashSet<float>[3];
        for(int lod=0;lod<3;lod++){
            result[lod]=new FaultCarving(region,type,lod);
            keys[lod]=new HashSet<float>();
            foreach(Vector4 v in result[lod].lift)keys[lod].Add(v.w);
        }
        foreach(FaultCarving part in result){
            for(int j=0;j<part.p.Count;j++){
                if(part.p[j].z<.5f){part.travel.Add(Vector2.zero);continue;}
                float k=part.lift[j].w;
                float end=keys[2].Contains(k)?FaultWall.FarLimit:
                    keys[1].Contains(k)?FaultWall.MiddleLimit:FaultWall.NearLimit;
                float a=end*((end==FaultWall.FarLimit?.63f:.676f)+.098f*k);
                float b=end*((end==FaultWall.FarLimit?.853f:.935f)+.048f*k);
                part.travel.Add(new Vector2(a,b));
            }
        }
        return result;
    }
    readonly int detail;
    readonly int seed;
    public int Count=>faces.Count/3;
    int Steps(int near,int mid,int far)=>detail==0?near:detail==1?mid:far;
    public FaultCarving(int region,int type,int level){
        detail=level;
        seed=region*16493+type*61121+901;
        Plane();
        switch(region){
            case 0: Precipice(type);break;
            case 1: Rainfall(type);break;
            case 2: Fault(type);break;
            case 3: Mantle(type,false);break;
            case 4: Mantle(type,true);break;
        }
    }
    float R(int i,int salt)=>Descent.Random01(seed+1879*i,salt+561);
    float B(int i,int salt)=>2*R(i,salt)-1;
    static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
    static Vector2 U(float x,float y)=>new Vector2(x,y);
    static float S(float a,float b,float t)=>Descent.Fade(a,b,t);
    static float Bow(float t)=>4*t*(1-t);
    int Vertex(Vector2 anchor,int material,float key,Vector3 q,Vector3 axis,float ao,float v) {
        int k=p.Count;
        p.Add(V(anchor.x,anchor.y,material));
        n.Add(axis);
        lift.Add(new Vector4(q.x,q.y,q.z,key));
        grain.Add(U(ao,v));
        return k;
    }
    void Tri(int a,int b,int c){faces.Add(a);faces.Add(b);faces.Add(c);}
    void Plane() {
        int x=FaultWall.Width,y=FaultWall.Steps,w=x+1;
        for(int j=0;j<=y;j++)
            for(int i=0;i<=x;i++){
                int k=Vertex(U((float)i/x,(float)j/y),Back,0,Vector3.zero,Vector3.forward,1,0);
                if(i>0&&j>0) {
                    if(((i+j)&1)==0){
                        Tri(k-w-1,k-w,k-1);
                        Tri(k-w,k,k-1);
                    }else{
                        Tri(k-w-1,k-w,k);
                        Tri(k-w-1,k,k-1);
                    }
                }
            }
    }
    // Parallel-transported sections keep a clean silhouette even where a
    // damp root bends back against its mother cliff. Adjacent rows determine
    // the taper normal. The cap is a separate plane, never a collapsed ring.
    void Rib(Vector2 anchor,int kind,float key,int rows,int sides,
        Func<float,Vector3> line,Func<float,Vector2> widths,float etch,float ao=.48f){
        int start=p.Count;
        Vector3 dir=line(.003f)-line(0);
        Vector3 x=Abs(dir.normalized.x)>.85f?Vector3.forward:Vector3.right;
        float swirl=key*12.9f;
        Vector3[] points=new Vector3[(rows+1)*sides];
        for(int j=0;j<=rows;j++){
            float t=j/(float)rows;
            Vector3 at=line(t),axis=(line(Min(t+.013f,1))-line(Max(0,t-.013f))).normalized;
            x=(x-axis*Vector3.Dot(x,axis)).normalized;
            Vector3 z=Vector3.Cross(axis,x);
            Vector2 r=widths(t);
            for(int i=0;i<sides;i++){
                float a=Tau*i/sides+swirl+etch*.141f*Sin(3.3f*t+key*23);
                float rough=1+etch*(.149f*Cos(a*3+swirl+t*.41f)+.13f*Sin(2*a-.41f*t)+.082f*Sin(a+10.6f*t));
                points[j*sides+i]=at+(x*(Cos(a)*Max(.055f,r.x))+z*(Sin(a)*Max(.055f,r.y)))*rough;
            }
        }
        for(int j=0;j<=rows;j++){
            float t=j/(float)rows;
            for(int i=0;i<sides;i++){
                int u=(i+1)%sides,w=(i+sides-1)%sides;
                Vector3 edge=points[j*sides+u]-points[j*sides+w];
                Vector3 up=points[Min(rows,j+1)*sides+i]-points[Max(0,j-1)*sides+i];
                Vector3 normal=Vector3.Cross(edge,up).normalized;
                float light=Lerp(ao,1,S(0,.48f,t))*(.916f+.084f*Cos(6.2f*i/sides+swirl));
                int k=Vertex(anchor,kind,key,points[j*sides+i],normal,light,t);
                if(j>0){
                    int next=start+j*sides+u;
                    Tri(k-sides,next-sides,k);Tri(next-sides,next,k);
                }
            }
        }
        for(int j=0;j<=1;j++){
            int end=start+sides*rows*j,centre=p.Count;
            var d=(line(j==1?1:0)-line(j==1?.997f:.003f)).normalized;
            Vertex(anchor,kind,key,line(j),d,j==0?ao:1,j);
            for(int i=0;i<sides;i++){
                int h=(i+1)%sides;
                Tri(centre,end+(j==0?h:i),end+(j==0?i:h));
            }
        }
    }
    void Leaf(Vector2 pin,float key,Vector3 baseP,float span,float a,float tilt,float thick,int kind=Frond){
        Vector3 axis=V(Cos(a),0,Sin(a));
        Vector3 side=V(-Sin(a),0,Cos(a));
        int count=Steps(4,3,2);
        int prevA=0,prevB=0;
        for(int j=0;j<=count;j++){
            float t=j/(float)count;
            Vector3 centre=baseP+axis*(span*t)+Vector3.up*(span*(tilt*t+.213f*Bow(t)));
            float width=thick*(.021f+(.726f+.526f*t)*Bow(t));
            Vector3 normal=(Vector3.up-axis*(tilt+.852f*(1-2*t))).normalized;
            int a0=Vertex(pin,kind,key,centre-side*width,normal,.48f+.51f*t,t);
            int b0=Vertex(pin,kind,key,centre+side*width,normal,.57f+.41f*t,t);
            if(j>0){Tri(prevA,prevB,a0);Tri(a0,prevB,b0);}
            prevA=a0;prevB=b0;
        }
    }
    void Moss(Vector2 pin,float key,Vector3 p0,int i,float size,int count){
        if(detail>1)return;
        int leaves=detail==0?count:(count+1)/3;
        for(int j=0;j<leaves;j++){
            float a=2.397f*j+21.3f*R(i,120);
            float length=size*(.643f+.763f*R(i,j+163));
            float angle=.33f+.763f*B(i,j+146);
            Leaf(pin,key,p0,length,a,angle,length*(.159f+.127f*R(i,j+201)),j%4==1?Lichen:Frond);
        }
    }
    void Tassel(Vector2 pin,float key,Vector3 p0,float t,int i,int count){
        if(detail==2)return;
        for(int j=0;j<(detail==0?count:(count+2)/3);j++) {
            float a=R(i,j+179)*Tau;
            float b=R(i,j+322)*1.46f;
            Vector3 foot=p0;
            foot+=V(b*Cos(a),.64f,b*Sin(a));
            float h=t*(.342f+.749f*R(i,j+147));
            float width=(.063f+.17f*R(i,j+519))*(1f+t/18f);
            Func<float,Vector3> vine=u=>foot+V(.126f*h*u*Sin(1.816f*u+a),-h*u,h*.073f*u*Cos(3*u+1.75f*a));
            Rib(pin,Trail,key,Steps(5,3,2),3,vine,u=>U(width*(1-.766f*u),width*(.873f-.719f*u)),.48f);
            if(j==0&&detail==0){
                for(int k=0;k<4;k++){
                    float v=.147f+.171f*k;
                    Leaf(pin,key,vine(v),width*5.4f,a+k*2.42f,-.71f,width*1.41f,Lichen);
                }
            }
        }
    }
    // Great Fault. The protuberances are short, upward swept and nearly
    // parallel in a family, as on the lower rim of the printed section.
    void Precipice(int type){
        for(int i=0;i<Steps(36,26,18);i++){
            float v=Repeat(.2281f+.65893f*i,1);
            Vector2 pin=U(.022f+.951f*Repeat(.1183f+i*.39321f,1),.015f+.974f*v);
            float key=R(i,1);
            float size=(i<8?1.36f:i<18?.99f:.63f)*Lerp(.73f,1.19f,R(i,2));
            float dx=3.49f*B(i,7);
            Func<float,Vector3> axis=t=>V(dx*t*t,size*(-5.13f+6.7f*t+10.74f*t*t),size*(-11+31.5f*t-10.13f*t*t));
            Rib(pin,Tooth,key,Steps(5,3,2),Steps(7,5,4),axis,t=>U(
                size*(6.15f-5.53f*t+.57f*Bow(t)),size*(7.19f-6.83f*t+.56f*Bow(t))),.99f,.33f);
            // Smaller teeth share the blunt root but break up the upper edge.
            if(i<Steps(21,7,1)) {
                float side=(i%2==0?1:-1)*size;
                Rib(pin,Tooth,key,Steps(4,3,2),5,
                    t=>axis(.268f+t*.6f)+V(side*(1.4f+2.74f*t),-.41f,1.17f*size),
                    t=>U(size*(2.3f-2.14f*t),size*(3.1f-2.63f*t)),.926f,.44f);
            }
            if(i<Steps(10,3,0)){
                Moss(pin,key,axis(.714f)+V(-.13f,1.46f,-.174f),81+i,1.32f*size,4);
                Tassel(pin,key,axis(.52f)+V(.24f,-.38f,2.21f),size*9.73f,5337+i,3);
            }
        }
        for(int i=0;i<Steps(9,6,3);i++){
            int j=i+227;
            float dir=R(j,1)<.5f?-1:1;
            float span=Lerp(26,57,R(j,3)),r=Lerp(1.87f,4.17f,R(j,4));
            float h=2.61f*B(j,7);
            Vector2 a=U(.18f+.64f*R(j,5),.073f+.88f*Repeat(.2432f*i+type*.136f,1));
            Rib(a,Grit,R(j,2),Steps(6,4,3),Steps(6,5,4),
                t=>V(dir*span*(t-.5f),h*(t-.5f)+1.17f*Bow(t),-8+13.13f*Bow(t)),
                t=>U(r*1.47f,r*.83f),.846f);
        }
        // Arch only at the very first landing. The associated cleft is
        // carved into the relief, giving the threshold actual depth.
        if(type==FaultWall.Variant(40,0)){
            // The opening in the backing, not the ornament, carries the gap.
            // Flank it with two sloping, heavily eroded battered jambs and a
            // projecting brow. Every root starts behind the cut.
            Vector2 pin=U(.023f,.253f);
            for(int side=-1;side<=1;side+=2){
                for(int i=0;i<Steps(6,4,2);i++){
                    int id=i+431+37*side;
                    float size=i==0?6.21f:i<3?4.41f:2.83f;
                    float outward=i==0?0:(i%2==0?1:2)*4.67f;
                    float z=36+14*R(id,126);
                    float h=14+6*R(id,70);
                    Rib(pin,Gateway,R(id,211),Steps(8,6,4),Steps(7,6,5),
                        t=>V(side*(12+outward+7*(1-t))+3*Sin(4.3f*t+id),
                               -24+(h+23)*t,z*Bow(t*.694f)-14+2.5f*i),
                        t=>U(size*(1.43f-.68f*t),size*(1.2f-.181f*t)),.94f,.52f);
                }
            }
            for(int j=0;j<Steps(7,4,2);j++){
                int id=j+977;
                float width=j==0?6.67f:2.41f+R(id,301)*2.47f;
                float h=18+R(id,154)*6.4f;
                float z=36+15*R(id,122);
                float a=12*B(id,106);
                Rib(pin,Gateway,R(id,303),Steps(8,6,4),Steps(8,6,5),
                    t=>V(a+57*(t-.5f),h+4.1f*Sin(4.77f*t+j)+.711f*j,-9+(z+8)*Bow(t)),
                    t=>U(width*(.7f+Bow(t)*.636f),width*.81f),.86f,.39f);
            }
            // A return beneath the threshold catches a sliver of light.
            Rib(pin,Gateway,.413f,Steps(7,6,4),Steps(7,6,4),
                t=>V(52*(t-.5f),-14+2.8f*t,-13+57*Bow(t)),t=>U(6.75f,4.72f),.71f,.39f);
        }
    }
    // Broad stone fans project into the green chamber. The hanging roots
    // share the same anchor so the silhouette survives all patch rotations.
    void Rainfall(int type){
        for(int i=0;i<Steps(4,3,2);i++){
            int j=i+11;
            float key=R(j,1),dir=(i+type)%2==0?-1:1;
            float len=R(j,3)*14+23;
            float w=Lerp(14,27,R(j,4)),rise=Lerp(21,42,R(j,5));
            float turn=dir*(5+11*R(j,10));
            Vector2 pin=U(.195f+.62f*Repeat(.62f*i+.112f*type,1),.195f+.68f*Repeat(.24f*type+.382f*i,1));
            Func<float,Vector3> ledge=t=>V(turn*(t-.377f)+4.53f*Bow(t),rise*(.51f*t+.107f*Bow(t)-.384f),-16+(len+16)*t);
            Rib(pin,Grit,key,Steps(8,5,3),Steps(10,7,5),ledge,
                t=>U(w*(1.087f-.916f*t+.469f*Bow(t)),(13.39f-11.71f*t+.345f*Bow(t))),.91f);
            // The fine drapery is fastened to cross ribs at the lip.
            for(int r=0;r<Steps(4,2,1);r++) {
                float u=.461f+.102f*r;
                float span=w*(.803f-.073f*r);
                float bias=2.53f*B(j,r+43);
                Vector3 lip=ledge(u);
                Rib(pin,Grit,key,Steps(6,4,3),Steps(6,5,4),
                    t=>lip+V(span*(2*t-1),bias+2.86f*Bow(t),-5+18*Bow(t)-r*1.51f),
                    t=>U((.814f+.184f*Bow(t))*(4.18f-.62f*r),2.07f+1.19f*Bow(t)),.74f,.52f);
            }
            Func<float,Vector3> brace=t=>V(-.461f*turn+turn*.73f*t,-rise+rise*t,-14+(len*.763f+11)*t*t);
            Rib(pin,Root,key,Steps(9,6,4),Steps(8,6,4),brace,t=>U(
                6.83f+4.3f*Bow(t),7.17f+1.09f*Bow(t)),.782f);
            for(int k=0;k<Steps(5,3,1);k++) {
                float u=k==0?.61f:k==1?.84f:k==2?.46f:k==3?.92f:.748f;
                float lateral=w*B(j,44+k)*.28f;
                Vector3 centre=ledge(u)+V(lateral,0,0);
                float sideRise=R(j,51+k)*.47f+.53f;
                float above=(13.39f-11.71f*u)*.69f;
                Vector3 bud=centre+V(-.911f,above,-.137f);
                Moss(pin,key,bud,145*j+7*k,Lerp(3.11f,6.53f,sideRise),9);
                Tassel(pin,key,centre+V(.57f,-above*.76f,1),Lerp(19,38,R(j,61+k)),14*j+15*k,4);
            }
            for(int k=0;k<Steps(3,1,0);k++) {
                float phase=k*Tau/3+R(j,7)*1.5f;
                Rib(pin,Root,key,Steps(9,5,3),5,
                    t=>brace(t)+V(7.45f*Sin(2*t+phase),.71f,6.71f*Cos(2*t+phase)),
                    t=>U(1.67f+Bow(t),1.31f+1.78f*Bow(t)),.623f);
            }
        }
        int seed=86+type;
        float a=R(seed,171);
        Vector2 anchor=U(.38f,.55f);
        float off=31*B(seed,55);
        Func<float,Vector3> spine=t=>V(-17+23*t+off*Sin(2.83f*t),-80+156*t,-24+51*Bow(t));
        Rib(anchor,Root,a,Steps(15,10,6),Steps(10,7,5),spine,
            t=>U(5.3f+14*(1-Bow(t)),7.1f+7*(1-Bow(t))),.803f);
        if(detail==0){
            for(int k=0;k<6;k++){
                float at=.29f+.071f*k;
                float dir=(k%2)*2-1;
                var baseP=spine(at);
                Rib(anchor,Tooth,a,5,6,
                    t=>baseP+V(dir*t*7.63f,-2+13*t,3.86f+8.09f*t),
                    t=>U(3.97f-3.74f*t,2.86f-2.55f*t),.82f);
                var p0=baseP+V(dir*3.89f,2.34f,8.45f);
                for(int j=0;j<4;j++){
                    float u=.73f+j*.573f;
                    Rib(anchor,Bud,a,4,4,
                        t=>p0+V(Cos(u)*t*4.3f,1.61f*t+1.27f*Bow(t),Sin(u)*t*4.7f),
                        t=>U(.2f+.27f*Bow(t),.17f+.24f*Bow(t)),.4f);
                }
            }
        }
    }
    // Below the garden broad cross-bedded plates give rise to tilted
    // supports. A separate diagonal family cuts across the first.
    void Fault(int type){
        for(int i=0;i<Steps(3,3,2);i++){
            int id=i+516;
            float key=R(id,31);
            float dir=i==2?-1:1;
            float reach=20+19*R(id,32),span=72+42*R(id,33);
            float ls=31+22*R(id,34);
            float width=7+8*R(id,35);
            Vector2 anchor=U(.201f+.3f*i,.31f+.43f*Repeat(.477f*i+.273f*type,1));
            Func<float,Vector3> bridge=t=>V(
                dir*ls*(t-.5f)-7.25f*Bow(t),span*(t-.529f),-13+(reach+10)*Bow(t));
            int ribs=Steps(6,3,2);
            for(int j=0;j<ribs;j++){
                float a=j==0?0:(j%2==0?-1:1)*(.46f+.53f*R(id,j+56));
                float start=R(id,j+14)*.12f;
                float last=j==0?1:.737f+.21f*R(id,j+66);
                float r=j==0?width:width*Lerp(.239f,.61f,R(id,83+j));
                float k=.36f+a*.173f;
                Rib(anchor,j==0?Blade:j%2==0?Ice:Grit,key,
                    j==0?Steps(11,7,5):Steps(8,5,3),Steps(7,6,4),
                    t=>bridge(Lerp(start,last,t))+V(a*width,-a*width*k,j==0?0:r*.79f),
                    t=>U(r*(1.12f-.58f*t),r*(.823f+.386f*Bow(t))),.437f);
            }
            if(detail<2){
                for(int k=0;k<Steps(6,3,0);k++){
                    float direction=R(id,k+93)>.5f?-1:1;
                    Vector3 from=bridge(.339f+.052f*k);
                    float h=R(id,k+96)*20+12;
                    float r=2+3.14f*R(id,k+101);
                    Rib(anchor,Blade,key,Steps(4,3,2),5,
                        t=>from+V(direction*t*h*.57f,t*h,3+t*h*.28f),
                        t=>U(r*(1-.95f*t),2.73f-2.53f*t),.42f);
                    if(k%3==0)Tassel(anchor,key,from+V(0,-.63f,width*.693f),16,k+id,3);
                }
            }
        }
        for(int i=0;i<Steps(5,3,2);i++){
            float a=R(i,63);
            float h=R(i,95)*7+7;
            Vector2 anchor=U(.176f+i*.154f,.16f+.71f*Repeat(.357f*i+.623f*type,1));
            Rib(anchor,Blade,a,Steps(8,5,3),Steps(7,5,4),
                t=>V(-21+46*t,-7+16*t,-17+31*Bow(t)),
                t=>U(h*.77f,h),.618f);
        }
    }
    void Mantle(int type,bool shore){
        int columns=Steps(20,13,8);
        for(int i=0;i<columns;i++){
            int id=i+51;
            int family=i%3;
            float a=R(id,157),u=Repeat(i*.381966f+.183f*type,1);
            float y=shore?(.445f+.19f*R(id,163)):(.196f+.76f*Repeat(i*.616f+.29f*type,1));
            Vector2 pin=U(.025f+.951f*u,y);
            float w=(i>=8?.61f:1.16f)*(4.621f+7.96f*R(id,173));
            float h=(i>=8?.64f:1)*(66+45*R(id,182));
            float lean=B(52+family,72)*.084f*h;
            float depth=9+13*R(id,173);
            float sway=B(id,177)*3.41f;
            float incline=.51f+.49f*R(id,189);
            float toe=shore?-.77f:-.55f;
            Func<float,Vector3> axis=t=>V(lean*(t-.5f)+sway*Bow(t),h*(toe+t),-10+depth*Bow(t)+5*(1-t));
            Rib(pin,i%4==3?Ice:Chalk,a,Steps(6,4,3),Steps(7,6,4),axis,
                t=>U(w*(1.27f-.63f*t),w*incline*(1.16f-.23f*t+.33f*Bow(t))),.45f);
            if(i<Steps(10,5,0)){
                for(int j=0;j<Steps(4,2,0);j++){
                    int q=122+11*j;
                    float x=R(id,q)*w*1.45f-.65f*w;
                    float d=R(id,q+2)*.68f+.416f;
                    float z=w*incline*d;
                    float b=R(id,q+4)*.16f;
                    float t0=.19f+b,t1=.71f+R(id,q+3)*.236f;
                    Rib(pin,j%3==1?Ice:Needle,a,Steps(5,3,2),5,
                        t=>axis(Lerp(t0,t1,t))+V(x,0,z+.31f*Bow(t)),
                        t=>U(w*.173f*(1-.55f*t),w*.213f*(1-.68f*t)),.262f);
                }
            }
        }
        if(!shore)return;
        // The sea is four metres below the littoral walkway. Fluted toes
        // widen abruptly into pale, battered platforms at the actual datum.
        for(int i=0;i<Steps(9,6,4);i++){
            int id=i+971;
            float key=R(id,42),h=2.27f+3.16f*R(id,45);
            float length=(i<4?49:22)*(1+.56f*R(id,52));
            float w=12+16*R(id,44);
            float angle=B(id,416)*10.26f;
            Vector2 pin=U(.03f+.944f*Repeat(i*.31263f+.081f*type,1),.375f);
            Func<float,Vector3> trail=t=>V(angle*t+7.67f*Bow(t)*B(id,948),h-4.63f-1.2f*t-.56f*Bow(t),-14+length*t);
            Rib(pin,Rind,key,Steps(7,5,4),Steps(10,8,6),trail,
                t=>U(w*(1.49f-.919f*t+.118f*Bow(t)),6.7f-2.38f*t),.573f);
            if(detail==0){
                for(int j=0;j<4;j++){
                    float s=R(id,340+j)*.28f+.56f;
                    float r=1.64f+R(id,353+j)*2.43f;
                    Vector3 foot=trail(s)+V(B(id,421+j)*w*.63f,2.83f,2.37f);
                    Rib(pin,Ice,key,3,6,
                        t=>foot+V((.84f+1.22f*B(id,393+j))*r*t,(R(id,155+j)*1.13f+1.37f)*r*(t-.35f),.56f*r*t),
                        t=>U(r*(1-.91f*t),r*(1-.72f*t)),.274f);
                }
            }
        }
    }
}
