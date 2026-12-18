using UnityEngine;
using UnityEditor;
using System.IO;
using static UnityEngine.Mathf;
using static Descent;
using Object=UnityEngine.Object;

public static partial class LayerSkyBuild {
    // Temporary strip only for verifying rock/foot contact before the main
    // streaming pass. Sample Descent exactly at half-station spacing. This
    // mesh never enters a scene or Resources.
    static Mesh CaveSurvey(){
        const int rows=773,columns=69;
        var xyz=new Vector3[rows*columns];
        var tone=new Color32[xyz.Length];
        var brush=new Vector4[xyz.Length];
        var ratio=new Vector2[xyz.Length];
        var faces=new int[(rows-1)*(columns-1)*6];
        int f=0;
        for(int i=0;i<rows;i++){
            float s=Cave+(i-386)*.5f;
            Strip a=Cross(s);
            var shade=Color.Lerp(new Color(.106f,.171f,.081f),new Color(.131f,.178f,.205f),a.cave);
            for(int j=0;j<columns;j++){
                float u=Lerp(-a.l,a.h,j/(columns-1f));
                int k=i*columns+j;
                xyz[k]=Surface(s,u);
                tone[k]=(shade*(.92f+.084f*Noise(.21f*s,.17f*u)+.067f*Noise(.86f*s,.71f*u))).gamma;
                brush[k]=new Vector4(u,s-Cave,a.cave>.27f?108:103,0);
                ratio[k]=Vector2.one;
                if(i==0||j==0)continue;
                faces[f++]=k-1-columns;faces[f++]=k-1;faces[f++]=k;
                faces[f++]=k;faces[f++]=k-columns;faces[f++]=k-1-columns;
            }
        }
        Mesh m=new Mesh{name="Unsaved Descent slice"};
        m.vertices=xyz;m.colors32=tone;m.SetUVs(0,brush);
        m.uv2=ratio;m.triangles=faces;m.RecalculateNormals();return m;
    }

    public static void HollowLook(){
        if(!Application.isBatchMode)throw new System.InvalidOperationException("Run the subterranean survey offscreen.");
        Studio.Begin();
        if(!AssetDatabase.LoadAssetAtPath<Mesh>(Output+"Hollow01Crust.asset"))DeadCrystal();
        Camera c=Opening.Check(false).GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        var root=new GameObject("Inside the mineral reef");
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        var foot=Shader.GetGlobalVector("_TravelerFoot");
        float old=focus.time;
        bool subject=focus.subject.gameObject.activeSelf;
        var creek=GameObject.Find("Green well");
        bool water=creek&&creek.activeSelf;
        var air=c.GetComponent<Skyfield>();var sun=c.GetComponent<Sunwell>();
        bool skyActive=air&&air.enabled,sunActive=sun&&sun.enabled;
        var position=c.transform.position;var rotation=c.transform.rotation;
        float fov=c.fieldOfView,near=c.nearClipPlane,far=c.farClipPlane;
        var bg=c.backgroundColor;var clear=c.clearFlags;
        Mesh road=null;
        try {
            focus.subject.gameObject.SetActive(false);
            if(water)creek.SetActive(false);
            if(air)air.enabled=false;if(sun)sun.enabled=false;
            c.clearFlags=CameraClearFlags.SolidColor;
            var soil=new FourthGround(Cave);
            Directory.CreateDirectory("Proof/LayerSky");
            using(var lines=new StreamWriter("Proof/LayerSky/CaveBank.tsv",false,System.Text.Encoding.ASCII)){
                for(int i=(Cave-Hollow.Span)/Step;i<=(Cave+Hollow.Span)/Step;i++)
                foreach(var site in soil.Lot(i).plants){
                    lines.WriteLine(System.FormattableString.Invariant($"{site.name}\t{site.p.x:R}\t{site.p.y:R}\t{site.p.z:R}\t{site.yaw:R}\t{site.size:R}"));
                }
            }
            road=CaveSurvey();
            root.AddComponent<MeshFilter>().sharedMesh=road;
            root.AddComponent<MeshRenderer>().sharedMaterial=
                AssetDatabase.LoadAssetAtPath<Material>("Assets/Moss/Goblet/Watershed.mat");
            using var sky=new LayerSky(root.transform,c);
            using var wall=new FaultWall(root.transform,c);
            using var rock=new Hollow(root.transform,c);
            using var bits=new Ornaments(root.transform,c,soil);
            Vector3 AtMeter(float t,float u,float h)=>Square(Cave+t,u,h);
            int peak=0;
            void Sight(float t,float x,float y,float aim,float u,float h,float angle,float time=6.47f){
                float s=Cave+t;
                var feet=Surface(s);
                Vector3 eye=AtMeter(t,x,y),point=AtMeter(aim,u,h);
                soil.Follow(feet);
                ForestStudy.AimAt(c,eye,point,angle);
                c.nearClipPlane=.04f;c.farClipPlane=520;
                focus.time=time;focus.Apply();
                float weight=Abs(x)>60?0:soil.CaveWeight;
                var airColor=Vector4.Lerp(new Vector4(.157f,.291f,.317f,.0122f),new Vector4(.043f,.089f,.127f,.032f),weight);
                var color=Vector4.Lerp(new Vector4(.807f,.889f,.964f,.364f),new Vector4(.688f,.864f,1.10f,.85f),weight);
                c.backgroundColor=new Color(airColor.x,airColor.y,airColor.z);
                Shader.SetGlobalVector("_ReachFog",airColor);
                Shader.SetGlobalVector("_ReachTint",color);
                Shader.SetGlobalVector("_TravelerFoot",new Vector4(feet.x,feet.y,feet.z,1));
                Shader.SetGlobalFloat("_MossTime",time);
                sky.Tick(feet,time,weight);wall.Tick(feet,s,time);bits.Tick(feet,time);
                rock.Tick(feet,s,time);
                if(rock.Draws==0)throw new InvalidDataException("No cave visible from "+s);
                peak=Max(peak,rock.Triangles);
            }
            Plate.Print(c,"hollow",803,523,3,3,i=>{
                switch(i){
                    case 0:Sight(-157,-2,2,-118,0,6,59);break;
                    case 1:Sight(-120,1,1.51f,-99,-1,5,68);break;
                    case 2:Sight(-91,-2,1.42f,-67,4,8,64);break;
                    case 3:Sight(-56,-1,1.42f,-30,0,5.3f,65);break;
                    case 4:Sight(-7,1.3f,1.32f,13,-1,5.24f,61);break;
                    case 5:Sight(18,-1.1f,1.3f,44,3,7,67);break;
                    case 6:Sight(61,3,1.37f,81,-4,8,73);break;
                    case 7:Sight(108,0,1.49f,132,-2,4,59);break;
                    default:Sight(151,1.8f,2,123,-2,7,64);break;
                }
            },true);
            Plate.Print(c,"hollowStudy",720,512,2,3,i=>{
                switch(i){
                    case 0:Sight(-3,-6,1.78f,11,3,19,79);break;
                    case 1:Sight(8,11.4f,1.57f,10,21,6.42f,67);break;
                    case 2:Sight(-43,-4,1.8f,-37,3,10.36f,73);break;
                    case 3:Sight(16,6,8,-27,-3,5,76);break;
                    case 4:Sight(21,-89,44,-7,-21,16,68);break;
                    default:Sight(89,-54,31,113,-14,12,62);break;
                }
            },true);
            Debug.Log("ORIGIN HollowLook 15 angles maximum "+peak);
        } finally {
            c.transform.SetPositionAndRotation(position,rotation);
            c.fieldOfView=fov;c.nearClipPlane=near;c.farClipPlane=far;c.backgroundColor=bg;c.clearFlags=clear;
            if(air)air.enabled=skyActive;if(sun)sun.enabled=sunActive;
            if(creek)creek.SetActive(water);focus.subject.gameObject.SetActive(subject);
            focus.time=old;focus.Apply();
            Shader.SetGlobalVector("_ReachFog",fog);Shader.SetGlobalVector("_ReachTint",tint);
            Shader.SetGlobalVector("_TravelerFoot",foot);
            Object.DestroyImmediate(root);if(road)Object.DestroyImmediate(road);
        }
    }
}
