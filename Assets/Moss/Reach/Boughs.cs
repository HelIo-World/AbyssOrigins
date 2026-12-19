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
    readonly int cell,pattern;
    int seed;
    public Boughs(int n){
        cell=n;
        pattern=ArtCell(n);
        seed=pattern*1031+1781;
        if(Owns(Hut))HomePlace();
        if(Owns(Bath)){
            Place("Spring",BathOrigin,Yaw(Bath)+90,1,true);
            // Two families of roots cling to opposite banks of the seep.
            // Leave the break in the canopy above the steaming water.
            void Soak(string id,float x,float z,float size,float sink){
                Place(id,On(BathOrigin,Bath,x,z)-Vector3.up*(sink*size),360*Dice(),size);
            }
            Soak("Elder",-12.3f,3.3f,.77f,.29f);
            Soak("Elder",-9.7f,7.8f,1.28f,.35f);
            Soak("Elder",-6.32f,8.91f,.46f,.25f);
            Soak("Elder",-4.88f,13.71f,1.03f,.34f);
            Soak("Elder",7.03f,10.82f,1.36f,.37f);
            Soak("Elder",11.93f,7.92f,.69f,.32f);
            Soak("Lichen",8.31f,6.76f,1.33f,.45f);
            Soak("Lichen",6.78f,5.22f,.61f,.43f);
            Soak("Fern",5.24f,5.46f,.76f,.056f);
            Soak("Coil",5.65f,4.97f,.5f,.041f);
            Soak("Fern",-7.1f,5.83f,.71f,.066f);
        }
        if(Owns(Ford))Place("Shallow",Square(Ford,0),Yaw(Ford),1,true);
        if(Owns(Waves))Massif(Waves,"Wave",22.45f,14);
        if(Owns(Ore))Massif(Ore,"Fossil",17.25f,12);
        if(Owns(Glass))Lightwell();
        if(Owns(Field))SpringHead();
        Seams();
        if(Owns(Length-1))Coast();
        Perches();
        Passages();
        Roadside(n);
        if(Abs(n*Step-Cave)<=Step)CrystalBank();
        Footings();
        Post();
        Colonies();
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
    // Resolve the final seat before creating either the render instance
    // or its collision root. A cluster may reach over the next plot.
    static string Native(string id,float s){
        if(MineralOnly(s))return id switch{
            "Lichen"=>"Slate","Crystal" or "Slate"=>id,_=>null
        };
        if(id=="Glow")return Understory(s);
        if(id=="Spore"&&!Mycelium(s,3))return Understory(s);
        return id;
    }
    void Place(string id,Vector3 p,float yaw,float scale,bool special=false){
        id=Native(id,At(p.x,p.z,cell*Step+Step*.5f));
        if(id==null)return;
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
           "Chute" or "Lichen" or "Slate" or "Fern" or "Coil" or "Spore" or "Glow" or "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar"){
            int key=RoundToInt(p.p.x*113)+RoundToInt(p.p.z*109)*8191;
            if(Random01(key,313)<.5f){m.m00=-m.m00;m.m20=-m.m20;}
            float bias=Random01(key,849);
            m.m11*=p.name switch{
                "Vault"=>1+.11f*bias,
                "Chute"=>.77f+.41f*bias,
                "Elder"=>p.anchor?.94f+.18f*bias:.72f+.44f*bias,
                "Crystal" or "Crooked" or "Spiral"=>.67f+.58f*bias,
                _=>.88f+.225f*bias
            };
            // Keep a buried foot while letting the broken tips lean and
            // intersect. Avoid a repeated straight line on the skyline.
            float pitch=p.name switch{
                "Crooked"=>.29f,"Chute"=>.181f,"Spiral"=>.18f,"Crystal"=>.235f,
                "Elder" when !p.anchor=>.136f,"Fern" or "Coil"=>.33f,_=>0f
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
            "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar" or "Fern" or "Glow" or "Fortitude" or "Coil"=>.27f,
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
    public IReadOnlyList<Plant> Details=>satellites;
    void Footings(){
        int start=cell*Step;
        var items=plants;
        int band=Zone(start+16);
        for(int j=0;j<items.Count;j++){
            var k=items[j];
            if(k.name is not ("Crooked" or "Spiral" or "Chute" or "Slate" or "Fossil" or "Wave"))continue;
            if(!k.anchor&&Random01(j+pattern*Step,4271)>.37f)continue;
            float s=At(k.p.x,k.p.z,start+16);
            var r=Cross(s);
            float u=Sqrt(k.p.x*k.p.x+k.p.z*k.p.z)-r.r;
            bool ice=band==6||band>=9;
            int count=k.anchor?3:1;
            for(int i=0;i<count;i++){
                int key=pattern*Step+j*97+i*13;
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
                    MineralOnly(t)?(j%3==0?"Crystal":"Slate"):
                    k.name=="Fossil"||k.name=="Wave"?(i==0?"Lichen":"Fern"):"Fern";
                float dim=(id=="Crystal"?.158f:id=="Slate"||id=="Lichen"?.26f:.51f)
                         *(.82f+.52f*Random01(key,653))*Min(1.22f,k.size);
                p.y=Rise(t,width,t0)-(id=="Fern"?.028f:.29f)*dim;
                var member=new Plant(id,p,k.yaw+Random01(key,1375)*126-63,dim);
                satellites.Add(member);Register(member);
            }
        }
    }
    // These ribs extend *across* the falling ground, including the first
    // few metres in front of the survey view. Their exposed roots split and
    // disappear, rather than making another avenue along the inside rim.
    void Seams(){
        void Toe(int at,string kind,float delta,float across,float size,float turn,float sink){
            float s=at+delta;
            if(!Owns(s))return;
            var a=Cross(s);
            float u=Clamp(across-a.trail*.72f,.7f-a.l,a.h-.7f);
            if(!Seed(kind,s,u,size,Yaw(s)+turn,sink,true))
                Seed(kind,s,Clamp(u+Sign(u)*.74f,.58f-a.l,a.h-.58f),size*.78f,Yaw(s)+turn+21,sink,true);
        }
        if(Abs(cell*Step+16-Blue)<57){
            Toe(Blue,"Spiral",-23.6f,8.8f,1.09f,129,.58f);
            Toe(Blue,"Spiral",-19.7f,5.82f,.42f,114,.61f);
            Toe(Blue,"Slate",-15.44f,3.52f,.92f,-123,.77f);
            Toe(Blue,"Crystal",-13.6f,1.83f,.25f,72,.47f);
            Toe(Blue,"Crystal",-12.7f,-2.3f,.53f,-49,.41f);
            Toe(Blue,"Spiral",-9.3f,-7.68f,1.34f,-34,.71f);
            Toe(Blue,"Crystal",-8.63f,-4.06f,.86f,-62,.35f);
            Toe(Blue,"Spiral",4.81f,6.55f,1.73f,-83,.96f);
            Toe(Blue,"Spiral",7.76f,9.73f,.91f,-129,.71f);
            Toe(Blue,"Crystal",6,3.85f,1.09f,107,.45f);
            Toe(Blue,"Slate",9.12f,2.94f,.43f,152,.62f);
            Toe(Blue,"Crystal",13.2f,-2.86f,.72f,-46,.58f);
            Toe(Blue,"Spiral",15.26f,-4.48f,.75f,160,.85f);
            Toe(Blue,"Crystal",17.9f,-5.84f,.75f,-81,.58f);
        }
        if(Abs(cell*Step+16-Bones)<58){
            Toe(Bones,"Crooked",-20,-10.3f,1.33f,111,.63f);
            Toe(Bones,"Crooked",-15.6f,-8.73f,.63f,136,.75f);
            Toe(Bones,"Slate",-13,-4.6f,1.11f,52,.87f);
            Toe(Bones,"Lichen",-9.83f,-2.32f,.47f,-61,.48f);
            Toe(Bones,"Crooked",.9f,6.6f,1.52f,24,.78f);
            Toe(Bones,"Lichen",1.97f,2.71f,.89f,34,.44f);
            Toe(Bones,"Crooked",5.4f,11.82f,.86f,61,.57f);
            Toe(Bones,"Crooked",10.6f,-6.93f,.93f,-132,.57f);
            Toe(Bones,"Crooked",14.2f,-10.77f,1.62f,-116,.64f);
            Toe(Bones,"Slate",8.6f,-3.6f,.66f,-64,.46f);
            Toe(Bones,"Lichen",9.6f,-1.92f,.43f,-24,.46f);
            Toe(Bones,"Crooked",18.84f,-18.68f,.71f,-72,.43f);
            Toe(Bones,"Elder",21.64f,3.88f,.88f,-88,.63f);
        }
        // The exposed tips of two buried ice beds reappear beyond a wind
        // hollow. Keep the outlook itself low and the spray clear.
        if(cell*Step>Length-512){
            Toe(SeaLip-170,"Slate",-2.4f,6.37f,.91f,-34,.62f);
            Toe(SeaLip-170,"Crystal",1.27f,3.23f,.79f,19,.47f);
            Toe(SeaLip-170,"Slate",2.38f,1.87f,.42f,-37,.51f);
            Toe(SeaLip-170,"Crystal",4.43f,-3.62f,.41f,31,.62f);
            Toe(SeaLip-170,"Crystal",6.18f,-6.18f,1.14f,28,.61f);
            Toe(SeaLip-170,"Chute",12.61f,-8.71f,.63f,51,.88f);
            Toe(SeaLip,"Slate",-10.3f,-6.88f,.62f,-32,.41f);
            Toe(SeaLip,"Crystal",-8.71f,-4.8f,.79f,43,.59f);
            Toe(SeaLip,"Slate",-6.58f,-3.44f,.29f,108,.54f);
            Toe(SeaLip,"Crystal",7.72f,2.29f,.35f,19,.55f);
            Toe(SeaLip,"Slate",8.31f,4.99f,.84f,101,.54f);
            Toe(SeaLip,"Crystal",11.33f,6.21f,.79f,15,.49f);
            Toe(Length,"Slate",-23.24f,-5.61f,.74f,119,.52f);
            Toe(Length,"Crystal",-22.51f,-4.17f,.36f,-16,.55f);
            Toe(Length,"Slate",-11.18f,-6.41f,.33f,97,.35f);
        }
        if(Abs(cell*Step+16-Curtain)<51||Abs(cell*Step+16-FrostRib)<51||Abs(cell*Step+16-Jets)<51){
            bool north=cell*Step>(Jets+FrostRib)/2;
            int at=north?FrostRib:cell*Step>(Curtain+Jets)/2?Jets:Curtain;
            bool steam=at==Jets;
            float sign=steam?-1:1;
            Toe(at,"Slate",-16.38f,3.73f*sign,1.04f,106,.62f);
            Toe(at,north?"Crystal":"Slate",-12.5f,2.47f*sign,.48f,93,.57f);
            Toe(at,"Chute",-8.38f,-6.62f,1.15f,-74,.51f);
            Toe(at,north?"Crystal":"Slate",-6.23f,-3.44f,.76f,-53,.53f);
            Toe(at,"Slate",-5.34f,-1.72f,.28f,-84,.36f);
            Toe(at,"Slate",6.48f,-4.86f*sign,1.08f,42,.75f);
            Toe(at,north?"Crystal":"Slate",9.12f,-2.68f*sign,.72f,19,.62f);
        }
    }
    void SpringHead(){
        // Old weathered stones gather on two different shelves. A low line
        // of white flowers slips through the opening and around the roots.
        void Bank(string kind,float x,float z,float scale,float turn,float deep){
            x+=BrookField.X;
            float s=At(x,z,Field),u=Sqrt(x*x+z*z)-Cross(s).r;
            Seed(kind,s,u,scale,turn,deep);
        }
        Bank("Lichen",-23.82f,-.65f,1.07f,76,.35f);
        Bank("Lichen",-25.42f,-1.27f,.48f,-21,.34f);
        Bank("Coil",-24.1f,-1.92f,.39f,12,.05f);
        Bank("Fern",-25.58f,-2.2f,.51f,213,.07f);
        Bank("Fern",-26.12f,-1.93f,.33f,18,.09f);
        Bank("Lichen",-18.96f,-8.54f,.62f,-131,.52f);
        Bank("Lichen",-17.33f,-8.38f,.28f,133,.29f);
        Bank("Fern",-18.6f,-7.24f,.47f,-117,.067f);
        Bank("Fern",-18.31f,-7.38f,.26f,146,.04f);
        Bank("Elder",-23.8f,-13.7f,.8f,70,.49f);
        Bank("Lichen",-22.2f,-11.2f,1.32f,124,.62f);
        Bank("Lichen",-14.42f,-2.68f,.54f,22,.51f);
        Bank("Fortitude",-14.67f,-3.57f,.95f,40,.095f);
        Bank("Coil",-13.68f,-3.36f,.31f,179,.03f);
        Bank("Lichen",-19.4f,6.2f,1.47f,18,.4f);

        // Weathered ledges breaking out of the broken rim, with scattered
        // greens between the toes. Leave the broad west saddle open.
        Bank("Slate",-26.7f,11.2f,1.094f,34,.984f);
        Bank("Lichen",-28.7f,10.39f,1.05f,111,.84f);
        Bank("Lichen",-29.58f,8.76f,.62f,-33,.59f);
        Bank("Fern",-29.84f,7.87f,.47f,125,.07f);
        Bank("Dewbell",-30.07f,8.29f,.44f,-17,.065f);
        Bank("Coil",-30.33f,9.69f,.42f,20,.06f);
        Bank("Lichen",-26.61f,17.63f,.91f,23,.76f);
        Bank("Slate",-28.42f,16.45f,.76f,72,1.04f);
        Bank("Fern",-28.72f,15.37f,.59f,57,.093f);
        Bank("Lichen",-27.36f,-14.63f,1.084f,-39,.92f);
        Bank("Slate",-28.52f,-15.98f,.74f,133,.97f);
        Bank("Lichen",-30.02f,-16.22f,.59f,101,.76f);
        Bank("Fern",-29.72f,-14.97f,.56f,100,.064f);
        Bank("Dewbell",-29.19f,-14.04f,.51f,166,.062f);
        Bank("Slate",-24.74f,-18.79f,.91f,197,.976f);
    }
    void Massif(int s,string key,float stride,float offset){
        bool amber=key=="Fossil";
        // A fallen flank, a main exposure and a receding fragment, all cut
        // through the same bed. Keep the hero face turned toward its lookout.
        void Face(float shift,float width,float size,float turn,float bury){
            float t=s+shift;
            float u=Min(width,Cross(t).h-1.32f);
            Seed(key,t,u,size,Yaw(t)+turn,bury,true);
        }
        Face(amber?-1.72f:1.7f,offset,1.03f,amber?83:94,.38f);
        Face(-stride*.83f,offset*.69f,amber?.62f:.55f,amber?117:64,.74f);
        Face(stride*1.11f,offset*1.29f,amber?.87f:.71f,amber?43:135,.91f);
        Seed(amber?"Slate":"Lichen",s+9.7f,4.6f,.88f,Yaw(s)+34,.28f);
        Seed(amber?"Crystal":"Fern",s+8.87f,3.41f,.57f,Yaw(s)+126,.22f);
    }
    void Lightwell(){
        // Leave a single window in a tilting, interrupted spine.
        void Rib(string name,float ds,float u,float scale,float yaw,float bury){
            float s=Glass+ds;
            var a=Cross(s);
            u=Clamp(u,1.26f-a.l,a.h-1.39f);
            Seed(name,s,u,scale,Yaw(s)+yaw,bury,true);
        }
        Rib("Crooked",-27,8.7f,.79f,12,.83f);
        Rib("Slate",-15.7f,7.12f,1.27f,-51,.51f);
        Rib("Crooked",-9.64f,14.7f,1.58f,118,.68f);
        Rib("Crooked",1.38f,10.2f,1.4f,78,.64f);
        Rib("Crooked",22.9f,8.96f,1.8f,89,.55f);
        Rib("Slate",16.4f,4.8f,.61f,137,.24f);
        Rib("Crooked",-22,-8.93f,.83f,-9,.61f);
        Rib("Slate",-14.1f,-6.4f,.55f,-18,.27f);
        Rib("Slate",3.4f,-13.1f,1.03f,-46,.76f);
        Rib("Chute",12.3f,-12.5f,1.39f,-74,.18f);
        Rib("Crooked",19.5f,-7.19f,.67f,-33,.75f);
    }

    public Plant post;
    void Post(){
        // Only the shelter approaches, difficult junctions and a handful of
        // surviving survey cairns get human marks. Their feet favour a rock,
        // not a repeating offset from the centre of the route.
        int start=cell*Step,stop=Closest(start+16),j=ShelfAt(start+16);
        bool near=Owns(Book[stop].s)&&stop is 1 or 7 or 8 or 10 or 14 or 16 or 23 or 25;
        bool fork=j>=0&&Owns(Abs(Shelves[j]))&&Random01(j,231)<.39f;
        if(!near&&!fork&&Random01(pattern,455)>.092f)return;
        float s=near?Book[stop].s+5+8*Random01(stop,42):fork?Abs(Shelves[j])-5:start+4+23*Random01(pattern,47);
        if(s<34||Abs(s-Ford)<15||s>=Length-17||Abs(s-Field)<60||Abs(s-Hut)<8)return;
        float side=fork?Sign(Shelves[j]):(Random01(pattern,512)>.54f?-1:1);
        if(stop==Home||stop==7||stop==11||stop==23)side=-1;
        float k=(near?.78f:.84f)*(.76f+.49f*Random01(pattern,187));
        for(int m=0;m<5;m++){
            float t=s+4*Random01(pattern,m+432)-2;
            float u=side*(1.73f+Random01(pattern,m+147)*3.18f);
            var a=Cross(t);
            if(u>a.h-.6f||u<.6f-a.l||Abs(a.pocket)>.1f)continue;
            var p=Surface(t,u);
            if(Space(p.x,p.z,1)<.41f)continue;
            var dir=Surface(t+3.3f)-Surface(t-1.1f);
            post=new Plant(near?"Pilgrim":"Cairn",p,Atan2(dir.x,dir.z)*Rad2Deg+(Random01(pattern,11)-.5f)*39,k);
            return;
        }
    }

    // Each family has a characteristic place and habit. Use separate
    // deterministic seeds so adjusting a bed never moves a route marker.
    void Colonies(){
        int start=cell*Step;
        void Cluster(float s,float u,float scale,int key,int count){
            string species=Understory(s);
            if(species==null||species=="Fortitude")return;
            for(int j=0;j<count;j++){
                float a=j*2.4f+Random01(key,52)*6.28f;
                float r=j==0?0:.48f+j*.143f;
                float at=s+r*Cos(a),side=u+.69f*r*Sin(a);
                var bank=Cross(at);
                if(Abs(side)<1.31f||side<.52f-bank.l||side>bank.h-.52f||Understory(at)!=species)continue;
                var p=Surface(at,side);
                if(Hits(p+Vector3.up*.19f,.17f))continue;
                float k=scale*(j==0?1:.46f+.39f*Random01(key,j+73));
                Place(species,p-Vector3.up*.016f*k,Random01(key,j+35)*360,k);
            }
        }
        if(Owns(Plates))Seed("Spore",Plates+5.41f,4.84f,.91f,72,.097f);
        if(Owns(Hanging))Seed("Spore",Hanging+2.31f,-5.81f,.78f,-36,.111f);
        void Stand(float at,float u,float size){
            if(Owns(at))Cluster(at,u,size,RoundToInt(at*29),5);
        }
        Stand(Bath+2.7f,3.26f,1.22f);
        Stand(Bath-3.4f,4.93f,.98f);
        Stand(Plates+1.74f,2.91f,.95f);
        Stand(Spikes+3.33f,-3.51f,1.08f);
        Stand(Waves+2.8f,-2.64f,1.29f);
        Stand(Glass+1.61f,2.93f,1.16f);
        Stand(Hanging-3.62f,3.78f,.84f);
        Stand(Bones-1.46f,-3.31f,1.22f);
        int key=cell*617+703;
        if(Random01(key,43)<.59f){
            float t=start+2+27*Random01(key,21);
            if(!Reserved(t)&&Abs(t-Acid)>32&&Abs(t-Hut)>63){
                float u=(Random01(key,57)>.5f?1:-1)*(2.37f+Random01(key,34)*2.06f);
                Cluster(t,u,.72f+.34f*Random01(key,6),key,3+(int)(Random01(key,16)*4));
            }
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
        bool cold=s>Curtain-68||j==9;
        (string a,string b)=j switch {
            0=>("Chute","Slate"),
            1 or 3=>("Elder","Fossil"),
            2=>("Coil","Lichen"),
            4 or 6=>("Wave","Elder"),
            5=>("Lichen","Coil"),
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
        // In most alcoves the outcrop is one broken flank. Some have a
        // smaller remnant on the opposite flank or nothing there at all.
        float lean=Random01(s,1277)<.53f?1:-1;
        float along=lean*(a=="Wave"?14.8f:a=="Fossil"?11.84f:7.17f+Random01(s,711)*4.8f);
        float twist=Random01(s,912)*118-59;
        float core=.47f+Random01(s,731)*.379f;
        PlantAt(a,along,u*core,a=="Wave"?.69f:.68f+Random01(s,882)*.42f,twist,.47f);
        float echo=Random01(s,831);
        if(echo>.22f){
            float where=echo<.69f?along+lean*3.93f:-lean*(b=="Fossil"?11.85f:7.65f);
            PlantAt(b,where,u*(.33f+Random01(s,833)*.49f),.36f+Random01(s,893)*.52f,-38+twist,.4f);
        }
        bool crag=cold||s<350||s>Bones-186||s>Cave-273&&s<ColdStart;
        int count=3+(int)(Random01(s,498)*8);
        for(int m=0;m<count;m++){
            float k=Random01(s,m+90),r=Random01(s,m+798);
            float side=r>.73f?-lean:lean;
            float distance=4.3f+Abs(along)*k*.68f;
            float extent=(.25f+Random01(s,m+11)*.49f)*(.69f+.48f*k);
            string kind=crag?(r<.25f?"Crystal":"Slate"):(r<.32f?"Lichen":r<.64f?"Glow":"Fern");
            float lip=side==lean?core:.49f;
            float edge=Clamp(lip+.39f*(Random01(s,m+17)-.5f)-.24f*(1-k),.16f,.91f);
            PlantAt(kind,distance*side,u*edge,extent,twist-78+Random01(s,m+3)*156,crag?.41f:.08f);
        }
    }
    void Passages(){
        if(Owns(376)){
            var turn=Yaw(376);
            // Broken masonry of the fault opens into a fern-lined balcony.
            Seed("Slate",365.3f,-4.67f,1.24f,turn+91,.68f,true);
            Seed("Lichen",367.87f,-3.91f,.83f,turn+54,.52f);
            Seed("Fern",369.26f,-2.52f,.73f,turn+135,.075f);
            Seed("Glow",370.31f,-2.17f,.62f,turn+38,.05f);
            Seed("Slate",383.64f,-3.67f,.67f,turn-12,.58f,true);
            Seed("Lichen",384.26f,-3.33f,.48f,turn+35,.48f);
            Seed("Coil",382.42f,-4.32f,.3f,turn-73,.05f);
        }
        if(Owns(Hut)){
            // The approach is framed by one old root. It leaves both the
            // through-trail and the straight line to the stair unobstructed.
            Vector3 P(float x,float z)=>On(Door,Hut,x,z);
            float a=Yaw(Hut)+90;
            Place("Vault",P(0,-9.01f)-Vector3.up*.12f,a,1.11f,true);
            Place("Lichen",P(-3.81f,-10.05f)-Vector3.up*.39f,a+72,.93f,true);
            Place("Fern",P(-2.59f,-11.22f),a-91,.78f);
            Place("Fern",P(-2.71f,-10.41f),a+47,.42f);
            Place("Glow",P(-2.09f,-11.83f),a-67,.61f);
            Place("Lichen",P(4.55f,-7.87f)-Vector3.up*.57f,a-113,.76f,true);
            Place("Fern",P(3.8f,-9.29f),a+103,.74f);
            Place("Glow",P(3.35f,-8.97f),a+59,.51f);
        }
        if(Owns(PetalGate)){
            // Flowers spill through the old trunks to the rim.
            Place("Vault",Surface(PetalGate,-8.9f)-Vector3.up*.21f,Yaw(PetalGate)-94,1.46f,true);
            Place("Elder",Surface(PetalGate+16,7)-Vector3.up*.23f,Yaw(PetalGate+16)+43,1.19f,true);
        }
        if(Owns(Hanging)){
            // A short, asymmetric canopy bridges the upright stone forest.
            Seed("Vault",Hanging+3,-.46f,1.34f,Yaw(Hanging+3)+14,.176f,true);
            Seed("Elder",Hanging+14,-6.83f,1.18f,Yaw(Hanging+14)-61,.29f,true);
            Seed("Lichen",Hanging+11,-3.96f,1.16f,Yaw(Hanging+11)+113,.29f);
            Seed("Vault",Hanging+30,2.06f,.97f,Yaw(Hanging+30)-37,.23f,true);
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
        Seed("Tide",Length-6,11.38f,1.12f,Yaw(Length-6)+71,.34f,true);
        Seed("Tide",Length-29,16.74f,.75f,Yaw(Length-29)+121,.47f,true);
        Seed("Tide",Length-41,9.1f,.64f,Yaw(Length-41)+35,.48f,true);
        Seed("Tide",Length-64,12.9f,1.19f,Yaw(Length-64)+88,.39f,true);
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
        // Quiet gap to the sky over the memorial. Stones are hand placed,
        // but they grew outwards from the roots over time in small families.
        void Grove(float x,float z,float size){
            Place("Elder",FieldPoint(x,z)-Vector3.up*(size*.23f),360*Dice(),size);
        }
        Grove(-15.71f,22.48f,.91f);
        Grove(-12.31f,27.13f,1.61f);
        Grove(-6.87f,28.6f,.71f);
        Grove(-5.03f,35.87f,1.32f);
        Grove(6.78f,34.32f,1.72f);
        Grove(11.81f,30.48f,1.03f);
        Grove(14.3f,26.92f,.62f);
        void Stones(float x,float z,float axis,int count){
            float dx=Cos(axis),dz=Sin(axis);
            for(int j=0;j<count;j++){
                float off=(j-(count-1)*.5f)*1.77f+.35f*(Dice()-.5f);
                float bank=.91f*(Dice()-.5f);
                float a=x+off*dx-bank*dz,b=z+off*dz+bank*dx;
                Place("Marker",FieldPoint(a,b),rot+Dice()*43-21+axis*9,.59f+Dice()*.59f,true);
                int flowers=1+(int)(4*Dice());
                for(int i=0;i<flowers;i++)
                    Place("Fortitude",FieldPoint(a-.53f+Dice()*1.06f,b-.29f-.52f*Dice()),360*Dice(),.62f+Dice()*.69f);
            }
        }
        Stones(-5.7f,17.47f,-.62f,3);
        Stones(-7.01f,21.13f,.13f,5);
        Stones(-5.24f,25.02f,.48f,2);
        Stones(5.23f,19.31f,-.03f,2);
        Stones(8.91f,21.11f,.98f,3);
        Stones(6.05f,25.43f,-.39f,4);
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
        foreach(var a in Geodes){
            float s=Cave+a.ds;
            if(Owns(s))Place("Crystal",Surface(s,a.u)-Vector3.up*(a.size*.194f),Yaw(s)+a.turn,a.size,false);
        }
    }

    // Solid placement follows the same tilted, embedded mesh and layered
    // footprint as the camera and motor. Leave a body-width of slack through
    // bends, rather than excluding a fixed fraction of each bank.
    bool Seed(string kind,float s,float u,float size,float yaw,float bury,bool key=false){
        kind=Native(kind,s);
        if(kind==null)return false;
        var f=Cross(s);
        if(u<.34f-f.l||u>f.h-.34f)return false;
        if(f.pocket*Sign(u)>.17f)return false;
        var p=Surface(s,u)-Vector3.up*bury*size;
        var item=new Plant(kind,p,yaw,size,key);
        if(Profile.Find(kind,out var shape)){
            var test=new Root(item,cell,shape);
            float span=Min(14,size*shape.radius*1.32f+2.4f);
            float air=.66f+.21f*Random01(RoundToInt(s*17),213);
            for(float dt=-span;dt<span+.5f;dt+=.5f){
                float t=s+dt;
                var q=Cross(t);
                var foot=Out(t)*q.r;
                if(!test.Near(foot.x,foot.z,air+.5f))continue;
                if(test.Gap(foot.x,foot.z,Rise(t,0,q),0,.015f,1.82f,.26f,air+.08f)<air)return false;
            }
            roots.Add(test);
        }else if(Abs(u)<.55f&&size>.51f&&kind!="Fortitude")return false;
        plants.Add(item);
        return true;
    }
    static bool Reserved(float s){
        return s<24||Abs(s-Hut)<40||Abs(s-Bath)<17||Abs(s-Ford)<15||Abs(s-Field)<46||
            Abs(s-376)<13||Abs(s-Eggs)<13||Abs(s-Spikes)<16||Abs(s-Plates)<26||
            Abs(s-SeaLip)<11||s>Length-32;
    }
    // Inside bends catch an irregular fan of scree or a colony of plants.
    // The largest root may sit right on the old, unbent centreline. Trailing
    // chips and low leaves can be stepped over on the far side of the seam.
    void Spur(float s,int band,bool major){
        if(Reserved(s))return;
        var a=Cross(s);
        int stop=Closest(s);
        if(Abs(s-Book[stop].s)<6.4f)return;
        float side=Abs(a.trail)>.64f?-Sign(a.trail):(Dice()<.5f?-1:1);
        if(Abs(s-Acid)<23||Abs(s-Jets)<21)side=-1;
        float bank=side<0?a.l:a.h;
        if(bank<2.5f)return;
        float vigor=.53f+Dice()*.54f+.34f*a.fan;
        float v=Dice(),turn=Yaw(s)+82*side-74+Dice()*151;
        bool wet=band==2||band==3||band==7||band==8;
        bool ice=band>=9||band==6;
        string kind=band switch {
            1=>v<.69f?"Slate":"Chute",
            2 or 3=>v<.37f?"Lichen":v<.53f?"Elder":v<.78f?"Spore":"Coil",
            5=>v<.73f?"Crystal":"Slate",
            6=>v<.25f?"Spiral":v<.71f?"Crystal":"Slate",
            7=>v<.24f?"Elder":v<.78f?"Lichen":"Coil",
            8=>v<.43f?"Crooked":v<.67f?"Lichen":v<.78f?"Elder":"Slate",
            9=>v<.38f?"Slate":v<.57f?"Crystal":v<.76f?"Crooked":"Chute",
            _=>v<.48f?"Slate":"Crystal"
        };
        bool tall=kind is "Elder" or "Crooked" or "Chute" or "Spiral";
        bool leaf=kind=="Coil";
        float size=vigor*(major?1:.65f)*(tall?.82f:leaf?.55f:.68f);
        float gap=tall?3.31f:kind=="Spore"?1.16f:leaf?.79f:1.81f;
        float u=Clamp(Max(Abs(a.trail),.62f+gap*size)+Dice()*.71f,1,bank-.52f);
        float cover=leaf?.05f:tall?.34f:kind=="Spore"?.09f:.31f;
        for(int attempt=0;attempt<3;attempt++){
            if(Seed(kind,s,u*side,size,turn,cover))break;
            u=Min(bank-.63f,u+.58f);
            size*=.81f;
        }
        float sweep=Dice()>.43f?1:-1;
        int count=(int)(2+4*vigor+Dice()*3);
        for(int j=0;j<count;j++){
            float d=(.13f+.87f*Dice());
            float t=s+sweep*(d*6.75f-1.8f)+Dice()*.94f;
            float r=side*(u*(1.05f-d*.76f)+2.66f*Dice()-1.3f);
            if(Abs(t-Book[Closest(t)].s)<4.83f||Reserved(t))continue;
            float k=Dice();
            string id=wet?(k<.18f?"Lichen":k<.45f?band==7?"Fortitude":"Glow":k<.82f?"Fern":"Coil"):
                           k<.57f?"Slate":ice||band==5?"Crystal":"Slate";
            bool hard=id is "Lichen" or "Slate" or "Crystal";
            float dim=(.44f+Dice()*.78f)*Lerp(1,.42f,d);
            float scale=hard?(id=="Crystal"?.31f:.425f):id=="Coil"?.41f:1;
            Seed(id,t,r,dim*scale,turn+Dice()*96-53,hard?.29f:.062f);
        }
    }
    // A mature canopy needs space. Comparing fixed priorities rather than
    // loaded neighbours keeps the same opening when arriving from either side.
    static bool ArchClearing(int cell){
        static uint Priority(int i)=>Mix(unchecked((uint)(ArtCell(i)*16777619+78)));
        uint key=Priority(cell);
        if(key>.08f*uint.MaxValue)return false;
        for(int i=cell-4;i<=cell+4;i++)
            if(i!=cell&&Priority(i)<key)return false;
        return true;
    }
    void Roadside(int n){
        int start=n*Step;
        int band=Zone(start+16);
        // Broken belts of mature growth. Seed output varies with habitat, not
        // with the sector index or the order in which the player approaches.
        float density=Fade(-.7f,.74f,Noise(pattern*Step*.025f,71.37f));
        int amount=(int)((.53f+.96f*density)*(band switch{
            1=>11,2=>22,3=>18,5=>17,6=>11,7=>12,8=>13,_=>10}));
        for(int i=0;i<amount;i++){
            float s=start+Dice()*Step;
            if(s<22||Abs(s-Hut)<39||Abs(s-Bath)<16||Abs(s-Ford)<14||Abs(s-Glass)<21)continue;
            var a=Cross(s);
            bool outer=Dice()<.54f+.28f*Noise(.023f*(s+(pattern-n)*Step),71.74f);
            if(!outer&&(Abs(s-SeaLip)<12||s>Length-31||Abs(s-376)<12||Abs(s-Eggs)<10||Abs(s-Spikes)<15||Abs(s-Plates)<29))continue;
            if(outer&&(Abs(s-Acid)<19||Abs(s-Jets)<16||Abs(s-Waves)<32||Abs(s-Ore)<25||s>Length-62))continue;
            float side=outer?1:-1;
            float limit=outer?a.h:a.l;
            float power=Dice(),r=Dice(),u=limit*Lerp(.044f,.985f,power);
            float turn=Yaw(s)+90*side+(Dice()-.5f)*183;
            if(a.pocket*side>.17f)continue;
            float dim=.41f+Dice()*.84f;
            string id;
            switch(band){
                case 1:id=r<.61f?"Slate":r<.85f?"Chute":"Coil";break;
                case 2:case 3:
                    id=r<.115f?"Elder":r<.18f?"Spore":r<.262f?"Coil":r<.46f?"Lichen":r<.56f?"Glow":r<.63f?"Fortitude":"Fern";break;
                case 5:id=r<.62f?"Crystal":"Slate";break;
                case 6:id=r<.23f?"Spiral":r<.57f?"Crystal":"Slate";break;
                case 7:
                    if(Abs(s-Field)<49&&(!outer||u<6))continue;
                    id=r<.32f?"Lichen":r<.485f?"Elder":r<.575f?"Coil":"Fortitude";break;
                case 8:id=r<.46f?"Crooked":r<.67f?"Slate":r<.8f?"Elder":"Fern";break;
                case 9:
                    if(Abs(s-FrostRib)<37||Abs(s-Curtain)<35){
                        if(u>5.5f||r<.21f)continue;
                        id=s>(Jets+FrostRib)/2?"Crystal":"Slate";
                        dim*=.58f;
                        break;
                    }
                    id=r<.31f?"Chute":r<.48f?"Crystal":r<.75f?"Slate":"Crooked";break;
                default:id=r<.18f?"Tide":r<.6f?"Slate":"Crystal";break;
            }
            if(Abs(s-Book[Closest(s)].s)<5&&u<(outer?3.8f:5.68f))continue;
            if(id=="Crooked"||id=="Spiral")dim*=1.18f;
            if(id=="Crystal")dim*=band==5?1.03f:.68f;
            if(id=="Coil"&&u<1.5f)dim*=.38f;
            float bury=id is "Fern" or "Glow" or "Coil" or "Fortitude" or "Spore"?.043f:.243f;
            Seed(id,s,side*u,dim,turn,bury);
        }
        // Find a fold within the strip, not a regularly spaced midpoint.
        int colonies=(density<.16f&&Dice()<.67f?0:1)+(Dice()<.47f?1:0)+(Dice()<.15f?1:0);
        for(int j=0;j<colonies;j++){
            float best=-1,where=0;
            for(int k=0;k<(j==0?5:2);k++){
                float s=start+Dice()*Step;
                var a=Cross(s);
                float score=Abs(a.trail)*.6f+a.fan+Dice()*.91f;
                if(Abs(s-Book[Closest(s)].s)<5||score<best)continue;
                where=s;best=score;
            }
            if(best>=0)Spur(where,band,j==0);
        }
        if((band==2||band==7||band==8)&&ArchClearing(n)){
            float sink=.271f+.05f*Dice();
            float s=start+4+24*Dice();
            if(Abs(s-Hut)<135||Abs(s-PetalGate)<135||Abs(s-(Hanging+3))<135)return;
            if(!Reserved(s)&&ShelfAt(s)<0&&Abs(s-Book[Closest(s)].s)>21&&Cross(s).l>7&&Cross(s).h>7)
                Seed("Vault",s,Dice()*1.84f-.92f,1.01f+Dice()*.24f,Yaw(s)-21+42*Dice(),sink);
        }
    }
}