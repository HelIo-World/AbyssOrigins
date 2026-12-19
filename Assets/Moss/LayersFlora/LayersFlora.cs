using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// No per-plant objects or colliders. The CPU streams soil once; a camera
// dispatch chooses the same anchored plants at changing distances and wind.
public sealed class LayersFlora : IDisposable
{
    static class Slot {
        public static readonly int Land=Shader.PropertyToID("_Land"),
            Cells=Shader.PropertyToID("_Cells"),Start=Shader.PropertyToID("_StartCell"),
            Camera=Shader.PropertyToID("_Observer"),Floor=Shader.PropertyToID("_Walking"),
            Bounds=Shader.PropertyToID("_Edges"),Group=Shader.PropertyToID("_Family"),
            Hold=Shader.PropertyToID("_Growth"),Stops=Shader.PropertyToID("_Stops"),
            Scroll=Shader.PropertyToID("_Hour"),Changes=Shader.PropertyToID("_Changes"),
            Updates=Shader.PropertyToID("_Updates"),TargetSoil=Shader.PropertyToID("_TargetSoil");
        public static readonly int[] Target={Shader.PropertyToID("_Precise"),
            Shader.PropertyToID("_Simple"),Shader.PropertyToID("_Slight")};
    }
    // Height and fertility of a single ground corner per element.
    readonly Camera camera;
    readonly Transform owner;
    readonly FourthPlants book;
    readonly FourthBeds grid=new FourthBeds();
    readonly Windward flocks;
    FrostGlen scree;
    public int ColdBlends=>scree?.Blends??0;
    public int ColdInstant=>scree?.Instant??0;
    public int ColdDraws=>scree?.Draws??0;
    public int ColdTriangles=>scree?.Triangles??0;
    public int ColdPieces=>scree?.Count??0;
    public int FlyingBirds=>flocks?.Birds??0;
    public int GardenInsects=>flocks?.Lanterns??0;
    public int FlightDraws{get;private set;}
    readonly FourthBeds.Shift upload;
    readonly FourthBeds.Batch batch;
    public int UpdatedSamples=>batch?.count??0;
    readonly Vector4[] visible=new Vector4[FourthBeds.Max*FourthPlants.Count];
    readonly int[] seen=new int[FourthPlants.Count];
    readonly Plane[] frustum=new Plane[6];
    readonly Vector4[] planes=new Vector4[6];
    readonly LeafShade shade;
    readonly Crop[] crops=new Crop[FourthPlants.Count];
    readonly GraphicsBuffer points,cells,staging;
    readonly ComputeShader seed;
    readonly int small,detail,scatter;
    int frame;
    float clock;
    Vector3 player;
    bool planted,disposed;
    public FourthBeds Ground=>grid;
    public int SurfaceDraws {get;private set;}
    public int ActiveTiles {get;private set;}
    public int SubmittedCells {get;private set;}
    public int Renders=>frame;
    const int Meadow=1<<7;
    const int Wood=(1<<2)|(1<<3)|(1<<4);
    struct Limits {
        public float near,mid,end;
        public int blocks,sites;
        public Limits(int b,float n,float m,float e,int mask=0x7fe){blocks=b;near=n;mid=m;end=e;sites=mask;}
    }
    static readonly Limits[] flora={
        new Limits(4,2.67f,7.23f,21.6f), // 64 tufts per square metre
        new Limits(4,2.09f,6.73f,75.4f,Meadow|Wood),
        new Limits(2,3.14f,6.73f,15.8f),
        new Limits(1,5.2f,9.5f,22.5f,Meadow|Wood|(1<<8)),
        new Limits(1,3.2f,7.61f,14f,Meadow|Wood),
        new Limits(1,3.6f,7.77f,19.2f),
        new Limits(1,5.65f,13f,27.7f),
        new Limits(1,5.01f,11f,26f),
        new Limits(1,4.4f,8.5f,21.5f,Meadow|Wood),
        new Limits(2,2.55f,4.9f,10.9f,Meadow|Wood|(1<<8)),
        new Limits(1,3.7f,7.4f,17.5f,Meadow|Wood|(1<<8)),
    };
    sealed class Crop : IDisposable {
        public readonly GraphicsBuffer[] output=new GraphicsBuffer[3];
        public readonly MaterialPropertyBlock[] props=new MaterialPropertyBlock[3];
        public readonly GraphicsBuffer indirect;
        public readonly int argsStride;
        public readonly int[] capacity=new int[3];
        static int Capacity(float radius,float density) {
            // World-space disk bound inflated by the diagonal of a jitter cell.
            float r=radius+1.52f/Sqrt(density);
            return CeilToInt(PI*r*r*density);
        }
        public Crop(int id,Mesh[] meshes){
            var band=flora[id];
            var args=new GraphicsBuffer.IndirectDrawIndexedArgs[3];
            for(int i=0;i<3;i++){
                // The last outgoing plant can be at 1.091 x 1.09 times
                // the nominal radius. Both meshes share that fringe.
                float radius=i==0?band.near*1.20f:i==1?band.mid*1.20f:band.end;
                float per=4*band.blocks*band.blocks;
                int limit=Capacity(radius,per);
                if(i==2&&id==1){
                    // Overestimate full disks rather than assuming the camera
                    // will only see a wedge. See the nested ranks in Seedhead.
                    limit=Capacity(16,64)+Capacity(25,16)+Capacity(42,4)+Capacity(54,2)+Capacity(band.end,1);
                }
                if(i==2&&id==0)limit=Capacity(12,64)+Capacity(band.end,16);
                capacity[i]=limit;
                var mesh=meshes[id*3+i];
                args[i]=new GraphicsBuffer.IndirectDrawIndexedArgs{
                    indexCountPerInstance=mesh.GetIndexCount(0),
                    startIndex=mesh.GetIndexStart(0),baseVertexIndex=(uint)mesh.GetBaseVertex(0)
                };
                output[i]=new GraphicsBuffer(GraphicsBuffer.Target.Append,limit,32){name="Fourth/Canopy "+mesh.name};
                props[i]=new MaterialPropertyBlock();
                props[i].SetBuffer(Slot.Hold,output[i]);
                props[i].SetFloat(Slot.Group,id);
            }
            argsStride=GraphicsBuffer.IndirectDrawIndexedArgs.size;
            indirect=new GraphicsBuffer(GraphicsBuffer.Target.IndirectArguments,3,argsStride){name="Fourth/Draw "+id};
            indirect.SetData(args);
        }
        public void Dispose(){
            foreach(var list in output)list?.Dispose();
            indirect?.Dispose();
        }
    }

    public LayersFlora(Transform parent,Camera lens):this(parent,lens,null){}
    internal LayersFlora(Transform parent,Camera lens,Action<LeafShade,Vector3> footprints){
        owner=parent;
        camera=lens;
        if(!lens||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
        book=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        if(!book||!book.divide||!book.dye||book.varieties==null||book.varieties.Length!=flora.Length*3)
            throw new InvalidOperationException("Build the layer-four herbarium with LayersFloraBuild.Build().");
        if(!SystemInfo.supportsComputeShaders||!SystemInfo.supportsInstancing){
            Debug.LogWarning("Fourth-layer ground cover needs GPU instancing and compute shaders.");
            return;
        }
        flocks=new Windward(book);
        if(book.rimePaint&&book.rime?.Length==FrostGlen.Roles*2&&book.frost?.Length>4)
            scree=new FrostGlen(book);
        seed=book.divide;
        small=seed.FindKernel("Thickets");detail=seed.FindKernel("Sow");
        scatter=seed.FindKernel("Scatter");
        batch=new FourthBeds.Batch();
        upload=batch.Push;
        try {
            shade=new LeafShade(seed,footprints);
            staging=new GraphicsBuffer(GraphicsBuffer.Target.Structured,batch.points.Length,16){name="Fourth/Updates"};
            points=new GraphicsBuffer(GraphicsBuffer.Target.Structured,FourthBeds.Max*FourthBeds.Block,16){name="Fourth/Soil"};
            cells=new GraphicsBuffer(GraphicsBuffer.Target.Structured,visible.Length,16){name="Fourth/Beds"};
            for(int k=0;k<crops.Length;k++)crops[k]=new Crop(k,book.varieties);
            RenderPipelineManager.beginCameraRendering+=Draw;
        }catch{Dispose();throw;}
    }
#if UNITY_EDITOR
    // Fixed-step motion checks should exercise the same upload limits as play.
    public bool PreviewStreaming { get; set; }
#endif
    public void Tick(Vector3 feet,float time,IFourthSoil ground){
        if(disposed||points==null||!camera)return;
        planted=ground!=null;
        if(!planted)return;
        player=feet;clock=time;
        int budget=grid.PlotCount==0?11000:2540;
#if UNITY_EDITOR
        if(!Application.isPlaying&&!PreviewStreaming)budget=int.MaxValue;
#endif
        batch.count=0;
        grid.Tick(feet,ground,upload,budget);
        if(batch.count==0)return;
        // One CPU upload on streaming frames, none while stationary. Scatter
        // only the exact changed corners in GPU memory, preserving older tiles.
        staging.SetData(batch.points,0,0,batch.count);
        seed.SetInt(Slot.Changes,batch.count);
        seed.SetBuffer(scatter,Slot.Updates,staging);
        seed.SetBuffer(scatter,Slot.TargetSoil,points);
        seed.Dispatch(scatter,(batch.count+63)/64,1,1);
    }
    void Draw(ScriptableRenderContext context,Camera lens){
        if(disposed||!planted||!owner||!owner.gameObject.activeInHierarchy||lens!=camera||!seed)return;
        frame++;
        FlightDraws=SurfaceDraws=ActiveTiles=SubmittedCells=0;
        var eye=lens.transform.position;
        var clip=lens.projectionMatrix*lens.worldToCameraMatrix;
        GeometryUtility.CalculateFrustumPlanes(clip,frustum);
        for(int i=0;i<6;i++){
            var p=frustum[i];
            planes[i]=new Vector4(p.normal.x,p.normal.y,p.normal.z,p.distance);
        }
        Array.Clear(seen,0,seen.Length);
        for(int i=0;i<grid.PlotCount;i++){
            ref var t=ref grid.tiles[grid.around[i]];
            if(t.sites==0||!GeometryUtility.TestPlanesAABB(frustum,t.box))continue;
            float distance=t.box.SqrDistance(eye);
            if(distance>76f*76f)continue;
            ActiveTiles++;
            var at=new Vector4(4*t.x,4*t.z,t.Slot*FourthBeds.Block,t.divisions);
            for(int j=0;j<flora.Length;j++){
                var band=flora[j];
                if((t.sites&band.sites)==0||distance>band.end*band.end)continue;
                if(distance>26*26&&(t.sites&Meadow)==0&&j==1)continue;
                visible[j*FourthBeds.Max+seen[j]++]=at;
            }
        }
        // Compact the disjoint species ranges from left to right. Submit
        // once before any kernel reads this buffer; no write-after-read stalls.
        for(int j=0;j<seen.Length;j++){
            if(seen[j]==0)continue;
            int start=j*FourthBeds.Max;
            if(start!=SubmittedCells)Array.Copy(visible,start,visible,SubmittedCells,seen[j]);
            SubmittedCells+=seen[j];
        }
        if(SubmittedCells>0)cells.SetData(visible,0,0,SubmittedCells);
        seed.SetVector(Slot.Camera,eye);
        seed.SetVector(Slot.Floor,player);
        seed.SetFloat(Slot.Scroll,clock);
        seed.SetVectorArray(Slot.Bounds,planes);
        for(int k=0;k<2;k++){
            int kernel=k==0?detail:small;
            seed.SetBuffer(kernel,Slot.Land,points);
            seed.SetBuffer(kernel,Slot.Cells,cells);
        }
        var draw=new RenderParams(book.dye){
            camera=lens,layer=owner.gameObject.layer,receiveShadows=true,
            shadowCastingMode=ShadowCastingMode.Off,
            lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
            worldBounds=new Bounds(eye,Vector3.one*162)
        };
        shade.Start(eye,detail,small);
        int offset=0;
        for(int j=0;j<flora.Length;j++){
            var band=flora[j];var stock=crops[j];
            if(seen[j]<=0)continue;
            int kernel=band.blocks>1?detail:small;
            seed.SetInt(Slot.Start,offset);seed.SetInt(Slot.Group,j);
            offset+=seen[j];
            seed.SetVector(Slot.Stops,new Vector4(band.near,band.mid,band.end,band.blocks*8));
            for(int i=0;i<3;i++){
                stock.output[i].SetCounterValue(0);
                seed.SetBuffer(kernel,Slot.Target[i],stock.output[i]);
            }
            seed.Dispatch(kernel,seen[j],band.blocks,band.blocks);
            for(int i=0;i<3;i++){
                GraphicsBuffer.CopyCount(stock.output[i],stock.indirect,i*stock.argsStride+4);
                draw.matProps=stock.props[i];
                Graphics.RenderMeshIndirect(in draw,book.varieties[j*3+i],stock.indirect,1,i);
                SurfaceDraws++;
            }
        }
        shade.Finish();
        scree?.Draw(ref draw,eye,frustum,clock);
        FlightDraws=flocks.Draw(ref draw,grid,clock,eye,frustum);
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;planted=false;scree=null;
        RenderPipelineManager.beginCameraRendering-=Draw;
        foreach(var crop in crops)crop?.Dispose();
        shade?.Dispose();
        staging?.Dispose();cells?.Dispose();points?.Dispose();
    }
}