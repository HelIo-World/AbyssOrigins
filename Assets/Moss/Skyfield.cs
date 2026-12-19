using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Experimental.Rendering;
[DisallowMultipleComponent,ExecuteAlways]
public sealed class Skyfield : MonoBehaviour{
    public Texture3D red,green,blue,visibility;
    public Texture2D occluders;
    public Texture3D rebound;
    [Range(0,2)]public float bounce=1,understory=1,aerial=1;
    Vector4 LightMix(){
        float w=Shader.GetGlobalVector("_LayerMix").z;
        return new Vector4(rebound&&gather?w*bounce:0,rebound&&contact?w*understory:0,w*aerial,w);
    }
    public Sunwell spectrum;
    public ComputeShader integrator;
    [Range(0,2.5f)]public float light=1;
    [Range(0,2.5f)]public float splash=1;
    [Range(0,2.5f)]public float haze=1;
    public bool gather=true,contact=true,patterns=true,shafts=true;
    [Range(0,2)] public float gain=1;
    public void Evaluate(){
        if(!red||!occluders||!spectrum)return;
        Shader.SetGlobalTexture("_SkyOccluders",occluders);
        if(rebound)Shader.SetGlobalTexture("_Rebound",rebound);
        Shader.SetGlobalVector("_Relight",LightMix());
        Shader.SetGlobalTexture("_SkyRed",red);
        Shader.SetGlobalTexture("_SkyGreen",green);
        Shader.SetGlobalTexture("_SkyBlue",blue);
        Shader.SetGlobalTexture("_SkyVisibility",visibility);
        Shader.SetGlobalVector("_SkyFacts",new Vector4(gather?gain:0,contact?1:0,patterns?1:0,0));
    }
    public int intervals=96,columns=216;
    RenderTexture grid;
    public static Vector3Int Size(int columns,int intervals,float aspect,int edge){
        // Conserve an upper bound of 5M RGBA16F voxels, including portrait windows.
        int axis=Mathf.Clamp(edge,8,2048);
        int z=Mathf.Clamp(intervals,8,Mathf.Min(192,axis));
        int budget=5242880/z;
        float a=Mathf.Clamp(aspect,.01f,100);
        int w=Mathf.Clamp(Mathf.RoundToInt(Mathf.Min(columns,Mathf.Sqrt(budget*a))),8,axis);
        w=Mathf.Min(w,budget/8);
        int h=Mathf.Clamp(Mathf.RoundToInt(w/a),8,Mathf.Min(axis,budget/w));
        return new Vector3Int(w,h,z);
    }
    void BeginCamera(ScriptableRenderContext context,Camera cam){
        if(cam!=GetComponent<Camera>() && cam.cameraType!=CameraType.SceneView)return;
        if(spectrum)spectrum.View(cam);
        Evaluate();
        if(!integrator||!spectrum||!spectrum.air||!shafts||cam.orthographic||!SystemInfo.supportsComputeShaders)return;
        Vector3Int dims=Size(columns,intervals,cam.aspect,SystemInfo.maxTexture3DSize);
        int w=dims.x,h=dims.y,z=dims.z;
        if(w<8||h<8||z<8)return;
        if(!grid||grid.width!=w||grid.height!=h||grid.volumeDepth!=z){
            Dispose();
            var desc=new RenderTextureDescriptor(w,h,GraphicsFormat.R16G16B16A16_SFloat,0){
                volumeDepth=z,dimension=TextureDimension.Tex3D,enableRandomWrite=true,
                useMipMap=false,msaaSamples=1
            };
            grid=new RenderTexture(desc){name="Light through leaves",filterMode=FilterMode.Bilinear,
                wrapMode=TextureWrapMode.Clamp,hideFlags=HideFlags.HideAndDontSave};
        }
        if(!grid.IsCreated()&&!grid.Create())return;
        var s=integrator;
        Transform frame=cam.transform;
        float f=Mathf.Tan(cam.fieldOfView*Mathf.Deg2Rad*.5f);
        Vector4 eye=frame.position-spectrum.origin,rx=frame.right*(cam.aspect*f),ry=frame.up*f,rz=frame.forward;
        Vector4 volume=new Vector4(w,h,z,78);
        s.SetVector("_MeadowEye",eye);s.SetVector("_MeadowX",rx);s.SetVector("_MeadowY",ry);s.SetVector("_MeadowZ",rz);
        s.SetVector("_VeilSize",volume);s.SetVector("_AirParams",new Vector4(haze*spectrum.strength,light,splash,0));
        s.SetVector("_SkyFacts",new Vector4(gather?gain:0,contact?1:0,patterns?1:0,1));
        s.SetVector("_Relight",LightMix());
        s.SetVector("_DayCycle",Shader.GetGlobalVector("_DayCycle"));
        s.SetVector("_ShaftDrift",Shader.GetGlobalVector("_ShaftDrift"));
        s.SetFloat("_MossTime",Shader.GetGlobalFloat("_MossTime"));
        s.SetTexture(0,"_Cumulative",grid);
        s.SetTexture(0,"_SkyVisibility",visibility);
        s.SetTexture(0,"_SkyOccluders",occluders);s.SetTexture(0,"_Gouache",spectrum.gouache);
        s.Dispatch(0,(w+7)/8,(h+7)/8,1);
        Shader.SetGlobalVector("_MeadowEye",eye);Shader.SetGlobalVector("_MeadowX",rx);
        Shader.SetGlobalVector("_MeadowY",ry);Shader.SetGlobalVector("_MeadowZ",rz);Shader.SetGlobalVector("_VeilSize",volume);
        Shader.SetGlobalTexture("_AirIntegral",grid);
        Shader.SetGlobalVector("_SkyFacts",new Vector4(gather?gain:0,contact?1:0,patterns?1:0,1));
    }
    void Dispose(){
        if(!grid)return;
        grid.Release();
        if(Application.isPlaying)Destroy(grid);else DestroyImmediate(grid);
        grid=null;
    }
    void OnEnable(){Evaluate();RenderPipelineManager.beginCameraRendering+=BeginCamera;}
    void OnDisable(){
        RenderPipelineManager.beginCameraRendering-=BeginCamera;
        Shader.SetGlobalVector("_SkyFacts",Vector4.zero);
        Shader.SetGlobalVector("_Relight",Vector4.zero);
        Dispose();
    }
}

