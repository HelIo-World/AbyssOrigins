using UnityEngine;
[ExecuteAlways]
[Unity.Scripting.LifecycleManagement.AutoStaticsCleanup]
public sealed partial class Sunwell : MonoBehaviour {
    [System.NonSerialized] public Vector3 origin;
    public Texture2D gouache,low;
    public bool dapple=true;
    [Range(0,1.6f)]public float softness=.64f;
    [Range(0,3.7f)]public float width=1.69f;
    [Range(0,1)]public float shoulder=1f;
    public MeshFilter[] reflected;
    public bool frontToBack=true;
    MeshRenderer solid;
    Material landMaterial; int depthSlot=-1;
    public bool Occluder(Camera c,out MeshRenderer r,out int slot){
        r=null;slot=-1;
        if(reflected==null||reflected.Length<1||!reflected[0])return false;
        if(!solid||solid.transform!=reflected[0].transform)
            solid=reflected[0].GetComponent<MeshRenderer>();
        if(!solid||!solid.enabled||!solid.gameObject.activeInHierarchy||
            (c.cullingMask&(1<<solid.gameObject.layer))==0)return false;
        if(landMaterial!=solid.sharedMaterial){
            landMaterial=solid.sharedMaterial;
            depthSlot=landMaterial?landMaterial.FindPass("Reserve"):-1;
        }
        if(depthSlot<0)return false;
        slot=depthSlot;r=solid;return true;
    }
    public bool reflect=true,waves=true,caustics=true,showReflection=false;
    [Range(.18f,1f)]public float reflectionScale=.48f;
    public static Sunwell active;
    public TextAsset coverage;
    public bool visibilityTest=true;
    public bool waterInView{get;private set;}=true;
    float coverageRatio=1;
    Camera last;
    Matrix4x4 viewProjection;
    TextAsset lastMap;
    float cached;
    public void View(Camera camera){
        var map=visibilityTest?coverage:null;
        var matrix=camera.projectionMatrix*camera.worldToCameraMatrix;
        if(camera!=last||!matrix.Equals(viewProjection)||lastMap!=map){
            cached=map?Cove.Estimate(camera,map,origin):1f;
            last=camera;viewProjection=matrix;lastMap=map;
        }
        // Cove already feathers the projected area. Evaluating a second
        // camera or re-rendering a paused frame must not integrate time.
        coverageRatio=cached;
        waterInView=cached>.001f;
        Apply();
    }
    public bool Mirror=>waterInView&&reflect&&reflected!=null&&reflected.Length>0&&SystemInfo.supportsComputeShaders;
    public bool air=true,brush=true,strays=true,meadow=true,vista=true;
    public float strength=1,phase=3.3f;
    public void Apply(){
        Shader.SetGlobalFloat("_ReverseBrook",0);
        Shader.SetGlobalVector("_Pond",new Vector4(Mirror?coverageRatio:0,waves?1:0,caustics?1:0,showReflection?1:0));
        Shader.SetGlobalTexture("_Gouache",gouache);
        Shader.SetGlobalVector("_GardenFlags",new Vector4(air?1:0,brush?1:0,strays?1:0,meadow?1:0));
        Shader.SetGlobalTexture("_Low",low);
        Shader.SetGlobalVector("_Wash",new Vector4(softness,width,shoulder,0));
        bool colored=dapple&&low&&Planting.active&&Planting.active.visible;
        Shader.SetGlobalVector("_GardenDawn",new Vector4(strength,phase,vista?1:0,colored?1:0));
    }
    void OnPreCull()=>Apply();
    void OnEnable(){active=this;Apply();}
    void OnDisable(){
        if(active==this)active=null;
        Shader.SetGlobalVector("_Pond",Vector4.zero);
        Shader.SetGlobalFloat("_ReverseBrook",0);
    }
    void LateUpdate()=>Apply();
}

