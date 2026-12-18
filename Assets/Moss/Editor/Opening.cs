using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using static Studio;
using Object=UnityEngine.Object;

public static class Opening {
    public const string dawn=baseDir+"Scenes/Dawn.unity",study=baseDir+"Scenes/Study.unity";
    public const string costume=baseDir+"Nanachi.prefab";
    public static readonly int[] sequence={21,12,1,17,18,10,14,15,9,8,0,2,7,3,6,5,16,19,20,11,4,13};
    public static void Seats(Camera camera,bool studio){
        var nav=camera.gameObject.AddComponent<GalleryWalk>();
        nav.studio=studio;
        if(studio){
            var az=new float[]{0,-37,-90,90,142,180,0,32,145,0};
            var names=new[]{"portrait","left turn","left","right","rear turn","back","expression","profile","texture","iris"};
            nav.views=new GalleryWalk.Seat[az.Length];
            for(int i=0;i<az.Length;i++){
                if(i<6)Aim(camera,az[i],0,.606f,1.347f);
                else if(i==8)Aim(camera,az[i],4,.488f,.79f);
                else if(i==9)Aim(camera,az[i],1,.767f,.184f);
                else Aim(camera,az[i],0,.783f,.486f);
                nav.views[i]=new GalleryWalk.Seat(names[i],camera);
            }
        }else{
            if(sequence.Length!=ForestStudy.shots.Length)throw new Exception("Staged camera missing");
            nav.views=new GalleryWalk.Seat[sequence.Length];
            for(int i=0;i<sequence.Length;i++){
                ForestStudy.Frame(camera,sequence[i]);
                nav.views[i]=new GalleryWalk.Seat(ForestStudy.shots[sequence[i]],camera);
            }
        }
        nav.Choose(0);
    }
    public static Transform Player(){
        var prefab=Read<GameObject>("Nanachi.prefab");
        if(!prefab){
            var proto=Studio.ModelRoot("Traveler").gameObject;
            prefab=PrefabUtility.SaveAsPrefabAsset(proto,costume,out bool ok);
            Object.DestroyImmediate(proto);
            if(!ok||!prefab)throw new IOException("Cannot save character prefab");
        }
        return ((GameObject)PrefabUtility.InstantiatePrefab(prefab)).transform;
    }
    [MenuItem("Moss/Open the garden",false,1)]
    public static void Garden(){if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())EditorSceneManager.OpenScene(dawn);}
    [MenuItem("Moss/Open the studio",false,2)]
    public static void StudioRoom(){if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())EditorSceneManager.OpenScene(study);}
    public static void Configure(){
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(dawn,true),new EditorBuildSettingsScene(study,true)};
        PlayerSettings.productName="晨间水路";
        PlayerSettings.companyName="Field Study";
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
        PlayerSettings.defaultScreenWidth=1280;
        PlayerSettings.defaultScreenHeight=720;
        PlayerSettings.resizableWindow=true;
        PlayerSettings.runInBackground=false;
        PlayerSettings.forceSingleInstance=true;
        QualitySettings.vSyncCount=1;
        PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,false);
        PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,new[]{GraphicsDeviceType.Direct3D11});
    }
    public static void Install(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException("Authoring command is for an isolated batch");
        if(!AssetDatabase.IsValidFolder(baseDir+"Scenes"))AssetDatabase.CreateFolder("Assets/Moss","Scenes");
        var camera=ForestStudy.Build(true);
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Sun();
        camera=Camera();
        var actor=Player();
        var focus=camera.gameObject.AddComponent<Focus>();
        focus.subject=actor;focus.thickness=1.46f;
        focus.Apply();Seats(camera,true);
        if(!EditorSceneManager.SaveScene(scene,study))throw new IOException("Study save");
        Configure();
        AssetDatabase.SaveAssets();
        Verify();
    }
    static void Need(bool value,string msg){
        if(!value)throw new InvalidDataException(msg);
    }
    public static GalleryWalk Check(bool studio){
        string path=studio?study:dawn;
        var scene=EditorSceneManager.OpenScene(path);
        foreach(var root in scene.GetRootGameObjects()){
            foreach(Transform child in root.GetComponentsInChildren<Transform>(true))
                Need(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(child.gameObject)==0,"Missing script on "+child.name);
        }
        var camera=Object.FindAnyObjectByType<UnityEngine.Camera>();
        var nav=camera.GetComponent<GalleryWalk>();
        var focus=camera.GetComponent<Focus>();
        Need(focus.subject&&focus.studio==studio&&nav.studio==studio,"Missing traveler or camera");
        Need(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(focus.subject.gameObject)==costume,"Different character");
        Need(Vector3.Distance(focus.subject.lossyScale,Vector3.one)<.00001f,"Subject scale");
        var actor=focus.subject.GetComponent<TravelerDetail>();
        Need(actor.close&&actor.walk&&actor.hill&&actor.body.sharedMesh==actor.close&&actor.ink.sharedMesh==actor.close,"Mesh detail");
        Need(actor.body.GetComponent<MeshRenderer>().sharedMaterial==Read<Material>("Actor.mat"),"Pigment mismatch");
        Need(actor.ink.GetComponent<MeshRenderer>().sharedMaterial==Read<Material>("Line.mat"),"Ink mismatch");
        Need(Vector3.Distance(camera.transform.position,nav.views[0].eye)<.00001f,"Entry camera");
        if(!studio){
            var bank=Planting.active;
            var well=Sunwell.active;
            var sky=camera.GetComponent<Skyfield>();
            Need(bank&&bank.visible&&bank.beds.Length==12&&bank.culling&&bank.material,"Plants unavailable");
            bank.Allocate();Need(bank.groups.Count==12,"Plant buffers");
            Need(Read<UniversalRendererData>("Forward.asset").copyDepthMode==CopyDepthMode.AfterOpaques,"Riverbed must be copied ahead of transparent water");
            Need(Read<UniversalRenderPipelineAsset>("Pipeline.asset").supportsCameraDepthTexture,"Need camera depth");
            Need(well&&well.coverage&&well.gouache&&well.low&&well.reflected.Length==2,"Brook references");
            Need(sky&&sky.red&&sky.green&&sky.blue&&sky.occluders&&sky.visibility&&sky.integrator,"Baked light");
            Need(camera.GetUniversalAdditionalCameraData().renderPostProcessing&&Object.FindAnyObjectByType<Volume>().sharedProfile,"No post processing");
        }
        for(int j=0;j<nav.views.Length;j++){
            nav.Choose(j);Need(nav.index==j,"Camera skipped");
            Need(Quaternion.Angle(camera.transform.rotation,nav.views[j].rotation)<.1f,"Camera rotation");
        }
        nav.Choose(-1);Need(nav.index==nav.views.Length-1,"Select previous");
        nav.Choose(nav.index+1);Need(nav.index==0,"Wrap to first");
        Debug.Log("ORIGIN loaded "+path+" / "+nav.views.Length+" presets / "+actor.close.vertexCount+" points / "+focus.time);
        return nav;
    }
    public static void Verify(){
        Begin();
        var paths=EditorBuildSettings.scenes;
        Need(paths.Length==2&&paths[0].path==dawn&&paths[1].path==study,"Check build order");
        foreach(bool studio in new[]{false,true,false}){
            var nav=Check(studio);
            var camera=nav.GetComponent<UnityEngine.Camera>();
            var focus=nav.GetComponent<Focus>();
            var actor=focus.subject.GetComponent<TravelerDetail>();
            int h=int.Parse(flag("HEIGHT","756"));
            Photograph(camera,studio?"Studio":"Dawn",h*16/9,h,1,1,k=>{nav.Choose(0);focus.Apply();});
            Debug.Log("ORIGIN entry detail "+actor.shown);
            if(studio){
                nav.Choose(6);nav.Turn(32f,5);
                Photograph(camera,"Expression",h*16/9,h,1,1,k=>focus.Apply());
            }
            nav.Choose(0);
        }
        Debug.Log("ORIGIN reopening OK");
    }
    public static void Package(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException("Run packaging from a dedicated batch");
        Configure();
        AssetDatabase.SaveAssets();
        var paths=EditorBuildSettings.scenes;
        Need(paths.Length==2&&paths[0].path==dawn&&paths[1].path==study,"Check build order");
        // Keep a running build intact when recording a fresh preview in parallel.
        var output=flag("SIDE_BUILD","0")=="1"?"PreviewNext/Dawn.exe":"Preview/Dawn.exe";
        string dir=Path.GetDirectoryName(output);Directory.CreateDirectory(dir);
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            target=BuildTarget.StandaloneWindows64,scenes=new[]{dawn,study},
            locationPathName=output,options=BuildOptions.CompressWithLz4HC
        });
        var summary=report.summary;
        Debug.Log("ORIGIN preview "+summary.result+" / "+summary.totalSize+" bytes / "+summary.totalErrors+" errors / "+summary.totalWarnings+" warnings");
        Need(summary.result==BuildResult.Succeeded,"Build failed");
        AssetDatabase.SaveAssets();
    }
}

