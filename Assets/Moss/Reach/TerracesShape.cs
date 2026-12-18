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
        // The headwater has a much steeper cut than a rolling terrace.
        // Share its submerged half-metre grid across the three broad
        // levels, so the far mesh cannot breach the fixed waterfall.
        float innerPitch=pitch;
        if(BrookField.Ready&&Abs(s-Field)<72)
            innerPitch=Min(pitch,Abs(s-Field)<34?.54f:1.13f);
        // Respect the stair terrace and the vents' short, steep lips as
        // well. Only the bank containing the ledge needs extra samples.
        float outerPitch=pitch;
        if(Abs(s-Hut)<42)outerPitch=Min(pitch,1.13f);
        if(Abs(s-Acid)<39||Abs(s-Jets)<29)outerPitch=Min(pitch,1.87f);
        left=left>0?left:Steps(a.l,innerPitch);
        right=right>0?right:Steps(a.h,outerPitch);
        Ensure(Knees+Apron+left+right+1);
        Vector3 radial=Out(s);
        Ring k=new Ring{s=s,begin=Nv,lip=Nv+Knees-2,walk=Nv+Knees,axis=Nv+Knees+left,ledge=Nv+Knees+left+right,end=Nv+Knees+left+right+1+Apron,radial=radial};
        float inner=Rise(s,-a.l,a),outer=Rise(s,a.h,a);
        Cut(s,a,radial,-a.l,inner);
        for(int j=-left;j<=right;j++){
            float u=j<0?a.l*((float)j/left):a.h*((float)j/right);
            float y=j==-left?inner:j==right?outer:Rise(s,u,a);
            // Sink only the render skin. The shared floor stays at Vale height.
            if(Abs(s-Field)<72&&BrookField.Ready){
                var p=radial*(a.r+u);
                y-=.87f*Fade(-.87f,.81f,BrookField.Edge(p.x,p.z));
            }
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
    // A few freshly exposed edges surrounded by their own trail of chips.
    // Work in metres on the same surface as the motor. Their lower loops
    // penetrate the bank and the shallow tops stay below a normal foot lift.
    void Flake(float s,float u,float extent,float phase,int key,bool cold){
        if(Abs(s-Ford)<13||Abs(s-Hut)<34||Abs(s-Bath)<15||Abs(s-Field)<54||s<19||s>Length-7)return;
        var strip=Cross(s);
        if(u<extent-strip.l||u>strip.h-extent||Abs(s-Acid)<17&&u>5||Abs(s-Jets)<15&&u>5)return;
        Vector3 o=Surface(s,u);
        float dx=Cos(phase),dz=Sin(phase);
        Vector3 a=new Vector3(dx,0,dz)*extent;
        Vector3 b=new Vector3(-dz,0,dx)*(extent*Lerp(.38f,.82f,Random01(key,4)));
        float high=Min(.113f,.024f+extent*(.19f+.18f*Random01(key,287)));
        high*=Lerp(.45f,1,Fade(.13f,1.37f,Abs(u)));
        int count=5+(int)(Random01(key,901)*3);
        float shade=1.21f+Random01(key,925)*.74f;
        float slant=Random01(key,989)*.38f-.19f;
        int bottom=Nv;
        Ensure(2*count+1);
        for(int j=0;j<count;j++){
            float theta=(j+.31f*Random01(key,j+141))*2f*PI/count;
            float r=Lerp(.68f,1,Random01(key,j+178));
            var along=(a*Cos(theta)+b*Sin(theta))*r;
            var q=o+along;
            float t=At(q.x,q.z,s);
            var f=Cross(t);
            float w=Sqrt(q.x*q.x+q.z*q.z)-f.r;
            float z=Rise(t,w,f);
            q.y=z-.048f-extent*.26f;
            Put(q,s,u,shade,.46f);
            var p=o+along*(.74f+.14f*Random01(key,j+16))+a*slant;
            p.y=Lerp(o.y,z,.67f)+high*(.31f+.51f*Random01(key,j+77));
            Put(p,s,u,shade,.86f+.1f*Random01(key,j+122));
        }
        int ridge=Nv;
        Put(o+a*(slant+.11f)+b*(cold?.15f:-.12f)+Vector3.up*high,s,u,shade,1);
        for(int j=0;j<count;j++){
            int m=bottom+2*j,n=bottom+2*((j+1)%count);
            Triangle(m,m+1,n);Triangle(n,m+1,n+1);Triangle(m+1,ridge,n+1);
        }
    }
    void Scree(float start,float end){
        if(Level>1||end-start<9)return;
        int zone=Zone(start+7.3f);
        bool cold=zone==6||start>15100;
        bool barren=zone==1||zone==5||zone>=9||cold;
        float tide=Fade(-.65f,.82f,Noise(start*.0213f,92.2f));
        int fans=(int)(.58f+(barren?6.78f:2.31f)*(.45f+tide)+Random01(Cell,63)*2);
        for(int j=0;j<fans&&Nv<62800;j++){
            int seed=Cell*8033+j*179;
            float s=Lerp(start,end,Random01(seed,3));
            var f=Cross(s);
            float u=Lerp(-Min(f.l,9),Min(f.h,10),Random01(seed,6));
            if(j==0)u=1.59f*(Random01(seed,68)-.5f)-.7f*f.trail;
            float direction=Random01(seed,9)<.5f?-1:1;
            float fan=.174f+Random01(seed,7)*.59f;
            float swing=Noise(s*.03f,25.4f)*1.86f;
            float grain=Angle(s)+swing;
            int bits=7+(int)(10*Random01(seed,45));
            for(int k=0;k<bits;k++){
                int key=seed*211+k;
                float g=Random01(key,1);
                float extent=fan*(1-g*.85f)*(.38f+.62f*Random01(key,33));
                if(extent<(Level==0?.045f:.126f))continue;
                float a=s+g*swing+1.8f*(Random01(key,61)-.5f);
                float b=u+direction*(g*4.72f-.57f)+2.1f*(g+.42f)*(Random01(key,92)-.5f);
                Flake(a,b,extent,grain+1.33f*(Random01(key,7)-.5f),key,cold);
            }
        }
    }
    // A calving edge lives outside the walkable cross section. The pale
    // top, compressed dark ice and fracture faces share a buried base.
    // Every lod keeps the same outline for each surviving piece.
    void IceLens(float s,float offset,float length,float width,float lift,
                 float depth,float turn,int seed,bool drift){
        var f=Cross(s);
        Vector3 outwards=Out(s),side=Along(s);
        float d=Cos(turn),h=Sin(turn);
        Vector3 a=(side*d+outwards*h)*length;
        Vector3 b=(outwards*d-side*h)*width;
        Vector3 o=outwards*(f.r-f.l+offset);
        float lip=Rise(s,-f.l,f);
        float origin=drift?-3024f:offset>0?Rise(s,offset-f.l,f):lip;
        int n=7+(int)(Random01(seed,64)*4);
        int foot=Nv;
        float lean=Random01(seed,93)*.37f-.19f;
        float shear=Random01(seed,92)*.28f-.13f;
        float tint=Random01(seed,65);
        float azimuth=Random01(seed,126)*2f*PI;
        float pitch=drift?.092f:Min(.44f,lift*.896f);
        float peel=.22f+.77f*Random01(seed,38);
        float flank=tint<.5f?1f:-1f;
        int loops=Level<=1?5:3;
        Ensure(loops*n+2);
        for(int j=0;j<n;j++){
            float angle=azimuth+(j+Random01(seed,10+j)*.31f)*(2f*PI/n);
            float x=Cos(angle),z=Sin(angle);
            float flint=Random01(seed,20+j);
            float flange=.34f*peel*Max(0,-z)*Sin(2.16f*angle+7*tint);
            float r=.784f+.275f*flint+flange;
            Vector3 delta=(a*x+b*z)*r;
            float g=Vector3.Dot(delta,side),v=offset+Vector3.Dot(delta,outwards);
            float t=Clamp(s+g*Belt/(f.r-f.l),0,Length);
            var strip=Cross(t);
            float upper=origin+lift+pitch*(x*(.58f-tint)*1.49f-.55f*z+flint*.58f-.4f);
            upper-=.31f*lift*Max(0,flank*x+z*.32f);
            if(!drift){
                float bank=Rise(t,-strip.l,strip);
                upper+=Clamp(bank-lip,-.53f,.53f)*.69f;
                float inset=f.r-f.l+v-strip.r+strip.l;
                if(inset>.03f){
                    float walk=Rise(t,inset-strip.l,strip);
                    upper=Min(upper,walk+.048f+.071f*Fade(1.04f,.06f,inset));
                }
            }
            float roll=(.167f+Random01(seed,72+j)*.137f)*Min(depth,1);
            float cut=Min(.154f,.251f*depth)*(.48f+.71f*flint);
            Vector3 root=o+a*shear+b*lean;
            void RingPoint(Vector3 point,float y,float grade,float ao){
                point.y=y;
                Put(point,t,v-f.l,grade+.048f*tint,ao);
            }
            RingPoint(root+delta*(.68f+.146f*flint),origin-depth,3f,.52f);
            if(loops==5){
                RingPoint((root+o)*.5f+delta*(.912f+.052f*flint),
                    Lerp(origin-depth,upper-cut-roll,.65f),3.11f,.76f);
                RingPoint(o+delta*.94f,upper-cut-roll*.69f,3.17f,.61f);
            }
            RingPoint(o+delta,upper-cut,3.48f,.93f);
            RingPoint(o+delta*(.74f+.215f*flint),upper,3.66f+.132f*flint,.9f+.097f*tint);
        }
        int crown=Nv;
        Put(o+Vector3.up*(origin+lift+.151f*pitch),s,offset-f.l,3.67f+.201f*tint,1);
        Put(o+Vector3.up*(origin-depth),s,offset-f.l,3f,.55f);
        for(int j=0;j<n;j++){
            int m=foot+j*loops,k=foot+((j+1)%n)*loops;
            Triangle(crown+1,k,m);
            for(int l=0;l<loops-1;l++){
                Triangle(m+l,k+l,k+l+1);
                Triangle(m+l,k+l+1,m+l+1);
            }
            Triangle(crown,m+loops-1,k+loops-1);
        }
    }
    void Breakwater(float start,float end){
        if(end<18170||Level>3)return;
        const int salt=831419;
        for(int j=0;j<9;j++){
            int key=salt+Cell*3769+j*181;
            float s=Lerp(start+.27f,end-.27f,Random01(key,1));
            float pressure=Fade(-.58f,.74f,Noise(s*.095f,37.91f));
            float lane=Max(Near(s,18248,1.71f,5.86f),Near(s,Length-16,1.9f,5.1f));
            float length=.51f+1.85f*Random01(key,31);
            float skew=.88f*Noise(.063f*s,18.13f)+.52f*Random01(key,7)-.26f;
            float lift=(.092f+(.296f+.772f*pressure)*Random01(key,3))*(1-.841f*lane);
            if(j<6&&length>.43f+.27f*Level){
                // Pressure ice is keyed into the rim. The central gaps
                // frame the opening instead of bounding a straight path.
                float width=.37f+(.133f+.466f*Random01(key,15))*length;
                IceLens(s,-.26f,length,width,lift,1.28f+1.87f*pressure,skew,key,false);
                // One fracture fans out as tilted slivers lodged below the
                // main slab. They do not protrude into the walking lane.
                if(Level<3){
                    int flakes=1+(int)(pressure*3f);
                    for(int k=0;k<flakes;k++){
                        int seed=key+k*113+614;
                        float pos=s+(Random01(seed,19)-.5f)*length*1.27f;
                        if(pos>Length-.17f)continue;
                        float height=lift*(.38f+1.51f*Random01(seed,993));
                        float span=.44f+length*Random01(seed,28)*.83f;
                        float edge=.168f+.304f*width;
                        IceLens(pos,-.47f-width*.38f,span,edge,height,
                            1.68f+1.11f*pressure,skew+.8f*Random01(seed,43)-.4f,seed,false);
                    }
                }
                if(Level<2){
                    int pieces=3+(int)(5*pressure);
                    for(int k=0;k<pieces;k++){
                        int seed=key+17*k+231;
                        float r=.128f+Random01(seed,3)*.361f;
                        float pos=s+(.5f-Random01(seed,2))*length*1.97f;
                        if(pos<18170||pos>=Length-.4f)continue;
                        if(Level==1&&r<.3f)continue;
                        IceLens(pos,.27f+Random01(seed,7)*1.26f,r,.74f*r,
                            Min(.059f,.123f*r),.28f,skew+.536f*Random01(seed,8),seed,false);
                    }
                }
            }
            if(j<4&&s>18192){
                // Interrupted rafts at the low water line. Avoid the lip
                // of the funnel, where the water surface drops away.
                float off=5.1f+13.2f*Random01(key,88);
                var f=Cross(s);
                var center=Out(s)*(f.r-f.l-off)-new Vector3(57,0,-3);
                if(center.sqrMagnitude<75*75)continue;
                float size=.396f+2.59f*Random01(key,73)*(.57f+pressure*.51f);
                if(size<.4f*Level)continue;
                IceLens(s,-off,size,.61f*size,.111f+.078f*size,.64f,skew,key+131,true);
                if(Level<=1){
                    for(int k=1;k<=4;k++){
                        float q=.221f+Random01(key,94+k)*.41f;
                        float pos=s+size*(.82f+.243f*k+.77f*Random01(key,37+k));
                        if(pos>=Length)continue;
                        IceLens(pos,-off+size*(Random01(key,k+26)*1.73f-.865f),
                            q,q*.591f,.118f,.38f,skew+k*.22f,key+157*k,true);
                    }
                }
            }
        }
    }
    public void Cook(int sector,int level){
        Cell=sector;Level=level;
        Nv=Nt=SurfaceTriangles=0;
        Limits(sector,out float start,out float end);
        float ds=StepIn[level];
        float mid=start+Span*.5f;
        if(BrookField.Ready&&Abs(mid-Field)<64)
            ds=Min(ds,Abs(mid-Field)<32?.5f:1f);
        if(Abs(mid-Hut)<48||Abs(mid-Acid)<44||Abs(mid-Jets)<32)ds=Min(ds,2f);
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
        Scree(start,end);
        Breakwater(start,end);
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
