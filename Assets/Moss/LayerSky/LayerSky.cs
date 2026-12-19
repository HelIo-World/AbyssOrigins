using System;
using UnityEngine;
using UnityEngine.Rendering;

// A single weather stack for the whole continuous shaft. Keep all objects under
// the fourth-layer root so the study and the old creek can suspend it at once.
public sealed class LayerSky : IDisposable {
    public static readonly Vector3 Narrows=new Vector3(57,-3024,-3);
    static readonly int State=Shader.PropertyToID("_SkyState"),PoolMist=Shader.PropertyToID("_PoolMist");
    readonly Camera lens;
    readonly Transform stage;
    readonly MeshRenderer air,sea,wind,mist,rain;
    readonly MaterialPropertyBlock atmosphere=new MaterialPropertyBlock();
    const string Folder="LayerSky/";
    public LayerSky(Transform parent,Camera lens) {
        this.lens=lens;
        stage=new GameObject("Light through the Great Fault").transform;
        stage.gameObject.hideFlags=HideFlags.DontSave;
        stage.SetParent(parent,false);
        stage.gameObject.SetActive(false);
        try {
            air=Draw("Air");
            sea=Draw("Tide",Narrows);
            mist=Draw("Vapour",Narrows);
            wind=Draw("Spindrift");
            rain=Draw("Shower");
        } catch {
            Dispose();
            throw;
        }
    }
    MeshRenderer Draw(string name,Vector3 location=default) {
        Mesh mesh=Resources.Load<Mesh>(Folder+name+"Mesh");
        Material ink=Resources.Load<Material>(Folder+name);
        if(!mesh||!ink)
            throw new InvalidOperationException("Incomplete LayerSky resources. Run LayerSkyBuild.Build() before play. Missing "+name);
        GameObject obj=new GameObject(name);
        obj.hideFlags=HideFlags.DontSave;
        obj.transform.SetParent(stage,false);
        obj.transform.position=location;
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        MeshRenderer draw=obj.AddComponent<MeshRenderer>();
        draw.sharedMaterial=ink;
        draw.shadowCastingMode=ShadowCastingMode.Off;
        draw.receiveShadows=false;
        draw.lightProbeUsage=LightProbeUsage.Off;
        draw.reflectionProbeUsage=ReflectionProbeUsage.Off;
        draw.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        return draw;
    }
    static float Ease(float lo,float hi,float x) {
        float t=Mathf.Clamp01((x-lo)/(hi-lo));
        return t*t*(3-2*t);
    }
    static readonly string[] Stones={"Acid","Nimbus","Fumarole"};
    readonly Formation[] banks=new Formation[3];
    sealed class Formation {
        public readonly Transform root;
        public readonly MeshRenderer near,far,plume;
        public readonly float detail,limit;
        public bool parked;
        public Formation(int id,Transform stage){
            GameObject source=Resources.Load<GameObject>(Folder+Stones[id]);
            if(!source)throw new InvalidOperationException("Build the formation "+Stones[id]+" before placing it.");
            root=UnityEngine.Object.Instantiate(source,stage,false).transform;
            root.gameObject.hideFlags=HideFlags.DontSave;
            near=root.Find("Near").GetComponent<MeshRenderer>();
            far=root.Find("Far").GetComponent<MeshRenderer>();
            plume=root.Find("Plume").GetComponent<MeshRenderer>();
            detail=id==2?58f:86f;
            limit=id==2?217f:309f;
        }
        public void Offer(Vector3 eye,MaterialPropertyBlock state){
            if(parked)return;
            float d=Vector3.Distance(root.position,eye);
            bool visible=d<limit;
            if(root.gameObject.activeSelf!=visible)root.gameObject.SetActive(visible);
            if(!visible)return;
            float t=Mathf.InverseLerp(detail-9,detail+9,d);
            float mix=t>0&&t<1?Mathf.Clamp(Mathf.SmoothStep(0,1,t),.00025f,.99975f):0;
            if(near.enabled!=(t<1))near.enabled=t<1;
            if(far.enabled!=(t>0))far.enabled=t>0;
            if(near.enabled){
                state.SetFloat("_ReliefPair",-mix);
                near.SetPropertyBlock(state);
            }
            if(far.enabled){
                if(d>.89f*limit)mix=Mathf.Max(.00025f,Mathf.SmoothStep(1,0,Mathf.InverseLerp(.89f*limit,limit,d)));
                state.SetFloat("_ReliefPair",mix);
                far.SetPropertyBlock(state);
            }
            state.SetFloat("_ReliefPair",0);
            plume.SetPropertyBlock(state);
        }
    }
    // Anchors face -Z in their own local space. Supply one world bearing
    // from a landmark to the viewing terrace, undercroft centered at y=0.
    public void Landmark(int id,Vector3 centre,Vector3 towardViewer){
        if(id<0||id>=banks.Length)throw new ArgumentOutOfRangeException(nameof(id));
        if(!stage)throw new ObjectDisposedException(nameof(LayerSky));
        towardViewer.y=0;
        if(towardViewer.sqrMagnitude<1e-7f)throw new ArgumentException("A horizontal bearing is required",nameof(towardViewer));
        var shelf=banks[id]??(banks[id]=new Formation(id,stage));
        shelf.parked=false;
        shelf.root.SetPositionAndRotation(centre,Quaternion.LookRotation(-towardViewer.normalized,Vector3.up));
    }
    // Hide immediately while a sector is parked. A released instance is
    // recreated on the next Landmark call, with shared Resources retained.
    public void RemoveLandmark(int id,bool release=false) {
        if(id<0||id>=banks.Length)throw new ArgumentOutOfRangeException(nameof(id));
        var shelf=banks[id];
        if(shelf==null||!stage)return;
        shelf.parked=true;
        shelf.root.gameObject.SetActive(false);
        if(!release)return;
        banks[id]=null;
        if(Application.isPlaying)UnityEngine.Object.Destroy(shelf.root.gameObject);
        else UnityEngine.Object.DestroyImmediate(shelf.root.gameObject);
    }
    static readonly int SourceCount=Shader.PropertyToID("_SkyPlumeCount");
    public const int PlumeLimit=16;
    static readonly int Strengths=Shader.PropertyToID("_SkyWeights");
    readonly float[] strengths=new float[PlumeLimit];
    static readonly int Sources=Shader.PropertyToID("_SkyPlumes");
    readonly Vector4[] plumes=new Vector4[PlumeLimit];
    int plumeCount,lastCount;
    // Offers are valid for one Tick. Pool fixed-size GPU slots so disappearances
    // at chunk boundaries never leave a stale impact suspended in the air.
    public void Mist(Vector3 p,float radius,float strength=1) {
        if(radius<=0||strength<=0||plumeCount>=PlumeLimit)return;
        strengths[plumeCount]=Mathf.Clamp01(strength);
        plumes[plumeCount++]=new Vector4(p.x,p.y,p.z,radius);
    }
    void Flush() {
        for(int k=plumeCount;k<lastCount;k++){
            plumes[k]=Vector4.zero;
            strengths[k]=0;
        }
        lastCount=plumeCount;
        plumeCount=0;
    }
    public void Tick(Vector3 feet,float time,float enclosed,float basin=0) {
        Flush();
        if(!stage||!lens)return;
        float outside=1-Ease(0,1,enclosed);
        bool visible=outside>.0005f;
        if(stage.gameObject.activeSelf!=visible)stage.gameObject.SetActive(visible);
        if(!visible)return;
        float y=feet.y;
        float cups=Ease(-1160,-650,y)*Ease(2062,1872,y);
        float garden=Ease(-700,-370,y)*Ease(320,41,y);
        Vector3 eye=lens.transform.position;
        atmosphere.Clear();
        atmosphere.SetVector(State,new Vector4(time,outside,cups,garden));
        atmosphere.SetFloat(PoolMist,basin);
        Show(air,true,eye);

        // Near the opening the tall central falls are visible above the sea.
        bool gate=eye.y<Narrows.y+Mathf.Min(865f,lens.farClipPlane+343f);
        Show(sea,gate,Narrows);
        Show(mist,gate,Narrows);
        for(int j=0;j<banks.Length;j++)banks[j]?.Offer(eye,atmosphere);
        atmosphere.SetFloat(SourceCount,lastCount);
        if(lastCount>0||cups>.0001f){
            atmosphere.SetVectorArray(Sources,plumes);
            atmosphere.SetFloatArray(Strengths,strengths);
        }
        Show(wind,true,eye);
        Show(rain,cups>.0001f||lastCount>0,eye);
    }
    void Show(MeshRenderer surface,bool active,Vector3 position){
        if(surface.enabled!=active)surface.enabled=active;
        if(!active)return;
        surface.transform.position=position;
        surface.SetPropertyBlock(atmosphere);
    }
    public void Dispose(){
        if(!stage)return;
        stage.gameObject.SetActive(false);
        if(Application.isPlaying)UnityEngine.Object.Destroy(stage.gameObject);
        else UnityEngine.Object.DestroyImmediate(stage.gameObject);
    }
}
