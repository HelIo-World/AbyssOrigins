using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Rendering.RenderGraphModule;

// Single full-screen pass. The sample footprint is measured in picture
// heights. Choose the smooth side of a local edge rather than averaging
// foreground and background colour together.
public sealed class Watercolor : ScriptableRendererFeature{
    public Material paint;
    Sheet sheet;
    public override void Create(){
        sheet=new Sheet{
            requiresIntermediateTexture=true,
            renderPassEvent=RenderPassEvent.BeforeRenderingPostProcessing
        };
        sheet.ConfigureInput(ScriptableRenderPassInput.Depth);
    }
    public override void AddRenderPasses(ScriptableRenderer r,ref RenderingData data){
        var cam=data.cameraData.camera;
        if(!paint||cam.orthographic||data.cameraData.cameraType==CameraType.Preview)return;
        var well=Sunwell.active;
        if(!well||well.softness<=0f)return;
        sheet.paint=paint;
        r.EnqueuePass(sheet);
    }
    sealed class Sheet:ScriptableRenderPass{
        public Material paint;
        class Settings{public TextureHandle source;public Material paint;}
        public override void RecordRenderGraph(RenderGraph graph,ContextContainer state){
            var scene=state.Get<UniversalResourceData>();
            if(scene.isActiveTargetBackBuffer)return;
            var src=scene.activeColorTexture;
            var desc=graph.GetTextureDesc(src);
            desc.name="Broken colour";desc.clearBuffer=false;desc.msaaSamples=MSAASamples.None;
            desc.bindTextureMS=false;
            var dst=graph.CreateTexture(desc);
            using(var b=graph.AddRasterRenderPass<Settings>("Glade / wash and edge",out var d)){
                d.paint=paint;d.source=src;
                b.UseTexture(src);
                if(scene.cameraDepthTexture.IsValid())b.UseTexture(scene.cameraDepthTexture);
                b.SetRenderAttachment(dst,0,AccessFlags.Write);
                b.SetRenderFunc(static (Settings data,RasterGraphContext ctx)=>{
                    Blitter.BlitTexture(ctx.cmd,data.source,new Vector4(1,1,0,0),data.paint,0);
                });
            }
            scene.cameraColor=dst;
        }
    }
}

