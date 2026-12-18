using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using UnityEditor.SceneManagement;
using static Studio;
using static UnityEngine.Mathf;

public static class ForestStudy {
    public static Texture2D Palette(){
        string path=baseDir+"Pigment.asset";
        var tex=Read<Texture2D>("Pigment.asset");
        var buffer=File.ReadAllBytes(baseDir+"Models/Gouache.bytes");
        int n=RoundToInt(Sqrt(buffer.Length*.25f));
        if(!tex){
            tex=new Texture2D(n,n,TextureFormat.RGBA32,true,true){wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=4,name="Gouache"};
            AssetDatabase.CreateAsset(tex,path);
        }
        tex.SetPixelData(buffer,0);
        tex.Apply(true,false);
        EditorUtility.SetDirty(tex);
        return tex;
    }
    public static Texture2D Underlight(){
        string path=baseDir+"Occlusion.asset";
        var tex=Read<Texture2D>("Occlusion.asset");
        var buffer=File.ReadAllBytes(baseDir+"Models/Lowshade.bytes");
        int n=RoundToInt(Sqrt(buffer.Length*.5f));
        if(!tex){
            tex=new Texture2D(n,n,TextureFormat.RG16,true,true){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear,anisoLevel=4,name="Grass occlusion"};
            AssetDatabase.CreateAsset(tex,path);
        }
        tex.SetPixelData(buffer,0);tex.Apply(true,false);
        EditorUtility.SetDirty(tex);
        return tex;
    }
    public static readonly Vector3 ground=new Vector3(-1.25f,.492f,-.05f);
    public static readonly string[] shots={"court","glance","ford","edge","back","steps","spring","overview","mouth","vow","star","brush","vault","wander","course","veil","hollow","silk","shoulder","sun","echo","bank"};
    public static void AimAt(Camera camera,Vector3 eye,Vector3 look,float angle){
        camera.orthographic=false;
        camera.fieldOfView=angle;
        camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(look-eye,Vector3.up));
    }
    public static void Frame(Camera camera,int idx){
        switch(shots[idx]){
            case "court": AimAt(camera,new(.96f,2.62f,-5.92f),new(.26f,2.01f,6.15f),43f); break;
            case "glance": AimAt(camera,new(-.76f,1.19f,-2.58f),new(-1.19f,1.121f,-.06f),34.9f); break;
            case "ford": AimAt(camera,new(-1.83f,1.475f,-2.765f),new(1.97f,1.19f,7.19f),44.1f);break;
            case "edge": AimAt(camera,new(1.94f,1.04f,2.95f),new(-4.2f,1.99f,12.27f),44f);break;
            case "back": AimAt(camera,new(-2.42f,1.68f,3.39f),new(-.056f,1.245f,-2.61f),46f);break;
            case "steps": AimAt(camera,new(4.92f,2.41f,4.12f),new(10.31f,3.663f,11.63f),43f);break;
            case "spring": AimAt(camera,new(-6.733f,2.422f,11.3f),new(-10.38f,2.86f,21.01f),44f);break;
            case "overview": AimAt(camera,new(.71f,6.67f,-7.73f),new(.99f,.89f,9.33f),57f);break;
            case "mouth": AimAt(camera,new(10.77f,4.859f,10.43f),new(13.16f,5.526f,16.19f),46.12f);break;
            case "vow": AimAt(camera,new(-4.58f,2.23f,.95f),new(-6.29f,1.994f,4.88f),42f);break;
            case "star": AimAt(camera,new(-.84f,.954f,-1.073f),new(.09f,.546f,.055f),39f);break;
            case "brush": AimAt(camera,new(-2.36f,1.185f,-1.17f),new(-1.26f,1.23f,-.09f),30.07f);break;
            case "vault": AimAt(camera,new(.786f,2.07f,-4.29f),new(-.196f,3.14f,6.76f),54f);break;
            case "course": AimAt(camera,new(1.36f,.66f,2.91f),new(2.52f,.07f,1.12f),53f);break;
            case "veil": AimAt(camera,new(-7.91f,1.865f,17.12f),new(-10.73f,1.746f,20.946f),61f);break;
            case "hollow": AimAt(camera,new(12.257f,5.266f,12.714f),new(13.398f,5.193f,16.11f),49f);break;
            case "silk": AimAt(camera,new(-.08f,1.51f,-1.493f),new(-1.263f,1.207f,-.081f),32.8f);break;
            case "shoulder": AimAt(camera,new(-.54f,1.45f,1.63f),new(-1.286f,1.137f,-.026f),38.8f);break;
            case "sun": AimAt(camera,new(-.91f,1.087f,-2.46f),new(-1.284f,1.054f,-.061f),33f);break;
            case "echo": AimAt(camera,new(-2.672f,1.942f,1.841f),new(-1.013f,1.177f,-.128f),35.9f);break;
            case "bank": AimAt(camera,new(.79f,1.86f,-3.52f),new(-.237f,1.46f,1.73f),40.5f);break;
            case "wander": AimAt(camera,new(-1.29f,1.81f,-2.64f),new(-.84f,1.659f,3.41f),45.59f);break;
        }
    }
    public static Camera Build(bool save=false){
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Settings();
        var sun=Sun();
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.3367f,-.9272f,.1642f));
        sun.shadowStrength=.968f;
        var camera=Camera();
        camera.backgroundColor=new Color(.628f,.867f,.812f);
        var focus=camera.gameObject.AddComponent<Focus>();
        var well=camera.gameObject.AddComponent<Sunwell>();
        well.gouache=Palette();well.low=Underlight();
        well.coverage=Read<TextAsset>("Models/Cove.bytes");
        FieldEditor.Link(camera,well);
        focus.studio=false;focus.thickness=1.25f;
        var actor=Character("Traveler");
        actor.SetPositionAndRotation(ground,Quaternion.Euler(0,-17,0));
        focus.subject=actor;
        var land=new GameObject("Green well").transform;
        var rock=Model("Vale","Forest",land);
        well.reflected=new MeshFilter[]{rock.GetComponent<MeshFilter>(),actor.GetChild(0).GetComponent<MeshFilter>()};
        Model("Brook","Water",land,false);
        SeedEditor.Place(land);
        var sheet=SeedEditor.Install<Watercolor>();
        sheet.paint=Mat("Wash");
        EditorUtility.SetDirty(sheet);
        PaletteEditor.Link(camera);
        Opening.Seats(camera,false);focus.Apply();well.Apply();
        if(save){
            if(!AssetDatabase.IsValidFolder(baseDir+"Scenes"))AssetDatabase.CreateFolder("Assets/Moss","Scenes");
            if(!EditorSceneManager.SaveScene(scene,baseDir+"Scenes/Dawn.unity"))throw new Exception("Scene could not be saved");
            AssetDatabase.SaveAssets();
        }
        return camera;
    }
    public static void Solar(){
        Begin();
        var camera=Build(false);
        var sun=RenderSettings.sun;
        int h=396;
        Frame(camera,0);
        float[] pitch={59,62,68,59,65,72};
        float[] azimuth={148,132,116,-140,-42,44};
        Photograph(camera,"angles",h*16/9,h,2,3,j=>{
            float a=azimuth[j]*Deg2Rad,b=pitch[j]*Deg2Rad;
            sun.transform.rotation=Quaternion.LookRotation(new Vector3(-Sin(a)*Cos(b),-Sin(b),-Cos(a)*Cos(b)));
        });
    }
    [MenuItem("Moss/Photograph the brook")]
    public static void Sample(){
        Begin();
        var camera=Build(flag("SAVE")=="1");
        if(flag("GRADE")!="")PaletteEditor.Set(camera,UnityEngine.Object.FindAnyObjectByType<Volume>(),flag("GRADE"));
        var focus=camera.GetComponent<Focus>();
        var well=camera.GetComponent<Sunwell>();
        var sky=camera.GetComponent<Skyfield>();
        focus.subject.GetComponent<TravelerDetail>().test=int.Parse(flag("LEVEL","-1"));
        focus.billow=flag("BREEZE","1")=="1";focus.incident=flag("LOCAL","1")=="1";focus.feet=flag("FEET","1")=="1";
        focus.time=float.Parse(flag("TIME","7.55"),System.Globalization.CultureInfo.InvariantCulture);
        sky.gather=flag("GATHER","1")=="1";sky.contact=flag("CONTACT","1")=="1";sky.patterns=flag("PATTERNS","1")=="1";
        sky.shafts=flag("SHAFTS","1")=="1";well.air=flag("AIR","1")=="1";well.brush=flag("BRUSH","1")=="1";
        sky.gain=float.Parse(flag("GAIN","1"),System.Globalization.CultureInfo.InvariantCulture);
        float Number(string key,float def)=>float.Parse(flag(key,def.ToString(System.Globalization.CultureInfo.InvariantCulture)),System.Globalization.CultureInfo.InvariantCulture);
        well.softness=Number("SOFT",well.softness);well.width=Number("WIDTH",well.width);
        well.shoulder=Number("KNEE",well.shoulder);
        well.dapple=flag("BED","1")=="1";
        well.visibilityTest=flag("SKIP","1")=="1";
        well.reflect=flag("MIRROR","1")=="1";
        well.waves=flag("RIPPLE","1")=="1";well.caustics=flag("JEWELS","1")=="1";
        well.showReflection=flag("RVIEW")=="1";well.reflectionScale=Number("MRES",well.reflectionScale);
        sky.light=Number("LIGHT",sky.light);sky.haze=Number("HAZE",sky.haze);sky.splash=Number("SPLASH",sky.splash);
        sky.columns=(int)Number("COLUMNS",sky.columns);sky.intervals=(int)Number("INTERVALS",sky.intervals);
        sky.Evaluate();
        int h=int.Parse(flag("HEIGHT","720"));
        int w=h*16/9;
        Planting.active.visible=flag("GREEN","1")=="1";
        if(flag("RED")=="1")Shader.SetGlobalFloat("_ProbeSun",1f);
        var ids=flag("SHOTS","0 1 2 3").Split(' ');
        foreach(string s in ids){
            int idx=int.Parse(s);
            Frame(camera,idx);
            Photograph(camera,shots[idx],w,h,1,1,i=>{well.Apply();focus.Apply();});
            Debug.Log("ORIGIN water "+shots[idx]+" / "+well.Mirror);
            if(flag("COUNT","1")=="1")SeedEditor.Count(shots[idx]);
        }
    }
}

