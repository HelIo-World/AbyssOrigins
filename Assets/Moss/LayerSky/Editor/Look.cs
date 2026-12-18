using UnityEditor;
using UnityEngine;
using System.IO;
using Object=UnityEngine.Object;

public static partial class LayerSkyBuild {
    // Use the ordinary packed HDR / MSAA target from the game. This is a test
    // fixture only. It never reauthors or saves the open scene.
    public static void Look(){
        Studio.Begin();
        if(!AssetDatabase.LoadAssetAtPath<GameObject>(Output+"Acid.prefab"))Build();
        var nav=Opening.Check(false);
        Camera camera=nav.GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        focus.subject.gameObject.SetActive(false);
        var brook=GameObject.Find("Green well");
        if(brook)brook.SetActive(false);
        foreach(var script in camera.GetComponents<MonoBehaviour>()){
            if(script is Skyfield||script is Sunwell)script.enabled=false;
        }
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.farClipPlane=520;
        camera.backgroundColor=new Color(.13f,.201f,.277f);
        var root=new GameObject("Inspection of the basal strata");
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        float clock=Shader.GetGlobalFloat("_MossTime");
        try {
            using var sky=new LayerSky(root.transform,camera);
            Vector3[] centres={new Vector3(224,-1070,0),new Vector3(-178,-1670,44),new Vector3(11,-2113,201)};
            Vector3[] bearings={Vector3.left,new Vector3(.9f,0,-.397f),Vector3.back};
            void Check(int count){
                int actual=0;
                foreach(var r in root.GetComponentsInChildren<MeshRenderer>()){
                    if((r.name=="Near"||r.name=="Far")&&r.enabled)actual++;
                }
                if(actual!=count)throw new InvalidDataException("Landmark visibility "+actual+" vs "+count);
            }
            // All three in one stack, including a temporary hide and a release.
            for(int i=0;i<3;i++)sky.Landmark(i,centres[0]+Vector3.right*24*i,Vector3.back);
            camera.transform.position=centres[0]+Vector3.back*36;
            void Tick(int n){sky.Tick(camera.transform.position,2,0);Check(n);}
            Tick(3);
            sky.RemoveLandmark(0);Tick(2);
            sky.RemoveLandmark(2,true);Tick(1);
            sky.Tick(camera.transform.position,2,1);Check(0);
            for(int i=0;i<3;i++)sky.Landmark(i,centres[i],bearings[i]);
            camera.transform.position=Vector3.zero;Tick(0);
            void Frame(int i,Vector3 position,Vector3 target,float fov,float time){
                Quaternion facing=Quaternion.LookRotation(-bearings[i],Vector3.up);
                Vector3 eye=centres[i]+facing*position;
                Vector3 aim=centres[i]+facing*target;
                ForestStudy.AimAt(camera,eye,aim,fov);
                camera.farClipPlane=520;
                sky.Tick(eye,time,0);
                Check(1);
                focus.Apply();
                Shader.SetGlobalVector("_ReachFog",i==0?new Vector4(.151f,.297f,.293f,.012f):
                    i==1?new Vector4(.119f,.204f,.31f,.0101f):new Vector4(.082f,.145f,.23f,.0106f));
                Shader.SetGlobalVector("_ReachTint",new Vector4(.81f,.892f,.982f,.55f));
                Shader.SetGlobalFloat("_MossTime",time);
            }
            Plate.Print(camera,"landmarks",798,622,2,3,j=>{
                switch(j){
                    case 0:Frame(0,new Vector3(0,4,-33),new Vector3(0,16,0),69,5.1f);break;
                    case 1:Frame(0,new Vector3(-19,8,-22),new Vector3(0,5,-2),42,6.93f);break;
                    case 2:Frame(1,new Vector3(0,6,-50),new Vector3(0,2,0),69,2.1f);break;
                    case 3:Frame(1,new Vector3(-18,4,-34),new Vector3(0,5,-2),52,5.37f);break;
                    case 4:Frame(2,new Vector3(0,3,-25),new Vector3(0,9,0),62,3.68f);break;
                    default:Frame(2,new Vector3(14,12,-24),new Vector3(0,5,-3),51,6.2f);break;
                }
            },true);
            Plate.Print(camera,"landmarkSweep",536,425,3,2,j=>{
                if(j<3)Frame(j,new Vector3(0,14,-101),new Vector3(0,j==0?16:5,0),j==1?41:j==0?32:22,3.2f);
                else Frame(2,new Vector3(-4,4,-23),new Vector3(0,10,0),61,1.76f+(j-3)*2.713f);
            },true);
        } finally {
            Shader.SetGlobalVector("_ReachFog",fog);
            Shader.SetGlobalVector("_ReachTint",tint);
            Shader.SetGlobalFloat("_MossTime",clock);
            Object.DestroyImmediate(root);
        }
    }
    public static void WallLook(){
        Studio.Begin();
        if(!AssetDatabase.LoadAssetAtPath<Mesh>(Output+"FaultShell.asset"))Build();
        var nav=Opening.Check(false);
        Camera camera=nav.GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        focus.subject.gameObject.SetActive(false);
        var green=GameObject.Find("Green well");
        if(green)green.SetActive(false);
        foreach(var script in camera.GetComponents<MonoBehaviour>()){
            if(script is Skyfield||script is Sunwell)script.enabled=false;
        }
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.farClipPlane=520;
        camera.backgroundColor=new Color(.13f,.201f,.277f);
        var root=new GameObject("Exterior relief and threshold");
        Vector4 restoreFog=Shader.GetGlobalVector("_ReachFog"),restoreTint=Shader.GetGlobalVector("_ReachTint");
        float clock=Shader.GetGlobalFloat("_MossTime");
        try {
            using var sky=new LayerSky(root.transform,camera);
            using var wall=new FaultWall(root.transform,camera);
            int largest=0,batches=0;
            void Frame(float at,float u,float aim,float lift,float field,bool port=false,float above=1.36f){
                Vector3 eye=Descent.Surface(at,u)+Vector3.up*above;
                Vector3 dir=Descent.Out(at)*Mathf.Cos(aim)+Descent.Along(at)*Mathf.Sin(aim)+Vector3.up*lift;
                if(port)dir=LayerSky.Narrows-eye;
                ForestStudy.AimAt(camera,eye,eye+dir,field);
                camera.farClipPlane=520;
                float time=7.159f;
                sky.Tick(eye,time,0);
                wall.Tick(eye,at,time);
                if(wall.Triangles>FaultWall.Budget||wall.Triangles<384||
                   wall.Draws==0)throw new InvalidDataException("Fault wall at "+at+" exceeds coverage limits");
                largest=Mathf.Max(largest,wall.Triangles);
                batches=Mathf.Max(batches,wall.Draws);
                focus.Apply();
                Vector4 air=eye.y>2000?new Vector4(.414f,.467f,.353f,.0094f):
                    eye.y>280?new Vector4(.15f,.321f,.346f,.0109f):
                    eye.y> -270?new Vector4(.293f,.497f,.569f,.0126f):
                    eye.y> -1880?new Vector4(.118f,.155f,.24f,.0098f):
                    new Vector4(.068f,.099f,.168f,.0083f);
                Shader.SetGlobalVector("_ReachFog",air);
                Shader.SetGlobalVector("_ReachTint",new Vector4(.807f,.889f,.964f,.364f));
                Shader.SetGlobalFloat("_MossTime",time);
            }
            Plate.Print(camera,"fault",742,498,3,3,i=>{
                switch(i){
                    case 0:Frame(1,0,0,.12f,61);break;
                    case 1:Frame(164,0,2.157f,1.89f,72);break;
                    case 2:Frame(1186,0,-1.003f,-.257f,71);break;
                    case 3:Frame(2585,1,.11f,.27f,63);break;
                    case 4:Frame(4632,0,-1.094f,-.073f,59);break;
                    case 5:Frame(7680,17,.653f,.181f,69);break;
                    case 6:Frame(10104,-1,1.15f,-.345f,66);break;
                    case 7:Frame(13988,-1,-.43f,.137f,68);break;
                    default:Frame(18286,-1,1.372f,-.139f,65);break;
                }
            },true);
            Plate.Print(camera,"faultDepth",738,494,2,3,i=>{
                switch(i){
                    case 0:Frame(67,-4,2.678f,2.554f,64);break;
                    case 1:Frame(3133,0,1.949f,-1.143f,72);break;
                    case 2:Frame(5446,0,2.1f,.542f,72);break;
                    case 3:Frame(10551,1,1.994f,-1.127f,63);break;
                    case 4:Frame(18424,-3,0,0,65,true);break;
                    default:Frame(18422,-2,-1.126f,-.077f,67,false,5);break;
                }
            },true);
            Debug.Log("ORIGIN wall look max "+largest+" tri "+batches+" draws");
        } finally {
            Shader.SetGlobalVector("_ReachFog",restoreFog);
            Shader.SetGlobalVector("_ReachTint",restoreTint);
            Shader.SetGlobalFloat("_MossTime",clock);
            Object.DestroyImmediate(root);
        }
    }
    public static void LowerLook(){
        Studio.Begin();
        if(!AssetDatabase.LoadAssetAtPath<Mesh>(Output+"Lower00Vein.asset"))Build();
        var nav=Opening.Check(false);
        Camera c=nav.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        focus.subject.gameObject.SetActive(false);
        var brook=GameObject.Find("Green well");
        if(brook)brook.SetActive(false);
        foreach(var script in c.GetComponents<MonoBehaviour>())
            if(script is Skyfield||script is Sunwell)script.enabled=false;
        c.clearFlags=CameraClearFlags.SolidColor;
        c.farClipPlane=520;
        c.backgroundColor=new Color(.13f,.201f,.277f);
        Directory.CreateDirectory("Proof/LayerSky");
        using(var tab=new BinaryWriter(File.Create("Proof/LayerSky/Coast.bin"))){
            foreach(var v in new Boughs(Descent.Cells-1).plants){
                if(v.name!="Support"||!v.anchor)continue;
                tab.Write(v.p.x);tab.Write(v.p.y);tab.Write(v.p.z);
                tab.Write(v.yaw);tab.Write(v.size);
            }
        }
        var root=new GameObject("Roots and sea • sight lines");
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        float clock=Shader.GetGlobalFloat("_MossTime");
        int max=0,deep=0;
        try {
            using var sky=new LayerSky(root.transform,c);
            using var wall=new FaultWall(root.transform,c);
            using var tree=new GobletForest(root.transform,c);
            void Draw(float at,Vector3 eye,Vector3 aim,float angle){
                float time=11.83f+at*.000071f;
                ForestStudy.AimAt(c,eye,aim,angle);
                c.farClipPlane=520;
                focus.Apply();
                Vector4 air=eye.y> -1520?new Vector4(.118f,.155f,.24f,.0098f):
                    new Vector4(.068f,.099f,.168f,.0083f);
                Shader.SetGlobalVector("_ReachFog",air);
                Shader.SetGlobalVector("_ReachTint",new Vector4(.807f,.889f,.964f,.364f));
                Shader.SetGlobalFloat("_MossTime",time);
                tree.Tick(eye,at,time,sky);
                sky.Tick(eye,time,0);
                wall.Tick(eye,at,time);
                if(wall.Triangles>FaultWall.Budget||wall.RootDraws<1)
                    throw new InvalidDataException("Excess or missing lower branch at "+at);
                max=Mathf.Max(max,wall.Triangles);
                deep=Mathf.Max(deep,wall.RootTriangles);
            }
            void Path(float at,float pitch,float angle,bool sea=false){
                Vector3 eye=Descent.Surface(at,0)+Vector3.up*1.41f;
                Vector3 aim=sea?LayerSky.Narrows:new Vector3(0,eye.y+pitch,0);
                Draw(at,eye,aim,angle);
            }
            Plate.Print(c,"lower",772,512,3,3,j=>{
                switch(j){
                    case 0:Path(10928,-167,61);break;
                    case 1:Path(11344,22,71);break;
                    case 2:Path(12188,-101,66);break;
                    case 3:Path(13326,48,57);break;
                    case 4:Path(14290,-76,62);break;
                    case 5:Path(15744,94,66);break;
                    case 6:Path(17163,-162,68);break;
                    case 7:Path(18254,0,68,true);break;
                    default:Path(18432,0,63,true);break;
                }
            },true);
            Vector3[] land={new Vector3(-53,-1084,-27),new Vector3(-23,-983,51),
                new Vector3(54,-1058,32),new Vector3(31,-1026,-47)};
            Plate.Print(c,"moorings",675,468,2,3,j=>{
                if(j==4)Draw(18430,new Vector3(17,-3018,49),new Vector3(31,-3016,86),58);
                else if(j==5)Draw(18430,new Vector3(92,-2954,-10),LayerSky.Narrows,76);
                else {
                    Vector3 t=land[j];
                    Vector3 outward=new Vector3(t.x,0,t.z).normalized;
                    Vector3 eye=t+outward*53+Vector3.up*10+Vector3.Cross(Vector3.up,outward)*11;
                    Draw(11488,eye,t,62);
                }
            },true);
            Debug.Log("ORIGIN connected roots peak "+deep+" tris, including fault "+max);
        } finally {
            Shader.SetGlobalVector("_ReachFog",fog);
            Shader.SetGlobalVector("_ReachTint",tint);
            Shader.SetGlobalFloat("_MossTime",clock);
            Object.DestroyImmediate(root);
        }
    }
}
