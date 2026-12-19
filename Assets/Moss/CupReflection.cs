using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Experimental.Rendering;
using static UnityEngine.Mathf;

// Only the layer under the party needs a live image. Its matte is the
// actual animated silhouette, with the same detail choice as the main view.
// All other collectors only use sky, bank and pigment from Watershed.
internal sealed class CupReflection:ScriptableRenderPass {
    static readonly int Below=Shader.PropertyToID("_CupBelow");
    static readonly int Sheet=Shader.PropertyToID("_CupSheet");
    static readonly int Mode=Shader.PropertyToID("_ReverseBrook");
    readonly Vector3 ford=Descent.Square(Descent.Ford,0);
    readonly Vector3 bath=Descent.BathOrigin;
    struct Body {
        Transform root;
        MeshRenderer source;
        public MeshRenderer Bind(Transform who){
            if(root!=who||!source){
                root=who;
                source=null;
                if(who&&who.TryGetComponent<TravelerDetail>(out var model)&&model.body)
                    source=model.body.GetComponent<MeshRenderer>();
            }
            return source;
        }
    }
    sealed class Reflection {
        public FourthWorld landscape;
        public Material wash;
        public Plane[] frustum;
        public Vector3 eye;
        public int pass;
        public MeshRenderer leader,a,b;
        public Vector4 sheet;
    }
    Body leader,first,second;
    static float Near(Vector3 delta,float radius){
        if(Abs(delta.y)>=2.55f)return 0;
        float r=delta.x*delta.x+delta.z*delta.z;
        return InverseLerp((radius+2.5f)*(radius+2.5f),radius*radius,r)*InverseLerp(2.55f,.66f,Abs(delta.y));
    }
    float Height(Vector3 p,out float gain){
        gain=Near(p-ford,11.7f);
        if(gain>0)return ford.y-.004f;
        gain=Near(p-bath,4.55f);
        if(gain>0)return bath.y+.09f;
        for(int i=0;i<RimRoute.Count;i++){
            if(RimRoute.Shore(i))continue;
            Vector3 s=RimRoute.Seat(i);
            gain=Near(p-s,11.7f*RimRoute.Scale(i));
            if(gain>0)return s.y-.0034f;
        }
        return 0;
    }
    readonly Plane[] planes=new Plane[6];
    Material wash;
    int pass;
    Focus party;
    float level,mix;
    public bool Prepare(Camera view){
        Shader.SetGlobalVector(Sheet,Vector4.zero);
        if(!view||view.cameraType!=CameraType.Game||!view.TryGetComponent(out party)||
           !party.exploring||party.studio||!party.subject)return false;
        level=Height(party.subject.position,out mix);
        return mix>0&&view.transform.position.y>level;
    }
    public override void RecordRenderGraph(RenderGraph g,ContextContainer f){
        var view=f.Get<UniversalCameraData>().camera;
        var world=f.Get<UniversalResourceData>();
        float scale=Min(.375f,768f/Max(1,view.pixelWidth));
        int w=Max(64,CeilToInt(view.pixelWidth*scale));
        int h=Max(48,CeilToInt(view.pixelHeight*scale));
        var ink=g.CreateTexture(new TextureDesc(w,h){
            name="Wading / silhouettes",clearBuffer=true,clearColor=Color.clear,
            format=GraphicsFormat.R8G8B8A8_UNorm,filterMode=FilterMode.Bilinear,
            wrapMode=TextureWrapMode.Clamp
        });
        var depth=g.CreateTexture(new TextureDesc(w,h){
            name="Wading / depth",clearBuffer=true,depthBufferBits=DepthBits.Depth24
        });
        using var b=g.AddRasterRenderPass<Reflection>("Cups / waterline",out var d);
        d.leader=leader.Bind(party.subject);
        d.a=first.Bind(party.WalkerA); d.b=second.Bind(party.WalkerB);
        d.sheet=new Vector4(level,1f/w,1f/h,mix);
        d.landscape=view.TryGetComponent<GalleryWalk>(out var game)?game.Landscape:null;
        d.eye=view.transform.position;
        if(!wash&&d.landscape!=null){
            // Already resident while traveling the upper layer.
            var lod=Resources.Load<GameObject>("Goblet/Shallow").GetComponent<LODGroup>();
            wash=lod.GetLODs()[1].renderers[0].sharedMaterial;
            pass=wash.FindPass("CastBank");
        }
        var reflection=Matrix4x4.identity;
        reflection.m11=-1;reflection.m13=2*level;
        GeometryUtility.CalculateFrustumPlanes(view.projectionMatrix*view.worldToCameraMatrix*reflection,planes);
        d.frustum=planes;d.wash=wash;d.pass=pass;
        b.SetRenderAttachment(ink,0,AccessFlags.Write);
        b.SetRenderAttachmentDepth(depth,AccessFlags.Write);
        if(world.mainShadowsTexture.IsValid())b.UseTexture(world.mainShadowsTexture);
        b.SetGlobalTextureAfterPass(ink,Below);
        b.AllowGlobalStateModification(true);
        b.AllowPassCulling(false);
        b.SetRenderFunc(static (Reflection r,RasterGraphContext ctx)=>{
            ctx.cmd.SetGlobalVector(Sheet,r.sheet);
            r.landscape?.Fauna?.Below(ctx);
            ctx.cmd.SetGlobalFloat(Mode,2);
            if(r.wash&&r.pass>=0)
                r.landscape?.CastBank(ctx,r.frustum,r.eye,r.sheet.x,r.wash,r.pass);
            Draw(ctx,r.leader); Draw(ctx,r.a); Draw(ctx,r.b);
            ctx.cmd.SetGlobalFloat(Mode,0);
        });
    }
    static void Draw(RasterGraphContext ctx,MeshRenderer r){
        if(r&&r.enabled&&r.gameObject.activeInHierarchy&&r.sharedMaterial)
            ctx.cmd.DrawRenderer(r,r.sharedMaterial,0,0);
    }
}
