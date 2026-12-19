using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Descent;

// The cavern straddles the current descent. It supplies no alternate ground
// or player collisions: the same s,u pair always reaches the same floor.
public sealed class Hollow : IDisposable {
    public const int Span=132, Count=12, Chunk=22;
    public static string Name(int k,int kind)=>"Hollow"+k.ToString("00")+
        (kind==0?"Crust":kind==1?"Choir":"Window");
    public static bool Clips(float s,float u,float y,float radius) {
        float d=Abs(s-Cave);
        if(d>Span+3+radius)return false;
        Strip f=Cross(s);
        // Clear the walking footprint. Stop a spring-arm before it can look
        // through the vaulted ribs or see past the buried skirt of the wall.
        float gap=Min(u+f.l,f.h-u);
        // The lower seam sits under the trail and bends again just above
        // it. Allow for the chord of each unit strip and a grazing near plane.
        if(gap<radius+.26f)return true;
        float ground=gap<7?Lerp(f.y,Rise(s,u,f),Descent.Fade(7,4,gap)):f.y;
        float upper=4.96f-1.03f*Descent.Fade(96,112,d);
        return y-ground+radius>Min(upper,1.91f+.451f*gap);
    }
    readonly Camera lens;
    readonly Transform vault;
    readonly MaterialPropertyBlock veil=new MaterialPropertyBlock();
    readonly MeshRenderer[] rock=new MeshRenderer[3*Count];
    readonly int[] counts=new int[3*Count];
    readonly Bounds[] area=new Bounds[3*Count];
    readonly Plane[] cone=new Plane[6];
    readonly bool[] showing=new bool[3*Count];
    bool disposed;
    public int Draws{get;private set;}
    public int Triangles{get;private set;}
    public Hollow(Transform parent,Camera lens){
        this.lens=lens;
        vault=new GameObject("Dead Crystal Cave • veins and roof").transform;
        vault.gameObject.hideFlags=HideFlags.DontSave;
        vault.SetParent(parent,false);
        try { Survey(); }
        catch { Dispose();throw; }
    }
    void Survey(){
        const string folder="LayerSky/";
        Material wall=Resources.Load<Material>(folder+"Aster");
        Material mist=Resources.Load<Material>(folder+"Skylight");
        if(!wall||!mist)throw new InvalidOperationException("Run LayerSkyBuild.DeadCrystal() before opening the cavern.");
        // Reuse the three actual openings and their axes for the reflected
        // light on wet slate. Source data is eight vertices per shaft.
        var holes=new Vector4[3];
        var frames=new Vector4[3];
        var uv=new System.Collections.Generic.List<Vector4>(8);
        int window=0;
        for(int kind=0;kind<3;kind++)for(int k=0;k<Count;k++){
            if(kind==2&&!Shaft(k))continue;
            int idx=kind*Count+k;
            string key=Name(k,kind);
            var mesh=Resources.Load<Mesh>(folder+key);
            if(!mesh)throw new InvalidOperationException("Missing "+key+". Build DeadCrystal.");
            counts[idx]=checked((int)(mesh.GetIndexCount(0)/3));
            area[idx]=mesh.bounds;
            if(kind==2&&mesh.isReadable&&window<holes.Length){
                var axis=mesh.normals[0];
                mesh.GetUVs(0,uv);
                holes[window]=uv[0];
                mesh.GetUVs(1,uv);
                frames[window++]=new Vector4(axis.x,axis.z,uv[0].x,uv[0].w);
            }
            var node=new GameObject(key);
            node.hideFlags=HideFlags.DontSave;
            node.transform.SetParent(vault,false);
            node.AddComponent<MeshFilter>().sharedMesh=mesh;
            var renderer=node.AddComponent<MeshRenderer>();
            renderer.sharedMaterial=kind==2?mist:wall;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            renderer.receiveShadows=false;
            renderer.lightProbeUsage=LightProbeUsage.Off;
            renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
            renderer.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
            renderer.enabled=false;
            rock[idx]=renderer;
        }
        Shader.SetGlobalVectorArray("_VaultOpenings",holes);
        Shader.SetGlobalVectorArray("_VaultFrames",frames);
    }
    public static bool Shaft(int k)=>k==2||k==6||k==9;
    public void Tick(Vector3 feet,float station,float time){
        if(disposed||!vault||!lens)return;
        int previous=Draws;
        Triangles=Draws=0;
        Vector3 eye=lens.transform.position;
        bool around=Abs(eye.y-Cross(Cave).y)<lens.farClipPlane*1.72f+159;
        if(!around&&previous==0)return;
        if(around)GeometryUtility.CalculateFrustumPlanes(lens,cone);
        for(int i=0;i<rock.Length;i++){
            if(counts[i]==0)continue;
            bool visible=around&&GeometryUtility.TestPlanesAABB(cone,area[i]);
            if(visible&&i>=Count)visible=area[i].SqrDistance(eye)<(i>=2*Count?136*136:84*84);
            if(visible&&i>=Count&&i<2*Count){
                float d=Sqrt(area[i].SqrDistance(eye));
                float mix=d<=67f?0:Max(.00025f,SmoothStep(1,0,InverseLerp(67f,84f,d)));
                veil.SetFloat("_ReliefPair",mix);
                rock[i].SetPropertyBlock(veil);
            }
            if(visible){Triangles+=counts[i];Draws++;}
            if(visible!=showing[i])showing[i]=rock[i].enabled=visible;
        }
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        if(!vault)return;
        vault.gameObject.SetActive(false);
        if(Application.isPlaying)UnityEngine.Object.Destroy(vault.gameObject);
        else UnityEngine.Object.DestroyImmediate(vault.gameObject);
    }
}