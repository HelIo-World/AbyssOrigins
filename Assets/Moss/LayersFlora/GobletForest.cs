using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// Linked crowns and the separately authored trunk bands meet in world space.
// Draw only the active vertical slice. No per-frame service objects or meshes.
public sealed partial class GobletForest : IDisposable
{
    public const int TriangleLimit=470000;
    const float Range=391,Range2=Range*Range;
    const int PlumeCount=LayerSky.PlumeLimit;
    const int Rungs=12;
    static readonly Vector3[] Apron={
        new Vector3(0,-38.14f,-11.745f),new Vector3(11.914f,-31.428f,2.388f),
        new Vector3(-12.154f,-34.631f,2.985f),new Vector3(-3.683f,-39.224f,11.225f)
    };
    readonly Transform owner;
    readonly Camera camera;
    readonly FourthPlants book;
    readonly Plane[] frustum=new Plane[6];
    readonly int[] unit=new int[Rungs],drawCount=new int[Rungs],cost;
    // Each instance carries four spill limits and up to two foam centres.
    // Reuse one allocation for every level. Slice a large view before the
    // renderer needs to split an instance array behind our back.
    const int Packet=128;
    const float ProjectedEdge=.443f,WideLimit=1.41f;
    const float HoldRadius=1.107f,KeepBrush=.138f;
    static readonly int Drops=Shader.PropertyToID("_CupStops"),
        Breakers=Shader.PropertyToID("_CupWash"),Ripples=Shader.PropertyToID("_CupWake");
    readonly MaterialPropertyBlock water=new MaterialPropertyBlock();
    readonly int[][] draws=new int[Rungs][];
    readonly float[][] fractions=new float[Rungs][];
    readonly float[] masks=new float[Packet];
    float clock;
    public int Blends{get;private set;}
    public int Instant{get;private set;}
    readonly Matrix4x4[] batch=new Matrix4x4[Packet];
    readonly Vector4[] drop=new Vector4[Packet],wash=new Vector4[Packet],wake=new Vector4[Packet];
    readonly Bounds[] stems;
    readonly Head[] trees;
    readonly Mesh[] assets=new Mesh[Rungs];
    // One runner-up makes the weakest allocated source reach zero before
    // another source can replace it, even at a crowded group of falls.
    readonly Mist[] vapour=new Mist[PlumeCount+1];
    readonly Detail[] targets;
    bool disposed,ready;
    public int LastTriangles{get;private set;}
    public int LastDraws{get;private set;}
    public int LastCrowns{get;private set;}
    public int LastNear{get;private set;}
    public int LastMid{get;private set;}
    public int LastClose{get;private set;}
    public int LastBands{get;private set;}
    public int LastSprays{get;private set;}
    public int MaximumCost{get;private set;}
    public int Frames{get;private set;}
    struct Head {
        public Matrix4x4 matrix;
        public Bounds box;
        public Vector3 rim,outlet;
        public Vector4 stops,wash,wake;
        public float mark;
        public float spread,radius,priority;
        public int form,last;
        public DetailBlend phase;
        public bool bank;
    }
    struct Mist {
        public Vector3 at;
        public float score,radius,wet;
    }
    struct Detail {
        public int id,lod,goal;
        public float priority;
    }
    public GobletForest(Transform parent,Camera lens){
        owner=parent;
        camera=lens;
        if(!parent||!lens||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
        book=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        if(!book||!book.crownPaint||book.cups==null||book.cups.Length==0||book.table==null||book.stems==null||
                book.table.Length!=9||book.stems.Length==0)
            throw new InvalidOperationException("Missing rainwood. Run LayersFloraBuild.Build().");
        if(book.cups.Length>1023)throw new ArgumentException("Split the crown batches when extending the grove.");
        trees=new Head[book.cups.Length];
        targets=new Detail[trees.Length];
        stems=new Bounds[book.stems.Length];
        cost=new int[stems.Length];
        for(int i=0;i<stems.Length;i++){
            Mesh m=book.stems[i];
            cost[i]=(int)m.GetIndexCount(0)/3;
            stems[i]=m.bounds;
        }
        for(int k=0;k<Rungs;k++){
            assets[k]=k<9?book.table[k]:
                book.principal!=null&&book.principal.Length==3?book.principal[k-9]:book.table[(k-9)*3];
            unit[k]=(int)assets[k].GetIndexCount(0)/3;
            draws[k]=new int[trees.Length];
            fractions[k]=new float[trees.Length];
        }
        for(int j=0;j<trees.Length;j++){
            var item=book.cups[j];
            int slot=item.kind*3;
            ref Head h=ref trees[j];
            h.form=slot;
            h.bank=item.family>=12;
            h.last=2;
            h.rim=new Vector3(item.x,item.y,item.z);
            var rotation=Quaternion.Euler(0,item.yaw,0);
            h.matrix=Matrix4x4.TRS(h.rim,rotation,new Vector3(item.sx,item.sy,item.sz));
            var box=book.table[slot].bounds;
            box.Encapsulate(book.table[slot+1].bounds);
            box.Encapsulate(book.table[slot+2].bounds);
            if(h.bank)box.Encapsulate(assets[9+item.kind].bounds);
            var lo=box.min;var hi=box.max;
            h.box=new Bounds(h.rim,Vector3.zero);
            for(int k=0;k<8;k++){
                var q=new Vector3((k&1)==0?lo.x:hi.x,(k&2)==0?lo.y:hi.y,(k&4)==0?lo.z:hi.z);
                h.box.Encapsulate(h.matrix.MultiplyPoint3x4(q));
            }
            h.box.Expand(2.2f);
            h.radius=Max(box.extents.x*item.sx,box.extents.z*item.sz);
            h.priority=1f/Clamp(.77f+.016f*h.radius,.8f,1.14f);
            h.outlet=h.matrix.MultiplyPoint3x4(Apron[(j*7+item.family)&3]);
            h.spread=Clamp(.821f*h.radius,2.87f,15.9f);
        }
        if(book.rain!=null)foreach(var landing in book.rain){
            ref Head h=ref trees[landing.source];
            h.stops[landing.lane]=landing.depth;
            var hit=new Vector3(landing.x,landing.y,landing.z);
            if(h.mark<=landing.radius){
                h.mark=landing.radius;
                h.outlet=hit;
            }
            if(landing.radius<=0)continue;
            ref Head deck=ref trees[landing.deck];
            Vector4 foam=new Vector4(hit.x,hit.y,hit.z,1f/landing.radius);
            if(deck.wash.w<=0)deck.wash=foam;
            else deck.wake=foam;
        }
        RenderPipelineManager.beginCameraRendering+=Draw;
    }
    // The impact belongs to the waterfall, not the viewing cone. Use the
    // traveler's location even while the orbit boom swings around a corner.
    // Never vary physical size: the shader also derives particle age from it.
    public void Tick(Vector3 feet,float station,float time,LayerSky sky){
        if(disposed||trees==null||!camera||!owner)return;
        ready=true;clock=time;
        LastSprays=0;
        if(sky==null||!owner.gameObject.activeInHierarchy||feet.y>2270||feet.y< -1290)return;
        int count=0;
        for(int j=0;j<trees.Length;j++){
            ref Head h=ref trees[j];
            if(h.form!=0||Abs(h.outlet.y-feet.y)>221)continue;
            float d2=(h.outlet-feet).sqrMagnitude;
            if(d2>=221*221)continue;
            float d=Sqrt(d2);
            float wet=SmoothStep(0,1,InverseLerp(221,161,d));
            float score=h.spread*wet*(h.mark>0?1.26f:1f)/(14+d);
            int k=count;
            if(k==vapour.Length&&score<=vapour[k-1].score)continue;
            while(k>0&&score>vapour[k-1].score){
                if(k<vapour.Length)vapour[k]=vapour[k-1];
                --k;
            }
            vapour[k]=new Mist{at=h.outlet,score=score,radius=h.spread,wet=wet};
            count=Min(count+1,vapour.Length);
        }
        float edge=count>PlumeCount?vapour[PlumeCount].score:0;
        for(int i=0;i<Min(PlumeCount,count);i++){
            ref Mist plume=ref vapour[i];
            // Only opacity varies on the physical fringe or across capacity.
            // Equal priorities have equal weight, independent of sorting.
            float weight=plume.wet*SmoothStep(0,1,(plume.score-edge)/Max(.004f,.22f*plume.score));
            if(weight<=.0001f)continue;
            sky.Mist(plume.at,plume.radius,weight);
            LastSprays++;
        }
    }
    void Draw(ScriptableRenderContext context,Camera lens){
        if(disposed||!ready||camera!=lens||!owner||!owner.gameObject.activeInHierarchy)return;
        Frames++;
        Instant=Blends=0;
        LastTriangles=LastCrowns=LastDraws=LastBands=LastNear=LastMid=LastClose=0;
        var eye=lens.transform.position;
        if(eye.y< -1520||eye.y>2370)return;
        GeometryUtility.CalculateFrustumPlanes(lens.projectionMatrix*lens.worldToCameraMatrix,frustum);
        Array.Clear(drawCount,0,drawCount.Length);
        var cmd=new RenderParams(book.crownPaint){
            camera=lens,layer=owner.gameObject.layer,receiveShadows=false,
            shadowCastingMode=ShadowCastingMode.Off,
            lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
            worldBounds=new Bounds(eye,Vector3.one*(Range*2+120))
        };
        int tally=0;
        for(int k=0;k<stems.Length;k++){
            if(stems[k].SqrDistance(eye)>Range2||!GeometryUtility.TestPlanesAABB(frustum,stems[k]))continue;
            Graphics.RenderMesh(in cmd,book.stems[k],0,Matrix4x4.identity);
            LastBands++;
            tally+=cost[k];
        }
        LastDraws=LastBands;
        // Film the same detail at a comparable on-screen size. Wide lenses
        // make more crowns visible while shrinking each distant silhouette.
        float projection=lens.orthographic?1f:
            Clamp(Tan(lens.fieldOfView*Deg2Rad*.5f)/ProjectedEdge,1f,WideLimit);
        int count=0;
        for(int j=0;j<trees.Length;j++){
            ref Head h=ref trees[j];
            if(Abs(h.box.center.y-eye.y)>Range+h.box.extents.y||h.box.SqrDistance(eye)>Range2||
                !GeometryUtility.TestPlanesAABB(frustum,h.box))continue;
            Vector3 delta=h.rim-eye;
            float horizontal=Max(0,Sqrt(delta.x*delta.x+delta.z*delta.z)-h.radius*.7f);
            float vertical=Max(0,Max(eye.y-h.box.max.y,h.box.min.y-eye.y));
            float dist=Sqrt(horizontal*horizontal+vertical*vertical)*h.priority*projection;
            // Stay in the current detail level while moving along the boundary.
            int goal=dist<(h.last<=0?106:99)?0:dist<(h.last<2?181:171)?1:2;
            // A full brush pass is valuable within a few cap diameters.
            // Resolve this against the pool, not the base of its long stem.
            float pressure=h.bank?delta.magnitude/Clamp(h.radius*3.88f,14,46):2f;
            if(pressure<(h.last<0?HoldRadius:1f))goal=-1;
            float priority=goal<0?pressure-(h.last<0?KeepBrush:0f):
                dist-(h.last<0?9f:h.last==0?4f:h.last==1?2f:0f);
            int i=count++;
            while(i>0&&targets[i-1].priority>priority){targets[i]=targets[i-1];--i;}
            targets[i]=new Detail{id=j,lod=2,goal=goal,priority=priority};
            tally+=unit[h.form+2];
        }
        // Keep the silhouettes first. Reserve the nearest exposed lip for
        // a full-resolution view before fitting mid-distance and far meshes.
        for(int i=0;i<count;i++){
            ref Detail target=ref targets[i];
            if(target.goal>=0)continue;
            int form=trees[target.id].form;
            int added=unit[9+form/3]-unit[form+2];
            if(tally+added>TriangleLimit-32600)continue;
            target.lod=-1;
            tally+=added;
            break;
        }
        for(int lod=1;lod>=0;--lod)for(int i=0;i<count;i++){
            ref Detail choice=ref targets[i];
            if(choice.goal>lod||choice.lod!=lod+1)continue;
            int form=trees[choice.id].form;
            int added=unit[form+lod]-unit[form+choice.lod];
            if(tally+added>TriangleLimit)continue;
            choice.lod=lod;
            tally+=added;
        }
        for(int i=0;i<count;i++){
            ref Detail choice=ref targets[i];
            ref Head h=ref trees[choice.id];
            int key=choice.lod<0?9+h.form/3:h.form+choice.lod;
            h.last=choice.lod;
            if(choice.lod==0)LastNear++;
            if(choice.lod<0)LastClose++;
            if(choice.lod==1)LastMid++;
            float amount=h.phase.Select(key,Frames,clock,out int other,.48f);
            if(amount!=0){
                if(tally+unit[other]<=TriangleLimit){
                    fractions[other][drawCount[other]]=-amount;
                    draws[other][drawCount[other]++]=choice.id;
                    tally+=unit[other];
                    Blends++;
                }else{
                    h.phase.Settle(key);
                    amount=0;
                    Instant++;
                }
            }
            fractions[key][drawCount[key]]=amount;
            draws[key][drawCount[key]++]=choice.id;
        }
        for(int i=0;i<Rungs;i++)for(int k=0;k<drawCount[i];k+=Packet){
            int n=Min(drawCount[i]-k,Packet);
            for(int j=0;j<n;j++){
                ref Head h=ref trees[draws[i][k+j]];
                batch[j]=h.matrix;
                masks[j]=fractions[i][k+j];
                drop[j]=h.stops;
                wash[j]=h.wash;
                wake[j]=h.wake;
            }
            water.SetFloatArray(DetailBlend.Property,masks);
            water.SetVectorArray(Drops,drop);
            water.SetVectorArray(Breakers,wash);
            water.SetVectorArray(Ripples,wake);
            cmd.matProps=water;
            Graphics.RenderMeshInstanced(in cmd,assets[i],0,batch,n);
            LastDraws++;
        }
        LastCrowns=count;
        LastTriangles=tally;
        MaximumCost=Max(MaximumCost,tally);
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        RenderPipelineManager.beginCameraRendering-=Draw;
    }
}