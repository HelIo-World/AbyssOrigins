using System;
using System.IO;
using System.Threading;
using UnityEditor;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

// An intentionally isolated batch check. All renderers come from the live
// layer; no special terrain meshes, preview materials or old scenes.
public static partial class TerraceBake {
    static Vector4 Air(float s,float y){
        if(Abs(s-Cave)<121)return new Vector4(.057f,.112f,.14f,.021f);
        if(y>2000)return new Vector4(.414f,.467f,.353f,.0094f);
        if(y>280)return new Vector4(.15f,.321f,.346f,.0109f);
        if(y>-270)return new Vector4(.293f,.497f,.569f,.0126f);
        if(y>-1880)return new Vector4(.118f,.155f,.24f,.0098f);
        return new Vector4(.068f,.099f,.168f,.0083f);
    }
    public static void Look(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Off-screen only");
        Studio.Begin();
        if(!AssetDatabase.LoadAssetAtPath<Material>(Bank))Build();
        var camera=Opening.Check(true).GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        var subject=focus.subject.gameObject;
        var parent=new GameObject("Survey of the high banks"){hideFlags=HideFlags.DontSave};
        var skyColor=camera.backgroundColor;
        var oldClear=camera.clearFlags;
        var oldEye=camera.transform.position;
        var oldPose=camera.transform.rotation;
        float oldFov=camera.fieldOfView,oldNear=camera.nearClipPlane,oldFar=camera.farClipPlane;
        bool oldSubject=subject.activeSelf;
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        Vector4 walker=Shader.GetGlobalVector("_TravelerFoot");
        float oldTime=focus.time;
        try {
            subject.SetActive(false);
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.nearClipPlane=.03f;
            camera.farClipPlane=520;
            var soil=new FourthGround(1);
            using var bank=new Terraces(parent.transform,camera);
            using var sky=new LayerSky(parent.transform,camera);
            using var wall=new FaultWall(parent.transform,camera);
            using var hollow=new Hollow(parent.transform,camera);
            bool bare=Studio.flag("BANK_ALONE","0")=="1";
            using var deco=bare?null:new Ornaments(parent.transform,camera,soil);
            using var plants=bare?null:new LayersFlora(parent.transform,camera);
            if(!bare){
                sky.Landmark(0,Square(Acid,21),-Out(Acid));
                sky.Landmark(1,Square(Cloud,-35,6),Out(Cloud));
                sky.Landmark(2,Square(Jets,20),-Out(Jets));
            }
            int shot=0;
            void Frame(float s,Vector3 eye,Vector3 aim,float fov){
                while(Abs(soil.Station-s)>388)soil.Follow(Surface(soil.Station+Sign(s-soil.Station)*346));
                var feet=Surface(s);
                soil.Follow(feet);
                ForestStudy.AimAt(camera,eye,aim,fov);
                camera.farClipPlane=520;
                float time=6.2f+.391f*shot;
                var air=Air(s,eye.y);
                camera.backgroundColor=new Color(air.x,air.y,air.z);
                focus.time=time;focus.Apply();
                Shader.SetGlobalVector("_ReachFog",air);
                Shader.SetGlobalVector("_ReachTint",new Vector4(.807f,.889f,.964f,.364f));
                Shader.SetGlobalVector("_TravelerFoot",new Vector4(feet.x,feet.y,feet.z,0));
                Shader.SetGlobalFloat("_MossTime",time);
                bank.Tick(feet,s,time);
                var watch=System.Diagnostics.Stopwatch.StartNew();
                sky.Tick(feet,time,Descent.Near(s,Cave,94,133));
                wall.Tick(feet,s,time);
                hollow.Tick(feet,s,time);
                deco?.Tick(feet,time);
                plants?.Tick(feet,time,soil);
                while(!bank.Settled){
                    if(watch.Elapsed.TotalSeconds>30)throw new TimeoutException("Banks did not settle: "+bank.Waiting);
                    Thread.Sleep(2);
                    bank.Tick(feet,s,time);
                }
                if(bank.Cells<1||bank.ResidentTriangles==0)throw new InvalidDataException("Empty shelf "+s);
                Debug.Log($"TERRACE photo {shot++}, station {s}, resident {bank.Cells}, triangles {bank.ResidentTriangles}, uploaded {bank.Uploads}");
            }
            // Coordinates in metres local to the strip. +Z looks downhill.
            void AlongPath(float s,float x,float y,float z,float a,float b,float c,float fov){
                Vector3 p=Surface(s);
                Vector3 At(float u,float rise,float run)=>p+Out(s)*u+Vector3.up*rise+Along(s)*run;
                Frame(s,At(x,y,z),At(a,b,c),fov);
            }
            string mode=Studio.flag("TERRACE","check");
            if(mode=="check"||mode=="all"||mode=="0"){
                Plate.Print(camera,"Bank-gates",772,434,2,3,i=>{
                    switch(i){
                        case 0:AlongPath(4,-27,7,-19,1,-1,15,66);break;
                        case 1:AlongPath(1168,-2.1f,1.54f,-.25f,-22,-.38f,17,71);break;
                        case 2:AlongPath(Ford,-13,9,-22,0,-.29f,0,59);break;
                        case 3:AlongPath(Ford,0,1.15f,-12.9f,0,-.16f,2,63);break;
                        case 4:AlongPath(Field,5,1.37f,-8,-12,3,4,64);break;
                        default:AlongPath(Length-3,-12,3,9,2,-2,-13,66);break;
                    }
                },true);
            }
            if(mode=="check"||mode=="all"||mode=="1"){
                Plate.Print(camera,"Bank-roots",772,434,2,3,i=>{
                    switch(i){
                        case 0:AlongPath(Hut,0,1.58f,-2,14,5.85f,0,61);break;
                        case 1:AlongPath(Cave,-.6f,1.37f,0,1.2f,1.48f,19,68);break;
                        case 2:AlongPath(Blue,.4f,1.48f,-1,9,2.48f,18,68);break;
                        case 3:AlongPath(Bones,-.2f,1.49f,-1,7,2,17,68);break;
                        case 4:AlongPath(13332,-49,-12,-9,0,-13,20,67);break;
                        default:AlongPath(Jets,.2f,1.17f,1,9,.5f,-6,62);break;
                    }
                },true);
            }
            if(mode=="all"||mode=="close"){
                Plate.Print(camera,"Bank-cuts",698,524,2,3,i=>{
                    float[] heights={174,1060,Hut-9,Cave,13263,16768};
                    float s=heights[i];
                    Frame(s,Surface(s,-.62f)+Vector3.up*.872f,
                          Surface(s+1.61f,-.36f)+Vector3.up*.014f,56);
                },true);
            }
            if(mode=="book"||mode=="all")for(int page=0;page<3;page++){
                Plate.Print(camera,"Bank-"+page,607,363,3,3,n=>{
                    int id=page*9+n;
                    float s=Clamp(Book[id].s,2,Length-2);
                    var p=Stop(id);
                    float a=Book[id].dir*Deg2Rad;
                    var aim=p+Along(s)*Cos(a)*12+Out(s)*Sin(a)*12+Vector3.up*.92f;
                    Frame(s,p+Vector3.up*1.49f,aim,62);
                },true);
            }
            if(shot==0)throw new ArgumentException("MOSS_TERRACE="+mode);
        }finally{
            Object.DestroyImmediate(parent);
            subject.SetActive(oldSubject);
            camera.transform.SetPositionAndRotation(oldEye,oldPose);
            camera.fieldOfView=oldFov;
            camera.nearClipPlane=oldNear;camera.farClipPlane=oldFar;
            camera.clearFlags=oldClear;camera.backgroundColor=skyColor;
            focus.time=oldTime;focus.Apply();
            Shader.SetGlobalVector("_ReachFog",fog);Shader.SetGlobalVector("_ReachTint",tint);
            Shader.SetGlobalVector("_TravelerFoot",walker);
        }
    }
}
