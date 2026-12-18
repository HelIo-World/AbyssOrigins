using System;
using UnityEditor;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

public static partial class LayerReview {
    public static void Prepare(){
        const string path="Assets/Resources/Reach/Waymarks.mat";
        Shader shader=Shader.Find("Moss/Reach/Pilgrim");
        Need(shader!=null,"Pilgrim shader");
        var paint=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!paint){
            paint=new Material(shader);
            AssetDatabase.CreateAsset(paint,path);
        }
        paint.enableInstancing=true;
        EditorUtility.SetDirty(paint);
        AssetDatabase.SaveAssets();
        foreach(var msg in ShaderUtil.GetShaderMessages(shader))Debug.Log("TRAVERSE shader "+msg.message);
        Need(!ShaderUtil.ShaderHasError(shader),"Waymark import error");
        Check();
        Bay();
    }
    public static void Bay(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.016f);
        try{
            int[] list={0,1,3,4,7,10,13,18,20,21,22,23};
            for(int j=0;j<list.Length;j++){
                int index=list[j],k=Shelves[index],s=Abs(k);
                Land(g,Closest(s),j%3);
                g.Surveying(Surface(s),s,Yaw(s)+Sign(k)*67);
                Fill(g);
                Plate.Print(cam,"ledge-"+index,864,486,1,1,n=>g.Drive(Vector2.zero,false,Vector2.zero,0,.02f));
            }
        }finally{g.ReturnToGarden();}
    }
}