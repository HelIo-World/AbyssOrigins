using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static FaunaKind;

// Active wildlife only. RenderMeshInstanced receives one block per mesh
// band, never one GameObject or Material per instance. The contact wash has
// a separate instanced pass and never enters the directional shadow map.
public sealed partial class Wildlife {
    static readonly int Motion=Shader.PropertyToID("_Cycle"),Flair=Shader.PropertyToID("_Scent");
    static readonly float[] limit={68,56,158,233,17,26,67};
    static readonly float[] detail={14,11,24,53,5,6,13};
    static readonly float[] radius={3.78f,1.48f,2.44f,6.34f,.318f,.752f,1.04f};
    // Two shoals, up to four fish each. The moving sea draws the wake
    // where it intersects the body, even when the surface tips over the rim.
    const int SchoolLimit=8;
    static readonly int TideCount=Shader.PropertyToID("_NarrowsCount"),
        TidePositions=Shader.PropertyToID("_NarrowsHeads"),TideMotion=Shader.PropertyToID("_NarrowsFins");
    readonly Vector4[] heads=new Vector4[SchoolLimit],tails=new Vector4[SchoolLimit];
    readonly Camera eye;
    readonly WildCatalog assets;
    readonly Matrix4x4[] matrices=new Matrix4x4[Limit],pads=new Matrix4x4[Limit];
    static readonly int Paint=Shader.PropertyToID("_Wash");
    readonly Vector4[] wash=new Vector4[Limit];
    readonly MaterialPropertyBlock trace=new MaterialPropertyBlock();
    readonly Vector4[] wave=new Vector4[Limit],pigment=new Vector4[Limit];
    readonly Plane[] planes=new Plane[6];
    readonly int[] bucket=new int[Limit];
    readonly MaterialPropertyBlock mpb=new MaterialPropertyBlock();
    bool disposed;
    // A garden survey is independent of the layer's sky and floor.
    readonly GalleryWalk home;
    readonly Focus focus;
    public Wildlife(Camera cam,FourthGround ground,GalleryWalk garden=null){
        eye=cam;
        land=ground;
        home=garden;
        if(home)focus=cam.GetComponent<Focus>();
        assets=WildCatalog.Project();
        RenderPipelineManager.beginCameraRendering+=Draw;
    }
    void Draw(ScriptableRenderContext _, Camera cam){
        if(disposed||cam!=eye)return;
        if(creek){
            if(!home||home.OnLayer||home.studio||!home.CurrentActor)return;
            Survey(home.CurrentActor.position,-1,focus.time);
        }
        Visible=DrawCalls=Triangles=0;
        var p=eye.transform.position;
        GeometryUtility.CalculateFrustumPlanes(eye.projectionMatrix*eye.worldToCameraMatrix,planes);
        int flags=0,shadows=0,swimming=0;
        for(int i=0;i<Count;i++){
            ref Resident a=ref live[i];
            int k=(int)a.species;
            float d=Vector3.Distance(p,a.at),rad=radius[k]*a.size;
            if(d>=limit[k]||d<.27f||!GeometryUtility.TestPlanesAABB(planes,new Bounds(a.at,Vector3.one*(2*rad)))){bucket[i]=-1;continue;}
            int index=k+(d>detail[k]*a.size?WildCatalog.Species:0);
            flags|=1<<index;
            bucket[i]=index;
            Visible++;
            float fade=Hermite(limit[k],limit[k]*.766f,d);
            if(k<=1)fade*=Hermite(.97f*a.size,1.88f*a.size,d);
            else if(k==4)fade*=Hermite(.27f,.71f,d);
            a.scent.z=fade;
            if(k<2&&d<19){
                var direction=Quaternion.LookRotation(a.head,a.up);
                Vector3 axes=(k==0?new Vector3(1.36f,1,1.6f):new Vector3(.598f,1,1.04f))*a.size*fade;
                wash[shadows]=Vector4.zero;
                pads[shadows++]=Matrix4x4.TRS(a.at+a.up*.038f,direction,axes);
            }else if(a.species==Hama&&swimming<SchoolLimit){
                var dir=Flat(a.head).normalized;
                var wet=(a.at.y-a.scent.w)/a.size;
                heads[swimming]=new Vector4(a.at.x,a.at.z,1f/a.size,Hermite(-.387f,-.08f,wet)*fade);
                tails[swimming++]=new Vector4(dir.x,dir.z,a.cycle.y,a.at.y);
            }else if(a.species==Demon){
                var ahead=Flat(a.head).normalized;
                var up=a.inBrook?new Vector3(0,1,-.00713f).normalized:Vector3.up;
                var dir=Quaternion.LookRotation(Vector3.ProjectOnPlane(ahead,up),up);
                var axes=new Vector3(.667f,1,1.19f)*a.size;
                Vector3 mid=new Vector3(a.at.x,a.scent.w+.009f,a.at.z);
                float wet=(a.at.y-a.scent.w)/a.size;
                wash[shadows]=new Vector4(1,a.cycle.x,a.cycle.y,Hermite(-.267f,-.069f,wet)*fade);
                pads[shadows++]=Matrix4x4.TRS(mid-dir*Vector3.forward*(axes.z*.281f),dir,axes);
            }
        }
        if(!creek){
            if(swimming>0){
                Shader.SetGlobalVectorArray(TidePositions,heads);
                Shader.SetGlobalVectorArray(TideMotion,tails);
            }
            Shader.SetGlobalInteger(TideCount,swimming);
        }
        if(flags==0)return;
        var args=new RenderParams(assets.gouache){
            camera=cam,receiveShadows=true,
            shadowCastingMode=ShadowCastingMode.On,
            motionVectorMode=MotionVectorGenerationMode.Camera,
            lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off
        };
        for(int b=0;b<WildCatalog.Species*2;b++){
            if((flags&(1<<b))==0)continue;
            int j=b%WildCatalog.Species;
            int n=0;Bounds box=default;
            for(int i=0;i<Count;i++)if(bucket[i]==b){
                ref Resident a=ref live[i];
                Quaternion rot=Quaternion.LookRotation(a.head,a.up)*Quaternion.AngleAxis(-a.bank,Vector3.forward);
                matrices[n]=Matrix4x4.TRS(a.at,rot,Vector3.one*a.size);
                wave[n]=a.cycle;pigment[n]=a.scent;
                var bound=new Bounds(a.at,Vector3.one*(2*a.size*radius[j]));
                if(n==0)box=bound;else box.Encapsulate(bound);
                n++;
            }
            bool high=b<WildCatalog.Species;
            var model=high?assets.near[j]:assets.far[j];
            args.worldBounds=box;
            args.material=assets.gouache;
            args.shadowCastingMode=j==6?ShadowCastingMode.Off:ShadowCastingMode.On;
            args.matProps=mpb;
            mpb.SetVectorArray(Motion,wave);mpb.SetVectorArray(Flair,pigment);
            Graphics.RenderMeshInstanced(in args,model,0,matrices,n);
            int cost=(int)model.GetIndexCount(0)/3*n;
            DrawCalls++;Triangles+=cost;
            if(high){
                args.material=assets.outline;
                args.shadowCastingMode=ShadowCastingMode.Off;
                Graphics.RenderMeshInstanced(in args,model,0,matrices,n);
                DrawCalls++;Triangles+=cost;
            }
        }
        if(shadows>0){
            args.worldBounds=new Bounds(p,Vector3.one*148);
            args.material=assets.contact;
            trace.SetVectorArray(Paint,wash);args.matProps=trace;
            args.shadowCastingMode=ShadowCastingMode.Off;
            Graphics.RenderMeshInstanced(in args,assets.oval,0,pads,shadows);
            DrawCalls++;Triangles+=shadows*2;
        }
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        RenderPipelineManager.beginCameraRendering-=Draw;
        if(!creek){Shader.SetGlobalVector(Brood,Vector4.zero);Shader.SetGlobalInteger(TideCount,0);}
    }
}