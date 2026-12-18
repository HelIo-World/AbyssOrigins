#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;

// An explicit, camera-local batch scope. Never created by a scene component.
// It owns only the optional mirror lists and an unshared depth material.
public sealed class HerbLoad : IDisposable {
    public enum Mode { original, split, near, depth, both, front, full, noLeaves, grass, species, mixed, ordered, solid, early, earlyNear, balanced, allMain, tiled, screen, live }
    readonly bool wasEarly;
    Mode choice;
    public Mode mode {
        get=>choice;
        set{
            choice=value;
            bank.earlyDepth=value==Mode.live;
            if(value==Mode.live&&!bank.UseEarlyDepth)
                throw new InvalidOperationException("Need active D3D11 production passes");
        }
    }
    public static HerbLoad Active {get;private set;}
    readonly Camera lens;
    readonly Planting bank;
    readonly Dictionary<Planting.Pool,Pair> mirror=new Dictionary<Planting.Pool,Pair>();
    readonly ComputeShader segregate,dual;
    public readonly ComputeShader reduce,cull;
    public bool Warned;
    public int TileCount;
    public bool Occlude=>mode==Mode.tiled||mode==Mode.screen;
    bool Combined=>mode==Mode.balanced||mode==Mode.allMain||mode==Mode.screen;
    public ComputeShader select=>Solid?segregate:dual;
    public bool Solid=>mode==Mode.solid;
    readonly Material hard;
    readonly Material depth;
    readonly Dictionary<int,Material> variants=new Dictionary<int,Material>();
    readonly Dictionary<Mesh,int> taxa;
    public long extraBytes{get;private set;}
    public bool Separate=>mode==Mode.split||mode==Mode.both||mode==Mode.full||Occlude;

    public sealed class Pair : IDisposable {
        public readonly GraphicsBuffer[] visible=new GraphicsBuffer[3];
        public readonly MaterialPropertyBlock[] bindings=new MaterialPropertyBlock[3];
        public readonly GraphicsBuffer args;
        public Pair(Planting.Pool pool){
            var command=new uint[15];
            try{
                for(int i=0;i<3;i++){
                    var mesh=pool.spec.meshes[i];
                    command[5*i]=mesh.GetIndexCount(0);
                    command[5*i+2]=mesh.GetIndexStart(0);
                    command[5*i+3]=(uint)mesh.GetBaseVertex(0);
                    visible[i]=new GraphicsBuffer(GraphicsBuffer.Target.Append,pool.count,4){
                        name="Reflection / "+pool.spec.title+" / "+i
                    };
                    var p=bindings[i]=new MaterialPropertyBlock();
                    p.SetBuffer("_Selected",visible[i]);
                    p.SetBuffer("_AllSeeds",pool.seeds);
                }
                args=new GraphicsBuffer(GraphicsBuffer.Target.IndirectArguments,15,4){
                    name="Reflection commands / "+pool.spec.title
                };
                args.SetData(command);
            }catch{Dispose();throw;}
        }
        public void Dispose(){
            foreach(var b in visible)b?.Dispose();
            args?.Dispose();
        }
    }

    public HerbLoad(Camera camera,Planting owner,ComputeShader split,Shader reserve,Shader species,Dictionary<Mesh,int> kinds,ComputeShader packets,Shader testShade,
                    ComputeShader downsample,ComputeShader visible){
        if(!Application.isBatchMode||Application.isPlaying||Active!=null)
            throw new InvalidOperationException("One editor batch scope only");
        if(!split||!reserve||!species||!species.isSupported||split.FindKernel("Select")!=0||!reserve.isSupported)
            throw new InvalidOperationException("Missing HerbLoad shaders");
        if(!testShade||!packets||packets.FindKernel("Select")!=0||!testShade.isSupported)
            throw new InvalidOperationException("Missing opaque plant variants");
        if(!downsample||!visible||downsample.FindKernel("Reduce")!=0||visible.FindKernel("Select")!=0)
            throw new InvalidOperationException("Missing terrain rejection kernels");
        reduce=downsample;cull=visible;
        lens=camera;bank=owner;wasEarly=owner.earlyDepth;dual=split;taxa=kinds;segregate=packets;
        hard=new Material(owner.material){shader=testShade,hideFlags=HideFlags.HideAndDontSave};
        depth=new Material(reserve){hideFlags=HideFlags.HideAndDontSave};
        try{
            foreach(int kind in kinds.Values){
                if(variants.ContainsKey(kind))continue;
                var m=new Material(owner.material){shader=species,hideFlags=HideFlags.HideAndDontSave};
                variants.Add(kind,m);
                string key=kind==0?"HERB_MIX":"HERB_"+kind;
                m.EnableKeyword(key);
                if(!m.IsKeywordEnabled(key)||m.GetTexture("_Thallus")!=owner.material.GetTexture("_Thallus"))
                    throw new InvalidOperationException("Unexpected brush variant "+key);
            }
            owner.Allocate();
            foreach(var pool in owner.groups){
                mirror.Add(pool,new Pair(pool));
                extraBytes+=pool.count*12L+60;
            }
            if(mirror.Count==0)throw new InvalidOperationException("No active plant pools");
            mode=Mode.original;Active=this;
        }catch{Dispose();throw;}
    }
    public static HerbLoad For(Camera cam,Planting owner){
        var test=Active;
        return test!=null&&test.lens==cam&&test.bank==owner&&test.mode!=Mode.original&&test.mode!=Mode.live?test:null;
    }
    public Pair Mirror(Planting.Pool pool)=>mirror[pool];

    public bool Reserve(Planting.Pool pool,int lod,bool reflection=false){
        if(mode==Mode.live)return !reflection&&bank.UseEarlyDepth;
        if(Combined)return !reflection&&(mode!=Mode.balanced||(lod<2&&pool.spec.group<=1));
        if(mode==Mode.depth||mode==Mode.full||mode==Mode.early)return true;
        return (mode==Mode.near||mode==Mode.both||mode==Mode.earlyNear)&&lod<2&&pool.spec.group<=1;
    }
    Material Paint(Mesh mesh){
        if(!Combined&&mode!=Mode.grass&&mode!=Mode.species&&mode!=Mode.mixed&&mode!=Mode.ordered)return bank.material;
        int kind=taxa[mesh];
        if(mode==Mode.grass&&kind!=51||mode==Mode.species&&kind==0)return bank.material;
        return variants[kind];
    }
    // Only the optional scope calls this method. The original draw order is
    // preserved except in the independent near-to-far ordering experiment.
    public void Draw(RasterGraphContext ctx,bool reflection){
        if(mode==Mode.noLeaves)return;
        bool separate=reflection&&Separate;
        if(Solid){
            for(int pass=0;pass<2;pass++)foreach(var pool in bank.groups){
                if(!bank.Enabled(pool.spec.group))continue;
                var pair=pass==0?null:mirror[pool];
                var mat=pass==0&&!reflection?hard:bank.material;
                for(int j=0;j<3;j++)ctx.cmd.DrawMeshInstancedIndirect(pool.spec.meshes[j],0,mat,0,
                    pair?.args??pool.args,20*j,pair==null?pool.properties[j]:pair.bindings[j]);
            }
            return;
        }
        bool early=mode==Mode.early||mode==Mode.earlyNear||(Combined&&!reflection);
        if(early||mode==Mode.near||mode==Mode.both||mode==Mode.depth||mode==Mode.full){
            foreach(var pool in bank.groups){
                if(!bank.Enabled(pool.spec.group))continue;
                var pair=separate?mirror[pool]:null;
                for(int j=0;j<3;j++)if(Reserve(pool,j,reflection)){
                    ctx.cmd.DrawMeshInstancedIndirect(pool.spec.meshes[j],0,depth,0,
                        pair?.args??pool.args,20*j,pair==null?pool.properties[j]:pair.bindings[j]);
                }
            }
        }
        if(mode==Mode.front||mode==Mode.ordered||Combined){
            for(int j=0;j<3;j++)foreach(var pool in bank.groups){
                if(!bank.Enabled(pool.spec.group))continue;
                var pair=separate?mirror[pool]:null;
                bool pretested=early&&Reserve(pool,j,reflection);
                var mesh=pool.spec.meshes[j];
                ctx.cmd.DrawMeshInstancedIndirect(mesh,0,Paint(mesh),pretested?1:0,
                    pair?.args??pool.args,20*j,pair==null?pool.properties[j]:pair.bindings[j]);
            }
        }else{
            foreach(var pool in bank.groups){
                if(!bank.Enabled(pool.spec.group))continue;
                var pair=separate?mirror[pool]:null;
                for(int j=0;j<3;j++){
                    bool pretested=early&&Reserve(pool,j,reflection);
                    ctx.cmd.DrawMeshInstancedIndirect(pool.spec.meshes[j],0,pretested?hard:Paint(pool.spec.meshes[j]),pretested?1:0,
                        pair?.args??pool.args,20*j,pair==null?pool.properties[j]:pair.bindings[j]);
                }
            }
        }
    }
    public void Dispose(){
        if(Active==this){Active=null;if(bank)bank.earlyDepth=wasEarly;}
        foreach(var p in mirror.Values)p.Dispose();
        mirror.Clear();
        foreach(var m in variants.Values)if(m)UnityEngine.Object.DestroyImmediate(m);
        variants.Clear();
        if(hard)UnityEngine.Object.DestroyImmediate(hard);
        if(depth)UnityEngine.Object.DestroyImmediate(depth);
    }
}
#endif
