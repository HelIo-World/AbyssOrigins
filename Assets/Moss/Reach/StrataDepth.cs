using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Rendering.RenderGraphModule;

// Occlude the meadow behind boulders and large trees before shading it.
// The depth-only pass uses the same LOD clipping as the opaque drawing pass.
internal sealed class StrataDepth:ScriptableRenderPass{
    sealed class Batch { public RendererListHandle land; }
    static readonly ShaderTagId Objects=new("ScarpLandmarks");
    public override void RecordRenderGraph(RenderGraph g,ContextContainer f){
        var camera=f.Get<UniversalCameraData>().camera;
        var frame=f.Get<UniversalResourceData>();
        var data=f.Get<UniversalRenderingData>();
        if(!frame.activeDepthTexture.IsValid())return;
        var sort=new SortingSettings(camera){criteria=SortingCriteria.CommonOpaque};
        var draw=new DrawingSettings(Objects,sort){
            perObjectData=PerObjectData.None,enableInstancing=true
        };
        var filter=new FilteringSettings(RenderQueueRange.opaque,camera.cullingMask);
        using var b=g.AddRasterRenderPass<Batch>("Fourth / front rock",out var d);
        d.land=g.CreateRendererList(new RendererListParams(data.cullResults,draw,filter));
        b.UseRendererList(d.land);
        b.SetRenderAttachmentDepth(frame.activeDepthTexture,AccessFlags.ReadWrite);
        b.SetRenderFunc(static (Batch bed,RasterGraphContext ctx)=>ctx.cmd.DrawRendererList(bed.land));
    }
}
