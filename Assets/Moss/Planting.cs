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
    public sealed class Pool : IDisposable {
        public readonly Bed spec;
        public GraphicsBuffer seeds;
        public readonly GraphicsBuffer[] visible=new GraphicsBuffer[3];
        public readonly MaterialPropertyBlock[] properties=new MaterialPropertyBlock[3];
        public GraphicsBuffer args;
        public readonly int count;
        public Pool(Bed spec,bool basin=false){
            this.spec=spec;
            var list=spec.swath.GetData<Seed>();
            count=list.Length;
            if(count>=0x1000000)throw new InvalidOperationException("Bed exceeds 24-bit index");
            seeds=new GraphicsBuffer(GraphicsBuffer.Target.Structured,count,48){name="Plants/"+spec.title};
            if(basin&&spec.group<=1){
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
        foreach(Bed bed in beds){
            if(bed==null||bed.meshes==null||bed.meshes.Length!=3||!bed.swath||!bed.meshes[0]||!bed.meshes[1]||!bed.meshes[2])continue;
            groups.Add(new Pool(bed,Mathf.Abs(transform.position.x-BrookField.X)<.01f));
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
