using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// The same unit stations and feet band as FourthGround. A pair of independent
// skins meets at the portals, at the slit windows and beneath the ledge.
// Everything is authored in world metres. The rock shader has no influence on
// the walk clearances or on openings measured by the offline visibility test.
internal sealed partial class Geode {
    public readonly List<Vector3> points=new(),normals=new(),basepoint=new();
    public readonly List<Vector4> brush=new(),pigment=new();
    public readonly List<int> indices=new();
    readonly int piece,lo,hi;
    readonly bool fine;
    readonly System.Random rng;
    readonly Vector3 up=Vector3.up;
    const int Edge=32,Head=8;
    Vector3 floor;
    float R()=> (float)rng.NextDouble();
    float Rand(float a,float b)=>a+(b-a)*R();
    float Signed()=>2*R()-1;
    public Geode(int id,int kind){
        piece=id;
        lo=id*Hollow.Chunk-Hollow.Span;
        hi=lo+Hollow.Chunk;
        fine=kind==1;
        rng=new System.Random(147741+id*6722+kind*31637);
        if(kind==2){Lightwell();return;}
        if(!fine){Envelope();Buttresses();Bridges();}
        else Stitches();
        Prisms();
        if(!fine)MineralDrops();
        if(!fine&&Hollow.Shaft(id))RemoveOrphans();
    }
    // Where a through-cut passes the crown remove its unused centre knot.
    void RemoveOrphans(){
        int[] map=new int[points.Count];
        foreach(int u in indices)map[u]=1;
        int k=0;
        for(int i=0;i<map.Length;i++)if(map[i]>0){
            points[k]=points[i];normals[k]=normals[i];brush[k]=brush[i];pigment[k]=pigment[i];
            map[i]=k++;
        }
        int count=map.Length-k;
        points.RemoveRange(k,count);normals.RemoveRange(k,count);
        brush.RemoveRange(k,count);pigment.RemoveRange(k,count);
        for(int j=0;j<indices.Count;j++)indices[j]=map[indices[j]];
    }
    static float Opening(float t)=>Fade(91,133,Abs(t));
    static float Glow(float t)=>Max(Near(t,-77,2.1f,16),Max(Near(t,11,5,23),Near(t,77,2,17)));
    static float Pocket(float t)=>.8f*Near(t,2,9,46)+.34f*Near(t,-72,5,31)+.52f*Near(t,69,6,27);
    static float DepthAt(float q)=>Cross(Cave+q).y;
    static float Crown(float t){
        return 13.67f+Pocket(t)*16.8f+1.38f*Sin(.163f*t)+1.86f*Noise(t*.077f,.211f)+.97f*Noise(.19f*t,3.33f);
    }
    static float LightOffset(float t){
        return 2.7f*Sin(t*.066f)+.617f*Noise(t*.158f,2.73f);
    }
    static float Glass(float t){
        int center=t< -34?-77:t<40?11:77;
        float h=Max(.14f,1-Abs(t-center)/9f);
        return (.71f+1.26f*h+.514f*Noise(t*.399f,7.13f))*(center==11?1:.765f);
    }
    static bool Break(int t)=>Abs(t+.5f+77)<7||Abs(t+.5f-11)<9||Abs(t+.5f-77)<6;
    static bool Window(int t,int j)=> (j==15||j==16)&&Break(t);
    static Vector3 Point(float t,float u,float dy){
        float s=Cave+t;
        Strip x=Cross(s);
        return Out(s)*(x.r+u)+Vector3.up*(x.y+dy);
    }
    static float Side(float t,int side){Strip x=Cross(Cave+t);return side<0?x.l:x.h;}
    // A damp recessed foot, a mineral overhang and a canted crown. The
    // density of strata is independent of the noise frequencies in the path.
    static Vector3 Ridge(int t,int j,bool shell=false){
        int side=j<16?-1:1;
        int k=Min(j,32-j);
        float span=Side(t,side);
        float cell=8.49f*side+k*1.17f;
        float noise=Noise(.197f*t,cell);
        float ridge=Noise(.094f*t+.08f*k,side*1.38f);
        float roll=Noise(.64f*t,cell*.35f);
        float irregular=ridge*.934f+noise*.541f+.237f*roll;
        float high=Crown(t);
        float arch=high*(.444f+.067f*side)+1.177f*Sin(.21f*t+.514f*side);
        float tilt=2.34f*Noise(t*.093f+3.87f,side*.491f);
        float extent=3.62f+tilt+.703f*Sin(t*.14f+1.116f*side);
        float u=side*span,y=0;
        Strip f=Cross(Cave+t);
        float ground=Rise(Cave+t,u,f)-f.y;
        if(k<=Head){
            float z=k/(float)Head;
            if(shell){
                // The inland face always intersects the actual fault wall.
                float cover=side<0?14.5f+7*ridge+3.5f*Sin(.183f*t):305-f.r-f.h;
                float apron=side<0?6:12;
                u=side*(span+cover+irregular*2+5*Sin(z*3.1f));
                y=Lerp(-17+tilt,arch+apron,z)+irregular*1.6f;
            }else if(k<2){
                u=side*(span-.13f);
                y=k==0?-8.85f+tilt:ground-.231f;
            }else if(k==2){
                u=side*(span+.41f+.23f*noise);
                y=ground+.639f+.149f*roll;
            }else{
                float q=(k-2)/6f;
                u=side*(span+Max(.426f,extent*Sin(PI*q*.74f)+irregular*.965f));
                y=ground+.84f+(arch-.84f)*q+irregular*.44f;
            }
        }else{
            float a=(16-k)/8f;
            float w=Max(0,(15-k)/7f);
            float cover=shell?(side<0?14.5f+7*ridge+3.5f*Sin(.183f*t):305-f.r-f.h):extent*.67f;
            float span2=span+cover+irregular;
            float mid=LightOffset(t)+(shell?1.15f:0);
            float cut=k==16?0:Glass(t);
            u=Lerp(mid+side*cut,side*span2,w);
            y=Lerp(high,arch,a*a)+irregular*(.741f+.859f*w)-.62f*side*w;
            if(shell){
                y+=9.69f+3.2f*ridge+2.62f*noise;
                if(side>0)y+=w*6.71f;
            }
        }
        return Point(t,u,y);
    }
    // Exact interpolation on the rendered triangles. Decorations grow from
    // the same facets as the crust rather than an uncorrelated second noise.
    static Vector3 Seat(float t,float j){
        int a=FloorToInt(t),b=FloorToInt(j);
        float x=t-a,y=j-b;
        Vector3 p=Ridge(a,b),d=Ridge(a+1,b+1);
        if(x>=y)return p*(1-x)+Ridge(a+1,b)*(x-y)+d*y;
        return p*(1-y)+Ridge(a,b+1)*(y-x)+d*x;
    }
    static Vector3 Unit(Vector3 a){
        float k=a.sqrMagnitude;
        return k>1e-12f?a/Sqrt(k):Vector3.up;
    }
    static Vector3 Normal(int t,int j,bool shell){
        Vector3 x=Ridge(t+1,j,shell)-Ridge(t-1,j,shell);
        Vector3 y=Ridge(t,Min(Edge,j+1),shell)-Ridge(t,Max(0,j-1),shell);
        return Unit(Vector3.Cross(y,x))*(shell?-1:1);
    }
    int V(Vector3 p,Vector3 n,Vector4 uv,Vector4 col){
        int k=points.Count;
        points.Add(p);normals.Add(n);
        brush.Add(uv);pigment.Add(col);
        if(fine)basepoint.Add(floor);
        return k;
    }
    void Tri(int a,int b,int c){indices.Add(a);indices.Add(b);indices.Add(c);}
    void Quad(int a,int b,int c,int d){Tri(a,b,c);Tri(a,c,d);}
    int Crust(int t,int j,bool shell){
        Vector3 p=Ridge(t,j,shell);
        float ao=Fade(0,2,Min(j,Edge-j));
        float light=Max(shell?1:Opening(t),Glow(t)*Near(j,16,1,9));
        return V(p,Normal(t,j,shell),new Vector4(shell?1:0,t*.146f,j*.457f,ao),
             new Vector4(light,.53f+.42f*Noise(.132f*t,.77f*j),Glow(t),.34f));
    }
    void Join(int t,int j,int t2,int j2,int type,bool reverse=false){
        Vector3 a=Ridge(t,j),b=Ridge(t2,j2),c=Ridge(t2,j2,true),d=Ridge(t,j,true);
        Vector3 dir=Unit(Vector3.Cross(b-a,d-a))*(reverse?-1:1);
        int splits=type==1?5:3;
        int start=points.Count;
        for(int q=0;q<=splits;q++){
            float v=q/(float)splits;
            for(int e=0;e<2;e++){
                int h=e==0?t:t2,k=e==0?j:j2;
                Vector3 p=e==0?Vector3.Lerp(a,d,v):Vector3.Lerp(b,c,v);
                if(q!=0&&q!=splits){
                    if(type==1&&Abs(h)==Hollow.Span)p+=Along(Cave+h)*Sign(h)*(1.7f*Sin(PI*v)+Noise(k*.42f,q*.62f)*.96f);
                    if(type==7)p+=Vector3.up*Noise(.5f*h,.71f*k+q)*.46f;
                }
                float lit=type==7?.36f+.64f*v:1;
                V(p,dir,new Vector4(type,.21f*h,.31f*k,v),new Vector4(lit,v,.1f,.515f));
            }
            int i=start+2*q;
            if(q==0)continue;
            if(reverse)Quad(i-2,i,i+1,i-1);
            else Quad(i-2,i-1,i+1,i);
        }
    }
    void Envelope(){
        int stride=Edge+1;
        for(int i=0;i<2;i++){
            int begin=points.Count;
            for(int t=lo;t<=hi;t++){
                int b=begin+(t-lo)*stride;
                for(int j=0;j<=Edge;j++){
                    Crust(t,j,i==1);
                    if(t==hi||j==Edge||Window(t,j))continue;
                    int q=b+j;
                    if(i==0)Quad(q,q+1,q+1+stride,q+stride);
                    else Quad(q,q+stride,q+1+stride,q+1);
                }
            }
        }
        for(int t=lo;t<hi;t++){
            Join(t,0,t+1,0,1);Join(t,Edge,t+1,Edge,1,true);
            if(!Break(t))continue;
            Join(t,15,t+1,15,7,true);Join(t,17,t+1,17,7);
            for(int u=15;u<17;u++){
                if(!Break(t-1))Join(t,u,t,u+1,7);
                if(!Break(t+1))Join(t+1,u,t+1,u+1,7,true);
            }
        }
        if(piece==0||piece==Hollow.Count-1){
            int t=piece==0?lo:hi;
            for(int j=0;j<Edge;j++)Join(t,j,t,j+1,1,piece==0);
        }
    }
}
