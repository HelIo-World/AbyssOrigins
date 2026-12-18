using System;
using System.Runtime.InteropServices;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// A strip of the abyss in world metres. There is no private height map.
// The traveller, ornament roots and vegetation query the same Cross / Rise.
// Scratch arrays live with the worker, not with each of the streamed meshes.
internal sealed class TerracesShape {
    public const int Span=16, Count=Length/Span, Last=4;
    public const float Buried=346, Mouth=10.5f;
    // Vertex layout agreed with the Bank shader. Bed carries the unwrapped
    // angle in station units, signed distance from the path, a rock bias
    // (0 meadow, 1 stone) and crevice visibility.
    [StructLayout(LayoutKind.Sequential)]
    public struct Point {
        public Vector3 p,n;
        public Vector4 bed;
        public Point(Vector3 p,Vector4 brush){
            this.p=p;
            n=default;
            bed=brush;
        }
    }
    public Point[] V=new Point[4096];
    public ushort[] T=new ushort[24576];
    public int Nv,Nt,SurfaceTriangles,Cell,Level;
    public Vector3 Low,High;
    public struct Ring {
        public int begin,lip,walk,axis,ledge,end;
        public float s;
        public Vector3 radial;
        public int Width=>end-begin;
    }
    public Ring First,Final;
    // The steepest grain of the front cut occurs at the same point on
    // every strip. Keep the cross-section independent of the stride along s.
    const int Knees=15, Apron=18;
    const float Grain=.237f;
    static readonly float[] Pitch={Grain,.54f,1.13f,2.67f,5.33f};
    static readonly float[] StepIn={.25f,.5f,1,2,4};
    void Ensure(int count){
        if(Nv+count>=V.Length) Array.Resize(ref V,NextPowerOfTwo(Nv+count+1));
        if(Nv+count>65534)throw new InvalidOperationException("Terrace strip overflow");
    }
    static int NextPowerOfTwo(int n){
        int i=4096;
        while(i<n)i<<=1;
        return i;
    }
    void Put(Vector3 p,float s,float u,float mineral,float light){
        V[Nv++]=new Point(p,new Vector4(s,u,mineral,light));
    }
    void Triangle(int a,int b,int c){
        if(T.Length<Nt+3)Array.Resize(ref T,T.Length*2);
        T[Nt++]=(ushort)a; T[Nt++]=(ushort)b; T[Nt++]=(ushort)c;
        Vector3 e=V[b].p-V[a].p,f=V[c].p-V[a].p;
        Vector3 n=Vector3.Cross(e,f);
        V[a].n+=n;V[b].n+=n;V[c].n+=n;
    }
    // Distance to the next turn controls how much exposed rock is safe here.
    // In particular, the early shoulders above the retreat have a low soffit.
    static float Below(float s)=>s<=Length-1024?Depth(s+1024)-Depth(s):Depth(Length)-Depth(Length-1024);
    static float Above(float s)=>s>=1024?Depth(s)-Depth(s-1024):Depth(1024)-Depth(0);
    void Cut(float s,Strip a,Vector3 r,float u,float h) {
        // Long ramps of compacted earth alternate with the warm lips of
        // peat and the deep ribs of the stone beneath. Large and small
        // joints share a slow lean instead of repeating across sectors.
        float seed=Noise(.0077f*s,31.8f);
        float fracture=s+4.3f*Noise(.019f*s,38.11f);
        float shelf=Noise(.026f*fracture,.4f);
        float rib=Noise(.096f*fracture,1.47f);
        float flint=Noise(.28f*fracture,17.932f);
        float curl=.54f+.45f*Sin(.18f*fracture+2.42f*seed+.88f*shelf);
        float thorn=Fade(.11f,.92f,.53f*rib+.59f*flint+.21f*shelf);
        float butt=Fade(-.71f,.62f,seed+.543f*shelf+.36f*rib);
        float edge=a.r+u;
        float tip=edge-(.42f+.21f*flint+.16f*curl);
        float reach=Min(Below(s)*.51f,22+57*butt+4.4f*shelf+5.7f*rib+8.7f*thorn);
        reach=Max(11.6f,reach);
        float root=Min(tip+21+42*(1-butt)+7*flint,Buried-12);
        float end=Min(root+45+22*shelf,Buried-5);
        float fractureDepth=(.208f+.133f*curl+.094f*thorn)*reach;
        float drip=1.56f+.45f*curl+.382f*rib;
        float edgeDepth=.37f+.183f*curl+.096f*flint;
        float clamp=Min(1,(reach*.42f)/7);
        // Slope down from the embedded back, under the corbelled bottom,
        // around the lip and back up the sunlit broken edge.
        void Layer(float x,float d,float m,float ao){
            Put(r*x+Vector3.up*(h-d),s,x-a.r,m,ao);
        }
        Layer(Buried,.72f*reach,1,.39f);
        Layer(end,(.721f+.108f*shelf)*reach,1,.46f);
        Layer(Lerp(root,end,.23f),reach*(.69f+.13f*rib),1,.31f);
        Layer(root,reach,1,.46f);
        Layer(Lerp(tip,root,.69f),reach*(.813f+.148f*shelf),1,.28f);
        Layer(Lerp(tip,root,.41f),reach*(.617f+.117f*flint),1,.388f);
        Layer(Lerp(tip,root,.29f),reach*(.43f+.077f*shelf),1,.48f);
        Layer(tip+2.03f+.68f*curl+.4f*flint,Max(4.47f,fractureDepth),1,.38f);
        Layer(tip+1.47f+.241f*flint,2.12f+(2.1f+.5f*curl)*clamp,.982f,.47f);
        Layer(tip+.89f+.12f*rib,1.73f+1.04f*clamp,.934f,.49f);
        Layer(tip+.582f+.097f*flint,drip,.966f,.73f);
        Layer(tip+.237f+.12f*rib,1.19f+.281f*flint,.81f,.67f);
        Layer(tip+.108f+.021f*rib,.641f+.238f*curl,.783f,.85f);
        Layer(tip,edgeDepth,.434f,.92f);
        Layer(Lerp(tip,edge,.383f),.106f+.044f*flint,.216f,.971f);
    }
    // x > outer walkable edge. Keep the first six metres falling away
    // below the spring arm. Beyond that toe, follow the shear and folds of
    // the enclosing wall, finally burying the shelf past FaultWall's radius.
    static readonly float[] Foot={.279f,.726f,1.5f,2.91f,4.15f,5.8f,7.3f,8.7f,10.5f,13.2f,16.1f};
    static readonly float[] Far={.039f,.108f,.179f,.286f,.455f,.695f,1};
    void Wall(float s,Strip a,Vector3 r,float h){
        float angle=s+5.81f*Noise(.013f*s,15.4f);
        float slip=Noise(.068f*angle,27.81f);
        float knoll=Noise(.026f*angle,.754f);
        float ledge=Noise(.008f*angle,17.26f);
        float terrace=Fade(-.36f,.52f,knoll-.328f*slip);
        float bank=Clamp01(.21f+.48f*ledge+.28f*knoll+.29f*a.bank);
        float spur=Fade(-.19f,.47f,.62f*slip+.31f*knoll+.48f*ledge);
        float acid=Near(s,Acid,27,49);
        float damp=Max( Near(s,Field,96,226), Max(Near(s,Hut,43,110),Near(s,Bath,27,60)) );
        float maxLift=Min(Above(s)*.29f,14+28*bank+8*slip);
        float coast=Fade(18100,18432,s);
        float lift=maxLift*(1-.604f*damp)*(1-.29f*coast);
        float toe=a.r+a.h, fjord=1-.19f*slip;
        float reach=16.1f*fjord;
        float dim=.716f+.17f*knoll;
        for(int j=0;j<Apron;j++){
            float x=j<Foot.Length?Foot[j]*fjord:reach+Far[j-Foot.Length]*(Buried-toe-reach);
            float w=Fade(4,11,x),p=Fade(5.54f,32+9*knoll,x);
            float ledges=Fade(11,14+11*terrace,x);
            float g=Noise(.061f*angle-.04f*x,.069f*x+91.13f);
            float stretch=Noise(.113f*angle,.191f*x);
            float soft=Fade(2,6,x)*(1-p);
            float stone=.226f+.632f*w+.147f*stretch*w;
            float cut=soft*(-.73f+.71f*g+.34f*stretch);
            float rise=lift*(.217f*p+.342f*spur*w+.277f*terrace*ledges+.22f*g*p+.134f*stretch*w);
            float y=h+cut+rise+.15f*stretch*Fade(0,2,x)-acid*(1-w)*Fade(1,4,x)*1.91f;
            float occlusion=Lerp(.93f,dim+.089f*stretch+.071f*g,w);
            Put(r*(toe+x)+Vector3.up*y,s,x+a.h,stone,occlusion);
        }
    }
    static int Steps(float w,float pitch)=>Max(1,CeilToInt(w/pitch));
    static float FloorLight(float u,float s,Strip a){
        float flank=Min(u+a.l,a.h-u);
        float dim=(1-Fade(.24f,4.37f,flank))*(.128f+.294f*a.cave);
        if(Abs(s-Hut)<22){
            float rad=a.r+u;
            float x=-Sin((s-Hut)*Winding)*rad,z=Cos((s-Hut)*Winding)*rad-186;
            float foyer=Fade(4.94f,3.77f,Max(Abs(x),Abs(z-3.62f)));
            float right=Fade(3.65f,2.96f,Max(Abs(x-6.47f),Abs(z-3.25f)));
            float ladder=Fade(1.26f,.65f,Max(Abs(x),Abs(z+2.68f)-2.54f));
            dim+=.65f*Max(foyer,right)+.251f*ladder;
        }
        return Max(.17f,1-dim);
    }
    Ring Row(float s,int level,int left=0,int right=0){
        var a=Cross(s);
        float pitch=Pitch[level];
        if(level==0&&Abs(s-Hut)<36)pitch=.17f;
        left=left>0?left:Steps(a.l,pitch);
        right=right>0?right:Steps(a.h,pitch);
        Ensure(Knees+Apron+left+right+1);
        Vector3 radial=Out(s);
        Ring k=new Ring{s=s,begin=Nv,lip=Nv+Knees-2,walk=Nv+Knees,axis=Nv+Knees+left,ledge=Nv+Knees+left+right,end=Nv+Knees+left+right+1+Apron,radial=radial};
        float inner=Rise(s,-a.l,a),outer=Rise(s,a.h,a);
        Cut(s,a,radial,-a.l,inner);
        for(int j=-left;j<=right;j++){
            float u=j<0?a.l*((float)j/left):a.h*((float)j/right);
            float y=j==-left?inner:j==right?outer:Rise(s,u,a);
            float m=.015f+.18f*(1-Fade(0,1.04f,Min(a.l+u,a.h-u)));
            Put(radial*(a.r+u)+Vector3.up*y,s,u,m,FloorLight(u,s,a));
        }
        Wall(s,a,radial,outer);
        return k;
    }
    // Lace two monotonic rows. Midpoint order limits diagonal stretch when
    // the shelf widens quickly. No T-junctions even at a LOD transition.
    float Distance(int k,Vector3 d)=>Vector3.Dot(d,V[k].p);
    void Lace(int x,int xEnd,int y,int yEnd,Vector3 d,bool reverse=false,bool commonTip=false){
        int a=xEnd>=x?1:-1,b=yEnd>=y?1:-1;
        while(x!=xEnd||y!=yEnd){
            bool right=x==xEnd||y!=yEnd&&Distance(x,d)+Distance(x+a,d)>Distance(y,d)+Distance(y+b,d);
            int z=right?y+b:x+a;
            if(!commonTip){
                if(reverse)Triangle(y,x,z);else Triangle(x,y,z);
            }
            commonTip=false;
            if(right)y=z;else x=z;
        }
    }
    void Band(int a,int b,int n){
        for(int i=0;i<n;i++){
            int k=a+i,j=b+i;
            Triangle(k,j,k+1);Triangle(k+1,j,j+1);
        }
    }
    void Link(Ring a,Ring b){
        Band(a.begin,b.begin,Knees);
        Vector3 d=(a.radial+b.radial)*.5f;
        int record=Nt;
        Lace(a.walk,a.ledge,b.walk,b.ledge,d);
        SurfaceTriangles+=(Nt-record)/3;
        Band(a.ledge,b.ledge,Apron);
    }
    // Independently built cells own identical endpoint samples and tangent
    // planes. Derive these on two virtual high-resolution rows, then drop
    // the scratch rows. Adjacent strips never require a neighbour mesh.
    void Boundary(Ring row){
        int save=Nv;
        int l=row.axis-row.walk,h=row.ledge-row.axis;
        Ring left=Row(row.s-.19f,0,l,h),right=Row(row.s+.19f,0,l,h);
        Nv=save;
        for(int i=0;i<row.Width;i++){
            int m=row.begin+i;
            var u=V[right.begin+i].p-V[left.begin+i].p;
            var v=V[Min(row.end-1,m+1)].p-V[Max(row.begin,m-1)].p;
            V[m].n=Vector3.Cross(u,v);
        }
    }
    float Elevation(ref int a,int end,float r,Vector3 dir){
        int stride=end>a?1:-1;
        while(a!=end&&Distance(a+stride,dir)<r)a+=stride;
        if(a==end)return V[a].p.y;
        float x=Distance(a,dir),xx=Distance(a+stride,dir);
        return Lerp(V[a].p.y,V[a+stride].p.y,(r-x)/Max(.00001f,xx-x));
    }
    // Tumbled end grain exposed at both gates and either side of the ford.
    // The cap is closed against the upper and lower contours. Its outer
    // edge, several metres inside the fault, is the only open cross-section.
    void Break(Ring q,bool tail){
        bool ford=Abs(q.s-Ford)<12;
        Vector3 t=Along(q.s)*(tail?1:-1),r=q.radial;
        float inner=Distance(q.lip,r);
        int old=q.lip,oldEnd=q.begin;
        int sweep=Nv, rounds=5,n=58;
        Ensure((n+1)*rounds);
        for(int j=1;j<=rounds;j++){
            int bottom=q.lip,top=q.lip;
            float h=(float)j/(rounds+1);
            int next=Nv;
            for(int i=0;i<=n;i++){
                if(i==0){
                    V[Nv++]=V[q.lip];
                    continue;
                }
                float x=(float)i/n;
                float at=Lerp(inner,Buried,x*(.13f+.87f*x));
                float a=Elevation(ref bottom,q.begin,at,r),b=Elevation(ref top,q.end-1,at,r);
                float bank=Noise(.137f*at+.01f*q.s,h*.61f);
                float nick=Noise(.321f*at-h*.817f,h*2.27f);
                float y=Lerp(a,b,h+.24f*h*(1-h)*bank);
                float d=4*h*(1-h)*(.714f+.47f*bank+.21f*nick)*Fade(0,4,at-inner)*(ford?1.61f:5.5f);
                Put(r*at+Vector3.up*y+t*d,q.s,at-Cross(q.s).r,1,.593f+.17f*bank+.126f*nick);
            }
            Lace(old,oldEnd,next,Nv-1,r,tail,true);
            old=next;oldEnd=Nv-1;
        }
        Lace(old,oldEnd,q.lip,q.end-1,r,tail,true);
        for(int j=0;j<rounds;j++)V[sweep+j*(n+1)].n=t;
    }
    public static void Limits(int sector,out float start,out float end){
        start=sector*Span;
        end=start+Span;
        if(start==Ford)start+=Mouth;
        if(end==Ford)end-=Mouth;
    }
    public void Cook(int sector,int level){
        Cell=sector;Level=level;
        Nv=Nt=SurfaceTriangles=0;
        Limits(sector,out float start,out float end);
        float ds=StepIn[level];
        var previous=First=Row(start,0);
        for(float s=start;s<end;){
            s=Min(s+ds,end);
            var next=Row(s,s==end?0:level);
            Link(previous,next);
            previous=next;
        }
        Final=previous;
        if(start==0||start==Ford+Mouth)Break(First,false);
        else Boundary(First);
        if(end==Length||end==Ford-Mouth)Break(Final,true);
        else Boundary(Final);
        Low=High=V[0].p;
        for(int i=0;i<Nv;i++){
            var p=V[i].p;
            Low=Vector3.Min(Low,p);High=Vector3.Max(High,p);
            Vector3 n=V[i].n;
            float length2=n.sqrMagnitude;
            V[i].n=length2<1e-13f?Vector3.up:n/Sqrt(length2);
        }
    }
}
