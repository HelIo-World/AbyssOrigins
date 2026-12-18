using UnityEngine;
using UnityEngine.Rendering.Universal;
using static Studio;

public static partial class Plate {
    public static void RestoreDepth(){
        if(!Application.isBatchMode)throw new System.InvalidOperationException("Offline only");
        var renderer=Read<UniversalRendererData>("Forward.asset");
        renderer.copyDepthMode=CopyDepthMode.AfterOpaques;
        UnityEditor.EditorUtility.SetDirty(renderer);
        UnityEditor.AssetDatabase.SaveAssets();
        WaterTest();
    }
    public static void WaterTest(){
        Compare();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        var ad=cam.GetUniversalAdditionalCameraData();
        var f=cam.GetComponent<Focus>();
        Frame(g,"pool");
        Print(cam,"times",605,364,2,2,n=>{f.time=7.55f+n*.193f; f.Apply();});
        Frame(g,"course");
        f.time=7.55f;f.Apply();
        var s=Sunwell.active;
        var width=s.softness;
        Print(cam,"edge-test",393,220,2,3,n=>{
            ad.renderPostProcessing=n==0;
            s.softness=n<=1?width:0;
            s.reflect=n<3;
            s.waves=n<4;
            s.caustics=n<5;
            s.Apply();
        });
    }
}

