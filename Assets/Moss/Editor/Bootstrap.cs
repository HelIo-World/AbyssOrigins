using UnityEngine;
using UnityEditor;
public static class Bootstrap {
    public static void Initialize(){
        Debug.Log("ORIGIN Editor "+Application.unityVersion+" on "+SystemInfo.graphicsDeviceName);
        PlayerSettings.colorSpace=ColorSpace.Linear;
        PlayerSettings.productName="晨间水路";
        PlayerSettings.companyName="Field Study";
        QualitySettings.vSyncCount=0;
        AssetDatabase.SaveAssets();
        Debug.Log("ORIGIN installed URP "+typeof(UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset).Assembly.FullName);
    }
}
