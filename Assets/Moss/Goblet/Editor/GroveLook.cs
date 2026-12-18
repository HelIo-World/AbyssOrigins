using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

public static partial class GobletBuild {
    // A narrow cross-section only, to isolate the ornaments and inspect root
    // contact at true coordinates before the full streamed scene is loaded.
    // The proxy uses the production field. It is never saved in the game.
    static Mesh Bench(float s){
        const int cols=68,rows=323;
        var pts=new Vector3[cols*rows];
        var ink=new Color32[pts.Length];
        var tex=new Vector4[pts.Length];
        var ao=new Vector2[pts.Length];
        var faces=new List<int>(6*pts.Length);
        for(int i=0;i<rows;i++){
            float t=s+(i-161)*.5f;
            var band=Cross(t);int zone=Zone(t);
            Color soil=zone==5||zone==6||zone>=9?new Color(.231f,.294f,.354f):new Color(.271f,.401f,.171f);
            for(int j=0;j<cols;j++){
                int id=i*cols+j;
                float u=Lerp(-band.l,band.h,j/(cols-1f));
                pts[id]=Surface(t,u);
                ink[id]=soil*(.94f+.13f*Noise(.67f*t,.73f*u)+.11f*Noise(.14f*t,.17f*u));
                tex[id]=new Vector4(u,t-s,zone==5||zone==6||zone>=9?108:103,0);
                ao[id]=Vector2.one;
                if(i==0||j==0||t<.5f||t>Length||Abs(t-Ford-.25f)<10.5f)continue;
                faces.Add(id-cols-1);faces.Add(id-1);faces.Add(id);
                faces.Add(id);faces.Add(id-cols);faces.Add(id-cols-1);
            }
        }
        var mesh=new Mesh{name="Station survey"};
        mesh.vertices=pts;mesh.colors32=ink;
        mesh.SetUVs(0,tex);mesh.uv2=ao;mesh.SetTriangles(faces,0);mesh.RecalculateNormals();
        return mesh;
    }
    public static void Grove(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch rendering only");
        Studio.Begin();
        var camera=Opening.Check(true).GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        var subject=focus.subject.gameObject;
        var parent=new GameObject("Sightline survey");
        var skyColor=camera.backgroundColor;
        var oldClear=camera.clearFlags;
        var oldEye=camera.transform.position;
        var oldPose=camera.transform.rotation;
        var oldFov=camera.fieldOfView;
        var oldNear=camera.nearClipPlane;
        var oldFar=camera.farClipPlane;
        bool oldSubject=subject.activeSelf;
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        Vector4 walker=Shader.GetGlobalVector("_TravelerFoot");
        float oldTime=focus.time;
        Mesh slab=null;
        try{
            subject.SetActive(false);
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.nearClipPlane=.032f;
            camera.farClipPlane=251;
            var holder=parent.AddComponent<MeshFilter>();
            var groundMesh=parent.AddComponent<MeshRenderer>();
            groundMesh.sharedMaterial=Read<Material>(Source+"Watershed.mat");
            var soil=new FourthGround(Eggs);
            using var deco=new Ornaments(parent.transform,camera,soil);
            using var plants=new LayersFlora(parent.transform,camera);
            var shots=new[]{
                new[] {Eggs,Plates,Spikes,0,Waves,Ore},
                new[] {Bath,Hut,Hut,Hut,Hut,Hut},
                new[] {Ford,Cave,Blue,Glass,Bones,Length-42}
            };
            int previous=-1,frames=0;
            int start=0,stop=shots.Length;
            if(int.TryParse(Studio.flag("GROVE","all"),out int tag)){
                if(tag<0||tag>=shots.Length)throw new ArgumentOutOfRangeException("MOSS_GROVE");
                start=tag;stop=tag+1;
            }
            void Report(){
                if(previous<0)return;
                Debug.Log($"ORNAMENTS frame {previous} sites {deco.Streamed} resident {deco.Residents} creepers {deco.LiveCreepers} camera {deco.CameraSurfaces} visible {deco.LastVisible} near {deco.LastNear} batches {deco.LastDraws} triangles {deco.LastTriangles} shadow {deco.LastShadowTriangles}");
                if(deco.Frames==frames)throw new InvalidDataException("No ornament dispatch");
                if(previous>2&&deco.LastVisible==0)throw new InvalidDataException("No visible landmarks "+previous);
                frames=deco.Frames;
            }
            for(int k=start;k<stop;k++){
                Plate.Print(camera,"Rooted-"+k,724,413,2,3,i=>{
                    Report();
                    int n=previous=i+6*k;
                    int s=shots[k][i];
                    if(i==0||s!=shots[k][i-1]){
                        if(slab)Object.DestroyImmediate(slab);
                        holder.sharedMesh=slab=Bench(s);
                        // Resolve the correct turn even across multiple revolutions.
                        while(Abs(soil.Station-s)>388)soil.Follow(Surface(soil.Station+Sign(s-soil.Station)*346));
                    }
                    Vector3 p=Surface(s);
                    Vector3 Spot(float x,float y,float z)=>Local(p,s,x,z,y);
                    Vector3 House(float x,float y,float z)=>Local(Door,Hut,x,z,y);
                    Vector3 feet=Stop(Closest(s));
                    Vector3 eye=Spot(-.45f,1.48f,-2.95f),aim=Spot(0,.57f,-11);
                    float fov=56;
                    switch(n){
                        case 1:aim=Spot(0,1.43f,-19);fov=76;break;
                        case 3:feet=Surface(1);eye=Spot(-.54f,1.41f,1);aim=Surface(22)+Vector3.up*3;break;
                        case 4:eye=Spot(3.24f,2.38f,-1.1f);aim=Spot(-.5f,5.61f,14f);fov=71;break;
                        case 5:eye=Spot(-3.65f,1.69f,-1.9f);aim=Spot(.42f,3.56f,12f);fov=68;break;
                        case 6:eye=Spot(-.98f,1.32f,3.62f);aim=Spot(.41f,1.47f,12.24f);fov=67;break;
                        case 7:eye=House(-3.24f,-1.86f,-13.8f);aim=House(1.43f,1.56f,2.13f);fov=51;break;
                        case 8:feet=House(0,-.24f,-.34f);eye=House(0,.81f,-.74f);aim=House(0,.92f,4.71f);fov=73;break;
                        case 9:feet=House(0,0,3.55f);eye=House(-.48f,1.19f,3.61f);aim=House(-3.41f,.96f,3.35f);fov=72;break;
                        case 10:feet=House(1.95f,0,3.55f);eye=House(1.5f,1.14f,3.55f);aim=House(3.82f,1,3.84f);fov=78;break;
                        case 11:feet=House(.45f,.64f,16);eye=House(.83f,2.07f,16.16f);aim=House(.2f,1.8f,23);fov=56;break;
                        case 12:eye=Spot(-.45f,1.87f,1.8f);aim=Surface(s+16)+Vector3.up*.51f;fov=66;break;
                        case 13:case 14:case 16:
                            eye=Surface(s-2)+Vector3.up*1.3f;
                            aim=Surface(s+18)+Out(s)*(n==16?2:-1.87f)+Vector3.up*(n==13?1.93f:4.9f);
                            fov=74;break;
                        case 15:eye=Surface(s-18)+Vector3.up*1.53f;aim=Surface(s+18)+Vector3.up*6.3f;fov=69;break;
                        case 17:feet=p;eye=Spot(.3f,2.09f,-2.1f);aim=Spot(33f,3.45f,-18f);fov=65;break;
                    }
                    soil.Follow(feet);
                    ForestStudy.AimAt(camera,eye,aim,fov);
                    float time=5.3f+n*.51f;
                    focus.time=time;focus.Apply();
                    bool cold=Zone(s)>=5;
                    var air=cold?new Vector4(.14f,.217f,.279f,.016f):new Vector4(.137f,.327f,.281f,.011f);
                    camera.backgroundColor=new Color(air.x,air.y,air.z);
                    Shader.SetGlobalVector("_ReachFog",air);
                    Shader.SetGlobalVector("_ReachTint",new Vector4(.861f,.95f,1,.24f));
                    Shader.SetGlobalVector("_TravelerFoot",new Vector4(feet.x,feet.y,feet.z,1));
                    deco.Tick(feet,time);
                    plants.Tick(feet,time,soil);
                    if(n<3&&deco.LiveCreepers<1)throw new InvalidDataException("Creeper missing");
                    bool Probe(Vector3 a,Vector3 b){
                        Vector3 d=b-a;
                        return Physics.SphereCast(a,.057f,d.normalized,out var hit,d.magnitude,1<<FourthGround.DoorLayer,QueryTriggerInteraction.Ignore);
                    }
                    if(n==6&&!Probe(Spot(.38f,1.11f,10),Spot(.38f,1.11f,17)))
                        throw new InvalidDataException("Spring camera backstop");
                    if(n==8&&Probe(House(0,.99f,-.31f),House(0,.99f,3.54f)))
                        throw new InvalidDataException("Occluded main aisle");
                    if(n==9&&!Probe(House(-1,1.11f,3.55f),House(-6,1.11f,3.55f)))
                        throw new InvalidDataException("Hideout backstop");
                });
            }
            Report();
            Debug.Log("ORNAMENTS survey "+frames+" views, maximum "+deco.MaximumCost);
        }finally{
            Object.DestroyImmediate(parent);
            if(slab)Object.DestroyImmediate(slab);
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
