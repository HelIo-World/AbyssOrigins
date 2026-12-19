using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

[ExecuteAlways]
[Unity.Scripting.LifecycleManagement.AutoStaticsCleanup]
public sealed partial class Planting : MonoBehaviour{
    [Serializable] public sealed class Bed {
        public string title;
        public TextAsset swath;
        public Mesh[] meshes;
        public Vector4 range;
        public bool wandering;
        public int group;
    }
    public ComputeShader culling;
    public Material material;
    public Bed[] beds;
    public static Planting active;
    public float detail=1;
    [Range(0,.24f)]public float transition=.152f;
    public bool visible=true;
    [Tooltip("Check plant depth before shading the main view on Direct3D 11.")]
    public bool earlyDepth=true;
    public bool UseEarlyDepth=>earlyDepth&&SystemInfo.graphicsDeviceType==GraphicsDeviceType.Direct3D11
        &&material&&material.passCount>=4;
    public bool grasses=true,blossoms=true,drifting=true,lichen=true,canopy=true;
    public struct Seed {public Vector4 position,normal,tone;}
    // A small companion to CreekFit. The walking map removes exactly one
    // backdrop group. Omit only the epiphytes rooted on those triangles.
    // Both the ordinary pass and the reflected pass share the compact pool.
    internal readonly struct Roots {
        public readonly int total,skip;
        readonly byte[] bits;
        Roots(System.IO.BinaryReader r){
            total=r.ReadInt32();skip=r.ReadInt32();
            bits=r.ReadBytes((total+7)/8);
            if(skip<0||skip>=total||bits.Length!=(total+7)/8)throw new System.IO.InvalidDataException("Invalid creek anchors");
        }
        public bool Detached(int n)=>(bits[n>>3]&(1<<(n&7)))!=0;
        public static Dictionary<string,Roots> Load(){
            var asset=Resources.Load<TextAsset>("Reach/BrookAnchors");
            if(!asset)throw new System.IO.FileNotFoundException("Run Art/Reach/CreekLeaves.py");
            using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(asset.bytes,false));
            Resources.UnloadAsset(asset);
            if(r.ReadUInt32()!=0x314e4143)throw new System.IO.InvalidDataException("Creek attachment format");
            var map=new Dictionary<string,Roots>(5,StringComparer.Ordinal);
            while(r.BaseStream.Position<r.BaseStream.Length)map.Add(r.ReadString(),new Roots(r));
            return map;
        }
    }
    public sealed class Pool : IDisposable {
        public readonly Bed spec;
        public GraphicsBuffer seeds;
        public readonly GraphicsBuffer[] visible=new GraphicsBuffer[3];
        public readonly MaterialPropertyBlock[] properties=new MaterialPropertyBlock[3];
        public GraphicsBuffer args;
        public readonly int count;
        public Pool(Bed spec,bool basin=false):this(spec,basin,basin?Roots.Load():null){}
        internal Pool(Bed spec,bool basin,Dictionary<string,Roots> anchors){
            this.spec=spec;
            var list=spec.swath.GetData<Seed>();
            Roots owner=default;
            if(basin&&spec.group>=3&&(!anchors.TryGetValue(spec.title,out owner)||owner.total!=list.Length))
                throw new System.IO.InvalidDataException("Stale creek anchors / "+spec.title);
            count=list.Length-owner.skip;
            if(count>=0x1000000)throw new InvalidOperationException("Bed exceeds 24-bit index");
            seeds=new GraphicsBuffer(GraphicsBuffer.Target.Structured,count,48){name="Plants/"+spec.title};
            if(owner.skip>0){
                var active=new Unity.Collections.NativeArray<Seed>(count,Unity.Collections.Allocator.TempJob,Unity.Collections.NativeArrayOptions.UninitializedMemory);
                try{
                    int live=0;
                    for(int i=0;i<list.Length;i++)if(!owner.Detached(i))active[live++]=list[i];
                    if(live!=count)throw new System.IO.InvalidDataException("Bad creek anchor count / "+spec.title);
                    seeds.SetData(active);
                }finally{active.Dispose();}
            }else if(basin&&spec.group<=1){
                // The original seeds belong to the uncut hillside. Re-seat
                // their roots once, before culling and both reflection passes.
                var seated=new Unity.Collections.NativeArray<Seed>(list,Unity.Collections.Allocator.TempJob);
                try{
                    for(int i=0;i<count;i++){
                        var seed=seated[i];
                        if(seed.position.x>=-12.16f)continue;
                        BrookField.SeatGrass(ref seed.position,ref seed.normal);
                        seated[i]=seed;
                    }
                    seeds.SetData(seated);
                }finally{seated.Dispose();}
            }else seeds.SetData(list);
            uint[] commands=new uint[15];
            for(int i=0;i<3;i++){
                visible[i]=new GraphicsBuffer(GraphicsBuffer.Target.Append,count,4){name=spec.title+"/"+i};
                commands[i*5]=spec.meshes[i].GetIndexCount(0);
                commands[i*5+2]=spec.meshes[i].GetIndexStart(0);
                commands[i*5+3]=(uint)spec.meshes[i].GetBaseVertex(0);
                var p=new MaterialPropertyBlock();
                p.SetBuffer("_Selected",visible[i]);p.SetBuffer("_AllSeeds",seeds);
                properties[i]=p;
            }
            args=new GraphicsBuffer(GraphicsBuffer.Target.IndirectArguments,15,4){name="Indirect/"+spec.title};
            args.SetData(commands);
        }
        public void Dispose(){
            for(int j=0;j<3;j++)visible[j]?.Dispose();
            seeds?.Dispose();args?.Dispose();
        }
    }
    [NonSerialized] public List<Pool> groups=new List<Pool>();
    public bool Enabled(int i){
        return visible && (i==0?grasses:i==1?blossoms:i==2?drifting:i==3?lichen:canopy);
    }
    [NonSerialized] volatile bool refresh;
    public void Allocate(){
        if(refresh){refresh=false;Release();}
        if(!SystemInfo.supportsComputeShaders||!SystemInfo.supportsInstancing)return;
        if(beds==null||groups.Count>0)return;
        bool basin=Mathf.Abs(transform.position.x-BrookField.X)<.01f;
        var anchors=basin?Roots.Load():null;
        foreach(Bed bed in beds){
            if(bed==null||bed.meshes==null||bed.meshes.Length!=3||!bed.swath||!bed.meshes[0]||!bed.meshes[1]||!bed.meshes[2])continue;
            groups.Add(new Pool(bed,basin,anchors));
        }
    }
    public void Release(){
        foreach(var pool in groups)pool.Dispose();
        groups.Clear();
    }
    void OnEnable(){active=this;Allocate();}
    void OnDisable(){Release();if(active==this)active=null;}
    void OnValidate(){refresh=true;}
}