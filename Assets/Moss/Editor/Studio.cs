using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor.SceneManagement;
using UnityEditor.Rendering;
using UnityEngine.SceneManagement;
using Object=UnityEngine.Object;
using static UnityEngine.Mathf;

public static class Studio {
    public const string baseDir="Assets/Moss/";
    public static string flag(string key,string d="")=>Environment.GetEnvironmentVariable("MOSS_"+key)??d;
    public static T Read<T>(string file) where T:Object=>AssetDatabase.LoadAssetAtPath<T>(baseDir+file);
    public static T Make<T>(string name) where T:ScriptableObject{
        var asset=Read<T>(name);
        if(!asset){asset=ScriptableObject.CreateInstance<T>();AssetDatabase.CreateAsset(asset,baseDir+name);}
        return asset;
    }
    public static void Settings(){
        var renderer=Make<UniversalRendererData>("Forward.asset");
        renderer.renderingMode=RenderingMode.ForwardPlus;
        renderer.copyDepthMode=CopyDepthMode.AfterOpaques; // Rivulet samples the bed before transparent geometry.
        ResourceReloader.ReloadAllNullIn(renderer,"Packages/com.unity.render-pipelines.universal");
        renderer.postProcessData=AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
        var pipeline=Read<UniversalRenderPipelineAsset>("Pipeline.asset");
        if(!pipeline){
            pipeline=UniversalRenderPipelineAsset.Create(renderer);
            AssetDatabase.CreateAsset(pipeline,baseDir+"Pipeline.asset");
        }
        pipeline.supportsHDR=true;
        pipeline.colorGradingMode=ColorGradingMode.HighDynamicRange;
        pipeline.colorGradingLutSize=48;
        pipeline.renderScale=1f;
        pipeline.msaaSampleCount=4;
        pipeline.supportsCameraDepthTexture=true;
        pipeline.supportsCameraOpaqueTexture=true;
        pipeline.shadowDistance=31f;pipeline.shadowCascadeCount=4;
        pipeline.cascade4Split=new Vector3(.09f,.23f,.49f);
        pipeline.mainLightShadowmapResolution=4096;
        pipeline.shadowDepthBias=.328f;pipeline.shadowNormalBias=.235f;
        var so=new SerializedObject(pipeline);
        so.FindProperty("m_SoftShadowsSupported").boolValue=true;
        so.FindProperty("m_SoftShadowQuality").intValue=3;
        so.ApplyModifiedPropertiesWithoutUndo();
        GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=pipeline;
        EditorUtility.SetDirty(renderer);EditorUtility.SetDirty(pipeline);
        AssetDatabase.SaveAssets();
    }
    public static T New<T>(string name,Transform host=null) where T:Component {
        var g=new GameObject(name);
        if(host)g.transform.SetParent(host,false);
        return g.AddComponent<T>();
    }
    public static Material Mat(string shader){
        var code=Read<Shader>(shader+".shader");
        if(!code)throw new InvalidOperationException(shader);
        var material=Read<Material>(shader+".mat");
        if(!material){material=new Material(code);AssetDatabase.CreateAsset(material,baseDir+shader+".mat");}
        material.shader=code;EditorUtility.SetDirty(material);
        return material;
    }
    public static MeshRenderer Model(string file,string shader,Transform host,bool shadows=true){
        var obj=New<MeshFilter>(file+" / "+shader,host);
        var mesh=Read<Mesh>("Models/"+file+".meshbin");
        if(!mesh)throw new IOException("Missing "+file);
        obj.sharedMesh=mesh;
        var r=obj.gameObject.AddComponent<MeshRenderer>();
        r.sharedMaterial=Mat(shader);r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        r.shadowCastingMode=shadows?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
        return r;
    }
    public static Transform Character(string file){
        return file=="Traveler"?Opening.Player():ModelRoot(file);
    }
    public static Transform ModelRoot(string file){
        var root=new GameObject("Nanachi").transform;
        var body=Model(file,"Actor",root);
        var line=Model(file,"Line",root,false);
        if(file=="Traveler"){
            var d=root.gameObject.AddComponent<TravelerDetail>();
            d.body=body.GetComponent<MeshFilter>();d.ink=line.GetComponent<MeshFilter>();
            d.close=d.body.sharedMesh;
            d.walk=Read<Mesh>("Models/TravelerWalk.meshbin");
            d.hill=Read<Mesh>("Models/TravelerHill.meshbin");
            if(!d.walk||!d.hill)throw new IOException("Need three derived levels of "+file);
        }
        return root;
    }
    public static Light Sun(){
        var sun=New<Light>("Sky light");
        sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(.43f,-.79f,.53f));
        sun.color=new Color(1,.964f,.897f);sun.intensity=1.4f;
        sun.shadows=LightShadows.Soft;sun.shadowStrength=.88f;
        sun.GetUniversalAdditionalLightData();RenderSettings.sun=sun;
        return sun;
    }
    public static Camera Camera(){
        var cam=New<Camera>("Camera");
        cam.tag="MainCamera";
        cam.allowMSAA=true;cam.allowHDR=true;
        cam.nearClipPlane=.04f;cam.farClipPlane=150f;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.873f,.87f,.839f);
        cam.GetUniversalAdditionalCameraData().renderShadows=true;
        return cam;
    }
    public static string proof=>"Proof/"+flag("TAG","sample");
    public static void Begin(){
        Directory.CreateDirectory(proof);
        ShaderUtil.allowAsyncCompilation=false;
        Debug.Log("ORIGIN "+Application.unityVersion+" / "+QualitySettings.activeColorSpace+" / "+proof);
    }
    public static void Photograph(Camera cam,string name,int w,int h,int cols,int rows,Action<int> arrange){
        var last=RenderTexture.active;
        var before=cam.targetTexture;
        var t=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        t.antiAliasing=4;
        t.Create();cam.targetTexture=t;cam.aspect=(float)w/h;
        var print=new Texture2D(w*cols,h*rows,TextureFormat.RGB24,false);
        try{
            for(int i=0;i<cols*rows;i++){
                arrange(i);
                if(i==0)cam.Render();
                cam.Render();
                RenderTexture.active=t;
                print.ReadPixels(new Rect(0,0,w,h),i%cols*w,(rows-1-i/cols)*h,false);
                RenderTexture.active=last;
            }
            print.Apply(false);
            File.WriteAllBytes(proof+"/"+name+".png",print.EncodeToPNG());
            Debug.Log("ORIGIN image "+name+" "+print.width+"x"+print.height);
        }finally{
            cam.targetTexture=before;t.Release();Object.DestroyImmediate(t);Object.DestroyImmediate(print);
        }
    }
    public static void Aim(Camera cam,float yaw,float pitch,float y,float extent,float zoom=0,float dx=0,float dz=0){
        cam.orthographic=zoom==0;
        float radius=zoom>0?zoom:2.09f;
        cam.orthographicSize=extent*.5f;cam.fieldOfView=Rad2Deg*2*Atan(extent*.5f/radius);
        Vector3 pivot=new Vector3(dx,y,dz);
        Vector3 arm=new Vector3(Sin(yaw*Deg2Rad)*Cos(pitch*Deg2Rad),Sin(pitch*Deg2Rad),-Cos(yaw*Deg2Rad)*Cos(pitch*Deg2Rad));
        cam.transform.SetPositionAndRotation(pivot+radius*arm,Quaternion.LookRotation(-arm,Vector3.up));
    }
    [MenuItem("Moss/Photograph character")]
    public static void Frames(){
        Begin();
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Settings();
        var sun=Sun();
        var camera=Camera();
        var actor=Character(flag("FILE","Traveler"));
        var focus=camera.gameObject.AddComponent<Focus>();
        focus.subject=actor;focus.thickness=1.46f;focus.Apply();
        var views=new[]{0f,-37f,-90f,90f,142f,180f};
        Opening.Seats(camera,true);
        if(flag("SAVE")=="1"){
            if(!AssetDatabase.IsValidFolder(baseDir+"Scenes"))AssetDatabase.CreateFolder("Assets/Moss","Scenes");
            EditorSceneManager.SaveScene(scene,baseDir+"Scenes/Study.unity");AssetDatabase.SaveAssets();
        }
        int factor=flag("LARGE")=="1"?2:1;
        Photograph(camera,"turn",444*factor,764*factor,3,2,i=>Aim(camera,views[i],0,.606f,1.324f));
        Photograph(camera,"portrait",518*factor,480*factor,3,1,i=>Aim(camera,new[]{0f,39f,-85f}[i],0,.803f,.425f));
        if(flag("LIGHT")=="1"){
            var start=sun.transform.rotation;
            Photograph(camera,"light",448*factor,520*factor,3,2,i=>{
                focus.finish=i>=3;focus.Apply();
                sun.transform.rotation=Quaternion.AngleAxis(new[]{0f,79f,-164f}[i%3],Vector3.up)*start;
                Aim(camera,17,1,.77f,.54f);
            });
            sun.transform.rotation=start;focus.finish=true;focus.Apply();
        }
        if(flag("DETAIL")=="1"){
            Photograph(camera,"look",462*factor,552*factor,3,1,i=>Aim(camera,new[]{-41f,0,108f}[i],new[]{-18f,7f,30f}[i],.70f,.71f,.93f));
            Photograph(camera,"eyes",726*factor,421*factor,2,1,i=>Aim(camera,i==0?0:-39,1,.771f,.181f));
            Photograph(camera,"drape",475*factor,546*factor,3,1,i=>Aim(camera,new[]{10f,63f,151f}[i],5,.481f,.774f));
            focus.material=false;focus.thickness=0;focus.Apply();
            Photograph(camera,"clay",444*factor,764*factor,3,1,i=>Aim(camera,views[i],0,.606f,1.324f));
            focus.material=true;focus.thickness=1;focus.Apply();
        }
        camera.GetComponent<GalleryWalk>().Choose(0);
    }
}
