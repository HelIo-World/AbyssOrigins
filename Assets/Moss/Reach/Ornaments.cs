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
public sealed class Ornaments : IDisposable {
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
        public int count;
        public Batch(ShadowCastingMode mode){this.mode=mode;}
        public void Add(in Instance i){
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
        public Form(string name){
            id=name;
            path="Goblet/"+name;
            (range,detail,boost)=name switch {
                "Hideout"=>(168f,34f,8f),
                "Shallow"=>(145f,29f,3.1f),
                "Spring"=>(119f,24f,3.1f),
                "Resting"=>(73f,17f,1.86f),
                "Marker"=>(48f,8f,1.31f),
                "Glow" or "Fortitude"=>(27f,5.8f,.92f),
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
    }
    struct Target {
        public Page page;
        public int id;
        public float priority;
        public bool near,sun,close,precise;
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
            if(count++==0)box=b;else box.Encapsulate(b);
        }
    }

    public Ornaments(Transform parent,Camera lens,FourthGround ground){
        owner=parent;this.lens=lens;this.ground=ground??throw new ArgumentNullException(nameof(ground));
        if(!parent||!lens||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
        instanced=SystemInfo.supportsInstancing;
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
        if(p.name is "Fern" or "Coil" or "Glow"){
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
        page.Add(form,p,Planted(p,page.id));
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
            Tuft(Hut,d,"Glow",-2.24f,-2.36f,.8f,50);
            Tuft(Hut,d,"Glow",-1.75f,-2.43f,.41f,109);
            Tuft(Hut,d,"Fern",-1.36f,-3.79f,.69f,48);
            Tuft(Hut,d,"Fern",1.51f,-2.48f,.92f,-76);
            Tuft(Hut,d,"Glow",2.05f,-2.2f,.63f,-20);
            Tuft(Hut,d,"Fortitude",1.13f,-5.18f,.78f,-24);
            Tuft(Hut,d,"Fortitude",1.54f,-4.76f,.65f,137);
            Tuft(Hut,d,"Glow",4.43f,11.16f,.63f,31);
            Tuft(Hut,d,"Fern",6.83f,10.42f,.94f,74);
            Tuft(Hut,d,"Fern",7.3f,10.59f,.55f,-119);
            Tuft(Hut,d,"Fern",-2.28f,23.7f,.63f,65);
            Tuft(Hut,d,"Fortitude",-1.23f,22.49f,.86f,51);
            Tuft(Hut,d,"Fortitude",1.22f,22.63f,.72f,-60);
        }
        if(Contains(Bath)){
            Vector3 d=BathOrigin;
            Tuft(Bath,d,"Glow",2.31f,-4.45f,.81f,-55);
            Tuft(Bath,d,"Glow",2.69f,-4.21f,.5f,-125);
            Tuft(Bath,d,"Fern",3.16f,-4.03f,.71f,124);
            Tuft(Bath,d,"Coil",-4.07f,-2.86f,.68f,49);
            Tuft(Bath,d,"Fern",-4.35f,-3.59f,.66f,128);
            Tuft(Bath,d,"Glow",-2.64f,-4.41f,.82f,63);
        }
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
        traveler=feet;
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
            Graphics.RenderMeshInstanced(in rp,batch.mesh,0,batch.model,batch.count);
            LastDraws++;
        }else{
            for(int i=0;i<batch.count;i++)Graphics.RenderMesh(in rp,batch.mesh,0,batch.model[i]);
            LastDraws+=batch.count;
        }
        batch.count=0;
    }
    void Record(Batch batch,in Instance item){
        if(batch.count==batch.model.Length)Flush(batch,item.art);
        batch.Add(item);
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
        if(kind is not ("Coil" or "Glow" or "Fern" or "Fortitude"))return;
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
    void Draw(ScriptableRenderContext context,Camera camera){
        if(!awake||disposed||camera!=lens||!owner||!owner.gameObject.activeInHierarchy||center<0)return;
        LastDraws=LastVisible=LastNear=LastTriangles=LastCasters=LastShadowTriangles=0;
        Frames++;
        var eye=camera.transform.position;
        Matrix4x4 projection=camera.projectionMatrix;
        GeometryUtility.CalculateFrustumPlanes(projection*camera.worldToCameraMatrix,planes);
        float angle=Abs(projection.m11)*.5f;
        var sun=RenderSettings.sun;
        Vector3 beam=sun?sun.transform.forward:new Vector3(.39f,-.84f,.37f);
        int count=0,desire=0;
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
                if(dist2>limit*limit)continue;
                bool sunlit=dist2<f.sun*f.sun&&(!framed||dist2<60f);
                if(!GeometryUtility.TestPlanesAABB(planes,it.box)){
                    if(sunlit&&InSun(it.box,beam,planes)){
                        Record(f.cast,it);
                        LastShadowTriangles+=f.low;LastCasters++;
                    }
                    continue;
                }
                float depth=camera.orthographic?1:Max(.04f,(it.focus-eye).magnitude);
                float coverage=it.detail*Clamp(angle,.68f,1.72f)/depth;
                float priority=coverage*it.weight*(it.high?1.143f:1);
                queue[count]=new Target{page=page,id=j,priority=priority,sun=sunlit,
                    close=dist2<42.25f&&depth<11.5f};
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
        // Keep every visible silhouette. The largest visual gain wins the
        // detail budget; hysteresis prevents a pair of trees fighting for it.
        for(int j=0;j<desire;j++){
            ref var t=ref queue[ranked[j]];
            var f=t.page.items[t.id].art;
            int d=f.high-f.low;
            if(LastTriangles+d<=home){
                t.near=true;
                LastTriangles+=d;
                // Keep contact shadows and all indoor architecture at full
                // quality. Tall distant crowns need only their low shadow.
                if(t.sun&&t.close&&(LastShadowTriangles+d<=lightBudget||room&&f.id=="Hideout")){
                    t.precise=true;
                    LastShadowTriangles+=d;
                }
            }
        }
        for(int j=0;j<count;j++){
            ref var t=ref queue[j];
            ref var item=ref t.page.items[t.id];
            var f=item.art;
            item.high=t.near;
            var display=item;
            if(t.close)ClearFronds(ref display,eye);
            if(t.near){
                LastNear++;
                Record(t.precise?f.near:f.uncoupled,display);
                if(t.sun&&!t.precise)Record(f.cast,item);
            }else Record(t.sun?f.mid:f.far,display);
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
