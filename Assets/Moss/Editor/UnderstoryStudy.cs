using System;
using UnityEngine;
using UnityEngine.Rendering;
using static Studio;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

// Close inspection of the two production meshes under fixed, common light.
// The lower half of each diptych is the mesh used at play distance.
public static partial class LayerReview {
    // Actual atlas landings, a walk to the rim and a grazing-angle close-up.
    // Re-use the live sky and materials, keeping water and foliage phase fixed.
    public static void Waterline(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var camera=g.GetComponent<Camera>();
        var clock=g.GetComponent<Focus>();
        g.Tick(.015f);OrbitBackdrop.Attach(camera);
        try{
            foreach(int id in new[]{2,11}){
                clock.time=4.25f;
                Land(g,id,2);
                for(int n=0;n<52;n++)g.Drive(default,false,default,0,1f/60);
                var pos=g.Traveler.Position;
                bool egg=id==2;
                Vector3 at=egg?Descent.Surface(Descent.Eggs):pos;
                var axis=Quaternion.LookRotation((egg?-1:1)*Descent.Out(egg?Descent.Eggs:Descent.Acid));
                Vector3 P(float x,float y,float z)=>at+axis*new Vector3(x,y,z);
                void InspectEdge(int k){
                    if(k==0)return;
                    if(egg){
                        if(k==1)ForestStudy.AimAt(camera,P(-2.91f,1.03f,3.9f),P(1.76f,1.12f,11.8f),38f);
                        else ForestStudy.AimAt(camera,P(2.45f,.73f,9.46f),P(2.893f,1.44f,11.93f),53f);
                    }else{
                        if(k==1)ForestStudy.AimAt(camera,P(-2.1f,1.99f,3.25f),P(.29f,1.4f,21f),44f);
                        else ForestStudy.AimAt(camera,P(4f,2.53f,8.1f),P(-.38f,.667f,22f),32f);
                    }
                }
                Photograph(camera,egg?"Brood":"Cascade",928,522,1,3,InspectEdge);
            }
        }finally{g.ReturnToGarden();}
        Debug.Log("DETAIL living banks "+proof);
    }
    // Two ends of the final ice shelf. Inspect the playable lane and
    // the outer cut from the same fixed cameras for successive art passes.
    public static void IceEdge(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var camera=g.GetComponent<Camera>();
        var clock=g.GetComponent<Focus>();
        g.Tick(.015f);OrbitBackdrop.Attach(camera);
        try{
            foreach(int id in new[]{25,26}){
                clock.time=4.25f;
                Land(g,id,2);
                for(int n=0;n<52;n++)g.Drive(default,false,default,0,1f/60);
                float s=id==25?Descent.SeaLip:Descent.Length-16;
                var f=Descent.Cross(s);
                Vector3 bank=Descent.Surface(s,-f.l);
                Vector3 O(float a,float b,float h)=>bank+Descent.Along(s)*a+Descent.Out(s)*b+Vector3.up*h;
                Debug.Log($"DETAIL shelf {s} player {g.Traveler.Position} edge {bank} width {f.l}");
                void View(int k){
                    if(k==0)return;
                    if(k==1)ForestStudy.AimAt(camera,O(-4.6f,3.6f,1.92f),O(3.26f,-1.41f,-.34f),54);
                    else ForestStudy.AimAt(camera,O(4.8f,-5.41f,3.16f),O(-1.8f,.4f,-1.72f),56);
                }
                Photograph(camera,id==25?"Rim":"Strand",928,522,1,3,View);
            }
        }finally{g.ReturnToGarden();}
        Debug.Log("DETAIL strand line "+proof);
    }
    public static void Understory(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Begin();
        UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene,UnityEditor.SceneManagement.NewSceneMode.Single);
        Sun();
        var cam=Studio.Camera();
        cam.backgroundColor=new Color(.731f,.799f,.793f);
        cam.nearClipPlane=.009f;
        Shader.SetGlobalVector("_ReachTint",Vector4.one);
        Shader.SetGlobalVector("_ReachFog",new Vector4(.5f,.7f,.78f,0));
        Shader.SetGlobalVector("_TravelerFoot",Vector4.zero);
        Shader.SetGlobalFloat("_Breeze",0);
        Shader.SetGlobalFloat("_MossTime",3.5f);
        GameObject current=null;
        void Shot(string name,Vector3 eye,Vector3 focus,float fov,int lod){
            if(current)Object.DestroyImmediate(current);
            current=Object.Instantiate(Resources.Load<GameObject>("Goblet/"+name));
            var group=current.GetComponent<LODGroup>();
            group.ForceLOD(lod);
            ForestStudy.AimAt(cam,eye,focus,fov);
        }
        try{
            Photograph(cam,"Crowns",680,460,3,2,i=>{
                switch(i%3){
                    case 0:Shot("Elder",new(7.78f,8.16f,-28.3f),new(.13f,11.32f,0f),38.4f,i/3);break;
                    case 1:Shot("Elder",new(-6.25f,9.55f,-12f),new(-1.3f,12,-4.96f),34.5f,i/3);break;
                    default:Shot("Vault",new(-1.32f,1.3f,-8.8f),new(.91f,6.2f,.1f),57.5f,i/3);break;
                }
            });
            Photograph(cam,"Ferns",610,472,3,2,i=>{
                switch(i%3){
                    case 0:Shot("Coil",new(1.81f,1.81f,-4.91f),new(0f,1.65f,0f),42.4f,i/3);break;
                    case 1:Shot("Coil",new(-1f,2.35f,1.83f),new(.53f,2.75f,.03f),44f,i/3);break;
                    default:Shot("Fern",new(-1.51f,.64f,-1.36f),new(0,.59f,0),43f,i/3);break;
                }
            });
            Photograph(cam,"ForestFloor",570,430,3,2,i=>{
                switch(i%3){
                    case 0:Shot("Elder",new(-3.33f,1.4f,-7.3f),new(-.4f,3,0),60f,i/3);break;
                    case 1:Shot("Spore",new(.71f,1.51f,-3.91f),new(0,1.072f,0),44.3f,i/3);break;
                    default:Shot("Fortitude",new(.42f,.66f,-.91f),new(0,.41f,0),40.5f,i/3);break;
                }
            });
        }finally{if(current)Object.DestroyImmediate(current);}
        var garden=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        var draw=new RenderParams(garden.dye){
            camera=cam,worldBounds=new Bounds(Vector3.zero,Vector3.one*3),
            matProps=new MaterialPropertyBlock(),lightProbeUsage=LightProbeUsage.Off,
            shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,
            motionVectorMode=MotionVectorGenerationMode.ForceNoMotion};
        using var soil=new GraphicsBuffer(GraphicsBuffer.Target.Structured,1,32);
        soil.SetData(new[]{new FlowerAudit.Shoot{root=new(0,0,0,1),pose=new(0,0,512.071f,7.51f)}});
        draw.matProps.SetBuffer("_Growth",soil);
        draw.matProps.SetFloat("_Family",1);
        int detail=0;
        void Display(ScriptableRenderContext ctx,Camera lens){
            if(lens==cam)Graphics.RenderMeshPrimitives(in draw,garden.varieties[3+detail],0,1);
        }
        RenderPipelineManager.beginCameraRendering+=Display;
        cam.backgroundColor=new Color(.153f,.295f,.237f);
        try{
            Photograph(cam,"Ivory",470,392,3,2,i=>{
                detail=i%3;
                Vector3 p=new(.003f,.274f,-.012f);
                ForestStudy.AimAt(cam,p+(i<3?new Vector3(.02f,.31f,-.108f):new Vector3(-.161f,.109f,-.241f)),p,i<3?28:32);
            });
        }finally{RenderPipelineManager.beginCameraRendering-=Display;}
        Debug.Log("DETAIL production specimens "+proof);
    }
}
