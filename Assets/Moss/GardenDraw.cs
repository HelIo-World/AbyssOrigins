using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Rendering.RenderGraphModule;
using System.Collections.Generic;
using UnityEngine.Experimental.Rendering;

public sealed class GardenDraw : ScriptableRendererFeature{
    Draw pass;
    Reserve reserve;
    CupReflection shallows;
    StrataDepth strata;
#if UNITY_EDITOR
    // Isolate the effect of a LOD change without moving the projection or time.
    public static Vector4? selectionProbe;
    public static bool latePlants;
    public static System.Func<Sunwell,Camera,MeshRenderer[]> StreamDepth;
#endif
    public override void Create(){
        reserve=new Reserve(){renderPassEvent=RenderPassEvent.BeforeRenderingOpaques};
        strata=new StrataDepth(){renderPassEvent=RenderPassEvent.BeforeRenderingOpaques};
        shallows=new CupReflection(){renderPassEvent=RenderPassEvent.BeforeRenderingOpaques};
        pass=new Draw();
        // Foliage must contribute to the opaque depth copy for refraction and wash.
        pass.renderPassEvent=RenderPassEvent.BeforeRenderingOpaques+1;
    }
    public override void AddRenderPasses(ScriptableRenderer renderer,ref RenderingData data){
        var camera=data.cameraData.camera;
        if(camera.cameraType==CameraType.Game&&camera.TryGetComponent<GalleryWalk>(out var g)&&g.OnLayer)
            renderer.EnqueuePass(strata);
        if(shallows.Prepare(data.cameraData.camera))renderer.EnqueuePass(shallows);
        var bank=Planting.active;
        if(!bank||!bank.isActiveAndEnabled||!bank.culling||!bank.material)return;
        if(data.cameraData.cameraType==CameraType.Preview)return;
        bank.Allocate();
        if(bank.groups.Count==0)return;
        var well=Sunwell.active;
        if(well&&well.frontToBack&&data.cameraData.cameraType==CameraType.Game)renderer.EnqueuePass(reserve);
#if UNITY_EDITOR
        pass.renderPassEvent=latePlants?RenderPassEvent.AfterRenderingOpaques:RenderPassEvent.BeforeRenderingOpaques+1;
#endif
        renderer.EnqueuePass(pass);
    }
    // The grove is a continuous two-sided mesh. Reserve the front surface
    // before the multi-layer pigment shader runs on the hidden valley walls.
    sealed class Reserve:ScriptableRenderPass{
        sealed class Bed{
            public MeshRenderer land;
            public int pass;
#if UNITY_EDITOR
            public MeshRenderer[] stream;
#endif
        }
        public override void RecordRenderGraph(RenderGraph g,ContextContainer f){
            var well=Sunwell.active;
            if(!well)return;
            var camera=f.Get<UniversalCameraData>().camera;
            MeshRenderer land=null;
            int slot=-1;
#if UNITY_EDITOR
            var chunks=StreamDepth?.Invoke(well,camera);
            if(chunks!=null){
                foreach(var m in chunks)if(m&&m.enabled){land=m;break;}
                if(!land||!land.sharedMaterial||(slot=land.sharedMaterial.FindPass("Reserve"))<0)return;
            }else
#endif
            if(!well.Occluder(camera,out land,out slot))return;
            var frame=f.Get<UniversalResourceData>();
            using var b=g.AddRasterRenderPass<Bed>("Glade / front surface",out var d);
            d.land=land;d.pass=slot;
#if UNITY_EDITOR
            d.stream=chunks;
#endif
            b.SetRenderAttachmentDepth(frame.activeDepthTexture,AccessFlags.ReadWrite);
            b.SetRenderFunc(static (Bed data,RasterGraphContext ctx)=>{
#if UNITY_EDITOR
                if(data.stream!=null){
                    foreach(var m in data.stream)if(m&&m.enabled)ctx.cmd.DrawRenderer(m,m.sharedMaterial,0,data.pass);
                    return;
                }
#endif
                ctx.cmd.DrawRenderer(data.land,data.land.sharedMaterial,0,data.pass);
            });
        }
    }
    public class Draw:ScriptableRenderPass{
        class Data{
            public Planting bank;
#if UNITY_EDITOR
            public HerbLoad experiment;
            public HerbLoadField field;
#endif
            // RenderGraph pools the per-pass payload. Each recording keeps
            // its own equations until the compute command has been issued.
            public readonly Vector4[] planes=new Vector4[6];
            public Vector4 camera;
            public Sunwell pond;
            public Vector3 eye,forward;
            public float near;
        }
        struct Binding {
            public BufferHandle input,close,middle,far,args;
#if UNITY_EDITOR
            public BufferHandle mirrorClose,mirrorMiddle,mirrorFar,mirrorArgs;
#endif
        }
        // Scratch used only while describing dependencies, never by a
        // deferred render function. Every enabled entry is imported anew.
        Binding[] handles;
        readonly Plane[] frustum=new Plane[6];
        static readonly int All=Shader.PropertyToID("_AllSeeds"),Short=Shader.PropertyToID("_Short"),
          Middle=Shader.PropertyToID("_Middle"),Far=Shader.PropertyToID("_Far");
#if UNITY_EDITOR
        static readonly int[] Reflected={
            Shader.PropertyToID("_ReflectedShort"),Shader.PropertyToID("_ReflectedMiddle"),Shader.PropertyToID("_ReflectedFar")
        };
#endif
        // All levels use the same indirect commands, animated vertices and
        // sample masks for depth and colour. Reflected plants only need colour.
        static void Leaves(Planting bank,RasterGraphContext ctx,bool reflection){
            bool early=bank.UseEarlyDepth;
            if(!early||!reflection){
                int pass=early?1:0;
                foreach(var bed in bank.groups){
                    if(!bank.Enabled(bed.spec.group))continue;
                    for(int j=0;j<3;j++)ctx.cmd.DrawMeshInstancedIndirect(bed.spec.meshes[j],0,
                        bank.material,pass,bed.args,j*20,bed.properties[j]);
                }
            }
            if(!early)return;
            int paint=reflection?3:2;
            for(int j=0;j<3;j++)foreach(var bed in bank.groups){
                if(!bank.Enabled(bed.spec.group))continue;
                ctx.cmd.DrawMeshInstancedIndirect(bed.spec.meshes[j],0,bank.material,paint,
                    bed.args,j*20,bed.properties[j]);
            }
        }
        public override void RecordRenderGraph(RenderGraph g, ContextContainer f){
            Planting bank=Planting.active;
            if(!bank||bank.groups.Count==0)return;
            var camera=f.Get<UniversalCameraData>().camera;
            var frame=f.Get<UniversalResourceData>();
            var well=Sunwell.active;
            bool reflect=well&&well.Mirror;
#if UNITY_EDITOR
            var experiment=HerbLoad.For(camera,bank);
            bool separate=reflect&&experiment!=null&&experiment.Separate;
            bool auxiliary=separate||(experiment!=null&&(experiment.Solid||experiment.Occlude));
            var field=experiment!=null&&experiment.Occlude
                ?HerbLoadField.Record(g,frame.activeDepthTexture,camera,experiment):default;
#endif
            if(handles==null||handles.Length!=bank.groups.Count)handles=new Binding[bank.groups.Count];
            for(int i=0;i<handles.Length;i++){
                Planting.Pool bed=bank.groups[i];
                if(!bank.Enabled(bed.spec.group))continue;
                handles[i]=new Binding{input=g.ImportBuffer(bed.seeds),close=g.ImportBuffer(bed.visible[0]),
                    middle=g.ImportBuffer(bed.visible[1]),far=g.ImportBuffer(bed.visible[2]),args=g.ImportBuffer(bed.args)};
#if UNITY_EDITOR
                if(auxiliary){
                    var second=experiment.Mirror(bed);
                    handles[i].mirrorArgs=g.ImportBuffer(second.args);
                    handles[i].mirrorClose=g.ImportBuffer(second.visible[0]);
                    handles[i].mirrorMiddle=g.ImportBuffer(second.visible[1]);
                    handles[i].mirrorFar=g.ImportBuffer(second.visible[2]);
                }
#endif
            }
            using(var b=g.AddComputePass<Data>("Glade / project and select levels",out var d)){
                d.bank=bank;
                d.pond=reflect?well:null;
#if UNITY_EDITOR
                d.experiment=auxiliary?experiment:null;
                d.field=field;
                if(field.Ready)b.UseBuffer(field.cells,AccessFlags.Read);
#endif
                var fs=frustum;
                var offset=well?well.origin:Vector3.zero;
                GeometryUtility.CalculateFrustumPlanes(camera.projectionMatrix*camera.worldToCameraMatrix*Matrix4x4.Translate(offset),fs);
                for(int i=0;i<6;i++)d.planes[i]=new Vector4(fs[i].normal.x,fs[i].normal.y,fs[i].normal.z,fs[i].distance);
                var p=camera.transform.position-offset;
                float lens=bank.detail*Mathf.Clamp(.38386f/Mathf.Tan(.5f*camera.fieldOfView*Mathf.Deg2Rad),.5f,2.6f);
                d.camera=new Vector4(p.x,p.y,p.z,lens);
#if UNITY_EDITOR
                if(selectionProbe.HasValue)d.camera=selectionProbe.Value;
#endif
                for(int i=0;i<handles.Length;i++){
                    if(!bank.Enabled(bank.groups[i].spec.group))continue;
                    Binding r=handles[i];
                    b.UseBuffer(r.input,AccessFlags.Read);b.UseBuffer(r.args,AccessFlags.ReadWrite);
                    b.UseBuffer(r.close,AccessFlags.Write);b.UseBuffer(r.middle,AccessFlags.Write);b.UseBuffer(r.far,AccessFlags.Write);
#if UNITY_EDITOR
                    if(auxiliary){
                        b.UseBuffer(r.mirrorArgs,AccessFlags.ReadWrite);
                        b.UseBuffer(r.mirrorClose,AccessFlags.Write);
                        b.UseBuffer(r.mirrorMiddle,AccessFlags.Write);
                        b.UseBuffer(r.mirrorFar,AccessFlags.Write);
                    }
#endif
                }
                b.AllowPassCulling(false);
                b.SetRenderFunc(static (Data data,ComputeGraphContext cg)=>{
                    var c=data.bank.culling;
#if UNITY_EDITOR
                    if(data.experiment!=null){
                        c=data.field.Ready?data.experiment.cull:data.experiment.select;
                        if(data.field.Ready)data.field.Bind(cg,c);
                    }
#endif
                    var cmd=cg.cmd;
#if UNITY_EDITOR
                    if(data.experiment!=null&&data.experiment.Solid){
                        var foot=Shader.GetGlobalVector("_TravelerFoot");
                        foot.w=Shader.GetGlobalFloat("_TrailView");
                        cmd.SetComputeVectorParam(c,"_ProbeFoot",foot);
                    }
#endif
                    cmd.SetComputeFloatParam(c,"_PoolActive",data.pond?1:0);
                    cmd.SetComputeFloatParam(c,"_Spread",data.bank.transition);
                    cmd.SetComputeFloatParam(c,"_Clock",Shader.GetGlobalFloat("_MossTime"));
                    cmd.SetComputeVectorArrayParam(c,"_Frustum",data.planes);
                    cmd.SetComputeVectorParam(c,"_Eye",data.camera);
                    foreach(Planting.Pool pool in data.bank.groups){
                        if(!data.bank.Enabled(pool.spec.group))continue;
                        for(int j=0;j<3;j++)cmd.SetBufferCounterValue(pool.visible[j],0);
                        cmd.SetComputeIntParam(c,"_Count",pool.count);
                        cmd.SetComputeVectorParam(c,"_Distance",pool.spec.range);
                        cmd.SetComputeFloatParam(c,"_Moving",pool.spec.wandering?1:0);
                        cmd.SetComputeBufferParam(c,0,All,pool.seeds);
                        cmd.SetComputeBufferParam(c,0,Short,pool.visible[0]);
                        cmd.SetComputeBufferParam(c,0,Middle,pool.visible[1]);
                        cmd.SetComputeBufferParam(c,0,Far,pool.visible[2]);
#if UNITY_EDITOR
                        var second=data.experiment?.Mirror(pool);
                        if(second!=null)for(int j=0;j<3;j++){
                            cmd.SetBufferCounterValue(second.visible[j],0);
                            cmd.SetComputeBufferParam(c,0,Reflected[j],second.visible[j]);
                        }
#endif
                        cmd.DispatchCompute(c,0,(pool.count+63)/64,1,1);
#if UNITY_EDITOR
                        if(second!=null)for(uint j=0;j<3;j++)cmd.CopyCounterValue(second.visible[j],second.args,4+20*j);
#endif
                        for(uint j=0;j<3;j++)cmd.CopyCounterValue(pool.visible[j],pool.args,4+20*j);
                    }
                });
            }
            if(reflect){
                int w=Mathf.Max(64,Mathf.CeilToInt(camera.pixelWidth*well.reflectionScale));
                int h=Mathf.Max(64,Mathf.CeilToInt(camera.pixelHeight*well.reflectionScale));
                var desc=new TextureDesc(w,h){
                    name="Reflected light",clearBuffer=true,clearColor=new Color(.47f,.872f,.684f,1f),
                    format=GraphicsFormat.B10G11R11_UFloatPack32,filterMode=FilterMode.Bilinear,
                    wrapMode=TextureWrapMode.Clamp
                };
                var pool=g.CreateTexture(desc);
                var dep=g.CreateTexture(new TextureDesc(w,h){name="Brook occlusion",clearBuffer=true,depthBufferBits=DepthBits.Depth24});
                using(var b=g.AddRasterRenderPass<Data>("Glade / reflected glade",out var d)){
                    d.bank=bank;d.pond=well;
#if UNITY_EDITOR
                    d.experiment=experiment;
#endif
                    d.eye=camera.transform.position;d.forward=camera.transform.forward;d.near=camera.nearClipPlane;
                    b.SetRenderAttachment(pool,0,AccessFlags.Write);
                    b.SetRenderAttachmentDepth(dep,AccessFlags.Write);
                    if(frame.mainShadowsTexture.IsValid())b.UseTexture(frame.mainShadowsTexture,AccessFlags.Read);
                    for(int i=0;i<handles.Length;i++){
                        if(!bank.Enabled(bank.groups[i].spec.group))continue;
                        Binding r=handles[i];
#if UNITY_EDITOR
                        if(auxiliary){
                            b.UseBuffer(r.mirrorArgs);
                            b.UseBuffer(r.mirrorClose);b.UseBuffer(r.mirrorMiddle);b.UseBuffer(r.mirrorFar);
                            if(separate){b.UseBuffer(r.input);continue;}
                        }
#endif
                        b.UseBuffer(r.input);b.UseBuffer(r.args);b.UseBuffer(r.close);b.UseBuffer(r.middle);b.UseBuffer(r.far);
                    }
                    b.SetGlobalTextureAfterPass(pool,Shader.PropertyToID("_SkyBelow"));
                    b.AllowGlobalStateModification(true);b.AllowPassCulling(false);
                    b.SetRenderFunc(static (Data data,RasterGraphContext ctx)=>{
                        int mode=Shader.PropertyToID("_ReverseBrook");
                        ctx.cmd.SetGlobalFloat(mode,1);
                        foreach(var m in data.pond.reflected){
                            if(!m||!m.sharedMesh||!m.gameObject.activeInHierarchy)continue;
                            var r=m.GetComponent<MeshRenderer>();
                            if(r&&r.enabled){
                                // A manual draw bypasses renderer culling. Use a conservative
                                // sphere with animation slack on the reflected side.
                                var bounds=r.bounds;
                                Vector3 center=bounds.center;
                                float side=2*(center.y-.00713f*center.z);
                                center.y-=side*.999949f;center.z+=side*.00712964f;
                                if(Vector3.Dot(center-data.eye,data.forward)+bounds.extents.magnitude+.39f<data.near)continue;
                                var rig=r.HasPropertyBlock()?r.GetComponentInParent<Wayfarer>():null;
                                ctx.cmd.DrawMesh(m.sharedMesh,m.transform.localToWorldMatrix,r.sharedMaterial,0,0,rig?rig.Properties:null);
                            }
                        }
#if UNITY_EDITOR
                        if(data.experiment!=null)data.experiment.Draw(ctx,true);
                        else
#endif
                        Leaves(data.bank,ctx,true);
                        ctx.cmd.SetGlobalFloat(mode,0);
                    });
                }
            }
            using(var b=g.AddRasterRenderPass<Data>("Glade / leaves and petals",out var d)){
                d.bank=bank;
#if UNITY_EDITOR
                d.experiment=experiment;
#endif
                b.SetRenderAttachment(frame.activeColorTexture,0,AccessFlags.ReadWrite);
                b.SetRenderAttachmentDepth(frame.activeDepthTexture,AccessFlags.ReadWrite);
                if(frame.mainShadowsTexture.IsValid())b.UseTexture(frame.mainShadowsTexture,AccessFlags.Read);
                for(int i=0;i<handles.Length;i++){
                    if(!bank.Enabled(bank.groups[i].spec.group))continue;
                    Binding r=handles[i];
#if UNITY_EDITOR
                    if(experiment!=null&&experiment.Solid){
                        b.UseBuffer(r.mirrorArgs);
                        b.UseBuffer(r.mirrorClose);b.UseBuffer(r.mirrorMiddle);b.UseBuffer(r.mirrorFar);
                    }
#endif
                    b.UseBuffer(r.input);b.UseBuffer(r.args);b.UseBuffer(r.close);b.UseBuffer(r.middle);b.UseBuffer(r.far);
                }
                b.AllowPassCulling(false);
                b.SetRenderFunc(static (Data data,RasterGraphContext ctx)=>{
#if UNITY_EDITOR
                    if(data.experiment!=null){data.experiment.Draw(ctx,false);return;}
#endif
                    Leaves(data.bank,ctx,false);
                });
            }
        }
    }
}
