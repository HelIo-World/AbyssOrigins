using UnityEngine;
using UnityEditor;
using System.IO;
using static Studio;
using Object=UnityEngine.Object;
using UnityEngine.Rendering;
using System;
public static class Expedition {
    const string Base="Assets/Moss/Caravan/";
    [Serializable] class Table {public Vector3[] joints=null;public int[] parent=null;public string sha256=null;}
    static void Need(bool status,string what){if(!status)throw new InvalidDataException(what);}
    static Mesh LoadMesh(string id){
        string path=Base+"Mesh/TravelerC"+id+".meshbin";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);Need(mesh&&mesh.vertexCount>1,path);return mesh;
    }
    public static void Build(string name){
        if(name!="Riko"&&name!="Reg")throw new ArgumentException("Unknown party member",nameof(name));
        bool lens=name=="Riko";
        var rig=JsonUtility.FromJson<Table>(File.ReadAllText(Base+"Mesh/"+name+"Rig.json"));
        Need(rig.joints.Length==Wayfarer.Count&&rig.parent.Length==Wayfarer.Count,"Binding size");
        for(int i=0;i<rig.parent.Length;i++)Need(rig.parent[i]<i,"Parent chain");
        var root=new GameObject(name);
        try{
            var detail=root.AddComponent<TravelerDetail>();
            detail.close=LoadMesh(name);detail.walk=LoadMesh(name+"Walk");detail.hill=LoadMesh(name+"Hill");
            var actor=root.AddComponent<ExpeditionActor>();
            actor.joints=rig.joints;actor.parent=rig.parent;actor.mantle=!lens;
            if(!lens){
                actor.regStride=AssetDatabase.LoadAssetAtPath<TextAsset>(Base+"Mesh/RegStride.bytes");
                Need(actor.regStride,"Missing Reg actions");
            }else{
                actor.rikoStride=AssetDatabase.LoadAssetAtPath<TextAsset>(Base+"Mesh/RikoStride.bytes");
                Need(actor.rikoStride,"Missing Riko actions");
            }
            actor.paint=new Renderer[lens?3:2];
            for(int i=0;i<actor.paint.Length;i++){
                var go=new GameObject(i==0?"Pigment":i==1?"Contour":"Spectacles");
                go.transform.SetParent(root.transform,false);
                var mf=go.AddComponent<MeshFilter>();mf.sharedMesh=i==2?LoadMesh("Lens"):detail.close;
                if(i==0)detail.body=mf;else if(i==1)detail.ink=mf;
                Material mat;
                if(i!=2)mat=Read<Material>(i==0?"Actor.mat":"Line.mat");
                else {
                    var p=Base+"Quiet Glass.mat";mat=AssetDatabase.LoadAssetAtPath<Material>(p);
                    if(!mat){var glass=Shader.Find("Caravan/Quiet Glass");Need(glass,"Glass missing");mat=new Material(glass);AssetDatabase.CreateAsset(mat,p);}
                }
                Need(mat,"Material missing");
                var mr=go.AddComponent<MeshRenderer>();mr.sharedMaterial=mat;
                mr.reflectionProbeUsage=ReflectionProbeUsage.Off;mr.lightProbeUsage=LightProbeUsage.Off;
                mr.shadowCastingMode=i==0?ShadowCastingMode.On:ShadowCastingMode.Off;
                actor.paint[i]=mr;
            }
            actor.ResetPose();
            var path="Assets/Resources/Party/"+name+"/"+name+".prefab";
            PrefabUtility.SaveAsPrefabAsset(root,path,out bool ok);
            Need(ok,"Saving "+name);
            Debug.Log("EXPEDITION installed "+name+" "+rig.sha256+" / "+detail.close.vertexCount);
        }finally{Object.DestroyImmediate(root);}
    }
    public static void BuildParty(){Build("Riko");Build("Reg");}
    public static void Apply(){
        Need(Application.isBatchMode,"Offline only");
        Begin();
        var name=flag("SUBJECT","Riko");
        bool both=name=="Pair";
        if(flag("INSTALL","0")=="1"){
            if(both)BuildParty();else Build(name);
            AssetDatabase.SaveAssets();
        }
        if(flag("ROOM","B")!="D"){
            if(!both)Observe(name,true);
            else Group(true);
        }
        if(flag("ROOM","B")!="S"){
            if(!both)Observe(name,false);
            else Group(false);
        }
    }
    static void Observe(string name,bool studio){
        int k=name=="Riko"?2:1;
        var g=Opening.Check(studio);
        var f=g.GetComponent<Focus>();var cam=g.GetComponent<Camera>();
        g.Tick(.01f);f.Apply();
        var n=f.subject;
        Need(g.SelectHero(k),"Could not select "+name);f.Apply();
        var actor=g.Alternate as ExpeditionActor;
        Need(actor&&actor.transform==f.subject&&actor.paint.Length>=2,"No active model");
        var d=actor.GetComponent<TravelerDetail>();
        var p=actor.transform.position;
        actor.transform.rotation=Quaternion.identity;
        void Stand(){
            actor.ResetPose();
            actor.Perform(0,Vector3.zero,0,null,-1,0);f.Apply();
        }
        Stand();
        string room=studio?"Studio":"Dawn";
        float sky=g.EyeLevel;
        bool fast=flag("FAST","1")=="1";
        float h=g.ActorHeight;
        string key=name+room;
        float[] az={0,33,90,-90,-144,180};
        void Shot(float yaw,float pitch,float offset,float span,float zoom=0){
            f.Apply();
            Aim(cam,yaw,pitch,p.y+offset,span,zoom,p.x,p.z);
        }
        void Print(string suffix,int w,int h,int cols,int rows,Action<int> act){
            Plate.Print(cam,key+suffix,w,h,cols,rows,act);
        }
        Debug.Log("EXPEDITION "+key+" "+AssetDatabase.GetAssetPath(d.close)+" "+d.close.vertexCount+" at "+p+" eyes "+sky+" pose "+actor.FootLeft+" "+actor.FootRight);
        if(studio||!fast)
            Print("Six",fast?434:596,fast?798:1116,3,2,i=>Shot(az[i],0,h*.504f,h*1.095f));
        if(studio){
            Print("Face",fast?492:708,fast?480:668,3,1,i=>Shot(new[]{0,34,-81}[i],0,sky+.02f,.345f));
            Print("Smile",512,384,3,1,i=>{
                actor.Expression(new[]{0,.54f,1}[i],new[]{.46f,.78f,1f}[i]);Shot(i==1?43:0,0,sky-.011f,.196f);
            });
            Stand();
            if(flag("MOTION","0")=="1"){
                Print("Motion",396,592,4,3,i=>{
                    if(i%4==0)actor.ResetPose();
                    float v=(i<4?TrailMotor.WalkSpeed:i<8?TrailMotor.RunSpeed:0)*GalleryWalk.TravelScale(k);
                    int steps=i<8?(i%4==0?24:(i<4?9:7)):46;
                    for(int j=0;j<steps;j++)actor.Perform(1/60f,Vector3.back*v,0,null,i<8?-1:(i-8)*46/60f+j/60f,i<8?0:1f);
                    Shot(i<8?(i%2==0?18:72):(i%2==0?0:53),2,h*.507f,h*1.19f);
                });
                Stand();
            }
            if(flag("CLOTH","0")=="1"){
                // Clipping is clearest at the inside elbow and at mid-step.
                Print("Clearance",514,490,3,2,i=>{
                    actor.ResetPose();
                    float speed=(i<3?0:i==3?TrailMotor.WalkSpeed:TrailMotor.RunSpeed)*GalleryWalk.TravelScale(k);
                    int frames=i<3?79:i==3?25:i==4?31:45;
                    for(int j=0;j<frames;j++)
                        actor.Perform(1/60f,Vector3.back*speed,0,null,i<3?j/60f:-1,i<3?1f:0);
                    Shot(new[]{17,87,144,34,81,-146}[i],i<3?8:5,i<3?.601f:.288f,i<3?.523f:.478f);
                });
                Stand();
            }
            if(!fast){
                Print("Outfit",720,651,3,1,i=>Shot(new[]{-17,-63,130}[i],4,.537f,.485f,2.12f));
                Print("Boot",551,711,3,1,i=>Shot(new[]{14,78,-144}[i],9,.214f,.494f,2.1f));
            }
        }
        if(!studio||!fast)Print("Hero",fast?840:1212,fast?1010:1536,1,1,i=>Shot(k==2?21:-27,4.7f,.51f*h,h*1.148f,2.8f));
        if(!studio)Print("Head",fast?801:1260,fast?606:881,1,1,i=>Shot(k==2?-18:24,1,sky-.036f,.466f,1.95f));
        if(!studio&&flag("BUDDY","0")=="1"){
            n.position=p+Vector3.right*.34f;n.rotation=Quaternion.identity;
            n.gameObject.SetActive(true);n.GetComponent<Wayfarer>().Idle(0);
            actor.transform.position=p-Vector3.right*.34f;
            Print("Pair",1196,1032,1,1,i=>Shot(0,1.9f,.613f,1.355f,3.11f));
        }
    }
    static void Group(bool studio){
        var g=Opening.Check(studio);
        var f=g.GetComponent<Focus>();var cam=g.GetComponent<Camera>();
        var t=new Transform[3];
        g.Tick(.01f);f.Apply();t[0]=f.subject;
        Vector3 p=t[0].position;
        for(int k=1;k<3;k++){
            Need(g.SelectHero(k),"Load "+k);
            t[k]=g.CurrentActor;
        }
        g.SelectHero(0);
        t[0].GetComponent<Wayfarer>().Idle(0);
        for(int i=0;i<3;i++){
            t[i].gameObject.SetActive(true);
            t[i].position=p+Vector3.right*(i==0?0:i==1?.597f:-.597f);
            t[i].rotation=Quaternion.Euler(0,studio?0:i==1?11:i==2?-10:0,0);
            if(i>0){
                var a=t[i].GetComponent<ExpeditionActor>();a.ResetPose();
                a.Perform(0,Vector3.zero,0,null,-1,0);
            }
        }
        f.subject=t[0];f.Apply();
        Plate.Print(cam,studio?"StudioParty":"DawnParty",2168,1478,1,1,i=>Aim(cam,0,studio?0:3,p.y+.602f,1.346f,studio?0:3.97f,p.x,p.z));
        if(!studio){
            // A garden portrait with the live gait and expressions of
            // the three actors. No pose or camera is saved to the scene.
            var center=t[0].GetComponent<Wayfarer>();
            float yaw=23;
            var align=Quaternion.Euler(0,-yaw,0);
            center.Sample(Wayfarer.Start+Wayfarer.Step*2.87f);
            t[0].SetPositionAndRotation(p+align*new Vector3(-.007f,0,-.037f),align*Quaternion.Euler(0,13,0));
            for(int i=1;i<=2;i++){
                var runner=t[i].GetComponent<ExpeditionActor>();
                runner.ResetPose();
                for(int j=0;j<(i==1?32:40);j++)
                    runner.Perform(1/60f,Vector3.back*.779f,i==1?52:-46,null,-1,0);
                runner.Expression(i==1?.07f:0,i==1?.04f:.83f);
                t[i].SetPositionAndRotation(p+align*(i==1?new Vector3(.539f,0,-.129f):new Vector3(-.568f,0,.048f)),
                    align*Quaternion.Euler(0,i==1?22:-18,0));
            }
            Plate.Print(cam,"DawnJourney",2388,1382,1,1,i=>Aim(cam,yaw,4,p.y+.641f,1.287f,3.43f,p.x,p.z));
        }
    }
}
