using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using static Studio;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

// Verify actual injection of instanced properties in the forward pass.
// If one mesh covers 1/4 and its copy covers 3/4 the resolved image must
// equal the full mesh, even where one instance overlaps the other.
public static partial class LayerReview {
    public static void Coverage(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Begin();
        UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene,UnityEditor.SceneManagement.NewSceneMode.Single);
        Sun();
        var cam=Studio.Camera();
        cam.allowHDR=false;
        cam.backgroundColor=Color.black;
        cam.orthographic=true;
        cam.orthographicSize=.72f;
        cam.aspect=2;
        cam.transform.position=new Vector3(0,3,-5);
        cam.cullingMask=1<<30;
        var library=Resources.Load<GameObject>("Goblet/Lichen").GetComponent<LODGroup>().GetLODs();
        var node=library[0].renderers[0];
        var mesh=node.GetComponent<MeshFilter>().sharedMesh;
        var ink=node.sharedMaterial;
        var box=mesh.bounds;
        Quaternion q=Quaternion.Euler(-32,13,0);
        float k=.98f/Max(box.size.x,box.size.y,box.size.z);
        Matrix4x4 Model(float x)=>Matrix4x4.TRS(new Vector3(x,3,0)-q*box.center*k,q,Vector3.one*k);
        var transforms=new[]{Model(-.7f),Model(.7f)};
        var pair=new MaterialPropertyBlock();
        float[] val=new float[128];
        int mode=0;
        void Submit(ScriptableRenderContext ctx,Camera lens){
            if(lens!=cam)return;
            var rules=new RenderParams(ink){camera=cam,layer=30,worldBounds=new Bounds(Vector3.up*3,Vector3.one*8),
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                shadowCastingMode=ShadowCastingMode.Off,motionVectorMode=MotionVectorGenerationMode.ForceNoMotion};
            for(int i=0;i<(mode%3==2?2:1);i++){
                float sign=i==0?1:-1;
                val[0]=mode%3==0?0:.25f*sign;
                val[1]=mode%3==0?0:.75f*sign;
                rules.matProps=pair;
                if(mode<3){
                    pair.Clear();pair.SetFloatArray(DetailBlend.Property,val);
                    Graphics.RenderMeshInstanced(in rules,mesh,0,transforms,2);
                }else for(int a=0;a<2;a++){
                    pair.Clear();pair.SetFloat(DetailBlend.Property,val[a]);
                    Graphics.RenderMesh(in rules,mesh,0,transforms[a]);
                }
            }
        }
        Shader.SetGlobalVector("_ReachTint",Vector4.one);
        Shader.SetGlobalVector("_ReachFog",new Vector4(.5f,.7f,.78f,0));
        Shader.SetGlobalVector("_TravelerFoot",Vector4.zero);
        RenderPipelineManager.beginCameraRendering+=Submit;
        try{
            const int w=512,h=256;
            Photograph(cam,"masks",w,h,3,2,i=>mode=i);
            var img=new Texture2D(2,2);
            img.LoadImage(File.ReadAllBytes(proof+"/masks.png"));
            var c=img.GetPixels32();
            Object.DestroyImmediate(img);
            bool valid=true;
            for(int row=0;row<2;row++)for(int side=0;side<2;side++){
                double full=0,sample=0,miss=0;
                static int Light(Color32 p)=>p.r+p.g+p.b;
                for(int y=0;y<h;y++)for(int x=0;x<w/2;x++){
                    int n=(y+h*row)*3*w+side*w/2+x;
                    full+=Light(c[n]);sample+=Light(c[n+w]);miss+=Abs(Light(c[n])-Light(c[n+w*2]));
                }
                double ratio=sample/Math.Max(full,1),error=miss/Math.Max(full,1);
                Debug.Log($"BLEND {(row==0?"single":"instance")} side={side} full={full} ratio={ratio:F4} residual={error:F5}");
                valid&=full>50000&&error<.012&&ratio>.15&&ratio<.981&&(side==0?ratio<.68:ratio>.68);
            }
            Need(valid,"Check MSAA sample transport in "+proof);
        }finally{RenderPipelineManager.beginCameraRendering-=Submit;}
    }
}
