using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// The wall is a height field on a cylinder, never a stack of overlapping
// shells. The editor bakes the radial relief and the road clearances once.
// At runtime the GPU bends a few shared patches around the loaded shaft.
public sealed class FaultWall : IDisposable {
    public const int Budget=168000;
    public const float NearLimit=132,MiddleLimit=255,FarLimit=345;
    public const int Arcs=12, Bands=45, Bottom=-3072, Height=128, Width=12, Steps=16;
    public const int MapX=2*Arcs*Width, MapY=2*Bands*Steps+1;
    public const int Regions=5, Variants=3;
    const string Home="LayerSky/";
    const int Shell=Regions*Variants*3;
    readonly int Cell=Shader.PropertyToID("_FaultCell");
    public static string Key(int region,int type,int lod)=>"Fault"+region+type+lod;
    public static int Region(int row) {
        int y=Bottom+(row*Height+Height/2);
        return y>=1984?0:y>=-128?1:y>=-1536?2:y>=-2944?3:4;
    }
    public static int Variant(int row,int arc)=>(arc+(row*7)%11+arc/4)%Variants;
    public static int First(int row,int arc)=>3*(Region(row)*Variants+Variant(row,arc));
    public int Triangles {get;private set;}
    public int Draws {get;private set;}
    public int Blends {get;private set;}
    public int Instant {get;private set;}
    int stamp;
    readonly int Pair=Shader.PropertyToID("_ReliefPair");
    bool disposed;
    readonly LowerAbyss lower;
    public int RootDraws=>lower.Draws;
    public int RootTriangles=>lower.Triangles;
    readonly Transform stage;
    readonly Camera lens;
    readonly Material material;
    readonly MaterialPropertyBlock layout=new MaterialPropertyBlock();
    readonly Plane[] planes=new Plane[6];
    readonly Mesh[] library=new Mesh[Shell+1];
    readonly int[] faces=new int[Shell+1];
    readonly List<Plate> pool=new List<Plate>(106);
    readonly Slab[] fixedSlabs=new Slab[Arcs*Bands], used=new Slab[Arcs*Bands];
    sealed class Plate{
        public readonly MeshFilter filter;
        public readonly MeshRenderer surface;
        public int last=-1;
        public float fraction;
        public Plate(Transform root,Material material){
            GameObject g=new GameObject("Contoured rim");
            g.hideFlags=HideFlags.DontSave;
            g.transform.SetParent(root,false);
            filter=g.AddComponent<MeshFilter>();
            surface=g.AddComponent<MeshRenderer>();
            surface.sharedMaterial=material;
            surface.shadowCastingMode=ShadowCastingMode.Off;
            surface.receiveShadows=false;
            surface.lightProbeUsage=LightProbeUsage.Off;
            surface.reflectionProbeUsage=ReflectionProbeUsage.Off;
            surface.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        }
    }
    sealed class Slab:IComparable<Slab> {
        public readonly int id,arc,row,mesh;
        public readonly Bounds bounds;
        public readonly Vector4 control;
        public readonly Vector3 normal;
        public float distance;
        public DetailBlend phase;
        public int requested;
        public int CompareTo(Slab other){
            int test=distance.CompareTo(other.distance);
            return test==0?id.CompareTo(other.id):test;
        }
        public Slab(int i){
            id=i;arc=id%Arcs;row=id/Arcs;
            float yaw=2*PI*(arc+.5f)/Arcs;
            normal=new Vector3(Cos(yaw),0,Sin(yaw));
            float y=Bottom+(row+.5f)*Height;
            bool neck=y>1960;
            float centre=neck?197:y< -2780?269:251;
            Vector3 p=normal*centre+Vector3.up*y;
            float radial=neck?124:88;
            float lateral=y< -2900?126:108;
            bounds=new Bounds(p,new Vector3(
                2*(Abs(normal.x)*radial+Abs(normal.z)*lateral),254,
                2*(Abs(normal.z)*radial+Abs(normal.x)*lateral)));
            mesh=First(row,arc);
            control=new Vector4(arc,row,((i*1571+541)%107)/107f,((i*71+311)%839)/839f);
        }
        public void Rate(Vector3 eye) {
            Vector3 d=eye-bounds.center;
            float along=Max(0,Abs(normal.x*d.z-normal.z*d.x)-70);
            float h=Max(0,Abs(d.y)-64);
            float w=Max(0,Abs(Vector3.Dot(normal,d))-18);
            distance=Sqrt(along*along+h*h+w*w);
        }
    }
    void Load(string label,int index){
        var mesh=Resources.Load<Mesh>(Home+label);
        if(!mesh)throw new InvalidOperationException("Missing "+Home+label+". Run LayerSkyBuild.Build()");
        library[index]=mesh;
        faces[index]=checked((int)(mesh.GetIndexCount(0)/3));
    }
    public FaultWall(Transform parent,Camera lens){
        this.lens=lens;
        material=Resources.Load<Material>(Home+"Fault");
        if(!material)throw new InvalidOperationException("Fault material is missing. Run LayerSkyBuild.Build()");
        Load("FaultShell",Shell);
        for(int region=0;region<Regions;region++)
            for(int type=0;type<Variants;type++)
                for(int lod=0;lod<3;lod++)Load(Key(region,type,lod),3*(region*Variants+type)+lod);
        for(int k=0;k<fixedSlabs.Length;k++)fixedSlabs[k]=new Slab(k);
        stage=new GameObject("The great fault • exposed strata").transform;
        stage.gameObject.hideFlags=HideFlags.DontSave;
        stage.SetParent(parent,false);
        try { lower=new LowerAbyss(stage); }
        catch { Dispose();throw; }
    }
    int Detail(Slab s,int room) {
        float d=s.distance;
        int choice=d<NearLimit?0:d<MiddleLimit?1:d<FarLimit?2:3;
        while(choice<3){
            int index=s.mesh+choice;
            if(faces[index]<=room)return index;
            choice++;
        }
        return Shell;
    }
    void Submit(int slot,Slab s,int key,float fraction){
        if(slot>=pool.Count)pool.Add(new Plate(stage,material));
        var plate=pool[slot];
        if(plate.last!=s.id||plate.fraction!=fraction){
            if(plate.last!=s.id)plate.filter.transform.position=s.bounds.center;
            layout.SetVector(Cell,s.control);
            layout.SetFloat(Pair,fraction);
            plate.surface.SetPropertyBlock(layout);
            plate.last=s.id;
            plate.fraction=fraction;
        }
        if(plate.filter.sharedMesh!=library[key])plate.filter.sharedMesh=library[key];
        if(!plate.surface.enabled)plate.surface.enabled=true;
    }
    public void Tick(Vector3 feet,float station,float time) {
        if(disposed||!stage||!lens)return;
        Vector3 eye=lens.transform.position;
        GeometryUtility.CalculateFrustumPlanes(lens,planes);
        int count=0;
        // Only blocks touching this camera can submit draws. The inactive
        // pool retains shared meshes, never an entire duplicate wall.
        for(int k=0;k<fixedSlabs.Length;k++){
            Slab s=fixedSlabs[k];
            if(!GeometryUtility.TestPlanesAABB(planes,s.bounds))continue;
            s.Rate(eye);
            used[count++]=s;
        }
        Array.Sort(used,0,count);
        lower.Tick(planes,eye,Min(56000,Budget-count*faces[Shell]));
        int triangles=lower.Triangles;
        // The distance sort can reshuffle every frame. Keep the history on
        // its geological patch and budget the final shells before spare draws.
        int overlap=Min(20100,Max(0,Budget-triangles-count*faces[Shell]));
        for(int i=0;i<count;i++){
            Slab s=used[i];
            int available=Budget-triangles-overlap-(count-i-1)*faces[Shell];
            s.requested=Detail(s,available);
            triangles+=faces[s.requested];
        }
        stamp++;
        Blends=Instant=0;
        int slot=0;
        for(int i=0;i<count;i++){
            Slab s=used[i];
            float mix=s.phase.Select(s.requested,stamp,time,out int old,.53f);
            if(mix!=0){
                if(triangles+faces[old]<=Budget){
                    Submit(slot++,s,old,-mix);
                    triangles+=faces[old];
                    Blends++;
                }else{
                    s.phase.Settle(s.requested);
                    mix=0;
                    Instant++;
                }
            }
            Submit(slot++,s,s.requested,mix);
        }
        for(int k=slot;k<Draws;k++)pool[k].surface.enabled=false;
        Triangles=triangles;Draws=slot;
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        lower?.Dispose();
        if(!stage)return;
        stage.gameObject.SetActive(false);
        if(Application.isPlaying)UnityEngine.Object.Destroy(stage.gameObject);
        else UnityEngine.Object.DestroyImmediate(stage.gameObject);
    }
}
