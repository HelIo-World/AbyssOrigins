using System;
using System.IO;
using UnityEngine;
using static Studio;

// Read the two saved scenes without running the asset-producing entry points.
// Each pair uses the same mesh, camera, wind time and grading on both sides.
public static partial class Plate {
    static void LayerPair(GalleryWalk g,string label,string[] fields,Action<Focus,float> set,int w=752,int h=430){
        var c=g.GetComponent<Camera>();
        var f=g.GetComponent<Focus>();
        Print(c,label,w,h,2,fields.Length,i=>{
            Frame(g,fields[i/2]);set(f,i%2);f.Apply();
        });
        set(f,1);f.Apply();
    }
    public static void Layers(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline cameras only");
        Begin();
        var g=Opening.Check(false);
        var c=g.GetComponent<Camera>();
        var f=c.GetComponent<Focus>();
        var sky=c.GetComponent<Skyfield>();
        if(!sky||!sky.rebound||f.wilds!=1||f.atmosphere!=1||f.portrait!=1||f.surfaces!=1)
            throw new InvalidDataException("Incomplete lighting profile");
        var r=Rig(g);r.Idle(0);
        LayerPair(g,"bole-pair",new[]{"bole","shards"},(a,v)=>a.surfaces=v);
        LayerPair(g,"glance-pair",new[]{"glance","silk"},(a,v)=>a.portrait=v);
        LayerPair(g,"bank-pair",new[]{"bank","vault"},(a,v)=>a.atmosphere=v);
        LayerPair(g,"course-pair",new[]{"course","rush"},(a,v)=>a.wilds=v);
        LayerPair(g,"spring-pair",new[]{"spring","pool"},(a,v)=>a.wilds=v);
        var views=new[]{"bank","court","vault","edge","steps","mouth"};
        Print(c,"air",640,376,2,3,i=>{Frame(g,views[i]);f.Apply();});
        views=new[]{"bank","ford","back","steps","star","edge"};
        Print(c,"meadow",632,356,2,3,i=>{Frame(g,views[i]);f.Apply();});
        Print(c,"plant",632,356,2,3,i=>{Stem(c,i);f.Apply();});
        Print(c,"leaf-pair",706,404,2,2,i=>{Stem(c,i<2?0:2);f.wilds=i%2;f.Apply();});
        g=Opening.Check(true);Rig(g).Idle(0);
        LayerPair(g,"apron-pair",new[]{"apron","pelt"},(a,v)=>a.surfaces=v,648,536);
        SunSweep();
        Opening.Check(false);
    }
    public static void Views(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline cameras only");
        Begin();
        float[] angles={0,-37,-90,90,142,180};
        var saved=new Matrix4x4[Wayfarer.Count];
        foreach(bool studio in new[]{false,true}){
            var g=Opening.Check(studio);
            var c=g.GetComponent<Camera>();
            var f=c.GetComponent<Focus>();
            var r=Rig(g);
            g.BeginAction();g.Seek(1.92f);g.FreezeMotion(true);
            for(int i=0;i<saved.Length;i++){
                if(!studio)saved[i]=r.Joint(i);
                else if(saved[i]!=r.Joint(i))throw new InvalidDataException("Six-view poses differ");
            }
            Vector3 p=r.transform.position;
            float yaw=Vector3.SignedAngle(Vector3.back,r.transform.rotation*Vector3.back,Vector3.down);
            void Angle(int i){
                g.Seek(1.92f);
                // Stand inside the gap between the bank stone and the subject.
                // Keep the same angular views. Do not remove foreground plants.
                float radius=i==2?1.335f:i==3?1.59f:i>3?1.79f:2.185f;
                float rise=i<2?4.1f:i<4?7.2f:12.5f;
                Aim(c,angles[i]+yaw,studio?0f:rise,p.y+.605f,studio?1.36f:i<2?1.396f:1.435f,studio?0f:radius,p.x,p.z);
                f.Apply();
            }
            Print(c,studio?"full-studio":"full-garden",489,744,3,2,Angle);
            if(studio){
                f.material=false;f.thickness=0;
                Print(c,"full-clay",489,744,3,2,Angle);
            }
        }
        Opening.Check(false);
    }
    public static void Decision(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline cameras only");
        Initial();
        Layers();
        Views();
        Act();
        PathAudit();
        Seams();
        ScaleStudy();
        CostBreakdown();
        Opening.Check(false);
        Debug.Log("ORIGIN final plates complete");
    }
}
