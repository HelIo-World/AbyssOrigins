#if UNITY_EDITOR
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;

// Draw preparation runs after the existing Vale prepass. The reduction and
// the following selection exchange only frame-local RenderGraph resources.
public struct HerbLoadField {
    public BufferHandle cells;
    public Vector4 dims,right,up,forward;
    public float offset;
    public bool Ready=>cells.IsValid();
    sealed class Reduce {
        public TextureHandle source;
        public BufferHandle result;
        public Vector4 dims;
        public ComputeShader program;
    }
    public static HerbLoadField Record(RenderGraph graph,TextureHandle source,Camera lens,HerbLoad trial){
        trial.TileCount=0;
        if(!source.IsValid()||!lens.targetTexture||lens.orthographic||
            SystemInfo.graphicsDeviceType!=GraphicsDeviceType.Direct3D11||
            !SystemInfo.usesReversedZBuffer)return default;
        var desc=graph.GetTextureDesc(source);
        if(!desc.bindTextureMS||desc.msaaSamples!=MSAASamples.MSAA4x){
            if(!trial.Warned)Debug.LogWarning("HerbLoad needs a readable 4x MSAA depth attachment. Falling back to split lists.");
            trial.Warned=true;return default;
        }
        int w=lens.pixelWidth,h=lens.pixelHeight,nx=(w+15)/16,ny=(h+15)/16;
        var transform=lens.transform;
        float n=lens.nearClipPlane,f=lens.farClipPlane;
        var proj=lens.projectionMatrix;
        if(Mathf.Abs(proj.m02)+Mathf.Abs(proj.m12)>1e-6f)return default;
        var view=new HerbLoadField{
            cells=graph.CreateBuffer(new BufferDesc(nx*ny,4){name="HerbLoad / farthest terrain"}),
            dims=new Vector4(w,h,nx,ny),right=transform.right,up=transform.up,
            forward=transform.forward,offset=-n/(f-n)
        };
        view.right.w=proj.m00*w*.5f;
        view.up.w=proj.m11*h*.5f;
        view.forward.w=f*n/(f-n);
        trial.TileCount=nx*ny;
        using(var pass=graph.AddComputePass<Reduce>("HerbLoad / reduce terrain 16x16",out var d)){
            d.source=source;d.result=view.cells;d.dims=view.dims;d.program=trial.reduce;
            pass.UseTexture(source,AccessFlags.Read);
            pass.UseBuffer(view.cells,AccessFlags.Write);
            pass.SetRenderFunc(static (Reduce data,ComputeGraphContext ctx)=>{
                var cmd=ctx.cmd;
                var shader=data.program;
                cmd.SetComputeVectorParam(shader,"_BladeGrid",data.dims);
                cmd.SetComputeTextureParam(shader,0,"_TerrainSamples",data.source);
                cmd.SetComputeBufferParam(shader,0,"_Farthest",data.result);
                cmd.DispatchCompute(shader,0,(int)data.dims.z,(int)data.dims.w,1);
            });
        }
        return view;
    }
    public void Bind(ComputeGraphContext ctx,ComputeShader shader){
        var cmd=ctx.cmd;
        cmd.SetComputeVectorParam(shader,"_BladeGrid",dims);
        cmd.SetComputeVectorParam(shader,"_BladeRight",right);
        cmd.SetComputeVectorParam(shader,"_BladeUp",up);
        cmd.SetComputeVectorParam(shader,"_BladeForward",forward);
        cmd.SetComputeFloatParam(shader,"_BladeOffset",offset);
        cmd.SetComputeBufferParam(shader,0,"_GroundLimit",cells);
    }
}
#endif
