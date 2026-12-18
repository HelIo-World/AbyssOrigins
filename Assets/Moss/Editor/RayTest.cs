using UnityEditor;
using UnityEngine;
using static Studio;
public static class RayTest {
    public static void Second(){
        First();
        LayerSkyBuild.Look();
        RikoBuild.Build();RegBuild.Build();
        PartyCheck.Sample();
    }
    public static void First(){
        Begin();
        LayerSkyBuild.Build();
        LayersFloraBuild.Build();
        AssetDatabase.SaveAssets();
        PartyCheck.Hut();
        var g=Opening.Check(false);
        var c=g.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();focus.subject.gameObject.SetActive(false);
        var stream=GameObject.Find("Green well");if(stream)stream.SetActive(false);
        foreach(var a in c.GetComponents<MonoBehaviour>())if(a is Skyfield||a is Sunwell)a.enabled=false;
        c.clearFlags=CameraClearFlags.SolidColor;
        c.farClipPlane=520;c.backgroundColor=new Color(.15f,.22f,.28f);
        var root=new GameObject("Fourth");
        using var sky=new LayerSky(root.transform,c);
        Plate.Print(c,"sky",890,488,2,4,j=>{
            var eye=new Vector3[]{new(150,2030,0),new(160,1540,0),new(130,1010,0),new(130,0,0),new(150,-1400,0),new(154,-3018,0),new(131,-2948,-15),new(175,-2780,60)}[j];
            var ray=new Vector3[]{new(-1,2,0),new(-1,.12f,0),new(-1,-.45f,0),new(-1,.34f,0),new(-1,.33f,0),LayerSky.Narrows-eye,LayerSky.Narrows-eye,LayerSky.Narrows-eye}[j];
            Shader.SetGlobalVector("_ReachFog",j<4?new Vector4(.167f,.436f,.507f,.0125f):new Vector4(.066f,.17f,.32f,.007f));
            ForestStudy.AimAt(c,eye,eye+ray,j<6?62:68);c.farClipPlane=520;
            if(j==1)sky.Mist(eye+new Vector3(-11,-2,0),2.75f);
            sky.Tick(eye,7.55f,j==4?.78f:0);
            focus.Apply();
        },true);
    }
}
