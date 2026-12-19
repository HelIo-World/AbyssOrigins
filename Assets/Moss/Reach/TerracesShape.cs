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
    public struct Pebble {
        public Vector4 foot;
        public float dx,dz;
    }
    public Pebble[] impressions=new Pebble[24];
    public int impressionCount;
    public struct Ring {
        public int begin,lip,walk,axis,ledge,end;
        public float s;
        public Vector3 radial;
        public int Width=>end-begin;
    }
    public Ring First,Final;
    // The steepest grain of the front cut occurs at the same point on
    // every strip. Keep the cross-section independent of the stride along s.
    const int Knees=25;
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
    static (float tip,float shelf,float rib,float flint,float curl,float thorn,float butt) Profile(float s,float edge){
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
        return (edge-(.42f+.21f*flint+.16f*curl),shelf,rib,flint,curl,thorn,butt);
    }
    static float BevelDepth(float flint)=>.106f+.044f*flint;
    static float LipDepth(float curl,float flint)=>.37f+.183f*curl+.096f*flint;
    const float RollIn=.383f;
    // The rock curls outward past the last walkable sample. Grip a point
    // on the bevel between the last two exterior rows of the real strip.
    internal static Vector3 LedgeGrip(float s){
        var a=Cross(s);
        float edge=a.r-a.l;
        var p=Profile(s,edge);
        const float f=.53f;
        float h=Rise(s,-a.l,a)-Lerp(LipDepth(p.curl,p.flint),BevelDepth(p.flint),f);
        return Out(s)*Lerp(p.tip,edge,RollIn*f)+Vector3.up*h;
    }
    void Cut(float s,Strip a,Vector3 r,float u,float h) {
        float edge=a.r+u;
        var (tip,shelf,rib,flint,curl,thorn,butt)=Profile(s,edge);
        float reach=Min(Below(s)*.51f,22+57*butt+4.4f*shelf+5.7f*rib+8.7f*thorn);
        reach=Max(11.6f,reach);
        float root=Min(tip+21+42*(1-butt)+7*flint,Buried-12);
        float end=Min(root+45+22*shelf,Buried-5);
        float fractureDepth=(.208f+.133f*curl+.094f*thorn)*reach;
        float drip=1.56f+.45f*curl+.382f*rib;
        float edgeDepth=LipDepth(curl,flint);
        float clamp=Min(1,(reach*.42f)/7);
        // Slope down from the embedded back, under the corbelled bottom,
        // around the lip and back up the sunlit broken edge.
        void Layer(float x,float d,float m,float ao){
            Put(r*x+Vector3.up*(h-d),s,x-a.r,m,ao);
        }
        // The last reaches of the Great Fault pass close above the spring.
        // Six narrow bed partings interrupt the long, steep shelf triangles.
        // All sections stay in the same order at every quality setting.
        float seam=Noise(s*.079f,17.55f),fault=Noise(s*.151f,48.31f);
        Layer(Buried,.72f*reach,1,.39f);
        float flake=Noise(.16f*s,4.37f);
        Layer(Lerp(end,Buried,.33f),(.69f+.051f*flake)*reach,1,.425f);
        Layer(end,(.721f+.108f*shelf)*reach,1,.46f);
        Layer(Lerp(root,end,.63f+.086f*seam),(.686f+.134f*seam)*reach,1,.66f);
        Layer(Lerp(root,end,.483f+.046f*seam),(.813f+.163f*seam+.062f*fault)*reach,1,.73f);
        Layer(Lerp(root,end,.41f+.036f*seam),(.724f+.089f*seam)*reach,1,.38f);
        Layer(Lerp(root,end,.23f),reach*(.69f+.13f*rib),1,.31f);
        Layer(Lerp(root,end,.071f),reach*(.82f+.047f*flint),1,.43f);
        Layer(root,reach,1,.63f);
        Layer(Lerp(tip,root,.923f),reach*(.973f+.061f*flake),.96f,.688f);
        Layer(Lerp(tip,root,.816f+.043f*fault),reach*(.887f+.08f*flake),1,.65f);
        Layer(Lerp(tip,root,.69f),reach*(.813f+.148f*shelf),1,.31f);
        Layer(Lerp(tip,root,.564f),reach*(.726f+.08f*flake),1,.438f);
        Layer(Lerp(tip,root,.491f+.033f*seam),reach*(.802f+.12f*fault),.981f,.667f);
        Layer(Lerp(tip,root,.41f),reach*(.617f+.117f*flint),1,.414f);
        Layer(Lerp(tip,root,.29f),reach*(.43f+.077f*shelf),1,.553f);
        Layer(Lerp(tip,root,.226f+.028f*seam),reach*(.461f+.089f*thorn),1,.697f);
        Layer(tip+2.03f+.68f*curl+.4f*flint,Max(4.47f,fractureDepth),1,.38f);
        Layer(tip+1.47f+.241f*flint,2.12f+(2.1f+.5f*curl)*clamp,.982f,.47f);
        Layer(tip+.89f+.12f*rib,1.73f+1.04f*clamp,.934f,.49f);
        Layer(tip+.582f+.097f*flint,drip,.966f,.73f);
        Layer(tip+.237f+.12f*rib,1.19f+.281f*flint,.81f,.67f);
        Layer(tip+.108f+.021f*rib,.641f+.238f*curl,.783f,.85f);
        Layer(tip,edgeDepth,.434f,.92f);
        Layer(Lerp(tip,edge,RollIn),BevelDepth(flint),.216f,.971f);
    }
    // x > outer walkable edge. Keep the first six metres falling away
    // below the spring arm. Beyond that toe, follow the shear and folds of
    // the enclosing wall, finally burying the shelf past FaultWall's radius.
    static readonly float[] Foot={0.28f,0.71f,1.3f,2.3f,3.54f,4.71f,5.82f,6.37f,7.15f,8.43f,9.76f,10.4f,11.2f,12.92f,14.41f,16.1f};
    static readonly float[] Far={0.012f,0.024f,0.041f,0.066f,0.086f,0.108f,0.123f,0.143f,0.171f,0.21f,0.251f,0.286f,0.318f,0.374f,0.455f,0.571f,0.695f,0.85f,1f};
    static readonly int Apron=Foot.Length+Far.Length;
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
        float coast=Fade(ShoreStart,Length,s);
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
            // A skew fault breaks the smooth apron into benches. Keep
            // the entire transition off the walking ribbon.
            float strength=Fade(3.4f,9.1f,x)*(1-Fade(56,115,x));
            float angleOfBed=.23f*x+1.74f*g+.57f*stretch+.038f*angle;
            float band=Sin(angleOfBed);
            float fault=Fade(-.25f,.38f,band);
            float crack=Noise(angle*.271f+.13f*x,x*.304f+13);
            float beds=(fault-.36f)*1.82f+.52f*crack+.81f*stretch;
            y+=Min(1.83f,lift*.138f)*strength*beds;
            occlusion*=1-strength*(.216f*(1-fault)+.112f*(1-crack));
            stone=Clamp01(stone+strength*(.24f*crack-.07f));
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
        if(extent>.059f){
            if(impressionCount==impressions.Length)Array.Resize(ref impressions,impressions.Length*2);
            impressions[impressionCount++]=new Pebble{
                foot=new Vector4(o.x,o.z,extent*1.31f+.04f,b.magnitude*1.31f+.04f),dx=dx,dz=dz
            };
        }
        float high=Min(.113f,.024f+extent*(.19f+.18f*Random01(key,287)));
        high*=Lerp(.45f,1,Fade(.13f,1.37f,Abs(u)));
        int count=7+(int)(Random01(key,901)*4);
        float shade=1.21f+Random01(key,925)*.554f;
        float slant=Random01(key,989)*.38f-.19f;
        int bottom=Nv;
        Ensure(4*count+1);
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
            var foot=q;
            foot.y=z+high*.113f;
            Put(foot,s,u,shade,.685f+.066f*Random01(key,j+9));
            var p=o+along*(.74f+.14f*Random01(key,j+16))+a*slant;
            p.y=Lerp(o.y,z,.67f)+high*(.31f+.51f*Random01(key,j+77));
            Put(p,s,u,shade,.79f+.1f*Random01(key,j+122));
            Vector3 bevel=o+along*(.54f+.131f*Random01(key,j+99))+a*slant;
            bevel.y=Lerp(o.y,z,.54f)+high*(.87f+.091f*Random01(key,j+43));
            Put(bevel,s,u,shade,.952f+.048f*Random01(key,j+18));
        }
        int ridge=Nv;
        Put(o+a*(slant+.11f)+b*(cold?.15f:-.12f)+Vector3.up*high,s,u,shade,1);
        for(int j=0;j<count;j++){
            int m=bottom+4*j,n=bottom+4*((j+1)%count);
            for(int i=0;i<3;i++){
                Triangle(m+i,m+i+1,n+i);Triangle(n+i,m+i+1,n+i+1);
            }
            Triangle(m+3,ridge,n+3);
        }
    }
    // Short split faces and mica at the feet of the crystal fans. Heights
    // above ground stay below a normal step. Use the same fades and contact
    // atlas as other stones, never a separate pickup or invisible collider.
    void Spall(float s,float u,float extent,float phase,int key){
        var strip=Cross(s);
        if(u<extent-strip.l||u>strip.h-extent||Nv>63700)return;
        var o=Surface(s,u);
        float dx=Cos(phase),dz=Sin(phase);
        Vector3 a=new Vector3(dx,0,dz)*extent;
        float width=extent*(.21f+.42f*Random01(key,46));
        Vector3 b=new Vector3(-dz,0,dx)*width;
        float rise=Min(.113f,extent*(.224f+.537f*Random01(key,148)));
        rise*=Lerp(.315f,1,Fade(.36f,2.51f,Abs(u)));
        float tilt=Random01(key,5)*.41f-.18f;
        float dip=.14f+.281f*Random01(key,757);
        int index=Nv;
        const int sides=6;
        float ore=9.1f+Random01(key,44)*.87f;
        float skew=Random01(key,7)*.4f-.17f;
        Ensure(3*sides+1);
        for(int j=0;j<sides;j++){
            float theta=(j+.17f*Random01(key,39+j))*2*PI/sides;
            float x=Cos(theta),y=Sin(theta);
            float split=.76f+.38f*Random01(key,802+j);
            var p=(a*(x+y*skew)+b*y)*split;
            Vector3 q=o+p;
            float t=At(q.x,q.z,s);
            var f=Cross(t);
            float ground=Rise(t,Sqrt(q.x*q.x+q.z*q.z)-f.r,f);
            q.y=ground-.081f-extent*.33f;
            Put(q,s,u,ore,.12f);
            var basePoint=o+p*.948f;
            basePoint.y=ground+rise*(.128f+.093f*x)-.008f;
            Put(basePoint,s,u,ore,.463f+.042f*x);
            var glint=o+p*(.61f+.24f*Random01(key,708+j)-.123f*x)+a*tilt;
            glint.y=Lerp(o.y,ground,.67f)+rise*(.604f+dip*x+.176f*y+.15f*Random01(key,870+j))-.006f;
            Put(glint,s,u,ore,.894f+.088f*x);
        }
        int top=Nv;
        Put(o+a*(tilt+.21f)+b*skew+Vector3.up*rise,s,u,ore,1);
        for(int j=0;j<sides;j++){
            int l=index+3*j,r=index+3*((j+1)%sides);
            Triangle(l,l+1,r);Triangle(r,l+1,r+1);
            Triangle(l+1,l+2,r+1);Triangle(r+1,l+2,r+2);Triangle(l+2,top,r+2);
        }
        if(extent<=.049f)return;
        if(impressionCount==impressions.Length)Array.Resize(ref impressions,impressions.Length*2);
        impressions[impressionCount++]=new Pebble{
            foot=new Vector4(o.x,o.z,extent*1.52f+.049f,width*1.51f+.051f),dx=dx,dz=dz
        };
    }
    void Scraps(float start,float end){
        if(Level>1||start>Cave+119||end<Cave-119)return;
        // A few broad fans along the same fracture line; keep the middle of
        // the chamber mostly empty to show the light falling through the roof.
        for(int i=0;i<Geodes.Length;i++){
            var vein=Geodes[i];
            float s=Cave+vein.ds;
            if(s<start||s>=end)continue;
            float phase=vein.turn*Deg2Rad+Angle(s);
            for(int a=0;a<3;a++){
                int key=89077+i*534+a*103;
                float turn=phase+2.398f*a+.44f*Random01(key,33);
                float span=.294f+vein.size*3.92f;
                for(int j=0;j<13;j++){
                    int k=key+j;
                    float tip=Random01(k,64);
                    if(tip>.68f&&Level==1)continue;
                    float d=vein.size*1.52f+span*(.133f+.93f*tip);
                    float t=turn+(Random01(k,89)-.5f)*(.29f+.83f*tip);
                    float x=s+Sin(t)*d,w=vein.u+Cos(t)*d;
                    float r=Lerp(.019f,.121f+.326f*vein.size,Random01(k,77)*(1-.62f*tip));
                    if(r<(Level==0?.028f:.079f))continue;
                    float axis=Angle(s)+t+.77f*(Random01(k,788)-.5f);
                    if(Random01(k,66)>.75f)Flake(x,w,r,axis,k,true);
                    else Spall(x,w,r,axis,k);
                    if(Level==0&&r>.075f){
                        for(int n=0;n<2;n++){
                            int sub=k*41+7*n;
                            float st=turn+Random01(sub,43)*5.8f;
                            float drift=r*(1.31f+Random01(sub,1));
                            float chip=r*Lerp(.119f,.393f,Random01(sub,613));
                            Spall(x+Sin(st)*drift,w+Cos(st)*drift,chip,axis+st,sub);
                        }
                    }
                }
            }
        }
    }
    void Scree(float start,float end){
        if(Level>1||end-start<9)return;
        int zone=Zone(start+7.3f);
        bool cold=zone==6||start>Jets-104;
        bool barren=zone==1||zone==5||zone>=9||cold;
        float tide=Fade(-.65f,.82f,Noise(start*.0213f,92.2f));
        int pattern=Cell+Book[Closest(start+Span/2)].grain*(Step/Span);
        int fans=(int)(.58f+(barren?6.78f:2.31f)*(.45f+tide)+Random01(pattern,63)*2);
        for(int j=0;j<fans&&Nv<62800;j++){
            int seed=pattern*8033+j*179;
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
                float axis=grain+1.33f*(Random01(key,7)-.5f);
                if(Abs(a-Cave)<129&&Random01(key,39)<.493f)
                    Spall(a,b,Min(extent,.241f),axis,key);
                else Flake(a,b,extent,axis,key,cold);
            }
        }
    }
    // Jointed bedrock under the outer wall. Neighbouring fingers share
    // one dip and strike. Each foot extends into the shoulder, clear of
    // the playable shelf. Profile knots stay fixed through the LOD bands.
    static readonly float[] ScarpY={-.86f,.09f,.35f,.42f,.49f,.68f,.84f,.93f,1};
    static readonly float[] ScarpR={1.12f,1.05f,.96f,.83f,.935f,.89f,.792f,.659f,.373f};
    void Scarp(float s,float x,float breadth,float depth,float height,float lean,int seed){
        var f=Cross(s);
        var face=Out(s);
        var across=Along(s);
        float half=breadth*1.49f;
        float radius=f.r+f.h;
        float y=Rise(s,f.h,f);
        for(int n=-2;n<=2;n++){
            if(n==0)continue;
            var q=Cross(Clamp(s+n*half*.5f,0,Length));
            radius=Max(radius,q.r+q.h);
        }
        float run=radius+x+depth*1.23f;
        if(run>Buried-9)return;
        Vector3 origin=face*run+Vector3.up*y;
        float turn=Random01(seed,723)*.9f-.45f;
        float angle=Random01(seed,43)*2*PI;
        float bank=Random01(seed,55)*.22f-.085f;
        float pressure=.058f+.108f*Random01(seed,7);
        int first=Nv;
        int sides=breadth>3?14:10;
        int rows=ScarpY.Length;
        Ensure(sides*rows+1);
        for(int j=0;j<sides;j++){
            float a=2*PI*(j+.21f*Random01(seed,829+j))/sides+angle;
            float sn=Sin(a),cs=Cos(a);
            float raw=.85f+.226f*Random01(seed,142+j);
            float strike=Pow(Abs(cs),.75f)*Sign(cs);
            float rise=Pow(Abs(sn),.75f)*Sign(sn);
            float split=(Random01(seed,438+j)-.5f)*.151f;
            float e=.87f+.117f*Random01(seed,317+j);
            for(int i=0;i<rows;i++){
                float h=ScarpY[i];
                float skin=(ScarpR[i]+.047f*Sin(3*a+4*h+angle))*raw;
                float offset=breadth*(strike*skin+lean*h);
                float radial=depth*(rise*skin+turn*.38f*strike*skin)+.171f*h*depth;
                float limit=radius+2.25f;
                var q=origin+offset*across+Max(radial,limit-run)*face;
                q.y+=height*(h+split*.84f+bank*strike*skin+pressure*rise*skin);
                float mineral=i<6?.97f:i==6?.86f:i==7?.58f:.26f;
                float ao=i==0?.42f:i==3?.58f:i==4?.879f:i<6?.81f:.99f;
                Put(q,s+offset*Belt/run,f.h+x+radial+depth*1.23f,mineral,ao*e);
            }
        }
        int crest=Nv;
        Put(origin+across*(breadth*lean)+face*(depth*.171f)+Vector3.up*(height*1.026f),
            s+breadth*lean*Belt/run,f.h+x+depth*1.4f,.232f,.975f);
        for(int j=0;j<sides;j++){
            int m=first+j*rows,n=first+(j+1)%sides*rows;
            for(int i=0;i<rows-1;i++){
                Triangle(m+i,n+i,m+i+1);Triangle(m+i+1,n+i,n+i+1);
            }
            Triangle(m+rows-1,n+rows-1,crest);
        }
    }
    // An overhang belongs to two views. From the trail above it has a low
    // friable lip; on the next loop of the descent it becomes the ceiling.
    // Anchor each cluster to a cross-section common to all LODs, with the
    // foot of every smaller spur embedded in the larger stone's mass.
    static readonly float[] Fall={-.91f,-.17f,.03f,.241f,.338f,.423f,.681f,.751f,.863f,.926f,1};
    static readonly float[] Heel={.832f,1.1f,1.038f,.981f,.779f,.872f,.738f,.583f,.589f,.497f,.231f};
    static readonly float[] Recess={.32f,.38f,.434f,.63f,.43f,.79f,.77f,.499f,.71f,.86f,.75f};
    static readonly int[] LongEdge={0,1,2,3,4,5,6,7,8,9,10};
    static readonly int[] ShortEdge={0,1,3,4,5,6,8,10};
    static readonly int[] HazeEdge={0,1,3,5,6,8,10};
    void Pendant(Vector3 root,float s,float reach,float width,float breadth,Vector3 shift,int id,bool core,bool damp){
        int first=Nv;
        bool close=Level<3;
        int count=core?13:(close?9:7);
        var samples=core?(close?LongEdge:ShortEdge):HazeEdge;
        int rows=samples.Length;
        Ensure(rows*count+1);
        float phase=Random01(id,411)*2*PI;
        float slant=.29f*(Random01(id,488)-.5f);
        float split=.078f+.106f*Random01(id,799);
        float ledge=.351f+.418f*Random01(id,257);
        Vector3 tangent=Along(s);
        var radial=Out(s);
        for(int j=0;j<count;j++){
            float a=phase+(j+.31f*Random01(id,837+j))*2*PI/count;
            float sn=Sin(a),cs=Cos(a);
            float across=Sign(cs)*Pow(Abs(cs),.792f);
            float outwards=Sign(sn)*Pow(Abs(sn),.741f);
            float wall=.786f+.331f*Random01(id,463+j);
            float skew=.121f*(Random01(id,123+j)-.5f)+slant*across+split*outwards;
            float e=.812f+.178f*Random01(id,667+j);
            Vector3 wing=tangent*(width*across)+radial*(breadth*(outwards+.217f*across));
            for(int i=0;i<rows;i++){
                int b=samples[i];
                float t=Fall[b];
                float w=Heel[b]*wall*(1+.063f*Sin(a*3+t*5+phase));
                float h=t+skew*(1-.612f*t)+.033f*Random01(id*7+j,b);
                var p=root+wing*w+shift*(t*(.829f+.171f*t))-Vector3.up*(reach*h);
                Put(p,s,ledge,4.31f+ledge*.63f+t*.119f,Recess[b]*e);
            }
        }
        int tip=Nv;
        Put(root+shift-Vector3.up*(reach*1.012f),s,ledge,4.96f,.86f);
        for(int j=0;j<count;j++){
            int a=first+j*rows,b=first+(j+1)%count*rows;
            for(int i=0;i<rows-1;i++){
                Triangle(a+i,a+i+1,b+i);Triangle(a+i+1,b+i+1,b+i);
            }
            Triangle(a+rows-1,tip,b+rows-1);
            if(damp&&core&&j%2==0){
                int seam=close?5:4;
                MossFall(b+seam,a+seam,s,reach,id,j);
            }
        }
    }
    void Undercut(Ring row,int key){
        float s=row.s;
        if(s<363||s>ShoreStart||MineralOnly(s)||Abs(s-Ford)<56||Abs(s-Hut)<60)return;
        float open=Below(s);
        if(open<54||open>348)return;
        var radial=row.radial;
        var tangent=Along(s);
        float weather=Noise(s*.031f,98.4f);
        bool damp=s>452&&s<Bones&&Abs(s-Cave)>261&&Zone(s)!=6;
        int groups=weather<-.46f?1:weather>.29f?3:2;
        for(int k=0;k<groups;k++){
            int id=key+k*97;
            int band=k switch {0=>Random01(id,216)>.46f?8:13,1=>Random01(id,449)>.34f?4:16,_=>9};
            Vector3 seat=V[row.begin+band].p;
            float d=Cross(s).y-seat.y;
            float cap=Min(open*.239f,open-d-27);
            if(cap<3.4f||d<4)continue;
            float fall=Min(cap,5.17f+11.74f*Random01(id,21))*(k==0?1:.76f);
            float radius=(4.31f+5.6f*Random01(id,71))*(k==0?1:.725f);
            float depth=radius*(.62f+.562f*Random01(id,922));
            float tilt=-.095f-.391f*Random01(id,13);
            float dip=Random01(id,17)*.647f-.272f;
            var drift=(radial*tilt+tangent*dip)*fall;
            Pendant(seat,s,fall,radius,depth,drift,id,true,damp);
            int pieces=k==0?3:1;
            for(int j=0;j<pieces;j++){
                int splinter=id*73+j*379;
                float a=j*2.19f+Random01(id,492)*2*PI;
                float r=(.19f+.34f*Random01(splinter,142));
                float rise=.193f+.147f*Random01(splinter,166);
                var q=seat+drift*rise-Vector3.up*(fall*rise)+
                      (tangent*(Cos(a)*radius)+radial*(Sin(a)*depth))*.69f;
                float length=Min(cap*(.92f-rise),fall*(.39f+.649f*Random01(splinter,41)));
                Pendant(q,s,length,r*radius,r*depth,(drift/fall+
                  .15f*tangent*Sin(a))*length,splinter,false,false);
            }
        }
    }
    // Broad bosses of weathered bedrock: skewed, cleft strata under a
    // projecting cap. The direction of the bedding follows the local fault,
    // but each block has its own broken corners and erosion depth.
    // Use a continuous coordinate along the strike, including both returns.
    static readonly float[] Brow={-1.25f,-.21f,.07f,.177f,.216f,.234f,.57f,.648f,.688f,.718f,.875f,.942f,.99f,1};
    static readonly float[] Rib={1.08f,1.174f,1.124f,1.016f,.903f,.874f,.864f,.823f,.788f,.963f,.983f,.944f,.855f,.674f};
    static readonly float[] Seal={.46f,.49f,.64f,.88f,.63f,.67f,.71f,.55f,.36f,.56f,.82f,.98f,1,.97f};
    // Only the seam facing the open shaft catches the spray. Strands
    // start inside the wet lip, grow out over the ledge and droop at
    // different lengths; a folded cross section reads from below.
    void MossFall(int a,int b,float s,float reach,int key,int index){
        Vector3 p=V[a].p,q=V[b].p;
        Vector3 side=q-p;
        float breadth=side.magnitude;
        if(breadth<.44f)return;
        side/=breadth;
        Vector3 face=Vector3.Cross(side,Vector3.up);
        float frontal=Vector3.Dot(face,Out(s));
        if(frontal>-.18f)return;
        face.Normalize();
        int id=unchecked(key*19+index*353);
        float garden=Noise(s*.14f,7.1f);
        float cover=Random01(id,182)+.32f*garden;
        if(cover<.297f)return;
        float axis=.271f+.493f*Random01(id,26);
        float length=Min(reach*.46f,Min(6.57f,1.49f+.62f*breadth)*(.72f+.57f*Random01(id,46)));
        int tufts=Level>=3?2:cover>.763f?6:4;
        int rows=Level>=3?3:5;
        Ensure(3*rows*tufts);
        for(int j=0;j<tufts;j++){
            int n=id+43*j;
            float fan=j==0?0:(j%2==0?-1:1)*(.09f+.4f*Random01(n,175));
            float t=Clamp(axis+fan,.052f,.946f);
            float width=Min(1.04f,breadth*.42f)*(.33f+.43f*Random01(n,73));
            float h=length*(j==0?1:.18f+.65f*Random01(n,522));
            if(j>1&&j%3==0){width*=.324f;h*=1.492f;}
            float twist=width*(Random01(n,443)-.5f);
            float hue=.136f+.5f*Random01(n,994);
            float phase=Random01(n,252)*PI;
            float pulse=.1f+.145f*Random01(n,385);
            Vector3 origin=Vector3.Lerp(p,q,t);
            int first=Nv;
            for(int i=0;i<rows;i++){
                float d=i/(float)(rows-1);
                float span=width*(.074f+.95f*(1-d*d))*(.87f+.217f*Sin(phase+14*d));
                float wave=Sin(5*d+phase);
                float sweep=width*(.46f*Sin(3.14f*d)+.62f*(1-d)+pulse*wave)+.12f;
                if(i==0)sweep=-Min(.44f,.61f*width);
                Vector3 e=origin+face*sweep+side*(twist*d+.24f*span*wave)+Vector3.up*(.057f-h*d);
                float shade=Clamp01(.48f+.47f*(1-d)+.185f*wave);
                // Three paired strokes along a broken ridge, in metres.
                Put(e-side*span,s,0,8.11f+hue*.77f,shade*.77f);
                Put(e+face*(.083f+.44f*span)+side*(wave*.17f*span),s,0,8.34f+hue,shade);
                Put(e+side*span,s,0,8.14f+hue,shade*.76f);
            }
            for(int j0=0;j0<rows-1;j0++)for(int k=0;k<2;k++){
                int u=first+j0*3+k;
                Triangle(u,u+3,u+1);
                Triangle(u+1,u+3,u+4);
            }
        }
    }
    static readonly byte[] FullBrow={0,1,2,3,4,5,6,7,8,9,10,11,12,13};
    static readonly byte[] LowBrow={0,2,3,5,7,8,9,11,12,13};
    static readonly byte[] DistantBrow={0,2,5,8,9,11,13};
    void Crag(float s,float offset,float size,float depth,float rise,float skew,int key,bool broad){
        var strip=Cross(s);
        var along=Along(s);
        var outwards=Out(s);
        float radius=strip.r+strip.h;
        // Establish the full outer edge across this buttress. The size
        // here is in meters, while each sector measures a turn of the spiral.
        float span=size*1.54f*Belt/radius;
        for(int j=1;j<=4;j++){
            var a=Cross(s+span*.25f*j);
            var b=Cross(s-span*.25f*j);
            radius=Max(radius,Max(a.r+a.h,b.r+b.h));
        }
        float centre=radius+offset+depth;
        if(centre+depth*1.34f>=Buried-1.5f)return;
        // Sample the very same wall used by the rendered terrace. Start
        // inside it instead of perching a boulder at an approximate altitude.
        float y0=Rise(s,strip.h,strip);
        int at=Nv;
        Ensure(Apron);
        Wall(s,strip,outwards,y0);
        float aim=centre-depth*.68f;
        for(int k=at+1;k<Nv;k++){
            float x=Vector3.Dot(outwards,V[k].p);
            if(x<aim)continue;
            float prev=Vector3.Dot(outwards,V[k-1].p);
            float baseY=Lerp(V[k-1].p.y,V[k].p.y,(aim-prev)/Max(.001f,x-prev));
            y0=Lerp(y0,baseY,broad?.72f:.53f);
            break;
        }
        Nv=at;
        rise=Min(rise,(strip.y-y0+Min(43.5f,Above(s)*.489f))/1.36f);
        if(rise<2.04f)return;
        int sides=broad?17:12;
        var profile=Level<2?FullBrow:Level==2?LowBrow:DistantBrow;
        int layers=profile.Length;
        int lip=Level<2?11:Level==2?7:5;
        Ensure(sides*layers+1);
        float cap=.11f+.44f*Random01(key,909);
        float recess=.067f+.306f*Random01(key,136);
        float cutback=.076f+.122f*Random01(key,566);
        float phi=PI*Random01(key,765);
        float shelf=.26f*(Random01(key,38)-.5f);
        float warp=.46f*(Random01(key,412)-.5f);
        float slope=.071f+.142f*Random01(key,755);
        float bias=.036f+.053f*Random01(key,811);
        float lean=.37f*(Random01(key,751)-.21f);
        float shift=.341f*Sin(.038f*s+1.7f*skew);
        float inset=.75f+.55f*Random01(key,912);
        for(int j=0;j<sides;j++){
            float a=2*PI*(j+.293f*(Random01(key,1721+j)-.5f))/sides+phi;
            float cs=Cos(a),sn=Sin(a);
            float x=Sign(cs)*Pow(Abs(cs),.57f);
            float z=Sign(sn)*Pow(Abs(sn),.53f);
            float split=.826f+.266f*Random01(key,j+44);
            float step=(.5f-Random01(key,j+103))*bias;
            float shade=.78f+.22f*Random01(key,j+49);
            float notch=.18f*Pow(.5f+.5f*Sin(3*a+phi),3);
            float grit=.52f+.46f*Sin(phi+5*a);
            float chip=.093f*(Random01(key,j+133)-.5f);
            float splitFace=Fade(.21f,1,Sin(4*a+phi))*recess;
            float eroded=cutback*(.53f+.47f*Cos(3*a+phi));
            for(int idx=0;idx<layers;idx++){
                int l=profile[idx];
                float v=Brow[l];
                float h=v+Min(1,Max(0,3.6f*v))*Min(1,3.1f*(1-v))*shelf;
                float d=Rib[l]+(l==8?-notch:l<7?-.24f*notch:.0f);
                d+=(l<7?.038f:.059f)*Sin(3*a+phi+3*h)+chip;
                if(l>8)d+=(cap-.55f)*.34f;
                d-=h*splitFace+Fade(.61f,1f,h)*eroded;
                d+=.136f*(1-h)*Fade(-.52f,.87f,Sin(3*a+phi));
                float alongU=x*d*split;
                float acrossU=(z+shift*x)*d*split;
                float ox=size*(alongU+skew*h+.062f*grit*Sin(h*7.1f));
                float oz=Max(radius+1.1f,centre+depth*(acrossU+lean*h+.046f*Sin(4.6f*h+phi)));
                float bed=h+warp*alongU+slope*acrossU+step-eroded*Fade(.47f,1,h);
                if(l==0)bed=Min(-.63f,bed);
                if(l==0)bed*=inset;
                float y=y0+rise*bed;
                float chalk=l<=10?.997f:l==11?.715f:l==12?.375f:.29f;
                float ao=Seal[l]*(l>10?.87f+.13f*grit:shade*(.906f-.42f*splitFace));
                Put(outwards*oz+along*ox+Vector3.up*y,s+ox*Belt/oz,oz-strip.r,chalk,ao);
            }
        }
        int tip=Nv;
        Put(outwards*(centre+depth*lean)+along*(size*skew)+Vector3.up*(y0+rise*1.019f),
            s+size*skew*Belt/centre,centre-strip.r,.284f,.994f);
        for(int j=0;j<sides;j++){
            int a=at+j*layers,b=at+(j+1)%sides*layers;
            for(int i=0;i<layers-1;i++){
                Triangle(a+i,b+i,a+i+1);
                Triangle(a+i+1,b+i,b+i+1);
            }
            Triangle(a+layers-1,b+layers-1,tip);
            if(s>471&&s<Bones+93&&Zone(s)!=6&&!MineralOnly(s)&&Abs(s-Cave)>238&&Abs(s-Acid)>72)
                MossFall(a+lip,b+lip,s,rise,key,j);
        }
    }
    void Escarpment(float start,float end){
        float s=(start+end)*.5f;
        if(s<386||s>ShoreStart||MineralOnly(s)||Abs(s-Ford)<35||Abs(s-Hut)<53||
            Abs(s-Acid)<33||Abs(s-Jets)<38)return;
        int key=Cell*3121+41861;
        float bend=Noise(s*.014f,259);
        float fold=Noise(s*.021f-3,5.03f);
        float warmth=Near(s,Bath,187,269);
        float canopy=Near(s,Field,92,195);
        float t=s+11.73f*(Random01(key,683)-.5f);
        float rake=.263f*bend+.173f*fold;
        float strength=Fade(-.65f,.73f,fold+.212f*bend+.35f*warmth);
        // Long sweeps of stone flank sheltered, lower pockets. The depth
        // of the outer drop controls how far a cap may project upwards.
        if(strength>.15f||Random01(key,107)<.34f){
            float width=7.35f+6.18f*Random01(key,83)+3.9f*strength;
            float dip=7.61f+12.37f*Random01(key,117);
            float h=(10.1f+18.5f*strength+7.14f*Random01(key,413))*(1-.37f*canopy);
            Crag(t,dip,width,width*.804f,h,rake,key,true);
            if(Random01(key,417)<.763f){
                float off=(Random01(key,661)<.48f?-1:1)*width*.716f;
                float w=width*(.273f+.366f*Random01(key,678));
                Crag(t+off,dip*.61f,w,.78f*w,h*(.5f+.317f*Random01(key,839)),rake,key+773,false);
            }
        }
        if(Random01(key,977)<.48f+.32f*warmth||fold<-.47f){
            float width=3.25f+3.74f*Random01(key,616);
            float offset=2.11f+3.5f*Random01(key,639);
            float h=(2.73f+8.53f*Random01(key,693)+3.62f*strength)*(1-.27f*canopy);
            Crag(t-3.41f,offset,width,width*.849f,h,rake,key+24,false);
        }
    }
    void Outcrops(float start,float end){
        // Skip sealed galleries, established silhouettes and the coast.
        float mid=.5f*(start+end);
        if(mid<385||mid>ShoreStart||MineralOnly(mid)||Abs(mid-Ford)<39||
           Abs(mid-Hut)<47||Abs(mid-Acid)<39||Abs(mid-Jets)<44)return;
        int key=Cell*104729+739;
        float exposure=Noise(.017f*mid,3.18f)+.41f*Noise(.11f*mid,41);
        bool pool=Abs(mid-Bath)<79;
        if(!pool&&exposure<-.43f)return;
        float s=Lerp(start+1,end-1,Random01(key,54));
        float wide=2.15f+Random01(key,16)*4.37f;
        float cap=Min(Above(s)*.238f,(pool?12.3f:17.7f)+7.9f*exposure);
        float h=Max(2.73f,cap)*(.64f+Random01(key,23)*.53f);
        float lean=.32f*Noise(.014f*s,201);
        float terrace=pool?6.5f:9.7f;
        float baseX=2.65f+terrace*Random01(key,94);
        Scarp(s,baseX,wide,.84f*wide,h,lean,key);
        for(int j=1;j<=4;j++){
            int id=key+j*79;
            float t=s+(Random01(id,83)-.5f)*wide*2.31f;
            float size=wide*(.28f+.53f*Random01(id,6));
            float x=1.7f+(baseX-1.7f)*Random01(id,74);
            float top=h*(.47f+.51f*Random01(id,53))*(j==4?.54f:1);
            Scarp(t,x,size,.84f*size,top,lean+.132f*Random01(id,33),id);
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
        if(end<Length-262||Level>3)return;
        const int salt=831419;
        for(int j=0;j<9;j++){
            int key=salt+(Cell+Book[End].grain*(Step/Span))*3769+j*181;
            float s=Lerp(start+.27f,end-.27f,Random01(key,1));
            float pressure=Fade(-.58f,.74f,Noise(s*.095f,37.91f));
            float lane=Max(Near(s,SeaLip,1.71f,5.86f),Near(s,Length-16,1.9f,5.1f));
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
                        if(pos<Length-262||pos>=Length-.4f)continue;
                        if(Level==1&&r<.3f)continue;
                        IceLens(pos,.27f+Random01(seed,7)*1.26f,r,.74f*r,
                            Min(.059f,.123f*r),.28f,skew+.536f*Random01(seed,8),seed,false);
                    }
                }
            }
            if(j<4&&s>Length-240){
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
        Nv=Nt=SurfaceTriangles=impressionCount=0;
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
        Undercut(First,Cell*9979+1);
        Outcrops(start,end);
        Escarpment(start,end);
        Scree(start,end);
        Scraps(start,end);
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