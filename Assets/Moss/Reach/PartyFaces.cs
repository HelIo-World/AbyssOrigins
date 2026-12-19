using UnityEngine;
using UnityEngine.Rendering;

// Draw the live party into a single small atlas. Read the same pose block
// as the world, including the eyelids, gaze, mouth, hair and head joint.
sealed class PartyFaces : System.IDisposable {
    const int Size=192;
    static readonly int Crop=Shader.PropertyToID("_Crop");
    static readonly int Atlas=Shader.PropertyToID("_Faces");
    static readonly string[] Masks={"_Twine","_Cheek","_Companions"};
    static readonly Vector4[] framing={
        new(0,.785f,-.056f,.161f),new(0,.862f,-.051f,.14f),new(0,.851f,-.052f,.141f)
    };
    readonly RenderTexture atlas;
    readonly Material paint;
    readonly CommandBuffer cmds=new(){name="Squad • live portrait strip"};
    readonly MaterialPropertyBlock[] pose={new(),new(),new()};
    readonly Transform[] roots=new Transform[3];
    readonly MeshRenderer[] ink=new MeshRenderer[3];
    readonly Mesh[] meshes=new Mesh[3];
    public PartyFaces(Material journal){
        atlas=new RenderTexture(3*Size,Size,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear){
            name="Live party",filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp,
            useMipMap=true,autoGenerateMips=false
        };
        paint=new Material(Resources.Load<Shader>("Rim/Cameo"));
        journal.SetTexture(Atlas,atlas);
    }
    public void Draw(GalleryWalk world){
        if(!atlas.IsCreated())atlas.Create();
        cmds.Clear();
        cmds.SetRenderTarget(atlas);
        cmds.ClearRenderTarget(true,true,Color.clear);
        for(int i=0;i<3;i++){
            var root=world.Member(i);
            if(!root)continue;
            if(roots[i]!=root){
                roots[i]=root;
                var detail=root.GetComponent<TravelerDetail>();
                ink[i]=detail.body.GetComponent<MeshRenderer>();
                // Keep the face geometry when the corresponding character
                // is at the distant world LOD or behind the camera.
                meshes[i]=detail.walk?detail.walk:detail.close;
                foreach(var name in Masks){
                    var source=ink[i].sharedMaterial;
                    var tex=source.GetTexture(name);
                    if(tex)paint.SetTexture(name,tex);
                }
            }
            var data=pose[i];
            ink[i].GetPropertyBlock(data);
            data.SetVector(Crop,framing[i]);
            cmds.SetViewport(new Rect(i*Size,0,Size,Size));
            cmds.DrawMesh(meshes[i],Matrix4x4.identity,paint,0,0,data);
        }
        cmds.GenerateMips(atlas);
        Graphics.ExecuteCommandBuffer(cmds);
    }
    public void Dispose(){
        cmds.Release();
        if(atlas)atlas.Release();
        foreach(Object o in new Object[]{paint,atlas}){
            if(!o)continue;
            if(Application.isPlaying)Object.Destroy(o);else Object.DestroyImmediate(o);
        }
    }
}
