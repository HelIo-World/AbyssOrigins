// Character checks only. Uses actual actors, pose samplers, scene, pipeline and post.
using UnityEngine;
using UnityEditor;
using static Studio;
using static UnityEngine.Mathf;
public static class AtelierChecks{
    static void Rebuild(){
        Begin();
        if(flag("REBUILD","1")=="1"){
            if(flag("HERO")!="1")RikoBuild.Build();
            if(flag("HERO")!="2")RegBuild.Build();
            AssetDatabase.SaveAssets();
        }
    }
    public static void Full(){Rebuild(); PartyCheck.Sample(); Details();}
    public static void Quick(){Rebuild();Details();}
    public static void Gallery(){Rebuild(); PartyCheck.Sample();}
    static void Details(){
        var g=Opening.Check(true);var c=g.GetComponent<Camera>();var f=c.GetComponent<Focus>();
        g.Tick(.01f);
        for(int k=1;k<=2;k++){
            if(flag("HERO","0")!="0"&&flag("HERO")!=k.ToString())continue;
            if(!g.SelectHero(k))throw new System.Exception("Missing actor "+k);
            var a=g.Alternate;
            string p=g.Explorer;
            bool r=k==2;
            void Act(float target,bool hello){
                a.ResetPose();
                int steps=CeilToInt(target*60);
                for(int i=0;i<steps;i++){
                    float t=(i+1)*target/steps;
                    a.Perform(target/steps,Vector3.zero,0,null,hello?t:-1,hello?Clamp01(Min(t,4.2f-t)*5):0);
                }
            }
            void Shot(string name,int w,int h,int cols,int rows,System.Action<int> set){
                Plate.Print(c,p+name,w,h,cols,rows,j=>{set(j); f.Apply();});
            }
            Act(.2f,false);
            float eye=g.EyeLevel;
            Shot("-portrait",566,463,3,1,j=>{
                Aim(c,new[]{0,-35,90}[j],0,eye-.003f,.265f);
            });
            Shot("-volume",431,394,4,2,j=>{
                if(j==4)Act(1.31f,true);
                Aim(c,new[]{38,79,-59,-9,0,-39,61,-83}[j],new[]{-7,5,15,-22,0,4,-8,10}[j],eye-.012f,.284f,1.29f);
            });
            Shot("-lid",406,324,4,1,j=>{
                Act((r?new[]{.24f,.319f,1.35f,4.15f}:new[]{.613f,.693f,1.25f,4.15f})[j],true);
                Aim(c,j==2?-27:5,0,eye-.008f,.251f,1.4f);
            });
            if(flag("SHORT")=="1")continue;
            Shot("-jacket",552,478,3,2,j=>{
                Act(j>=3?new[]{.56f,1.22f,2.18f}[j-3]:.2f,j>=3);
                Aim(c,new[]{0,55,101,19,54,123}[j],4,eye-.213f,.429f,1.64f,r?.05f:-.047f);
            });
            Shot("-stance",425,753,4,1,j=>{
                Act(new[]{.21f,1.37f,3.03f,5.08f}[j],false);
                Aim(c,new[]{0,-42,90,24}[j],2,.544f,1.143f,3.53f);
            });
        }
        Debug.Log("PARTY character inspection complete "+proof);
    }
}
