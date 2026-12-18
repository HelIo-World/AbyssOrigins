using System;
using UnityEngine;
using UnityEngine.Rendering;

// Draw the connected lower crowns in two additive layers. A sector never
// exchanges the load-bearing surface for a proxy. Thin flakes grow out of
// a single buried anchor as the camera approaches, and are culled beyond it.
public sealed class LowerAbyss : IDisposable {
    public const int Levels=12;
    public static string Name(int index,bool fine)=>"Lower"+index.ToString("00")+(fine?"Scree":"Vein");
    public int Triangles {get;private set;}
    public int Draws {get;private set;}
    bool disposed;
    readonly Transform gallery;
    readonly MeshRenderer[] stone=new MeshRenderer[2*Levels];
    readonly int[] count=new int[2*Levels];
    readonly Bounds[] bound=new Bounds[2*Levels];
    readonly bool[] active=new bool[2*Levels];
    public LowerAbyss(Transform parent) {
        gallery=new GameObject("Forest of crooked pillars • low tide").transform;
        gallery.gameObject.hideFlags=HideFlags.DontSave;
        gallery.SetParent(parent,false);
        try { Allocate(); }
        catch { Dispose();throw; }
    }
    void Allocate(){
        Material mat=Resources.Load<Material>("LayerSky/Lode");
        if(!mat)throw new InvalidOperationException("Missing Lode material. Run LayerSkyBuild.Build().");
        for(int i=0;i<stone.Length;i++){
            string id=Name(i%Levels,i>=Levels);
            Mesh mesh=Resources.Load<Mesh>("LayerSky/"+id);
            if(!mesh)throw new InvalidOperationException("Missing "+id+". Run LayerSkyBuild.Build().");
            count[i]=checked((int)(mesh.GetIndexCount(0)/3));
            bound[i]=mesh.bounds;
            var g=new GameObject(id);
            g.hideFlags=HideFlags.DontSave;
            g.transform.SetParent(gallery,false);
            g.AddComponent<MeshFilter>().sharedMesh=mesh;
            var surface=g.AddComponent<MeshRenderer>();
            surface.sharedMaterial=mat;
            surface.receiveShadows=false;
            surface.shadowCastingMode=ShadowCastingMode.Off;
            surface.lightProbeUsage=LightProbeUsage.Off;
            surface.reflectionProbeUsage=ReflectionProbeUsage.Off;
            surface.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
            surface.enabled=false;
            stone[i]=surface;
        }
    }
    public void Tick(Plane[] planes,Vector3 eye,int room){
        if(disposed)return;
        Draws=0;
        Triangles=0;
        for(int i=0;i<stone.Length;i++){
            bool fine=i>=Levels;
            bool visible=(!fine||bound[i].SqrDistance(eye)<251*251)&&
                GeometryUtility.TestPlanesAABB(planes,bound[i]);
            if(visible&&fine&&Triangles+count[i]>room)visible=false;
            if(visible){Triangles+=count[i];Draws++;}
            if(visible!=active[i])active[i]=stone[i].enabled=visible;
        }
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        if(!gallery)return;
        gallery.gameObject.SetActive(false);
        if(Application.isPlaying)UnityEngine.Object.Destroy(gallery.gameObject);
        else UnityEngine.Object.DestroyImmediate(gallery.gameObject);
    }
}
