using System;
using UnityEngine;
using static UnityEngine.Mathf;

// A small world-locked imprint at the base of the actual visible herbs and
// rock feet. Works at grazing angles without acquiring a screen-space halo
// around the party. The compute pass shares Seedhead's accepted roots, so a
// fading seed or a culled plant never leaves an unrelated dark dot.
internal sealed class LeafShade : IDisposable {
    const int Width=576;
    const float Rate=24;
    static readonly int Window=Shader.PropertyToID("_ShadeWindow"),
        Mass=Shader.PropertyToID("_RootMass"), Ink=Shader.PropertyToID("_RootInk"),
        Cuts=Shader.PropertyToID("_ContactCuts"), Plate=Shader.PropertyToID("_NearShade");
    readonly ComputeShader kernel;
    readonly int erase,print,distil;
    readonly GraphicsBuffer density;
    GraphicsBuffer press;
    readonly RenderTexture atlas;
    readonly Action<LeafShade,Vector3> footprints;
    // Two vectors per impression. XY is its centre, ZW its major and
    // minor radii. The second XY rotates into the local frame.
    Vector4[] profiles=new Vector4[384];
    Vector3 eye;
    int count;
    public LeafShade(ComputeShader seed,Action<LeafShade,Vector3> footprints){
        this.footprints=footprints;
        kernel=seed;
        erase=kernel.FindKernel("Erase");
        print=kernel.FindKernel("Impress");
        distil=kernel.FindKernel("Soften");
        try{
            density=new GraphicsBuffer(GraphicsBuffer.Target.Structured,Width*Width,4){name="Fourth / root mass"};
            atlas=new RenderTexture(Width,Width,0,RenderTextureFormat.RHalf,RenderTextureReadWrite.Linear){
                name="Fourth / soft contacts",enableRandomWrite=true,filterMode=FilterMode.Bilinear,
                wrapMode=TextureWrapMode.Clamp,hideFlags=HideFlags.DontSave
            };
            if(!atlas.Create())throw new InvalidOperationException("Unable to create ground contact map.");
        }catch{Dispose();throw;}
    }
    public void Ellipse(float x,float z,float a,float b,float dx,float dz,float ink){
        float distance=(x-eye.x)*(x-eye.x)+(z-eye.z)*(z-eye.z);
        float fade=1f-SmoothStep(0,1,InverseLerp(11+Max(a,b),14+Max(a,b),Sqrt(distance)));
        if(fade==0||a<.025f||b<.025f)return;
        if(count+2>profiles.Length)Array.Resize(ref profiles,profiles.Length*2);
        profiles[count++]=new Vector4(x,z,a,b);
        profiles[count++]=new Vector4(dx,dz,ink*fade,0);
    }
    public void Start(Vector3 origin,int dense,int sparse){
        eye=origin;
        var view=new Vector4(Floor(origin.x*Rate)-Width/2,Floor(origin.z*Rate)-Width/2,Rate,Width);
        kernel.SetVector(Window,view);
        kernel.SetBuffer(erase,Mass,density);
        kernel.Dispatch(erase,Width/8,Width/8,1);
        kernel.SetBuffer(dense,Mass,density);
        kernel.SetBuffer(sparse,Mass,density);
        count=0;
        footprints?.Invoke(this,eye);
        if(count>0){
            if(press==null||press.count<count){
                press?.Dispose();
                press=new GraphicsBuffer(GraphicsBuffer.Target.Structured,profiles.Length,16){name="Fourth / stone roots"};
            }
            press.SetData(profiles,0,0,count);
            kernel.SetBuffer(print,Cuts,press);
            kernel.SetBuffer(print,Mass,density);
            kernel.Dispatch(print,count/2,1,1);
        }
        Shader.SetGlobalVector(Window,view);
    }
    public void Finish(){
        kernel.SetBuffer(distil,Mass,density);
        kernel.SetTexture(distil,Ink,atlas);
        kernel.Dispatch(distil,Width/8,Width/8,1);
        Shader.SetGlobalTexture(Plate,atlas);
    }
    public void Dispose(){
        density?.Dispose();press?.Dispose();
        if(!atlas)return;
        if(Shader.GetGlobalTexture(Plate)==atlas){
            Shader.SetGlobalTexture(Plate,Texture2D.blackTexture);
            Shader.SetGlobalVector(Window,Vector4.zero);
        }
        atlas.Release();
        if(Application.isPlaying)UnityEngine.Object.Destroy(atlas);
        else UnityEngine.Object.DestroyImmediate(atlas);
    }
}
