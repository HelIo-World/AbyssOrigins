using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using System;
using static Studio;
using static UnityEngine.Mathf;

public static class PartyCheck {
    static void Need(bool ok,string msg){if(!ok)throw new Exception("Party / "+msg);}
    public static void Assemble(){
        Begin();
        Expedition.BuildParty();
        GobletBuild.Build();
        AssetDatabase.SaveAssets();
        Debug.Log("PARTY prefabs ready");
    }
    static void Draw(Camera c, string file,int w,int h,int cols,int rows,Action<int> action){
        Plate.Print(c,file,w,h,cols,rows,action);
    }
    public static void First(){
        Assemble();
        Sample();
        Hut();
    }
    public static void Sample(){
        Begin();
        int id=int.Parse(flag("HERO","0"));
        var g=Opening.Check(true);
        var c=g.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        var n=focus.subject.GetComponent<Wayfarer>();
        Transform[] tr={n.transform,null,null};
        g.Tick(.01f);
        for(int k=1;k<=2;k++){
            Need(g.SelectHero(k),"load "+k);
            tr[k]=g.CurrentActor;
            var a=g.Alternate;
            for(int j=0;j<12;j++)a.Perform(1/60f,Vector3.zero,0,null,-1,0);
            if(id!=0&&k!=id)continue;
            string label=g.Explorer;
            Draw(c,label+"-six",528,656,3,2,j=>{g.Choose(j);focus.Apply();});
            Draw(c,label+"-face",584,486,3,1,j=>{
                Aim(c,new[]{0f,-37f,85f}[j],0,g.EyeLevel+.018f,.362f*1.1f);
                focus.Apply();
            });
            Draw(c,label+"-cue",480,595,4,1,j=>{
                Aim(c,-21,1,.57f,1.224f);
                for(int t=0;t<56;t++){
                    float u=(j*56+t)*.017f;
                    a.Perform(.017f,Vector3.zero,0,null,u,Clamp01(Min(u,4.2f-u)*5));
                }
                focus.Apply();
            });
            float z=0;
            a.ResetPose();
            Draw(c,label+"-travel",421,526,4,2,j=>{
                Aim(c,j%4<2?-26:-79,3,.55f,1.235f);
                float speed=(j<4?.82f:1.55f)*GalleryWalk.WorldScale(k);
                for(int t=0;t<17;t++){
                    z-=speed/60;
                    a.transform.position=new(0,0,z);
                    a.Perform(1/60f,Vector3.back*speed,0,null,-1,0);
                }
                c.transform.position+=Vector3.forward*z;focus.Apply();
            });
            a.transform.position=Vector3.zero;a.ResetPose();
            a.Perform(0,Vector3.zero,0,null,-1,0);
        }
        for(int k=0;k<3;k++){
            tr[k].gameObject.SetActive(true);
            tr[k].position=new((k-1)*.718f,0,0);
        }
        n.Idle(0);
        Draw(c,"Trio",1640,946,1,1,j=>{Aim(c,0,0,.609f,1.36f);focus.Apply();});
        g=Opening.Check(false);
        c=g.GetComponent<Camera>();focus=g.GetComponent<Focus>();
        g.Tick(.01f);
        var p=focus.subject.position;
        for(int k=1;k<=2;k++){
            if(id!=0&&k!=id)continue;
            Need(g.SelectHero(k),"garden "+k);
            g.Tick(.06f);focus.Apply();
            string label=g.Explorer;
            Draw(c,label+"-field",720,664,2,1,j=>{
                float yaw=j==0?-10:-152;
                Aim(c,yaw,6,.54f,1.358f,2.28f);c.transform.position+=p;focus.Apply();
            });
            Draw(c,label+"-look",984,750,1,1,j=>{
                Aim(c,12,2,g.EyeLevel,.585f,1.53f);c.transform.position+=p;focus.Apply();
            });
        }
        var trail=new TrailGround();
        for(int k=2;k>=0;k--){
            Need(g.SelectHero(k),"group");
            tr[k]=g.CurrentActor;
        }
        var right=new Vector3(.91f,0,.41f);
        for(int k=0;k<3;k++){
            Vector3 q=p+right*((k-1)*.74f);
            q.y=trail.Height(q.x,q.z);
            tr[k].gameObject.SetActive(true);
            tr[k].SetPositionAndRotation(q,Quaternion.Euler(0,-24+(k-1)*11,0));
            if(k!=0){
                var a=tr[k].GetComponent<PartyActor>();
                a.ResetPose();
                for(int j=0;j<32;j++)a.Perform(.016f,Vector3.zero,0,trail,-1,0);
            }else{var a=tr[k].GetComponent<Wayfarer>();a.ResetRoam();a.Roam(.01f,Vector3.zero,0,trail);}
        }
        Draw(c,"Trio-brook",1920,1080,1,1,j=>{Aim(c,24,6,.61f,1.655f,3.52f);c.transform.position+=p;focus.Apply();});
        Debug.Log("PARTY sample complete "+proof);
    }
    public static void Hut(){
        Begin();
        GobletBuild.Build();
        var g=Opening.Check(true);
        var c=g.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();focus.subject.gameObject.SetActive(false);
        var go=UnityEngine.Object.Instantiate(Resources.Load<GameObject>("Goblet/Hideout"));
        go.GetComponent<LODGroup>().ForceLOD(0);
        c.backgroundColor=new Color(.21f,.29f,.25f);
        Draw(c,"House",760,477,2,3,j=>{
            var eye=new Vector3[]{new(1,2,-17),new(-10,.5f,-17),new(0,1.27f,.21f),new(.48f,1.18f,3.57f),new(-.44f,1.15f,3.5f),new(8.8f,1.45f,13.8f)}[j];
            var target=new Vector3[]{new(.2f,1.2f,3),new(.2f,1.5f,3),new(-.5f,1,4.3f),new(-2.9f,1.1f,3.55f),new(3,.98f,3.55f),new(1.5f,1.11f,6.4f)}[j];
            ForestStudy.AimAt(c,eye,target,j<2?44:69);focus.Apply();
        });
    }
}
