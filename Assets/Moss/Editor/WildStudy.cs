using UnityEngine;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using System;
public static partial class LayerReview {
    public static void Animals(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Studio.Begin();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var atlas=WildCatalog.Project();
        var eye=Studio.Camera();eye.orthographic=true;
        var sun=Studio.Sun();sun.transform.rotation=Quaternion.LookRotation(new Vector3(.51f,-.8f,-.42f));
        eye.backgroundColor=new Color(.778f,.826f,.812f);
        float[] height={3.56f,1.77f,3.96f,8.9f,.468f,.995f,1.495f};
        float[] center={1.542f,.529f,.04f,.163f,.044f,.023f,.0f};
        float[] depth={-.131f,-.089f,-.199f,-1.04f,0,-.118f,-.019f};
        string[] show=Studio.flag("SPECIES","0,1,2,3,4,5,6").Split(',');
        var node=new GameObject("Rotation study");
        var a=node.AddComponent<MeshFilter>();
        var b=node.AddComponent<MeshRenderer>();b.sharedMaterial=atlas.gouache;
        var ink=new GameObject("Colour edge");var edge=ink.AddComponent<MeshFilter>();
        var br=ink.AddComponent<MeshRenderer>();br.sharedMaterial=atlas.outline;br.shadowCastingMode=ShadowCastingMode.Off;
        var state=new MaterialPropertyBlock();
        foreach(var token in show){
            int k=int.Parse(token);
            var focus=new Vector3(0,center[k],depth[k]);
            eye.orthographicSize=height[k]*.5f;
            Plate.Print(eye,"Profile-"+k,680,496,2,2,i=>{
                float az=(k==0&&i==3?136:new[]{34,94,7,151}[i])*Deg2Rad;
                float el=new[]{.23f,.106f,.064f,.44f}[i]+(k==3||k==2?.403f:0);
                if(k==0&&i==3)el=.147f;
                if(k==3)el=new[]{.93f,-.241f,-1.89f,1.86f}[i];
                float trim=(k==2&&i==1)?.946f:(k==3&&i==2?1.17f:1);
                eye.orthographicSize=height[k]*trim*.5f;
                Vector3 dir=new(Sin(az),el,Cos(az));
                eye.transform.position=focus+dir.normalized*height[k]*2;
                eye.transform.LookAt(focus,Vector3.up);
                edge.sharedMesh=a.sharedMesh=i==3&&Studio.flag("FAR")=="1"?atlas.far[k]:atlas.near[k];
                state.SetVector("_Cycle",new Vector4(4.9f+i*.18f,1.52f+i*1.251f,.41f,i==2?.91f:0));
                state.SetVector("_Scent",new Vector4(0,.0f,1,-8000));
                b.SetPropertyBlock(state);br.SetPropertyBlock(state);
            });
            if(k==0&&Studio.flag("THREAT")=="1"){
                Plate.Print(eye,"Warning",568,424,3,2,i=>{
                    int j=i%3;
                    float az=(i<3?79:11)*Deg2Rad;
                    Vector3 dir=new(Sin(az),i<3?.126f:.06f,Cos(az));
                    var aim=new Vector3(0,1.544f,.47f);
                    eye.orthographicSize=2.012f;
                    eye.transform.position=aim+dir.normalized*7;
                    eye.transform.LookAt(aim,Vector3.up);
                    edge.sharedMesh=a.sharedMesh=Studio.flag("FAR")=="1"?atlas.far[k]:atlas.near[k];
                    state.SetVector("_Cycle",new Vector4(4.9f+j*.29f,1.52f,.25f*(1-j*.5f),j*.5f));
                    b.SetPropertyBlock(state);br.SetPropertyBlock(state);
                });
            }
        }
    }
}
