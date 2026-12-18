using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

// Full meshes at world positions, built once per Dawn instance. Study and
// ordinary edit-mode scene loading never install them. No per-frame work.
[DisallowMultipleComponent]
public sealed class OrbitBackdrop : MonoBehaviour {
    const HideFlags Temporary=HideFlags.DontSaveInEditor|HideFlags.DontSaveInBuild;
    Mesh west,north;
    MeshFilter[] original,extended;
    Sunwell pond;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Subscribe(){
        SceneManager.sceneLoaded-=Loaded;
        SceneManager.sceneLoaded+=Loaded;
    }
    static void Loaded(Scene scene,LoadSceneMode mode){
        if(!Application.isPlaying||scene.name!="Dawn")return;
        foreach(var root in scene.GetRootGameObjects()){
            var well=root.GetComponentInChildren<Sunwell>();
            if(well){Attach(well.GetComponent<Camera>());return;}
        }
    }

    public static OrbitBackdrop Attach(Camera lens){
        if(!lens||lens.gameObject.scene.name!="Dawn")return null;
        var focus=lens.GetComponent<Focus>();
        var well=lens.GetComponent<Sunwell>();
        if(!focus||focus.studio||!well||well.reflected==null||well.reflected.Length==0)return null;
        var vale=well.reflected[0];
        if(!vale||!vale.transform.parent)return null;
        var source=vale.GetComponent<MeshRenderer>();
        if(!source||!source.sharedMaterial)return null;
        var parent=vale.transform.parent;
        var previous=parent.GetComponentInChildren<OrbitBackdrop>(true);
        if(previous)return previous;
        var root=new GameObject("Far roots"){hideFlags=Temporary};
        root.transform.SetParent(parent,false);
        var belt=root.AddComponent<OrbitBackdrop>();
        try{
            belt.pond=well;
            belt.original=well.reflected;
            belt.extended=new MeshFilter[belt.original.Length+2];
            Array.Copy(belt.original,belt.extended,belt.original.Length);
            belt.extended[belt.original.Length]=belt.Make(source,"West",OrbitBackdropGrove.West(),out belt.west);
            belt.extended[belt.original.Length+1]=belt.Make(source,"North",OrbitBackdropGrove.North(),out belt.north);
            // Preserve slot zero for the terrain depth pass. Both new pieces
            // are included in the existing mirrored grove when water is seen.
            well.reflected=belt.extended;
            return belt;
        }catch{belt.Remove();throw;}
    }

    MeshFilter Make(MeshRenderer source,string label,OrbitBackdropGrove g,out Mesh mesh){
        mesh=new Mesh{name="Far roots / "+label,hideFlags=Temporary};
        mesh.SetVertices(g.points);
        mesh.SetNormals(g.normals);
        mesh.SetColors(g.pigment);
        mesh.SetUVs(0,g.bark);mesh.SetUVs(1,g.ambient);
        mesh.SetTriangles(g.triangles,0,true);
        mesh.UploadMeshData(true);
        var child=new GameObject(label){layer=source.gameObject.layer,hideFlags=Temporary};
        child.transform.SetParent(transform,false);
        var piece=child.AddComponent<MeshFilter>();
        piece.sharedMesh=mesh;
        var r=child.AddComponent<MeshRenderer>();
        r.sharedMaterial=source.sharedMaterial;
        r.shadowCastingMode=ShadowCastingMode.Off;
        r.lightProbeUsage=LightProbeUsage.Off;
        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        r.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        return piece;
    }

    // The comparison keeps pose, lighting, instancing and projection fixed.
    public void Show(bool value)=>gameObject.SetActive(value);

    void Release(){
        if(pond&&ReferenceEquals(pond.reflected,extended))pond.reflected=original;
        if(west)Discard(west);
        if(north)Discard(north);
        pond=null;west=north=null;
    }
    static void Discard(UnityEngine.Object item){
        if(Application.isPlaying)Destroy(item);
        else DestroyImmediate(item);
    }
    public void Remove(){
        Release();
        Discard(gameObject);
    }
    void OnDestroy()=>Release();
}
