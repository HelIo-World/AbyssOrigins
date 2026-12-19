using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static Descent;
using static UnityEngine.Mathf;
using Object = UnityEngine.Object;

// A narrow, moving window of the rooted objects in FourthGround. Geometry,
// collision and dressing all sample the same seed and the same revolution.
// Only the three creepers and two camera volumes need scene objects.
public sealed partial class Ornaments : IDisposable {
    const int Reach=7,Slots=2*Reach+1,CoastReach=16;
    public const int TriangleLimit=458000,HomeLimit=650000;
    const int SunLimit=231000,HouseSunLimit=463000;
    readonly Transform owner;
    readonly Camera lens;
    readonly FourthGround ground;
    readonly Dictionary<string,Form> library=new(24);
    readonly Page[] pages=new Page[Slots+1];
    readonly Plane[] planes=new Plane[6];
    readonly GameObject[] creepers=new GameObject[3];
    readonly GameObject[] walls=new GameObject[2];
    readonly int[] ledges={Eggs,Plates,Spikes};
    Vector3 traveler;
    float clock,priorTime;
    Vector3 priorForward;
    readonly MaterialPropertyBlock coverage;
    public int Blends{get;private set;}
    public int Instant{get;private set;}
    int center=-100;
    bool awake,disposed,inside,instanced;
    Target[] queue=new Target[640];
    int[] ranked=new int[640];
    public int LastDraws{get;private set;}
    public int LastVisible{get;private set;}
    public int LastNear{get;private set;}
    public int LastTriangles{get;private set;}
    public int LastCasters{get;private set;}
    public int LastShadowTriangles{get;private set;}
    public int ShadowPairs{get;private set;}
    const string SunPair="_SunPair";
    public int MaximumCost{get;private set;}
    public int Residents{get;private set;}
    public int Streamed{get;private set;}
    public int Frames{get;private set;}
    public int LiveCreepers{get;private set;}
    public int CameraSurfaces{get;private set;}

    // With tight per-species bounds, a shadow-only tree behind the viewer can
    // cast onto the path without drawing that tree in the colour pass too.
    sealed class Batch {
        public Mesh mesh;
        public readonly ShadowCastingMode mode;
        public readonly Matrix4x4[] model=new Matrix4x4[128];
        public Bounds bounds;
        public readonly float[] weights=new float[128];
        public readonly float[] shadows=new float[128];
        public bool mixed;
        public int count;
        public Batch(ShadowCastingMode mode){this.mode=mode;}
        public void Add(in Instance i,float weight,float shade){
            weights[count]=weight;
            shadows[count]=shade;
            mixed|=weight!=0||shade!=0;
            if(count==0)bounds=i.box;else bounds.Encapsulate(i.box);
            model[count++]=i.matrix;
        }
    }

    sealed class Form {
        public readonly string id,path;
        public readonly float range,detail,boost,sun;
        public readonly Batch near=new(ShadowCastingMode.On),far=new(ShadowCastingMode.Off),
            mid=new(ShadowCastingMode.On),cast=new(ShadowCastingMode.ShadowsOnly),
            uncoupled=new(ShadowCastingMode.Off);
        public GameObject source;
        public Material ink;
        public ResourceRequest request;
        public Bounds bounds;
        public Vector3 focus;
        public int high,low;
        public float threshold;
        public int keep;
        public readonly bool visitor;
        public Form(string name){
            id=name;
            visitor=name is "Mistwing" or "Cinderwing";
            path="Goblet/"+name;
            (range,detail,boost)=name switch {
                "Hideout"=>(168f,34f,8f),
                "Shallow"=>(145f,29f,3.1f),
                "Spring"=>(119f,24f,3.1f),
                "Resting"=>(73f,17f,1.86f),
                "Marker"=>(48f,8f,1.31f),
                "Glow" or "Fortitude"=>(27f,5.8f,.92f),
                "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar"=>(35f,8.6f,.97f),
                "Mistwing" or "Cinderwing"=>(18f,4.1f,.64f),
                "Fern"=>(33f,7.8f,.87f),
                "Coil" or "Spore"=>(53f,9.2f,.95f),
                "Lichen" or "Slate"=>(65f,11f,.99f),
                "Crystal"=>(87f,13.4f,1.18f),
                "Vault" or "Elder"=>(159f,20f,1.03f),
                "Support"=>(190f,30f,1.25f),
                "Wave" or "Fossil"=>(160f,32f,1.69f),
                _=>(157f,23f,1.16f)
            };
            sun=Clamp(.29f*range,12,33);
        }
        public void Warm(){
            if(!source&&request==null&&Application.isPlaying)request=Resources.LoadAsync<GameObject>(path);
        }
        public void Open(){
            if(source)return;
            source=request!=null&&request.isDone?request.asset as GameObject:Resources.Load<GameObject>(path);
            request=null;
            if(!source)throw new InvalidOperationException("Missing landmark "+path+". Build GobletBuild.Build().");
            var group=source.GetComponent<LODGroup>();var levels=group.GetLODs();
            var a=levels[0].renderers[0];var b=levels[1].renderers[0];
            near.mesh=uncoupled.mesh=a.GetComponent<MeshFilter>().sharedMesh;
            mid.mesh=far.mesh=cast.mesh=b.GetComponent<MeshFilter>().sharedMesh;
            ink=a.sharedMaterial;
            if(!ink||!ink.enableInstancing||b.sharedMaterial!=ink)throw new InvalidOperationException("Goblet paint "+id);
            bounds=near.mesh.bounds;
            bounds.Encapsulate(far.mesh.bounds);
            bounds.Expand(.125f);
            focus=group.localReferencePoint;
            threshold=group.size/Max(.01f,levels[0].screenRelativeTransitionHeight);
            high=(int)near.mesh.GetIndexCount(0)/3;
            low=(int)far.mesh.GetIndexCount(0)/3;
        }
        public void Release(){
            // Do not unload a shared mesh. The crown forest and gallery use
            // this same library. Drop local pins for normal scene collection.
            source=null;request=null;ink=null;
            near.mesh=mid.mesh=far.mesh=cast.mesh=uncoupled.mesh=null;
        }
    }
    struct Instance {
        public Form art;
        public Matrix4x4 matrix;
        public Bounds box;
        public Vector3 focus;
        public float detail,range,weight;
        public bool high;
        public DetailBlend phase;
    }
    struct Target {
        public Page page;
        public int id;
        public float priority,fringe,shadow,proximity;
        public bool wanted,carried,low,near,sun,close;
    }
    sealed class Page {
        public Instance[] items=new Instance[48];
        public int id=-1,count;
        public Bounds box;
        public void Add(Form f, in Boughs.Plant p, Matrix4x4 matrix){
            if(count==items.Length)Array.Resize(ref items,items.Length*2);
            var e=f.bounds.extents;
            Vector3 d=new(Abs(matrix.m00)*e.x+Abs(matrix.m01)*e.y+Abs(matrix.m02)*e.z,e.y*matrix.m11,
                          Abs(matrix.m20)*e.x+Abs(matrix.m21)*e.y+Abs(matrix.m22)*e.z);
            Bounds b=new(matrix.MultiplyPoint3x4(f.bounds.center),2*d);
            float k=Clamp(Sqrt(p.size),.49f,1.21f);
            items[count]=new Instance{art=f,matrix=matrix,box=b,focus=matrix.MultiplyPoint3x4(f.focus),
                detail=Min(f.threshold*p.size,f.detail*k),range=f.range*k,weight=f.boost*(p.anchor?1.22f:1)};
            if(f.visitor){
                b.Expand(2.62f);
                items[count].box=b;
            }
            if(count++==0)box=b;else box.Encapsulate(b);
        }
    }

    public Ornaments(Transform parent,Camera lens,FourthGround ground){
        owner=parent;this.lens=lens;this.ground=ground??throw new ArgumentNullException(nameof(ground));
        if(!parent||!lens||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
        instanced=SystemInfo.supportsInstancing;
        coverage=new MaterialPropertyBlock();
        for(int i=0;i<pages.Length;i++)pages[i]=new Page();
        RenderPipelineManager.beginCameraRendering+=Draw;
        awake=true;
    }
    Form Species(string id){
        if(!library.TryGetValue(id,out Form f))library.Add(id,f=new Form(id));
        return f;
    }
    static void Retire(GameObject item){
        if(!item)return;
        item.SetActive(false);
        if(Application.isPlaying)Object.Destroy(item);else Object.DestroyImmediate(item);
    }
    // The imported sight meshes contain structural surfaces, no foliage,
    // no movable door curtains and no tiny decorative objects. This layer
    // is sampled exclusively by FourthGround.CameraDistance.
    bool Screen(int i, int at,string name,Vector3 origin,float s){
        float delta=Abs(s-at);
        if(walls[i]&&delta>116){Retire(walls[i]);walls[i]=null;return true;}
        if(walls[i]||delta>85)return false;
        Mesh mesh=Resources.Load<Mesh>("Goblet/"+name+"Sight");
        if(!mesh)throw new InvalidOperationException("Missing sight mesh "+name);
        var obj=walls[i]=new GameObject(name+" • Camera"){layer=FourthGround.DoorLayer};
        obj.transform.SetPositionAndRotation(origin,Side(at));
        obj.transform.SetParent(owner,true);
        var wall=obj.AddComponent<MeshCollider>();
        wall.cookingOptions=MeshColliderCookingOptions.CookForFasterSimulation|MeshColliderCookingOptions.UseFastMidphase;
        wall.sharedMesh=mesh;
        return true;
    }
    void Fixtures(float s){
        LiveCreepers=0;
        for(int i=0;i<ledges.Length;++i){
            float d=Abs(ledges[i]-s);
            if(creepers[i]&&d>204){Retire(creepers[i]);creepers[i]=null;}
            if(!creepers[i]&&d<180){
                float site=ledges[i];
                creepers[i]=Kazura.Install(owner,i,Surface(site),-Out(site));
            }
            if(creepers[i])LiveCreepers++;
        }
        bool changed=Screen(0,Hut,"Hideout",Door,s);
        changed|=Screen(1,Bath,"Spring",BathOrigin,s);
        CameraSurfaces=(walls[0]?1:0)+(walls[1]?1:0);
        if(changed)Physics.SyncTransforms();
    }

    static float FloorAt(float x,float z,float s)=>Boughs.FloorAt(x,z,s);
    // Rendering, player clearance and camera use a single planting transform.
    public static Matrix4x4 Planted(in Boughs.Plant p,int page){
        Matrix4x4 m=p.Pose;
        return Boughs.Grounded(p,page,m);
    }
    void Place(Page page,Boughs.Plant p){
        if(p.name is "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar" or "Fern" or "Coil" or "Glow"){
            if(page.id==Hut/Step&&p.name=="Coil"){
                // Leave the lower fork of the approach open at character
                // eye height, including the view up the left side of the stair.
                var q=Inside(p.p,Hut,Door);
                if(Abs(q.x)<4.8f&&q.y< -6.25f&&q.y> -15)
                    p=new Boughs.Plant(p.name,p.p,p.yaw,p.size*.50f);
            }
            for(int i=0;i<page.count;i++){
                ref var other=ref page.items[i];
                if(other.art.id!=p.name)continue;
                float dx=other.matrix.m03-p.p.x,dz=other.matrix.m23-p.p.z;
                if(dx*dx+dz*dz<.155f*p.size*p.size)return;
            }
        }
        var form=Species(p.name);
        form.keep=4;
        form.Open();
        var matrix=Planted(p,page.id);
        page.Add(form,p,matrix);
        if(p.size<.81f||p.name is not ("Dewbell" or "Nightspray" or "Emberpod"))return;
        bool warm=p.name=="Emberpod";
        int seed=unchecked((int)WildSeed.Value+RoundToInt(371*p.p.x)+113*RoundToInt(419*p.p.z));
        if(p.size<1.065f&&Random01(seed,7)>.37f)return;
        // Rest point in the local frame of the first flower of each
        // species. The plant matrix includes the mirror and ground fit.
        Vector3 poll=p.name switch {
            "Dewbell"=>new Vector3(.042f,.759f,.233f),
            "Emberpod"=>new Vector3(.243f,1.143f,.111f),
            _=>new Vector3(.139f,.926f,.198f)
        };
        var at=matrix.MultiplyPoint3x4(poll);
        string id=warm?"Cinderwing":"Mistwing";
        var insect=new Boughs.Plant(id,at,Random01(seed,47)*360,.71f+.318f*Random01(seed,42));
        var wing=Species(id);wing.keep=4;wing.Open();
        page.Add(wing,insect,insect.Pose);
    }
    static Matrix4x4 Forage(Matrix4x4 m,float clock){
        // Hover and return periodically, pausing on a blossom. The same
        // flight is evaluated in the lit pass and in the shadow pass.
        float phase=.67f*m.m03+.86f*m.m23;
        float t=clock*(.67f+.13f*Sin(phase))+phase;
        float u=Sin(t);
        float free=SmoothStep(0,1,Clamp01((Abs(u)-.19f)*2.35f));
        float arc=t*2+.42f*Sin(4*t);
        var local=new Vector3(.51f*Sin(arc),.27f+.161f*Cos(t*4+.36f)+.044f*Sin(t*12),.476f*(1-Cos(arc)));
        var rot=Quaternion.Euler(7*Cos(4*t)*free,arc*Rad2Deg-90,13f*Sin(t*3)*free);
        return m*Matrix4x4.TRS(local*free,rot,Vector3.one);
    }
    internal void Footprints(LeafShade atlas,Vector3 eye){
        foreach(var page in pages){
            if(page==null||page.count==0||page.id<0||page.box.SqrDistance(eye)>18*18)continue;
            for(int j=0;j<page.count;j++){
                ref var it=ref page.items[j];
                if(it.box.SqrDistance(eye)>16*16)continue;
                ref var m=ref it.matrix;
                float scale=Sqrt(m.m00*m.m00+m.m20*m.m20);
                if(scale<.001f)continue;
                float radius=it.art.id switch{
                    "Elder"=>2.42f,"Crooked"=>2.21f,"Spiral"=>1.81f,
                    "Chute"=>1.63f,"Crystal"=>1.40f,"Fossil"=>2.5f,
                    "Lichen" or "Slate"=>1.84f,"Spore"=>1.02f,
                    "Fern"=>.39f,"Glow"=>.32f,"Coil"=>.44f,
                    "Emberpod"=>.48f,"Dewbell" or "Nightspray"=>.45f,
                    "Saltstar"=>.54f,_=>0
                };
                if(radius==0)continue;
                float a=Min(5.6f,radius*scale);
                float b=a*(radius>1.1f?.806f:.97f);
                atlas.Ellipse(m.m03,m.m23,a,b,m.m00/scale,m.m20/scale,radius>1.1f?3.4f:2.12f);
            }
        }
    }
    // Root clusters sit beyond the navigable edge, against the retaining scarp.
    void Skirt(Page page){
        int cell=page.id;
        float t=cell*Step+16;
        if(t<402||t>GorgeStart||MineralOnly(t)||Abs(t-Field)<110||Abs(t-Hut)<68||
           Abs(t-Acid)<53||Abs(t-Ford)<46||Zone(t)==6||Abs(t-Glass)<37)return;
        bool spring=Abs(t-Bath)<75;
        int bank=cell*9353+361;
        if(!spring&&Random01(bank,1)<.31f)return;
        void Edge(string id,float s,float outset,float size,float sink,int key){
            if(MineralOnly(s)||Zone(s)==6)return;
            var f=Cross(s);
            float wide=size*(id=="Elder"?4.7f:id=="Lichen"?2.19f:.91f);
            float toe=f.r+f.h;
            for(int i=-2;i<=2;i++){
                var q=Cross(s+wide*i*.5f);
                toe=Max(toe,q.h+q.r);
            }
            Vector3 seat=Out(s)*(toe+outset+wide)+Vector3.up*(Rise(s,f.h,f)-sink*size);
            Place(page,new Boughs.Plant(id,seat,360*Random01(key,331),size,true));
        }
        // Talus and a second canopy on the exposed side of the spring.
        if(cell==(Bath-23)/Step){
            Edge("Elder",Bath-23.5f,1.82f,.914f,.57f,774);
            Edge("Elder",Bath-32.6f,2.7f,.55f,.72f,1703);
            Edge("Lichen",Bath-18.24f,.48f,2.38f,.33f,918);
            Edge("Lichen",Bath-22.74f,.14f,1.74f,.26f,536);
            Edge("Lichen",Bath-28.31f,.69f,2.26f,.46f,779);
            Edge("Lichen",Bath-29.72f,.18f,.71f,.24f,122);
            Edge("Coil",Bath-25.6f,.28f,.65f,.19f,111);
        }
        float origin=t+17*(Random01(bank,81)-.5f);
        if(spring||Random01(bank,13)<.51f)
            Edge("Elder",origin+.85f,1.23f,.48f+.34f*Random01(bank,714),.62f,bank);
        int groups=spring?3:1+(int)(Random01(bank,265)*2);
        for(int j=0;j<groups;j++){
            int key=bank+j*831;
            float s=origin+.54f+(j==0?0:j==1?-7.7f:8.91f)+Random01(key,7)*3.7f;
            float size=1.18f+1.23f*Random01(key,9);
            Edge("Lichen",s,1.27f,size,.51f,key);
            Edge("Lichen",s+size*1.83f,.71f,size*.51f,.45f,key+55);
            Edge("Fern",s+.82f,.42f,1.34f,.19f,key+82);
            if(j==0)Edge("Coil",s-1.81f,.49f,.88f,.19f,key+126);
        }
    }
    // Short satellites live in the foot of an existing obstacle, or around
    // the stair and pool outside the walked lanes. Never add a new trunk,
    // never seed a second meadow, and leave the cup shelf to GobletForest.
    void Dress(Page page){
        int start=page.id*Step;
        bool Contains(int s)=>s>=start&&s<start+Step;
        void Tuft(int s,Vector3 origin,string id,float x,float z,float size,float yaw){
            var q=Local(origin,s,x,z);
            q.y=FloorAt(q.x,q.z,s)-.031f*size;
            Place(page,new Boughs.Plant(id,q,Yaw(s)+90+yaw,size));
        }
        if(Contains(Hut)){
            Vector3 d=Door;
            // A gap, rather than a row, between the stair and the stream.
            Tuft(Hut,d,"Coil",-2.05f,-1.72f,.53f,31);
            Tuft(Hut,d,"Nightspray",-2.24f,-2.36f,.8f,50);
            Tuft(Hut,d,"Nightspray",-1.75f,-2.43f,.41f,109);
            Tuft(Hut,d,"Fern",-1.36f,-3.79f,.69f,48);
            Tuft(Hut,d,"Fern",1.51f,-2.48f,.92f,-76);
            Tuft(Hut,d,"Nightspray",2.05f,-2.2f,.63f,-20);
            Tuft(Hut,d,"Fortitude",1.13f,-5.18f,.78f,-24);
            Tuft(Hut,d,"Fortitude",1.54f,-4.76f,.65f,137);
            Tuft(Hut,d,"Nightspray",4.43f,11.16f,.63f,31);
            Tuft(Hut,d,"Fern",6.83f,10.42f,.94f,74);
            Tuft(Hut,d,"Fern",7.3f,10.59f,.55f,-119);
            Tuft(Hut,d,"Fern",-2.28f,23.7f,.63f,65);
            Tuft(Hut,d,"Fortitude",-1.23f,22.49f,.86f,51);
            Tuft(Hut,d,"Fortitude",1.22f,22.63f,.72f,-60);
        }
        if(Contains(Bath)){
            Vector3 d=BathOrigin;
            Tuft(Bath,d,"Dewbell",2.31f,-4.45f,.81f,-55);
            Tuft(Bath,d,"Dewbell",2.69f,-4.21f,.5f,-125);
            Tuft(Bath,d,"Fern",3.16f,-4.03f,.71f,124);
            Tuft(Bath,d,"Coil",-4.28f,-4.29f,.574f,63);
            Tuft(Bath,d,"Fern",-3.64f,-4.35f,.76f,151);
            Tuft(Bath,d,"Dewbell",-2.64f,-4.41f,.82f,63);
        }
        Skirt(page);
        foreach(var member in ground.Lot(page.id).satellites)Place(page,member);
    }
    // The sea supports all belong to the terminal lot. Six of them stand
    // 66 to 201 stations before the shore. Let the sea own one persistent
    // extra page so the coast never appears as a block at the ring boundary.
    Page Slot(int cell)=>pages[cell==Cells-1?Slots:cell%Slots];
    void Shift(int next){
        center=next;
        foreach(var f in library.Values)f.keep--;
        int a=Max(0,center-Reach),b=Min(Cells-1,center+Reach);
        Streamed=0;
        int extra=b<Cells-1&&center>=Cells-1-CoastReach?1:0;
        for(int k=a;k<=b+extra;k++){
            int cell=k>b?Cells-1:k;
            var page=Slot(cell);
            if(page.id!=cell){
                page.id=cell;
                page.count=0;
                var plants=ground.Lot(cell).plants;
                for(int j=0;j<plants.Count;j++)Place(page,plants[j]);
                Dress(page);
            }else for(int j=0;j<page.count;j++){
                var f=page.items[j].art;
                f.keep=4;
                if(!f.source)f.Open();
            }
            Streamed+=page.count;
        }
        // Warm the next two strips in both directions rather than keeping
        // a second world loaded. Quick travel synchronizes the visible page.
        if(Application.isPlaying){
            for(int i=Reach+1;i<=Reach+2;i++)for(int sign=-1;sign<=1;sign+=2){
                int n=center+i*sign;
                if(n<0||n>=Cells)continue;
                var plants=ground.Lot(n).plants;
                for(int j=0;j<plants.Count;j++){
                    var f=Species(plants[j].name);
                    f.keep=4;f.Warm();
                }
            }
        }
        Residents=0;
        foreach(var f in library.Values){
            if(f.keep<1)f.Release();
            if(f.source)Residents++;
        }
        if(queue.Length<Streamed){
            int needed=NextPowerOfTwo(Streamed);
            queue=new Target[needed];
            ranked=new int[needed];
        }
    }
    public void Tick(Vector3 feet,float time){
        if(disposed||!awake||!owner||!lens)return;
        traveler=feet;clock=time;
        float s=ground.Station;
        int n=Clamp((int)(s/Step),0,Cells-1);
        if(n!=center)Shift(n);
        Fixtures(s);
        inside=ground.InRoom(feet);
    }

    // Each batch uses tight world bounds. A per-instance visibility test is
    // still needed because Unity culls an instanced draw as one object.
    void Flush(Batch batch,Form art){
        if(batch.count==0)return;
        var rp=new RenderParams(art.ink){
            camera=lens,layer=owner.gameObject.layer,receiveShadows=true,
            shadowCastingMode=batch.mode,worldBounds=batch.bounds,
            lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
            motionVectorMode=MotionVectorGenerationMode.Camera
        };
        if(instanced&&batch.count>1){
            if(batch.mixed){
                coverage.Clear();
                coverage.SetFloatArray(DetailBlend.Property,batch.weights);
                if(batch.mode!=ShadowCastingMode.Off)coverage.SetFloatArray(SunPair,batch.shadows);
                rp.matProps=coverage;
            }
            Graphics.RenderMeshInstanced(in rp,batch.mesh,0,batch.model,batch.count);
            LastDraws++;
        }else{
            for(int i=0;i<batch.count;i++){
                if(batch.weights[i]!=0||batch.shadows[i]!=0){
                    coverage.Clear();
                    coverage.SetFloat(DetailBlend.Property,batch.weights[i]);
                    if(batch.mode!=ShadowCastingMode.Off)coverage.SetFloat(SunPair,batch.shadows[i]);
                    rp.matProps=coverage;
                }else rp.matProps=null;
                Graphics.RenderMesh(in rp,batch.mesh,0,batch.model[i]);
            }
            LastDraws+=batch.count;
        }
        batch.count=0;
        batch.mixed=false;
    }
    void Record(Batch batch,in Instance item,float weight=0,float shade=0){
        if(batch.count==batch.model.Length)Flush(batch,item.art);
        batch.Add(item,weight,shade);
    }
    // The cheap caster remains beyond the frustum. Hand the near shadow
    // back to it over the last metre before a branch leaves the view.
    float LitFraction(in Bounds box,float gap){
        var c=box.center;var e=box.extents;
        for(int k=0;k<4;k++){
            ref var side=ref planes[k];
            var n=side.normal;
            float reach=Abs(n.x)*e.x+Abs(n.y)*e.y+Abs(n.z)*e.z;
            gap=Min(gap,side.GetDistanceToPoint(c)+reach);
        }
        return SmoothStep(0,1,Clamp01(gap/1.35f));
    }
    static bool InSun(in Bounds box,Vector3 light,Plane[] clip){
        if(light.y>-.07f)return false;
        var b=box;
        var sweep=light*Min(34,(1.64f+box.size.y)/-light.y);
        b.center+=sweep*.5f;
        b.Expand(new Vector3(Abs(sweep.x),Abs(sweep.y),Abs(sweep.z)));
        return GeometryUtility.TestPlanesAABB(clip,b);
    }
    // Only supple leaves are pressed aside. The collision surface of a
    // trunk, rock, stair or knotted root must always match its render.
    void ClearFronds(ref Instance plant,Vector3 eye){
        var kind=plant.art.id;
        if(kind is not ("Dewbell" or "Emberpod" or "Nightspray" or "Saltstar" or "Coil" or "Glow" or "Fern" or "Fortitude"))return;
        Vector3 origin=plant.matrix.GetColumn(3);
        var ray=traveler+Vector3.up*.68f-eye;
        float t=Clamp01(Vector3.Dot(origin-eye,ray)/Max(.01f,ray.sqrMagnitude));
        var d=eye+t*ray-origin;
        if(t>.995f||d.y<-.08f)return;
        float size=plant.matrix.m11;
        float radius=size*(kind=="Coil"?.71f:.49f);
        float gap=Sqrt(d.x*d.x+d.z*d.z);
        float yielding=(1-Fade(radius*.21f,radius+.36f,gap))*(1-Fade(.82f,1,t));
        float room=(d.y-.21f)/Max(.24f,plant.box.max.y-origin.y);
        plant.matrix.m11*=Lerp(1,Clamp(room,.062f,1),yielding);
    }
    // Estimate the next few metres of silhouettes just outside the frame.
    // Only reserve the cheap mesh. Ease the reserve in *before* an object
    // becomes visible, then let its actual triangle cost replace that reserve.
    static int Incoming(in Bounds box,Plane[] frustum,float outside,int faces){
        const float lead=5.6f;
        if(outside>=lead)return 0;
        Vector3 c=box.center,e=box.extents;
        for(int k=0;k<6;k++){
            ref var side=ref frustum[k];
            var n=side.normal;
            float reach=Abs(n.x)*e.x+Abs(n.y)*e.y+Abs(n.z)*e.z;
            outside=Max(outside,-side.GetDistanceToPoint(c)-reach);
            if(outside>=lead)return 0;
        }
        return RoundToInt(faces*(1-SmoothStep(0,1,outside/lead)));
    }

    void Draw(ScriptableRenderContext context,Camera camera){
        if(!awake||disposed||camera!=lens||!owner||!owner.gameObject.activeInHierarchy||center<0)return;
        LastDraws=LastVisible=LastNear=LastTriangles=LastCasters=LastShadowTriangles=ShadowPairs=0;
        Frames++;
        Instant=Blends=0;
        var eye=camera.transform.position;
        Matrix4x4 projection=camera.projectionMatrix;
        GeometryUtility.CalculateFrustumPlanes(projection*camera.worldToCameraMatrix,planes);
        float angle=Abs(projection.m11)*.5f;
        var sun=RenderSettings.sun;
        Vector3 beam=sun?sun.transform.forward:new Vector3(.39f,-.84f,.37f);
        int count=0,desire=0,arriving=0;
        bool house=Abs(ground.Station-Hut)<52;
        var localEye=house?Inside(eye,Hut,Door):Vector2.zero;
        bool room=house&&(inside||Abs(localEye.x)<1f)&&localEye.y>-.85f&&localEye.y<6.71f&&
                  localEye.x> -4.5f&&localEye.x<6.6f&&eye.y>Door.y+.04f;
        int home=house?HomeLimit:TriangleLimit;
        int lightBudget=house?HouseSunLimit:SunLimit;
        for(int h=0;h<pages.Length;h++){
            var page=pages[h];
            if(Abs(page.id-center)>(h==Slots?CoastReach:Reach)||page.id<0||page.count==0)continue;
            if(page.box.SqrDistance(eye)>228f*228f)continue;
            for(int j=0;j<page.count;j++){
                ref var it=ref page.items[j];
                var f=it.art;
                // An interior eye sees only small slits of the garden. Keep
                // near silhouettes through the windows, not hidden tree detail.
                bool framed=room&&f.id!="Hideout";
                float limit=framed?Min(25,it.range):it.range;
                float dist2=it.box.SqrDistance(eye);
                if(dist2>limit*limit){
                    if(dist2<(limit+5.6f)*(limit+5.6f))
                        arriving+=Incoming(it.box,planes,Sqrt(dist2)-limit,f.low);
                    continue;
                }
                float reach=framed?Min(7.7459667f,f.sun):f.sun;
                bool sunlit=dist2<reach*reach;
                float shadow=sunlit?DetailBlend.Fringe(dist2,reach):0;
                if(!GeometryUtility.TestPlanesAABB(planes,it.box)){
                    arriving+=Incoming(it.box,planes,0,f.low);
                    if(sunlit&&InSun(it.box,beam,planes)){
                        Record(f.cast,it,0,shadow);
                        LastShadowTriangles+=f.low;LastCasters++;
                    }
                    continue;
                }
                float depth=camera.orthographic?1:Max(.04f,(it.focus-eye).magnitude);
                float coverage=it.detail*Clamp(angle,.68f,1.72f)/depth;
                float priority=coverage*it.weight*(it.high?1.143f:1);
                bool close=dist2<42.25f&&depth<11.5f;
                queue[count]=new Target{page=page,id=j,priority=priority,sun=sunlit,shadow=shadow,
                    proximity=close&&sunlit?LitFraction(it.box,Min(6.5f-Sqrt(dist2),11.5f-depth)):0,
                    fringe=DetailBlend.Fringe(dist2,limit),
                    close=close};
                LastTriangles+=f.low;
                if(sunlit){LastShadowTriangles+=f.low;LastCasters++;}
                if((!framed||depth<5.4f)&&coverage>(it.high?.89f:1.02f)){
                    int k=desire++;
                    while(k>0&&queue[ranked[k-1]].priority<priority){
                        ranked[k]=ranked[k-1];k--;
                    }
                    ranked[k]=count;
                }
                count++;
            }
        }
        // Plan the settled view, then account for BOTH levels during a
        // handover. A new promotion may wait for an outgoing tree to finish.
        // Never spend that outgoing tree's space on a different object first.
        int target=LastTriangles;
        // Leave the grounds gradually. Keep a small separate allowance for
        // silhouettes entering the frustum during an existing handover.
        float outskirts=InverseLerp(52,35,Abs(ground.Station-Hut));
        float dt=clock-priorTime;
        var forward=camera.transform.forward;
        float turn=Frames>1&&dt>0&&dt<=.24f?Vector3.Angle(priorForward,forward)/dt:0;
        priorTime=clock;priorForward=forward;
        // A fast return sweeps many silhouettes into the view together.
        // Release lower priority detail first and finish the exchange while
        // it is moving across the screen. Slow tracking retains its full time.
        float rush=SmoothStep(0,1,InverseLerp(32,167,turn));
        int shift=RoundToInt((house?133000:104000)*rush);
        int reserve=Min(arriving,house?66000:52500);
        int budget=TriangleLimit+RoundToInt((HomeLimit-TriangleLimit)*outskirts)-Max(house?29200:20400,reserve+12400)-shift;
        int ceiling=home-Max(house?11800:7900,reserve);
        for(int j=0;j<desire;j++){
            ref var t=ref queue[ranked[j]];
            var f=t.page.items[t.id].art;
            int d=f.high-f.low;
            if(target+d>budget)continue;
            target+=d;
            t.wanted=true;
        }
        float transition=Lerp(.37f,.061f,rush);
        int planned=LastTriangles;
        for(int j=0;j<count;j++){
            ref var t=ref queue[j];
            ref var item=ref t.page.items[t.id];
            t.low=item.phase.Carries(0,Frames,clock);
            if(!item.phase.Carries(1,Frames,clock))continue;
            if(t.low&&!t.wanted){
                // Forecast one draw on a value copy. This frame may already
                // retire the old mesh. Paying for it an extra frame would
                // evict a different tree while the camera is panning.
                var forecast=item.phase;
                if(forecast.Select(0,Frames,clock,out _,transition)==0)continue;
            }
            var f=item.art;
            int retained=t.low?f.high:f.high-f.low;
            if(planned+retained>home){
                #if UNITY_EDITOR
                if(Application.isBatchMode)Debug.Log($"BLEND shortage at {ground.Station} {f.id} wanted {planned+retained}/{home} base {LastTriangles} rush {rush} planned {planned}");
                #endif
                item.phase.Settle(0);
                t.low=true;
                Instant++;
                continue;
            }
            t.carried=true;
            planned+=retained;
        }
        for(int j=0;j<count;j++){
            ref var t=ref queue[j];
            if(!t.carried)continue;
            t.near=t.wanted;
            if(t.near||t.low)continue;
            int extra=t.page.items[t.id].art.low;
            if(planned+extra<=home)planned+=extra;
            else t.near=true; // wait for a slot for its distant silhouette
        }
        for(int j=0;j<desire;j++){
            ref var t=ref queue[ranked[j]];
            if(t.carried||!t.wanted)continue;
            var f=t.page.items[t.id].art;
            int cost=t.low?f.high:f.high-f.low;
            if(planned+cost>ceiling-shift)continue;
            t.near=true;
            planned+=cost;
        }
        for(int j=0;j<count;j++){
            ref var t=ref queue[j];
            ref var item=ref t.page.items[t.id];
            var f=item.art;
            item.high=t.near;
            var display=item;
            if(f.visitor)display.matrix=Forage(item.matrix,clock);
            else if(t.close)ClearFronds(ref display,eye);
            int next=t.near?1:0;
            float amount=item.phase.Select(next,Frames,clock,out int companion,transition);
            // Colour and caster budgets are independent. At a distance the
            // low shape alone casts, even if both colour levels are drawn.
            // Near the camera split its light-space coverage with the high
            // shape. Charge both silhouettes while the split is in progress.
            bool highCast=false,lowCast=t.sun;
            float light=0,shade=t.shadow;
            if(t.proximity>0&&(t.near||amount!=0&&companion==1)){
                float part=amount==0?1:amount>0?amount:1+amount;
                float mix=t.proximity*(t.near?part:1-part);
                int extra=mix>=1?f.high-f.low:f.high;
                if(mix>0&&(LastShadowTriangles+extra<=lightBudget||room&&f.id=="Hideout")){
                    highCast=true;
                    LastShadowTriangles+=extra;
                    lowCast=mix<1;
                    if(lowCast){
                        light=Clamp(mix,.00025f,.99975f);
                        shade=-light;
                        ShadowPairs++;
                    }
                }
            }
            var large=highCast?f.near:f.uncoupled;
            var small=lowCast?f.mid:f.far;
            if(amount!=0){
                if(companion==1)Record(large,display,-amount,light);
                else Record(small,display,-amount,shade);
                LastTriangles+=companion==1?f.high:f.low;
                Blends++;
            }else{
                if(t.near&&lowCast)Record(f.cast,display,0,shade);
                amount=t.fringe;
            }
            if(t.near){
                LastTriangles+=f.high-f.low;
                LastNear++;
                Record(large,display,amount,light);
            }else Record(small,display,amount,shade);
        }
        foreach(var f in library.Values){
            Flush(f.near,f);
            Flush(f.uncoupled,f);
            Flush(f.mid,f);
            Flush(f.far,f);
            Flush(f.cast,f);
        }
        LastVisible=count;
        MaximumCost=Max(LastTriangles,MaximumCost);
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        RenderPipelineManager.beginCameraRendering-=Draw;
        foreach(var obj in creepers)Retire(obj);
        foreach(var obj in walls)Retire(obj);
        foreach(var f in library.Values)f.Release();
        library.Clear();
        Array.Clear(pages,0,pages.Length);
        Array.Clear(queue,0,queue.Length);
    }
}