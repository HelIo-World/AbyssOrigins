using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using static Studio;
using Object=UnityEngine.Object;

public static partial class Plate {
    public static void PathAudit(){
        Continuity();
        var nav=Opening.Check(false);var cam=nav.GetComponent<Camera>();
        var focus=cam.GetComponent<Focus>();
        var sky=cam.GetComponent<Skyfield>();
        var source=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Moss/Forward.asset");
        var wash=source.rendererFeatures.OfType<Watercolor>().Single();
        var before=wash.paint;
        var probe=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Moss/Editor/StudyDepth.shader"));
        var post=cam.GetComponent<UniversalAdditionalCameraData>();
        var active=post.renderPostProcessing;
        var field=Planting.active;
        Frame(nav,"bank");focus.Apply();
        foreach(float aspect in new[]{.01f,.08889f,.5f,1f,1.77778f,3f,32f}){
            var dim=Skyfield.Size(sky.columns,sky.intervals,aspect,SystemInfo.maxTexture3DSize);
            int cap=dim.x*dim.y*dim.z;
            Debug.Log("ORIGIN volume "+aspect+" / "+dim+" / "+cap+" voxels");
            if(cap>5242880||dim.x<8||dim.y<8||dim.z<8)throw new InvalidDataException("Volume limit failed");
        }
        try{
            wash.paint=probe;post.renderPostProcessing=false;
            using var d=new Delta(cam,960,536,"Occlusion");
            foreach(bool late in new[]{true,false}){
                GardenDraw.latePlants=late;
                foreach(string id in new[]{"bank","course","rush"}){
                    Frame(nav,id);
                    d.Compare(id+(late?"-late":"-early"),j=>field.visible=j!=0,true);
                }
            }
        }finally{
            wash.paint=before;GardenDraw.latePlants=false;field.visible=true;
            post.renderPostProcessing=active;Object.DestroyImmediate(probe);
        }
        Frame(nav,"bank");Print(cam,"narrow",128,1440,1,1,j=>{});
        foreach(string s in new[]{"bank","course","vault"})Print(cam,s,1424,750,1,1,j=>Frame(nav,s));
        nav=Opening.Check(true);cam=nav.GetComponent<Camera>();
        var a=Rig(nav);focus=cam.GetComponent<Focus>();
        try{
            Print(cam,"pen",628,476,2,2,j=>{
                a.Sample(j<2?0:3.81f);
                Aim(cam,j<2?0:-51,0,.768f,.52f);focus.Apply();
                Shader.SetGlobalFloat("_FlatTrial",j%2==0?1:0);
            });
        }finally{Shader.SetGlobalFloat("_FlatTrial",0);}
        Opening.Check(false);
    }
    public static void PathCost(){PathAudit();CostBreakdown();}
}
