using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// A deterministic plot. The same placed roots, rocks and pillars supply
// support clearance for the motor and a compact list for the GPU. Never
// use the global RNG, the visible LOD, or the order of streaming as a seed.
public sealed class Boughs {
    public struct Plant {
        public readonly string name;
        public readonly Vector3 p;
        public readonly float yaw,size;
        public readonly bool anchor;
        public Plant(string id,Vector3 at,float facing,float scale,bool key=false){
            name=id;p=at;yaw=facing;size=scale;anchor=key;
        }
        public Matrix4x4 Pose=>Matrix4x4.TRS(p,Quaternion.Euler(0,yaw,0),Vector3.one*size);
    }
    // Tests/Goblet/CutRoots.py cuts both detail levels with exact triangle /
    // cell tests. Each horizontal sheet stores its signed Euclidean distance,
    // in 12.5 mm units. The 14 profiles are shared by every streamed plot.
    // A single ellipse missed crooked side columns and filled archways.
    sealed class Profile {
        public readonly float[] y;
        public readonly float radius,step;
        readonly byte[] data;
        readonly int start,width,height,stride;
        readonly float x,z,oneOverStep;
        Profile(System.IO.BinaryReader r,byte[] blob){
            width=r.ReadUInt16();height=r.ReadUInt16();int depth=r.ReadUInt16();
            stride=width*height;
            step=r.ReadSingle();oneOverStep=1/step;
            x=r.ReadSingle();z=r.ReadSingle();
            float w=Max(-x,x+(width-1)*step),d=Max(-z,z+(height-1)*step);
            radius=Sqrt(w*w+d*d);
            y=new float[depth+1];
            for(int k=0;k<=depth;k++)y[k]=r.ReadSingle();
            start=checked((int)r.BaseStream.Position);
            data=blob;
            r.BaseStream.Seek(checked(depth*stride),System.IO.SeekOrigin.Current);
        }
        static Dictionary<string,Profile> Open(){
#if UNITY_5_3_OR_NEWER
            var source=Resources.Load<TextAsset>("Goblet/RootCuts");
            if(!source)throw new System.IO.FileNotFoundException("Missing Goblet/RootCuts");
            byte[] bytes=source.bytes;
            Resources.UnloadAsset(source);
#else
            // Same table in the standalone Mono road and foliage surveys.
            byte[] bytes=System.IO.File.ReadAllBytes("Assets/Resources/Goblet/RootCuts.bytes");
#endif
            using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(bytes,false));
            if(r.ReadInt32()!=0x31465347)throw new System.IO.InvalidDataException("RootCuts format");
            int count=r.ReadInt32();
            var map=new Dictionary<string,Profile>(count,StringComparer.Ordinal);
            for(int i=0;i<count;i++)map.Add(r.ReadString(),new Profile(r,bytes));
            if(r.BaseStream.Position!=bytes.Length||count!=14)throw new System.IO.InvalidDataException("RootCuts size");
            return map;
        }
        static readonly Dictionary<string,Profile> map=Open();
        public static bool Find(string id,out Profile profile)=>map.TryGetValue(id,out profile);
        public int Band(float bottom){
            int a=0,b=y.Length-1;
            while(b-a>1){int c=(a+b)>>1;if(y[c]<bottom)a=c;else b=c;}
            return a;
        }
        public float Distance(float u,float v,int layer){
            float p=(u-x)*oneOverStep,q=(v-z)*oneOverStep;
            float i=Clamp(p,0,width-1),j=Clamp(q,0,height-1);
            int ix=Min((int)i,width-2),iz=Min((int)j,height-2);
            float a=i-ix,b=j-iz;
            int k=start+layer*stride+iz*width+ix;
            float nw=data[k]+(data[k+1]-data[k])*a;
            k+=width;
            float sw=data[k]+(data[k+1]-data[k])*a;
            float d=(nw+(sw-nw)*b-128)*.0125f;
            // Tiny pieces can be narrower than the player. Their outer
            // distances keep growing past the two empty perimeter rows.
            if(p>=0&&p<=width-1&&q>=0&&q<=height-1)return d;
            float dx=(p-i)*step,dz=(q-j)*step;
            return Sqrt(d*d+dx*dx+dz*dz);
        }
    }
    readonly struct Root {
        readonly Profile cut;
        readonly float x,z,datum,scale,up,a,b,c,d,sx,sz,slope,reach;
        public Root(in Plant p,int page,Profile profile){
            cut=profile;
            // Expand the yaw analytically so offline callers don't need
            // Unity's native TRS. Grounded is shared with the renderer.
            x=p.p.x;z=p.p.z;scale=p.size;
            Matrix4x4 m=default;
            m.m00=m.m22=Cos(p.yaw*Deg2Rad)*scale;
            m.m02=Sin(p.yaw*Deg2Rad)*scale;m.m20=-m.m02;
            m.m11=scale;m.m03=x;m.m13=p.p.y;m.m23=z;m.m33=1;
            m=Grounded(p,page,m);
            datum=m.m13;up=m.m11;
            float inv=1/(scale*scale);
            a=m.m00*inv;b=m.m20*inv;c=m.m02*inv;d=m.m22*inv;
            sx=a*m.m01+b*m.m21;sz=c*m.m01+d*m.m21;
            slope=Sqrt(sx*sx+sz*sz);
            reach=scale*(cut.radius+slope*Max(-cut.y[0],cut.y[cut.y.Length-1]));
        }
        public bool Near(float px,float pz,float pad){
            float dx=px-x,dz=pz-z,r=reach+pad;
            return dx*dx+dz*dz<=r*r;
        }
        // Blend only the last few centimetres of a seam. The inner corner
        // closes slightly to keep the motor's 36 mm normal sample continuous.
        static float Join(float x,float y){
            const float k=.064f;
            float h=Max(k-Abs(x-y),0);
            return Min(x,y)-(.25f/k)*h*h;
        }
        // Interval query against the swept body or camera. Include adjacent
        // layers in a soft margin so sliding normals don't jump on slopes.
        public float Gap(float px,float pz,float elevation,float detail,float bottom,float top,float pad,float margin){
            float y=elevation-datum+detail;
            float lo=(y+bottom)/up,hi=(y+top)/up;
            float[] levels=cut.y;
            float extra=margin/up;
            if(lo-extra>levels[levels.Length-1]||hi+extra<levels[0])return margin;
            float dx=px-x,dz=pz-z;
            float u=a*dx+b*dz,v=c*dx+d*dz;
            float best=margin;
            int first=cut.Band(lo-extra);
            for(int k=first;k<levels.Length-1&&levels[k]<hi+extra;k++){
                float low=levels[k],high=levels[k+1];
                float dy=Max(lo-high,low-hi)*up;
                if(dy>=best+.064f)continue;
                float mid=(low+high)*.5f;
                float distance=cut.Distance(u-sx*mid,v-sz*mid,k);
                // The query moves sideways with a leaning stem. Cover
                // both height boundaries, including the side facing away.
                float side=(distance-.5f*slope*(high-low))*scale-pad;
                float rim=Max(side,dy);
                best=margin>.08f?Join(best,rim):Min(best,rim);
                if(best<-.48f)break;
            }
            return best;
        }
    }
    public readonly List<Plant> plants=new(48);
    readonly List<Root> roots=new(22);
    readonly int cell;
    int seed;
    public Boughs(int n){
        cell=n;
        seed=n*1031+1781;
        if(Owns(Hut))HomePlace();
        if(Owns(Bath)){
            Place("Spring",BathOrigin,Yaw(Bath)+90,1,true);
            for(int i=0;i<6;i++){
                float x=(2*i-5)*2.62f;
                Place("Elder",On(BathOrigin,Bath,x,9+4*Dice()),Dice()*360,.69f+.41f*Dice(),true);
            }
        }
        if(Owns(Ford))Place("Shallow",Square(Ford,0),Yaw(Ford),1,true);
        if(Owns(Waves))Massif(Waves,"Wave",22.45f,14);
        if(Owns(Ore))Massif(Ore,"Fossil",17.25f,12);
        if(Owns(Glass))Lightwell();
        if(Owns(Length-1))Coast();
        Perches();
        Passages();
        Roadside(n);
        if(Abs(n*Step-Cave)<=Step)CrystalBank();
        Footings();
        Post();
    }
    bool Owns(float u)=>u>=cell*Step&&u<(cell+1)*Step;
    float Dice()=>Random01(++seed,127463);
    // The bottom of the layer is three kilometres below origin. Sampling
    // the full absolute float height while the motor takes sub-millimetre
    // steps could create isolated walkable dots. Interpolate corner deltas
    // relative to the first sample, then subtract the stem datum first.
    // Adjacent normal samples often straddle a tile boundary. Retain a
    // small ring per plot instead of recalculating the same floor repeatedly.
    struct Patch {
        public bool ready;
        public int x,z;
        public float y,dx,dz,xz;
    }
    readonly Patch[] floor=new Patch[16];
    float Relief(float x,float z,out float y){
        float a=x*8,b=z*8;
        int i=FloorToInt(a),j=FloorToInt(b);
        ref var tile=ref floor[(i&3)|((j&3)<<2)];
        if(!tile.ready||tile.x!=i||tile.z!=j){
            float q=i*.125f,t=j*.125f,s=cell*Step+Step*.5f;
            tile.x=i;tile.z=j;
            tile.y=FloorAt(q,t,s);
            tile.dx=FloorAt(q+.125f,t,s)-tile.y;
            tile.dz=FloorAt(q,t+.125f,s)-tile.y;
            tile.xz=FloorAt(q+.125f,t+.125f,s)-tile.y-tile.dx-tile.dz;
            tile.ready=true;
        }
        y=tile.y;
        return (a-i)*tile.dx+(b-j)*tile.dz+(a-i)*(b-j)*tile.xz;
    }
    // Suppress sub-step hooks. A narrow resting point between bands can
    // have a slope opposite to the controller's +/-36 mm steering samples.
    // Blend only at actual contacts. Keep embedded trim outside this band.
    public float Space(float x,float z,float start){
        float d=Contact(x,z,Max(start,.19f));
        if(Abs(d)<.09f&&start>-.11f){
            const float h=.054f;
            float plane=.25f*(Contact(x+h,z,.19f)+Contact(x-h,z,.19f)
                             +Contact(x,z+h,.19f)+Contact(x,z-h,.19f));
            d+=Clamp(.76f*(plane-d)-.005f,-.027f,.015f)*Clamp01((.09f-Abs(d))/.045f);
        }
        return Min(d,start);
    }
    float Contact(float x,float z,float start){
        if(post.size>0){
            Vector3 p=post.p;
            float d=(x-p.x)*(x-p.x)+(z-p.z)*(z-p.z);
            if(d<4)start=Min(start,Sqrt(d)-(post.name=="Pilgrim"?.337f:.303f));
        }
        float delta=float.PositiveInfinity,floorY=0;
        for(int i=roots.Count-1;i>=0;i--){
            var r=roots[i];
            if(!r.Near(x,z,1.62f))continue;
            if(float.IsPositiveInfinity(delta))delta=Relief(x,z,out floorY);
            start=Min(start,r.Gap(x,z,floorY,delta,.047f,1.72f,.26f,Clamp(start,.09f,1.34f)));
            if(start<-.48f)break;
        }
        return start;
    }
    public bool Hits(Vector3 v,float radius){
        float pad=radius+.03f;
        if(post.size>0){
            var diff=v-post.p;
            float r=pad+.16f;
            if(diff.y> -r&&diff.y<pad+(post.name=="Pilgrim"?1.02f:.36f)&&
                    diff.x*diff.x+diff.z*diff.z<r*r)return true;
        }
        for(int i=roots.Count-1;i>=0;i--){
            var r=roots[i];
            if(r.Near(v.x,v.z,pad)&&r.Gap(v.x,v.z,v.y,0,-pad,pad,pad,.006f)<=0)return true;
        }
        return false;
    }
    static Vector3 On(Vector3 p,float s,float x,float z){
        Vector3 v=Local(p,s,x,z);
        float q=At(v.x,v.z,s);
        var f=Cross(q);float u=Sqrt(v.x*v.x+v.z*v.z)-f.r;
        v.y=Rise(q,u,f);return v;
    }
    void Place(string id,Vector3 p,float yaw,float scale,bool special=false){
        Plant item=new(id,p,yaw,scale,special);
        plants.Add(item);
        Register(item);
    }
    void Register(in Plant item){
        if(Profile.Find(item.name,out var shape))roots.Add(new Root(item,cell,shape));
    }
    internal static float FloorAt(float x,float z,float s){
        float t=At(x,z,s);var strip=Cross(t);
        return Rise(t,Sqrt(x*x+z*z)-strip.r,strip);
    }
    internal static Matrix4x4 Grounded(in Plant p,int page,Matrix4x4 m){
        // Uncouple crown height from its footprint. Preserve the surveyed
        // trunk and allow side growth in either direction. The made objects,
        // spring, aperture, waterline and fossil whorls keep their handedness.
        if(p.name is "Elder" or "Vault" or "Spiral" or "Crystal" or "Crooked" or
           "Chute" or "Lichen" or "Slate" or "Fern" or "Coil" or "Spore" or "Glow"){
            int key=RoundToInt(p.p.x*113)+RoundToInt(p.p.z*109)*8191;
            if(Random01(key,313)<.5f){m.m00=-m.m00;m.m20=-m.m20;}
            float bias=Random01(key,849);
            m.m11*=p.name switch{
                "Vault"=>1+.11f*bias,
                "Chute" or "Elder"=>.92f+.17f*bias,
                "Crystal" or "Crooked" or "Spiral"=>.83f+.31f*bias,
                _=>.88f+.225f*bias
            };
            // Keep a buried foot while letting the broken tips lean and
            // intersect. Avoid a repeated straight line on the skyline.
            float pitch=p.name switch{
                "Crooked"=>.174f,"Chute"=>.092f,"Spiral"=>.083f,"Crystal"=>.118f,_=>0f
            };
            if(pitch>0){
                float a=(2*Random01(key,321)-1)*pitch;
                float b=(2*Random01(key,374)-1)*pitch*.68f;
                m.m01=m.m00*a+m.m02*b;
                m.m21=m.m20*a+m.m22*b;
            }
        }
        if(p.anchor)return m;
        float radius=p.name switch {
            "Crooked" or "Spiral" or "Chute"=>1.76f,
            "Elder"=>1.61f,"Slate" or "Lichen" or "Crystal"=>1.27f,
            "Tide"=>2.21f,"Spore"=>.74f,
            "Fern" or "Glow" or "Fortitude" or "Coil"=>.27f,
            _=>0f
        };
        if(radius>0){
            float r=radius*p.size;
            float x=p.p.x,z=p.p.z,s=page*Step+Step*.5f;
            float low=Min(Min(FloorAt(x-r,z,s),FloorAt(x+r,z,s)),Min(FloorAt(x,z-r,s),FloorAt(x,z+r,s)));
            float margin=(radius>1?.38f:.047f)*p.size;
            m.m13-=Clamp(p.p.y-low-margin,0,(radius>1?.53f:.11f)*p.size);
        }
        return m;
    }
    // Maintain the same secondary order as Dress without changing primary
    // indices used by the bank layout. Solid offshoots also stop the motor.
    internal readonly List<Plant> satellites=new(5);
    void Footings(){
        int start=cell*Step;
        var items=plants;
        int band=Zone(start+16);
        for(int j=0;j<items.Count;j++){
            var k=items[j];
            if(k.name is not ("Crooked" or "Spiral" or "Chute" or "Slate" or "Fossil" or "Wave"))continue;
            if(!k.anchor&&Random01(j+start,4271)>.37f)continue;
            float s=At(k.p.x,k.p.z,start+16);
            var r=Cross(s);
            float u=Sqrt(k.p.x*k.p.x+k.p.z*k.p.z)-r.r;
            bool ice=band==6||band>=9;
            int count=k.anchor?3:1;
            for(int i=0;i<count;i++){
                int key=start+j*97+i*13;
                float phase=Random01(key,881)*1.66f-.83f;
                float radius=k.name switch {
                    "Wave"=>4.84f,"Fossil"=>4.32f,"Chute"=>3.3f,
                    "Slate"=>1.46f,_=>2.37f
                };
                float front=radius*k.size*(.90f+.12f*Random01(key,2193));
                float drift=(phase+(i-1)*.7f)*front;
                Vector3 p=k.p-Out(s)*(Sign(u)*front)+Along(s)*drift;
                float t=At(p.x,p.z,s);
                Strip t0=Cross(t);
                float width=Sqrt(p.x*p.x+p.z*p.z)-t0.r;
                if(Abs(width)<2.12f||width>t0.h-.6f||width<.6f-t0.l)continue;
                string id=ice?(i==1?"Slate":"Crystal"):
                    band==5?(j%3==0?"Crystal":"Glow"):
                    k.name=="Fossil"||k.name=="Wave"?(i==0?"Lichen":"Fern"):"Fern";
                float dim=(id=="Crystal"?.158f:id=="Slate"||id=="Lichen"?.26f:.51f)
                         *(.82f+.52f*Random01(key,653))*Min(1.22f,k.size);
                p.y=Rise(t,width,t0)-(id=="Fern"||id=="Glow"?.028f:.29f)*dim;
                var member=new Plant(id,p,k.yaw+Random01(key,1375)*126-63,dim);
                satellites.Add(member);Register(member);
            }
        }
    }
    void Massif(int s,string key,float stride,float offset){
        for(int i=-1;i<=1;i++){
            float t=s+stride*i;
            Place(key,Surface(t,offset+3.2f*Abs(i))-Vector3.up*.21f,Yaw(t)+90+12*i,i==0?1: .86f,true);
        }
    }
    void Lightwell(){
        // Two banks facing away from the opening. A walkable strip of light
        // is left between their footings and the canopy above the walker.
        for(int k=-2;k<=2;k++){
            float t=Glass+k*12.3f;
            Place("Crooked",Surface(t,11.8f)-Vector3.up*.63f,Yaw(t)+88+12*k,1.65f-.16f*Abs(k),true);
            float shape=Dice();
            // A single opening with flanking fractured ribs, not a row
            // of identical stone windows. Keep the ridge of the route clear.
            float reach=Min(Cross(t).l-1.4f,12.5f);
            if(k==1)Place("Chute",Surface(t,-reach)-Vector3.up*.25f,Yaw(t)-74,1.39f,true);
            else if(k!=-1&&reach>6f)
                Place(k==0?"Slate":"Crooked",Surface(t,-reach)-Vector3.up*.91f,Yaw(t)-46+21*k,.62f+.39f*shape,true);
        }
    }
    public Plant post;
    void Post(){
        int start=cell*Step, stop=Closest(start+Step*.5f);
        float s=Book[stop].s+9;
        bool mast=Owns(s);
        int j=ShelfAt(start+16);
        if(!mast&&j>=0&&Owns(Abs(Shelves[j])-3)){
            mast=true;s=Abs(Shelves[j])-3;
        }
        if(!mast){
            if(cell%2==0)return;
            s=start+9+14*Random01(cell,47);
            if(Abs(s-Book[stop].s)<19||j>=0&&Abs(s-Abs(Shelves[j]))<19)return;
        }
        if(s<19||Abs(s-Ford)<15||s>=Length-4||s<Hut+8&&s>Hut-7)return;
        float side=j>=0?Sign(Shelves[j]):(Random01(cell,512)>.5f?-1:1);
        if(stop==Home||stop==7||stop==11||stop==23)side=-1;
        float k=mast?.813f:.97f;
        for(int m=0;m<6;m++){
            float t=s+(m/2)*1.55f;
            float u=side*(m%2==0?1:-1)*(1.55f+Random01(m+cell,123)*.31f);
            var p=Surface(t,u);
            if(Space(p.x,p.z,1)<.286f)continue;
            var a=Surface(t+3.3f)-Surface(t-1.1f);
            post=new Plant(mast?"Pilgrim":"Cairn",p,Atan2(a.x,a.z)*Rad2Deg,k);
            return;
        }
    }
    void Perches(){
        int j=ShelfAt(cell*Step+16);
        if(j<0)return;
        int at=Shelves[j],s=Abs(at);
        if(!Owns(s))return;
        float arm=Sign(at);
        float u=arm>0?Cross(s).h:Cross(s).l;
        float yaw=Yaw(s)+arm*90;
        // Keep a clear centre and a view out over the opening, with a
        // different upstream and downstream silhouette at every halt.
        void PlantAt(string genus,float along,float across,float scale,float spin,float bury=.22f){
            float t=s+along;
            float drift=Min(minWidth(t)-1.2f,across);
            if(drift<3.25f)return;
            Place(genus,Surface(t,arm*drift)-Vector3.up*bury*scale,yaw+spin,scale,true);
        }
        float minWidth(float t)=>arm>0?Cross(t).h:Cross(t).l;
        bool cold=s>13700||s==7032;
        (string a,string b)=j switch {
            0=>("Chute","Slate"),
            1 or 3=>("Elder","Fossil"),
            2=>("Coil","Lichen"),
            4 or 6=>("Wave","Elder"),
            5=>("Spore","Coil"),
            7 or 8=>("Fossil","Crystal"),
            9=>("Spiral","Slate"),
            10 or 11=>("Elder","Coil"),
            12=>("Crooked","Elder"),
            13 or 15=>("Elder","Crooked"),
            14 or 16=>("Crooked","Crooked"),
            17=>("Chute","Fossil"),
            18 or 21=>("Slate","Crystal"),
            19=>("Fossil","Slate"),
            20=>("Chute","Crooked"),
            _=>("Crystal","Tide")
        };
        float twist=Random01(s,912)*17;
        PlantAt(a,a=="Wave"?-13.7f:a=="Fossil"?-9.75f:-7.64f,u*.711f,a=="Wave"?.74f:.81f+Random01(s,882)*.273f,7+twist,.44f);
        PlantAt(b,b=="Fossil"?10.3f:8.38f,u*.74f,.77f+Random01(s,893)*.24f,-24+twist,.29f);
        for(int m=0;m<7;m++){
            float sign=m%2==0?-1:1;
            float distance=4.2f+Random01(s,m+90)*2.25f;
            float extent=.38f+Random01(s,m+11)*.48f;
            bool crag=cold||s<350||s>10700||s>5500&&s<6520;
            string kind=crag?(m%3==0?"Crystal":"Slate"):(m%3==0?"Lichen":m%2==0?"Glow":"Fern");
            float edge=m<=2?.825f:.529f;
            PlantAt(kind,distance*sign,u*edge,extent,-43+Random01(s,m+3)*156,crag?.46f:.063f);
        }
    }
    void Passages(){
        if(Owns(376)){
            var turn=Yaw(376);
            // Broken masonry of the fault opens into a fern-lined balcony.
            for(int i=-1;i<=1;i+=2){
                int s=376+8*i;float u=Max(3,Cross(s).l*.78f);
                Place("Slate",Surface(s,-u)-Vector3.up*1.07f,turn+61*i,1.35f,true);
                Place("Lichen",Surface(s-i,-u+.65f)-Vector3.up*.45f,turn-55*i,.89f);
                Place("Fern",Surface(s-2*i,1-u),turn-120*i,.83f);
                Place("Glow",Surface(s-3*i,.85f-u),turn+36*i,.73f);
            }
        }
        if(Owns(Hut)){
            // The approach is framed by one old root. It leaves both the
            // through-trail and the straight line to the stair unobstructed.
            Vector3 P(float x,float z)=>On(Door,Hut,x,z);
            float a=Yaw(Hut)+90;
            Place("Vault",P(0,-9.01f)-Vector3.up*.12f,a,1.11f,true);
            for(int j=0;j<2;j++){
                int i=2*j-1;
                Place("Lichen",P(i*3.68f,-10.15f)-Vector3.up*.39f,a-83*i,.82f,true);
                Place("Fern",P(i*2.49f,-11.12f),a+91*i,.78f);
                Place("Fern",P(i*2.37f,-10.23f),a+47*i,.89f);
                Place("Glow",P(i*2.89f,-11.68f),a+67*i,.75f);
            }
        }
        if(Owns(7280)){
            // Flowers spill through the old trunks to the rim.
            Place("Vault",Surface(7280,-8.9f)-Vector3.up*.21f,Yaw(7280)-94,1.46f,true);
            Place("Elder",Surface(7296,7)-Vector3.up*.23f,Yaw(7296)+43,1.19f,true);
        }
        if(Owns(10048)){
            // A short, asymmetric canopy bridges the upright stone forest.
            for(int j=-1;j<=1;j++){
                float s=10048+10+j*11;
                Place("Vault",Surface(s)-Vector3.up*.21f,Yaw(s)+6*j,j==0?1.11f:1.52f,true);
            }
        }
    }
    void Coast(){
        // Two interrupted groups of ossified archways. A line of sight from
        // the lip at 12000 m to the falls stays open between the groups.
        void Rib(float ds,float off,float size,float turn){
            float s=Length-ds;
            var f=Cross(s);
            var p=Out(s)*(f.r-f.l-off)-Vector3.up*3024;
            Place("Support",p,Yaw(s)+turn,size,true);
        }
        Rib(245,29,1.14f,-84);
        Rib(214,39,.74f,-117);
        Rib(121,23,.79f,-73);
        Rib(92,42,.92f,-111);
        Rib(73,26,.56f,-91);
        for(int i=0;i<4;i++){
            float s=Length-17*i-4;
            Place("Tide",Surface(s,12.5f)-Vector3.up*.3f,Yaw(s)+82+Dice()*15,1+Dice()*.27f,true);
        }
    }
    void HomePlace(){
        Vector3 d=Door;float rot=Yaw(Hut)+90;
        Place("Hideout",d,rot,1,true);
        Vector3 FieldPoint(float x,float z)=>On(d,Hut,x,z);
        // Arching roots frame both the entrance and the secluded upper grove.
        Place("Vault",FieldPoint(-.35f,19.5f),rot+1.3f,1.57f,true);
        Place("Resting",FieldPoint(.2f,23.4f),rot-14,.88f,true);
        Place("Elder",FieldPoint(-9.25f,4.34f),rot+11,1.14f,true);
        Place("Elder",FieldPoint(14.5f,1.8f),rot-17,.94f,true);
        Place("Elder",FieldPoint(-10.8f,-8.1f),rot-23,.92f,true);
        Place("Elder",FieldPoint(11.2f,-7.6f),rot+66,.88f,true);
        for(int j=-2;j<=2;j++)
            Place("Elder",FieldPoint(7.14f*j,32+Dice()*3),Dice()*360,1.16f+Dice()*.62f,true);
        for(int j=0;j<19;j++){
            int row=j%4;
            float x=(3.7f+row*2.07f+.82f*Dice())*(j%8<4?-1:1);
            float z=23+(j/4-2)*2.69f+Dice();
            var p=FieldPoint(x,z);
            Place("Marker",p,rot+Dice()*52-26,.61f+Dice()*.64f,true);
            for(int i=0;i<3;i++)
                Place("Fortitude",FieldPoint(x-.4f+Dice()*.82f,z-.39f-.33f*Dice()),360*Dice(),.81f+Dice()*.6f);
        }
        for(int i=0;i<32;i++){
            float x=(i%2==0?1:-1)*(2.75f+Dice()*6.5f);
            float z=-2.9f-Dice()*8.53f;
            float scale=.47f+Dice()*.62f;
            string id=i%9==0?"Lichen":i%7==0?"Coil":i%4==0?"Glow":"Fern";
            if(id=="Lichen"&&Abs(x)<4.12f)x+=Sign(x)*2.32f;
            Place(id,FieldPoint(x,z),rot+Dice()*90-45,scale);
        }
    }
    // Low crystal fans and a few larger shoulders from the cavern floor.
    // Register these with movement and shading in a single pass.
    void CrystalBank(){
        void Add(float ds,float u,float k,float yaw){
            float s=Cave+ds;
            if(!Owns(s))return;
            Place("Crystal",Surface(s,u)-Vector3.up*(k*.194f),Yaw(s)+yaw,k,false);
        }
        Add(-18.31f,4.92f,.47f,142);
        Add(-17.17f,4.56f,.177f,-75);
        Add(-8.11f,-4.69f,.321f,57);
        Add(-6.87f,-4.24f,.189f,10);
        Add(1.58f,-3.7f,.372f,103);
        Add(2.06f,-3.07f,.136f,156);
        Add(2.74f,-4.34f,.217f,-161);
        Add(3.63f,3.94f,.238f,-23);
        Add(4.16f,3.45f,.129f,41);
        Add(5.12f,4.27f,.163f,179);
        Add(8.98f,-5.31f,.294f,-111);
        Add(10.72f,-5.94f,.55f,-93);
        Add(11.39f,-4.72f,.135f,-50);
        Add(17.57f,3.77f,.182f,-141);
        Add(18.83f,4.58f,.29f,39);
        Add(25.99f,-6.87f,.316f,89);
    }


    void Roadside(int n){
        int band=Zone(n*Step+16);
        // Shift the rhythm of each stretch. Rows of consecutive identical
        // crowns lose the scale of the fault when seen from the next turn.
        int amount=band switch{1=>10,2=>26,3=>19,5=>26,6=>15,7=>13,8=>14,_=>11};
        for(int i=0;i<amount;i++){
            float s=(n+Dice())*Step;
            if(s<22||Abs(s-Hut)<39||Abs(s-Bath)<14||Abs(s-Ford)<13||Abs(s-Glass)<27)continue;
            var a=Cross(s);
            bool right=Dice()<.63f;
            if(!right&&(Abs(s-18248)<12||s>Length-31||Abs(s-376)<12||Abs(s-Eggs)<10||Abs(s-Spikes)<15||Abs(s-Plates)<29))continue;
            if(right&&(Abs(s-Acid)<19||Abs(s-Jets)<16||Abs(s-Waves)<32||Abs(s-Ore)<25||s>Length-62))continue;
            float side=right?1:-1;
            float limit=right?a.h:a.l;
            float power=Dice(),r=Dice(),u=limit*Lerp(.31f,.99f,power);
            float flat=Yaw(s)+90*side;
            float turn=flat-25+50*Dice();
            if(u<1.66f)continue;
            if(a.pocket*side>.36f)continue;
            float dim=.44f+Dice()*.72f;
            string id;
            switch(band){
                case 1:id=r<.61f?"Slate":r<.85f?"Chute":"Coil";break;
                case 2:case 3:
                    id=r<.06f&&right?"Elder":r<.11f?"Spore":r<.22f?"Coil":r<.35f?"Lichen":r<.42f?"Glow":r<.53f?"Fortitude":"Fern";break;
                case 5:id=r<.65f?"Crystal":r<.91f?"Slate":"Glow";break;
                case 6:id=r<.39f?"Spiral":r<.63f?"Crystal":"Slate";break;
                case 7:
                    if(limit>22&&power<.68f)continue;
                    id=r<.19f?"Lichen":r<.28f&&right?"Elder":r<.49f?"Coil":"Fortitude";break;
                case 8:id=r<.56f?"Crooked":r<.78f?"Slate":r<.84f?"Elder":"Fern";break;
                case 9:
                    if(Abs(s-16896)<37||Abs(s-13824)<35){
                        if(u>5.5f||r<.21f)continue;
                        id=s>16000?"Crystal":"Slate";
                        dim*=.58f;
                        break;
                    }
                    id=r<.33f?"Chute":r<.53f?"Crystal":r<.77f?"Slate":"Crooked";break;
                default:id=r<.23f?"Tide":r<.64f?"Slate":"Crystal";break;
            }
            float gap=id switch{"Elder"=>4.62f,"Crooked"=>4.5f,"Spiral"=>3.1f,"Crystal"=>2.24f,
                "Chute"=>4.8f,"Tide"=>7.4f,"Lichen" or "Slate"=>2.6f,"Spore"=>1.32f,_=>.56f};
            if(id=="Crooked"||id=="Spiral")dim*=1.25f;
            if(id=="Crystal")dim*=band==5?1.18f:.72f;
            if(u<gap*dim+1.76f)continue;
            Vector3 at=Surface(s,side*u);float bury=gap>1.4f?.22f*dim:.028f;
            Place(id,at-Vector3.up*bury,turn,dim);
        }
        if(Abs(n*Step-Hut)>48&&Abs(n*Step-Bath)>31&&(band==2||band==7||band==8)&&Dice()<.24f){
            float k=n*Step+11;
            if(ShelfAt(k)<0&&Abs(k-Ford)>32&&Cross(k).l>7&&Cross(k).h>7)
                Place("Vault",Surface(k)-Vector3.up*.29f,Yaw(k),.94f+Dice()*.41f);
        }
    }
}
