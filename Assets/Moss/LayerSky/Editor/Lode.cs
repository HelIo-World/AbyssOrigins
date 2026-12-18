using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// A petrified vascular system. Each track is a single 2 km sweep. The blocks
// are cuts of that same surface, never independently rotated tile instances.
public sealed class Lode {
    public readonly List<Vector3> p=new List<Vector3>(),n=new List<Vector3>(),anchor=new List<Vector3>();
    public readonly List<Vector4> grain=new List<Vector4>();
    public readonly List<Vector2> tint=new List<Vector2>();
    public readonly List<int> faces=new List<int>();
    public int Count=>faces.Count/3;
    readonly int slab;
    readonly bool dressing;
    const int Shell=17;
    // First sample = surveyed GobletForest landing X,Z. Last samples frame
    // the entrance, with a negative-space cut on the southern/eastern shore.
    static readonly float[] y0={-1084,-983,-1058,-1026};
    static readonly float[,] X={
      {-53,-68,-19, 27, 42,  4,-39,-63,-90,-73,-28,-51,-82},
      {-23, -4, 43, 71, 43,-15,-53,-25,  8, 34,-13,-36,-38},
      { 54, 68, 29, -4,-42,-68,-27, 25, 67, 73, 46, 38, 36},
      { 31, 12,-37,-66,-74,-15, 41, 79, 58, 26,-12,-31,-27}};
    static readonly float[,] Z={
      {-27,  6, 44, 71, 24,-24,-53,-61,-23, 18, 53, 18, -7},
      { 51, 70, 38,  3,-41,-72,-42,-16, 43, 62, 75, 69, 59},
      { 32, 18,-47,-78,-51, -7, 28, 61, 47, 61, 77, 81, 91},
      {-47,-59,-42,  7, 42, 71, 50, 19,-39,-62,-53,-65,-74}};
    static Vector3 At(int f,int k){
        k=Clamp(k,0,LowerAbyss.Levels);
        return new Vector3(X[f,k],Lerp(y0[f]+21,-3056,k/12f),Z[f,k]);
    }
    static float Ease(float a,float b,float x){float t=Clamp01((x-a)/(b-a));return t*t*(3-2*t);}
    static Vector3 Dir(float a)=>new Vector3(Cos(a),0,Sin(a));
    static Vector3 Curve(int f,float s) {
        int j=Clamp(FloorToInt(s),0,11);
        float t=s-j;
        Vector3 a=At(f,j),b=At(f,j+1);
        Vector3 l=.5f*(b-At(f,j-1)),r=.5f*(At(f,j+2)-a);
        if(j==0)l=b-a;
        if(j==11)r=b-a;
        float h=t*(1-t);
        Vector3 v=a+t*(b-a)+h*((1-t)*(l+a-b)-t*(r+a-b));
        float bow=Ease(.111f,.614f,s)*Ease(12,11.64f,s);
        v+=bow*(Dir(7.19f*s+f*1.7f)*2.85f+Dir(11.471f*s-f*2.9f)*1.089f);
        // The first metres swallow all three surveyed stem ends.
        if(j==0){v.x=Lerp(a.x,v.x,Ease(.15f,.489f,t));v.z=Lerp(a.z,v.z,Ease(.15f,.489f,t));}
        return v;
    }
    static float Radius(int f,float s) {
        float r=9.96f+2.16f*Sin(3.24f*s+f*4.244f)+1.44f*Cos(7.76f*s+f*1.917f)
            +.794f*Cos(12.78f*s+f*.944f)+9.6f*Ease(11.35f,12,s);
        return Lerp(2.37f+8.16f*Ease(0,.125f,s),r,Ease(.192f,.6f,s));
    }
    static Vector3 ShellPoint(int f,float s,float u) {
        float a=u*PI*2+1.54f*f;
        float turn=a+.211f*Sin(2.35f*s+f)-.492f*s;
        float faces=1+.111f*Sin(5*a+.639f*f)+.104f*Cos(7*a+f*.98f)
            +.12f*Cos(3*a+5*f+3.65f*s)+.077f*Sin(6*a-2.81f*s);
        Vector3 centre=Curve(f,s);
        Vector3 p=centre+Radius(f,s)*faces*Dir(turn);
        p.y+=(1.68f*Cos(turn-f)+1.39f*Sin(turn*3+4.1f*s))*Ease(0,.105f,s);
        return p;
    }
    static float Dice(int a,int b){
        uint h=unchecked((uint)(a*982451653+b*147599417+7649351));
        h=unchecked((h^(h>>16))*0x7feb352d);
        h=unchecked((h^(h>>15))*0x846ca68b);
        return (h^(h>>16))*(1f/4294967295f);
    }
    static Vector3 Bound(Vector3 v){
        float r=Sqrt(v.x*v.x+v.z*v.z);
        if(r>107){
            float c=(107+11*(1-Exp(-(r-107)/11)))/r;
            v.x*=c;v.z*=c;
        }
        return v;
    }
    void Add(Vector3 x,Vector3 normal,float u,float v,int kind,float tintSeed,float value,float edge,Vector3 origin){
        p.Add(Bound(x)); n.Add(normal.normalized);
        grain.Add(new Vector4(u,v,kind,tintSeed));
        tint.Add(new Vector2(value,edge));
        if(dressing)anchor.Add(Bound(origin));
    }
    void Tri(int a,int b,int c) {faces.Add(a);faces.Add(b);faces.Add(c);}
    void Quad(int a,int b,int c,int d){Tri(a,b,c);Tri(c,d,a);}
    void Lid(int start,int sides,bool reverse) {
        for(int k=1;k<sides-1;k++)
            if(reverse)Tri(start,start+k+1,start+k);
            else Tri(start,start+k,start+k+1);
    }
    void Trunk(int f){
        int start=p.Count;
        int rows=slab==0?15:11;
        for(int i=0;i<=rows;i++){
            float s=slab+(float)i/rows;
            for(int j=0;j<=Shell;j++){
                float u=(float)(j%Shell)/Shell;
                Vector3 x=ShellPoint(f,s,u);
                Vector3 span=ShellPoint(f,s,u+1f/Shell)-ShellPoint(f,s,u-1f/Shell);
                Vector3 down=ShellPoint(f,s+.018f,u)-ShellPoint(f,s-.018f,u);
                Vector3 normal=Vector3.Cross(span,down).normalized;
                float edge=.5f+.5f*Sin(10*PI*u+f*.639f);
                float b=.814f+.157f*edge+.116f*Sin(4.637f*s+f);
                Add(x,normal,j==Shell?1:u,s*2.938f,0,Dice(f,81),b,edge,Vector3.zero);
                if(i>0&&j>0){
                    int right=p.Count-1;
                    Quad(right-Shell-2,right-Shell-1,right,right-1);
                }
            }
        }
        if(slab==0)Lid(start,Shell,true);
        if(slab==11)Lid(p.Count-Shell-1,Shell,false);
    }
    // Closed polygonal buttress, cross-strut, submerged tooth or split flake.
    // Controls are a quadratic spine plus a ridge running over the long side.
    // Flute, thickness and lopsided tip vary independently of the section.
    void Rib(Vector3 a,Vector3 c,Vector3 b,float ra,float rc,float rb,float width,
             int kind,int id,int rows,int sides,float shade=1){
        float t0=Dice(id,1);
        Vector3 axis=(b-a).normalized;
        Vector3 across=Vector3.Cross(axis,Abs(axis.y)>.976f?Vector3.forward:Vector3.up).normalized;
        Vector3 side=Vector3.Cross(axis,across);
        float angle=2*PI*t0;
        Vector3 ex=across*Cos(angle)+side*Sin(angle);
        int start=p.Count;
        for(int i=0;i<=rows;i++){
            float t=(float)i/rows;
            float o=1-t;
            Vector3 center=o*o*a+2*o*t*c+t*t*b;
            float scale=o*o*ra+2*o*t*rc+t*t*rb;
            float slope=2*(o*(ra-rc)+t*(rc-rb))/Max(.1f,(b-a).magnitude);
            Vector3 tangent=(o*(c-a)+t*(b-c)).normalized;
            Vector3 xAxis=(ex-tangent*Vector3.Dot(ex,tangent)).normalized;
            Vector3 zAxis=Vector3.Cross(tangent,xAxis);
            for(int j=0;j<=sides;j++){
                int k=j%sides;
                float theta=k*(2*PI/sides)+.11f*Sin(t0*13+t*3);
                float ridge=Dice(id,11+k);
                float r=scale*(.833f+.383f*ridge);
                Vector3 v=r*(xAxis*Cos(theta)+zAxis*(Sin(theta)*width));
                Vector3 pos=center+v;
                if(kind==4||kind==6)pos+=axis*((ridge-.5f)*scale*.617f);
                Vector3 normal=(xAxis*Cos(theta)+zAxis*(Sin(theta)/width)).normalized;
                normal+=slope*tangent;
                float paint=Lerp(1f,.674f,t)*(1-.213f*(1-ridge))*shade;
                if(kind>=4)paint=(.69f+.372f*t)*(.726f+.348f*ridge)*shade;
                Add(pos,normal,(float)j/sides,t*(b-a).magnitude*.021f,kind,t0,paint,ridge,a);
                if(i>0&&j>0){
                    int right=p.Count-1;
                    Quad(right-sides-2,right-sides-1,right,right-1);
                }
            }
        }
        Lid(start,sides,true);
        Lid(p.Count-sides-1,sides,false);
    }
    void Socket(int f) {
        // Staggered upward leaves fold around, rather than cap, the 3 stems.
        int count=dressing?17:9;
        for(int i=0;i<count;i++) {
            int id=f*53+i+37+(dressing?91:0);
            float u=i/(float)count;
            Vector3 d=Dir(u*2*PI+f+.41f*Dice(id,11)),v=Vector3.Cross(Vector3.up,d);
            Vector3 s=Curve(f,.288f+.041f*Dice(id,33));
            Vector3 a=s+d*4;
            Vector3 b=At(f,0)+d*(6.27f+2.54f*Dice(id,15))+v*1.72f;
            b.y+=Lerp(-27,11,Dice(id,19));
            Vector3 c=Vector3.Lerp(a,b,.47f)+d*6.81f+v*.79f;
            float w=(dressing?1.48f:4.27f)*(.71f+.38f*Dice(id,17));
            Rib(a,c,b,w,w*1.27f,.12f,.646f,1,id,4,dressing?5:6,1.16f);
        }
    }
    void Root(int f){
        // The shafts split into bundled flutes and fracture into stone plates
        // as they cool. Always begin inside the body of the shaft.
        int count=dressing?12:3;
        int seed=slab*961+f*177+(dressing?29:0);
        for(int i=0;i<count;i++){
            int id=seed+i;
            float s=slab+Lerp(.06f,.91f,(i+Dice(id,14)*.846f)/count);
            if(slab==0)s=.241f+.744f*s;
            float sign=Dice(id,17)>.413f?1:-1;
            if(s<.53f)sign=1;
            if(s>11.65f)sign=-1;
            float angle=(i*.618f+slab*.215f+f)*2*PI+.566f*Dice(id,7);
            Vector3 outward=Dir(angle),flow=Dir(angle+1.57f);
            float w=(dressing?1.928f:4.632f)*Lerp(.623f,1.21f,Dice(id,8));
            float extent=dressing?.229f:.379f;
            float e=Clamp(s+sign*(.493f+.841f*Dice(id,1))*extent,.092f,11.99f);
            float r=Radius(f,s);
            Vector3 a=Curve(f,s)+outward*(r*.411f);
            float arm=(dressing?7.3f:15.2f)*Dice(id,5);
            Vector3 b=Curve(f,e)+outward*(r+arm)+flow*Lerp(-7,7,Dice(id,19));
            Vector3 c=Vector3.Lerp(a,b,.42f)+outward*(8.31f+.354f*arm)+flow*3.9f;
            bool split=Dice(id,29)<.57f+.017f*s;
            if(!split)b=Curve(f,e)+outward*(.32f*Radius(f,e));
            Rib(a,c,b,w,w*1.38f,split?.191f:w*.627f,
                .518f+.344f*Dice(id,6),split?3:1,id,dressing?3:5,dressing?5:6);
        }
    }
    void Span(int f,int to,float s,float dest,int id,float width){
        Vector3 a=Curve(f,s),b=Curve(to,dest);
        Vector3 d=(b-a).normalized;
        Vector3 cross=Vector3.Cross(Vector3.up,d).normalized;
        Vector3 c=.5f*(a+b)+cross*Lerp(-47,47,Dice(id,44));
        c.y+=Lerp(-13,25,Dice(id,32));
        if(!dressing){
            Rib(a,c,b,width,width*.422f,width*.836f,.817f,2,id,10,9,1.01f);
            Rib(a,c+cross*14,b,width*.568f,width*.721f,width*.493f,.674f,1,id+1,9,6,.912f);
        }else for(int i=0;i<4;i++){
            int k=id+i+2;
            float spread=Lerp(-23,28,Dice(k,2));
            Rib(a,c+cross*spread+Vector3.up*8,b,width*.234f,width*.191f,width*.254f,.58f,2,k,9,5);
        }
    }
    void Vein(int f){
        int count=dressing?13:4;
        int seed=1977+f*611+slab*193+(dressing?27:0);
        for(int i=0;i<count;i++){
            int id=seed+i;
            float s=slab+Lerp(.057f,.947f,Dice(id,0));
            if(slab==0)s+=.234f*(1-s);
            Vector3 d=Dir(i*2.39f+f*4.24f+.431f*slab);
            Vector3 fanning=Vector3.Cross(d,Vector3.up);
            float radius=Radius(f,s);
            float flake=(dressing?.77f:1.4f)*Lerp(.9f,2.4f,Dice(id,38));
            float run=flake*Lerp(2.75f,7.9f,Dice(id,14));
            Vector3 a=Curve(f,s)+d*(.475f*radius);
            Vector3 orient=d*(.279f+.417f*Dice(id,11))+fanning*Lerp(-.53f,.32f,Dice(seed,30));
            Vector3 b=a+d*(.77f*radius)+(orient+Vector3.up)*run;
            Vector3 c=Vector3.Lerp(a,b,.539f)+d*(flake*.611f);
            int tip=Dice(id,46)<.31f?5:4;
            Rib(a,c,b,flake,flake*1.13f,flake*(tip==5?.089f:.687f),.469f,tip,id,3,dressing?4:5);
        }
    }
    // Sheared stacks of rock. Sections have planed front and back faces,
    // two short fracture bevels and a raked top. A group shares its break
    // plane and tilt, but never repeats its exact end profile or length.
    static readonly float[] FacetX={-1f,-.721f,.804f,1,.627f,-.835f};
    static readonly float[] FacetY={-.46f,-1,-1,.224f,1,.71f};
    static readonly float[] FacetEnd={-.112f,-.097f,.063f,.069f,.032f,-.148f};
    void Splinter(Vector3 basePoint,Vector3 end,Vector3 flank,float width,float depth,int key,int type) {
        int start=p.Count;
        Vector3 ray=end-basePoint;
        Vector3 tang=ray.normalized;
        Vector3 x=Vector3.Cross(tang,flank).normalized;
        Vector3 z=Vector3.Cross(tang,x);
        float seed=Dice(key,45);
        float bias=Dice(key,79);
        for(int i=0;i<=3;i++) {
            float u=i==1?.372f:i==2?.861f:i==3?1:0;
            float scale=i==1?1.139f:i==2?.947f:i==3?.651f+.267f*bias:.842f;
            Vector3 core=basePoint+u*ray+x*(width*.272f*Sin(2.64f*u));
            for(int k=0;k<=6;k++){
                int q=k%6;
                float ax=FacetX[q],az=FacetY[q];
                float spice=Dice(key,36+q);
                float endRake=(i==3?1:i==2?.463f:.13f);
                float notch=(FacetEnd[q]+(spice-.5f)*.057f)*(bias<.413f?-1:1);
                Vector3 p=core+ray*(endRake*notch)+scale*(ax*width*x+az*depth*z);
                Vector3 normal=(ax*x+az*z).normalized+tang*(i==3?.478f:.092f);
                Add(p,normal,k/6f,u*ray.magnitude*.022f,type,seed,.66f+.271f*u,spice,basePoint);
                if(i>0&&k>0) {
                    int j=this.p.Count-1;
                    Quad(j-8,j-7,j,j-1);
                }
            }
        }
        Lid(start,6,true);
        Lid(p.Count-7,6,false);
    }
    void Schist(int f){
        if(slab<1)return;
        int groups=slab>2?2:1;
        for(int j=0;j<groups;j++){
            int h=417*f+139*slab+27*j;
            float u=slab+Lerp(.28f,.51f,Dice(h,184))+.431f*j;
            float opposite=Dice(h,133)<.196f&&slab<10?1:-1;
            float e=u+opposite*(.153f+.272f*Dice(h,157));
            Vector3 d=Dir(f*1.33f+.958f*slab+3.27f*j+Dice(h,227));
            Vector3 along=Vector3.Cross(Vector3.up,d);
            float width=Lerp(4.3f,9.7f,Dice(h,33));
            float runout=Lerp(7f,17f,Dice(h,37));
            float lean=Lerp(-.62f,.53f,Dice(h,183));
            Vector3 a=Curve(f,u)+d*Radius(f,u)*.297f;
            Vector3 b=Curve(f,e)+(d+along*lean)*(Radius(f,e)+runout);
            if(!dressing){
                Splinter(a,b,d,width,width*.561f,h,7);
                Splinter(a+along*2,Vector3.Lerp(a,b,.82f)+d*5.96f+along*2.05f,
                    d,width*.681f,width*.467f,h+2,7);
            }else {
                for(int k=0;k<4;k++){
                    int id=h+k+4;
                    float shift=Dice(id,17)-.5f;
                    Vector3 at=a+along*(shift*4.11f);
                    Vector3 tip=Vector3.Lerp(a,b,.55f+.421f*Dice(id,144))+d*Lerp(2.7f,8.67f,Dice(id,36))
                        +along*(shift*1.7f*width);
                    Splinter(at,tip,d,width*.296f,width*.214f,id,k==2?8:7);
                }
            }
        }
    }
    void Shore(int f){
        // Strata push up through the sea in uneven stacks. The columns root
        // below the low-water mark. A darker sole extends behind and under.
        int count=dressing?19:8;
        for(int i=0;i<count;i++){
            int id=713*f+189+i+(dressing?0:91);
            float angle=(f+.417f+i*.6181f)*PI*2;
            Vector3 d=Dir(angle),v=Vector3.Cross(Vector3.up,d);
            float r=Lerp(13.2f,28,Dice(id,8));
            float w=Lerp(.85f,1.34f,Dice(id,4))*(dressing?1.94f:5.91f);
            Vector3 a=At(f,12)+5.4f*d+Vector3.up*7;
            Vector3 b=At(f,12)+d*r+v*2.5f;
            b.y=-3021+Pow(Dice(id,9),2)*Lerp(58,15,(r-12)/14);
            Vector3 c=Vector3.Lerp(a,b,.5f)+d*6.2f;
            int type=Dice(id,3)<.21f?5:6;
            Rib(a,c,b,w*1.31f,w,w*Lerp(.48f,.94f,Dice(id,5)),.747f,type,id,3,dressing?5:7);
        }
    }
    public Lode(int band,bool fine){
        slab=band;dressing=fine;
        for(int f=0;f<4;f++){
            if(!fine)Trunk(f);
            if(band==0)Socket(f);
            Root(f);
            Vein(f);
            Schist(f);
            if(band==11)Shore(f);
        }
        // Spans land inside adjacent shafts, including across slab boundaries.
        switch(band){
            case 0:Span(0,3,.293f,.853f,533,6.1f);break;
            case 1:Span(2,0,1.08f,1.797f,111,5.38f);break;
            case 2:Span(1,3,2.847f,2.114f,386,8.23f);break;
            case 3:Span(0,1,3.052f,3.54f,277,4.48f);break;
            case 4:Span(3,1,4.167f,5.33f,144,6.49f);break;
            case 5:Span(2,0,5.241f,6.037f,936,7.59f);break;
            case 6:Span(0,3,6.082f,6.818f,553,4.66f);break;
            case 7:Span(3,1,7.483f,7.907f,428,7.04f);break;
            case 8:Span(2,0,8.836f,8.23f,187,9.28f);break;
            case 9:Span(1,3,9.103f,9.713f,431,5.17f);break;
            case 10:Span(1,0,10.104f,10.986f,841,6.48f);break;
            case 11:Span(0,3,11.02f,11.807f,736,7.63f);break;
        }
    }
}
