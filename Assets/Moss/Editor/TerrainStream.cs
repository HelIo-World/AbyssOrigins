// Editor-only prototype. Nothing is registered until a batch review explicitly
// enters this scope. The original scene mesh stays referenced for A/B and restore.
using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Threading.Tasks;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using Clock=System.Diagnostics.Stopwatch;
using Object=UnityEngine.Object;

public sealed class TerrainStream : IDisposable {
    const int LoaderCount=3,MaxUploads=2,UploadBudget=840*1024;
    const int IndexMagic=0x31525356; // VSR1
    public const string Cache="TempBuild/TerrainStream";
    readonly Camera lens;
    readonly Sunwell well;
    readonly MeshFilter original;
    readonly MeshRenderer source;
    readonly MeshFilter[] saved,mirrors;
    readonly MeshRenderer[] depth;
    readonly Plane[] planes=new Plane[6];
    readonly bool previous,full,trim;
    readonly float range;
    readonly Region[] regions;
    readonly int leafCount;
    readonly List<Task> waiting=new List<Task>(LoaderCount);
    readonly List<Transfer> history=new List<Transfer>(256);
    readonly Func<Sunwell,Camera,MeshRenderer[]> reserve;
    bool installed,disposed;
    int outstanding;
    long totalBytes;
    double spent;
    public int Regions=>regions.Length;
    public int Children=>leafCount;
    public int Submitted{get;private set;}
    public int Finished{get;private set;}
    public int Evicted{get;private set;}
    public int ProxyEvicted{get;private set;}
    public int Cancelled{get;private set;}
    public int ReserveCalls{get;private set;}
    public int Pending=>outstanding;
    public int Uploads{get;private set;}
    public int UploadBytes{get;private set;}
    public long IncomingBytes{get;private set;}
    public long StagingCapacity{get;private set;}
    public long PeakStaging{get;private set;}
    public long PeakResident{get;private set;}
    public long OriginalPayload{get;private set;}
    public long OriginalNative{get;private set;}
    public string Digest{get;private set;}
    public double UploadMS{get;private set;}
    public double ReleaseMS{get;private set;}
    public double ProcessingMS=>spent;
    public double LastMS{get;private set;}
    public bool Ready=>installed;
    public ulong Stamp{get;private set;}
    public bool MaySwitch(){
        if(!installed||full)return false;
        Vector3 eye=lens.transform.position;
        foreach(var r in regions){
            float d=range+(r.show?1.2f:0f);
            bool detailed=r.detail!=null&&(r.show||r.horizon==null);
            if(detailed!=(r.bounds.SqrDistance(eye)<=d*d))return true;
        }
        return false;
    }
    public void Reframe(){
        if(installed)Publish();
    }
    public bool Complete{get;private set;}
    public IReadOnlyList<Transfer> History=>history;
    public Snapshot Current{get;private set;}
    public struct Snapshot {
        public int resident,showing,missing,critical,all,visible,mirror,meshes,draws,reflections;
        public int parents,waitingForParent;
        public long live,proxy,native;
    }
    public sealed class Transfer {
        public int tick,id,bytes;
        public string operation;
        public double workerMS,waitMS,mainMS;
    }
    sealed class Descriptor {
        public int bytes,faces;
        public byte[] hash;
        public string path;
        public Descriptor(BinaryReader r,string path){
            this.path=Path.GetFullPath(path);
            bytes=r.ReadInt32();faces=r.ReadInt32();hash=r.ReadBytes(32);
            if(bytes<40||bytes>UploadBudget||faces<=0||hash.Length!=32)throw new InvalidDataException(path);
        }
    }
    sealed class Region {
        public int id,leaves;
        public Bounds bounds;
        public Descriptor near,far;
        public Group detail,horizon;
        public bool want,show,wantFar,readingFar;
        public float distance;
        public Task<Data> work;
        public long queued;
    }
    sealed class Data {
        public byte[] bytes;
        public double ms;
        public static Data Read(Descriptor info){
            // Runs on a worker. Do not touch Unity objects or graphics APIs.
            long start=Clock.GetTimestamp();
            byte[] raw=File.ReadAllBytes(info.path);
            if(raw.Length!=info.bytes)throw new IOException("Wrong length "+info.path);
            using(var sha=SHA256.Create()){
                byte[] hash=sha.ComputeHash(raw);
                for(int i=0;i<hash.Length;i++)
                    if(hash[i]!=info.hash[i])throw new InvalidDataException("Stale tile "+info.path);
            }
            return new Data{bytes=raw,ms=Elapsed(start)};
        }
    }
    static double Elapsed(long before)=>(Clock.GetTimestamp()-before)*(1000d/Clock.Frequency);
    static Bounds Box(BinaryReader r){
        Vector3 Point()=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        Bounds box=new Bounds();
        box.SetMinMax(Point(),Point());
        box.Expand(.122f);return box;
    }

    static readonly VertexAttributeDescriptor[] format={
        new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),
        new VertexAttributeDescriptor(VertexAttribute.Normal,VertexAttributeFormat.Float32,3),
        new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),
        new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float16,4),
        new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float16,2)
    };
    sealed class Part : IDisposable {
        public MeshFilter filter;
        public MeshRenderer renderer;
        public Mesh mesh;
        public Bounds box,reflection;
        public bool above;
        public int count;
        public long payload,native;
        public void Read(BinaryReader r,byte[] bytes,MeshRenderer source,string label){
            int nv=r.ReadInt32();count=r.ReadInt32();
            if(nv<3||nv>=65535||count<=0||count>30000)throw new InvalidDataException(label);
            Bounds bounds=Box(r);
            int offset=checked((int)r.BaseStream.Position),v=nv*40,f=count*6;
            if(offset+v+f>bytes.Length)throw new EndOfStreamException(label);
            payload=v+f;
            mesh=new Mesh{name=label,hideFlags=HideFlags.HideAndDontSave};
            var data=Mesh.AllocateWritableMeshData(1);
            bool owned=true;
            try{
                var dst=data[0];
                dst.SetVertexBufferParams(nv,format);
                dst.SetIndexBufferParams(count*3,IndexFormat.UInt16);
                NativeArray<byte>.Copy(bytes,offset,dst.GetVertexData<byte>(),0,v);
                NativeArray<byte>.Copy(bytes,offset+v,dst.GetIndexData<byte>(),0,f);
                dst.subMeshCount=1;
                dst.SetSubMesh(0,new SubMeshDescriptor(0,count*3){bounds=bounds,vertexCount=nv},
                               MeshUpdateFlags.DontRecalculateBounds);
                Mesh.ApplyAndDisposeWritableMeshData(data,mesh,MeshUpdateFlags.DontRecalculateBounds);
                owned=false;
            }finally{if(owned)data.Dispose();}
            r.BaseStream.Position=offset+v+f;
            mesh.bounds=bounds;
            mesh.UploadMeshData(true);
            native=Profiler.GetRuntimeMemorySizeLong(mesh);
            var obj=new GameObject(label){hideFlags=HideFlags.HideAndDontSave,layer=source.gameObject.layer};
            obj.transform.SetParent(source.transform,false);
            filter=obj.AddComponent<MeshFilter>();
            filter.sharedMesh=mesh;
            renderer=obj.AddComponent<MeshRenderer>();
            renderer.enabled=false;
            renderer.sharedMaterial=source.sharedMaterial;
            renderer.renderingLayerMask=source.renderingLayerMask;
            renderer.shadowCastingMode=source.shadowCastingMode;
            renderer.receiveShadows=source.receiveShadows;
            renderer.reflectionProbeUsage=source.reflectionProbeUsage;
            renderer.lightProbeUsage=source.lightProbeUsage;
            renderer.motionVectorGenerationMode=source.motionVectorGenerationMode;
            box=renderer.bounds;
            // Mirror every corner using exactly the same sloping plane as
            // Studio.hlsl, retaining conservative bounds after reflection.
            Vector3 c=box.center,e=box.extents;
            const float k=.00713f,u=.999949f,w=.00712964f;
            above=c.y+e.y-k*(c.z-e.z)>=-.013f;
            float d=2f*(c.y-k*c.z);
            c.y-=d*u;c.z+=d*w;
            var t=new Vector3(e.x,(2*u-1)*e.y+2*u*k*e.z,2*w*e.y+(1-2*w*k)*e.z);
            reflection=new Bounds(c,t*2f);
        }
        public void Dispose(){
            if(filter)Object.DestroyImmediate(filter.gameObject);
            if(mesh)Object.DestroyImmediate(mesh);
        }
    }
    sealed class Group : IDisposable {
        public readonly Part[] pieces;
        public int faces;
        public long payload,native;
        bool active;
        public Group(Data data,int n,Descriptor info,MeshRenderer owner){
            pieces=new Part[n];
            try{
                using var r=new BinaryReader(new MemoryStream(data.bytes,false));
                if(r.ReadInt32()!=n)throw new InvalidDataException(info.path);
                for(int i=0;i<n;i++){
                    var part=pieces[i]=new Part();
                    part.Read(r,data.bytes,owner,"Vale "+Path.GetFileName(info.path)+" "+i);
                    faces+=part.count;payload+=part.payload;native+=part.native;
                }
                if(faces!=info.faces||r.BaseStream.Position!=data.bytes.Length)throw new InvalidDataException(info.path);
            }catch{Dispose();throw;}
        }
        public void Enable(bool value){
            if(active==value)return;
            active=value;
            foreach(var part in pieces)part.renderer.enabled=value;
        }
        public void Dispose(){
            foreach(var part in pieces)part?.Dispose();
        }
    }
    public TerrainStream(Camera camera,bool exact,float distance,bool trimHiddenParents=false){
        if(!Application.isBatchMode||Application.isPlaying)
            throw new InvalidOperationException("Editor batch review only");
        if(!(distance>=4f&&distance<=55f))throw new ArgumentOutOfRangeException(nameof(distance));
        lens=camera;well=camera.GetComponent<Sunwell>();full=exact;range=distance;
        trim=trimHiddenParents&&!exact;
        saved=well.reflected;
        original=saved[0];
        source=original.GetComponent<MeshRenderer>();
        if(original.sharedMesh.name!="Vale"||!source.enabled||!well.frontToBack||
           !source.transform.localToWorldMatrix.isIdentity||source.sharedMaterial.FindPass("Reserve")<0)
            throw new InvalidDataException("Expected the unchanged Dawn Vale renderer");
        previous=source.enabled;
        OriginalNative=Profiler.GetRuntimeMemorySizeLong(original.sharedMesh);
        using var r=new BinaryReader(File.OpenRead(Path.Combine(Cache,"regions.idx")));
        if(r.ReadInt32()!=IndexMagic)throw new InvalidDataException("Rebuild region index");
        byte[] digest=r.ReadBytes(32);
        Digest=BitConverter.ToString(digest).Replace("-","").ToLowerInvariant();
        int n=r.ReadInt32();OriginalPayload=r.ReadInt32()-16L;
        if(n<=0||n>1024)throw new InvalidDataException("Invalid region count");
        regions=new Region[n];
        int faces=0;
        for(int i=0;i<n;i++){
            string name=Path.Combine(Cache,i.ToString("000"));
            Region region=regions[i]=new Region{id=i,bounds=Box(r),leaves=r.ReadInt32(),
                       far=new Descriptor(r,name+".far"),near=new Descriptor(r,name+".near")};
            if(region.leaves<1||region.leaves>16)throw new InvalidDataException(name);
            leafCount+=region.leaves;faces+=region.near.faces;
        }
        if(r.BaseStream.Position!=r.BaseStream.Length||original.sharedMesh.GetIndexCount(0)!=faces*3)
            throw new InvalidDataException("Vale changed. Rebuild regions");
        depth=new MeshRenderer[leafCount];
        mirrors=new MeshFilter[leafCount+saved.Length-1];
        if(GardenDraw.StreamDepth!=null)throw new InvalidOperationException("Another stream is active");
        reserve=Reserve;
    }
    public void VerifySource(){
        using var algo=SHA256.Create();
        using var src=File.OpenRead("Assets/Moss/Models/Vale.meshbin");
        if(BitConverter.ToString(algo.ComputeHash(src)).Replace("-","").ToLowerInvariant()!=Digest)
            throw new InvalidDataException("Vale changed. Run Art/TerrainStreamBake.py");
    }
    MeshRenderer[] Reserve(Sunwell current,Camera eye){
        if(!installed||current!=well||eye!=lens)return null;
        ReserveCalls++;
        return depth;
    }
    int tick;
    void Select(bool reset){
        Vector3 eye=lens.transform.position;
        foreach(var r in regions){
            r.distance=Mathf.Sqrt(r.bounds.SqrDistance(eye));
            // Full data is prefetched before it is needed. Separate thresholds
            // for switching and releasing avoid repeated I/O at a seam.
            float use=range+(!reset&&r.show?1.2f:0);
            float retain=range+(!reset&&r.want?3f:1.7f);
            r.show=full||r.distance<=use;
            r.want=full||r.distance<=retain;
            // Optionally retire hidden parents deep inside the near zone.
            // Request them again before crossing the visible LOD threshold.
            float proxyStart=range-(!reset&&!r.wantFar?1f:2f);
            r.wantFar=!full&&(!trim||r.distance>=proxyStart);
        }
    }
    void Schedule(){
        while(outstanding<LoaderCount){
            Region best=null;
            float priority=float.MaxValue;
            foreach(var r in regions){
                if(r.work!=null)continue;
                bool missingProxy=r.wantFar&&r.horizon==null;
                if(!missingProxy&&(!r.want||r.detail!=null))continue;
                float p=r.distance+(missingProxy?-200:r.show?0:200);
                if(trim){
                    // Required children take precedence over speculative
                    // proxy reads. Both directions retain the previous mesh.
                    bool nearDue=r.show&&r.detail==null;
                    p=r.distance+(nearDue?-400:missingProxy&&!r.show?-200:missingProxy?100:200);
                }
                if(p<priority){best=r;priority=p;}
            }
            if(best==null)return;
            best.readingFar=best.wantFar&&best.horizon==null&&!(trim&&best.show&&best.detail==null);
            Descriptor file=best.readingFar?best.far:best.near;
            best.queued=Clock.GetTimestamp();
            best.work=Task.Run(()=>Data.Read(file));
            outstanding++;Submitted++;
            StagingCapacity+=file.bytes;IncomingBytes+=file.bytes;
            PeakStaging=Math.Max(PeakStaging,StagingCapacity);
        }
    }
    void Drain(){
        foreach(var r in regions){
            if(r.work==null||!r.work.IsCompleted)continue;
            Descriptor file=r.readingFar?r.far:r.near;
            if(Uploads==MaxUploads||UploadBytes+file.bytes>UploadBudget)continue;
            Data data=r.work.GetAwaiter().GetResult();
            r.work=null;outstanding--;Finished++;
            StagingCapacity-=file.bytes;
            var item=new Transfer{tick=tick,id=r.id,bytes=file.bytes,workerMS=data.ms,waitMS=Elapsed(r.queued)};
            history.Add(item);
            if(r.readingFar?!r.wantFar:!r.want){
                item.operation="stale";Cancelled++;
                continue;
            }
            long start=Clock.GetTimestamp();
            var group=new Group(data,r.readingFar?1:r.leaves,file,source);
            if(r.readingFar)r.horizon=group;
            else r.detail=group;
            item.operation=r.readingFar?"far":"near";
            totalBytes+=group.payload;
            PeakResident=Math.Max(PeakResident,totalBytes);
            UploadBytes+=file.bytes;Uploads++;
            UploadMS+=(item.mainMS=Elapsed(start));
        }
    }
    void Release(){
        int retired=0;
        foreach(var r in regions){
            // Never remove the last complete representation. A hard cut can
            // outrun a parent read and must still render the existing children.
            if((r.want&&r.wantFar)||r.detail==null||r.horizon==null)continue;
            bool dropParent=!r.wantFar;
            var old=dropParent?r.horizon:r.detail;
            var keep=dropParent?r.detail:r.horizon;
            long start=Clock.GetTimestamp();
            if(installed)keep.Enable(true);
            old.Enable(false);
            totalBytes-=old.payload;
            old.Dispose();Evicted++;
            if(dropParent){r.horizon=null;ProxyEvicted++;}
            else r.detail=null;
            double ms=Elapsed(start);
            history.Add(new Transfer{tick=tick,id=r.id,operation=dropParent?"evict_far":"evict",
                mainMS=ms,bytes=dropParent?r.far.bytes:r.near.bytes});
            ReleaseMS+=ms;
            if(++retired==2)break;
        }
    }
    void Publish(){
        Snapshot stats=default;
        ulong stamp=1469598103934665603UL;
        GeometryUtility.CalculateFrustumPlanes(lens,planes);
        Array.Clear(depth,0,depth.Length);
        Array.Clear(mirrors,0,mirrors.Length);
        foreach(var r in regions){
            bool detailed=r.detail!=null&&(r.show||r.horizon==null);
            Group group=detailed?r.detail:r.horizon;
            if(group==null)throw new InvalidOperationException("Missing terrain cover "+r.id);
            if(r.show&&!detailed){
                stats.missing++;
                if(r.distance<range*.7f)stats.critical++;
            }
            if(detailed&&!r.show)stats.waitingForParent++;
            if(detailed)stats.showing++;
            stamp=unchecked((stamp^(detailed?1UL:0UL))*1099511628211UL);
            if(r.detail!=null){
                stats.resident++;stats.live+=r.detail.payload;stats.native+=r.detail.native;
                r.detail.Enable(detailed);
            }
            if(r.horizon!=null){
                stats.parents++;stats.proxy+=r.horizon.payload;stats.native+=r.horizon.native;
                r.horizon.Enable(!detailed);
            }
            stats.all+=group.faces;
            foreach(var p in group.pieces){
                // Keep offscreen meshes enabled as potential shadow casters.
                // Only explicit depth and mirror draws need manual culling.
                stats.meshes++;
                if(GeometryUtility.TestPlanesAABB(planes,p.box)){
                    depth[stats.draws++]=p.renderer;stats.visible+=p.count;
                }
                if(p.above&&GeometryUtility.TestPlanesAABB(planes,p.reflection)){
                    mirrors[stats.reflections++]=p.filter;stats.mirror+=p.count;
                }
            }
        }
        Array.Copy(saved,1,mirrors,leafCount,saved.Length-1);
        if(stats.live+stats.proxy!=totalBytes)throw new InvalidDataException("Resident count mismatch");
        Current=stats;Stamp=stamp;
        if(!installed){
            source.enabled=false;
            well.reflected=mirrors;
            GardenDraw.StreamDepth=reserve;
            installed=true;
        }
    }
    // Each tick has fixed queue, upload and release limits. It never waits for
    // a worker. The existing level remains visible during any late read.
    public void Tick(bool reset=false){
        if(disposed)throw new ObjectDisposedException(nameof(TerrainStream));
        long start=Clock.GetTimestamp();
        tick++;Uploads=0;UploadBytes=0;UploadMS=0;ReleaseMS=0;
        Select(reset);Release();Drain();Schedule();
        Complete=outstanding==0;
        foreach(var r in regions){
            if(r.wantFar!=(r.horizon!=null)||r.want!=(r.detail!=null))Complete=false;
        }
        if(installed||Complete)Publish();
        LastMS=Elapsed(start);
        spent+=LastMS;
    }
    // Only fixed-pose comparisons and initial staging wait. Real motion uses
    // Tick alone and reports any late arrivals without blocking the frame.
    public int Settle(bool reset=true){
        int start=tick;
        long began=Clock.GetTimestamp();
        do{
            Tick(reset);
            if(Elapsed(began)>45000)throw new TimeoutException("Vale stream timed out");
            if(outstanding==0||Uploads>0)continue;
            waiting.Clear();
            foreach(var r in regions)if(r.work!=null)waiting.Add(r.work);
            Task.WaitAny(waiting.ToArray(),250);
        }while(!Complete);
        return tick-start;
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        if(GardenDraw.StreamDepth==reserve)GardenDraw.StreamDepth=null;
        if(well)well.reflected=saved;
        if(source)source.enabled=previous;
        foreach(var r in regions){
            r.detail?.Dispose();
            r.horizon?.Dispose();
            if(r.work!=null){
                // Workers own file buffers only. Do not let a failed/cancelled
                // review leave any read running into the next comparison.
                try{r.work.GetAwaiter().GetResult();}
                catch(Exception ex){Debug.LogException(ex);}
                r.work=null;
            }
        }
        installed=false;
    }
}
