using System;
using UnityEditor;
using UnityEngine;
using UnityEditor.SceneManagement;
using static Studio;

public static partial class Plate{
    static void WireSky(Camera c){
        var sky=c.GetComponent<Skyfield>();
        if(!sky)throw new ApplicationException("Skyfield missing");
        var rebound=FieldEditor.Second();
        if(sky.rebound!=rebound){
            sky.rebound=rebound;
            EditorUtility.SetDirty(sky);
            var scene=c.gameObject.scene;
            EditorSceneManager.MarkSceneDirty(scene);
            if(!EditorSceneManager.SaveScene(scene))throw new ApplicationException("Save failed");
            AssetDatabase.SaveAssets();
        }
    }
    public static void Atmosphere(){
        Compare();
        var nav=Opening.Check(false);
        var cam=nav.GetComponent<Camera>();
        var sky=cam.GetComponent<Skyfield>();
        var f=cam.GetComponent<Focus>();
        var names=new[]{"bank","court","vault","edge","steps","mouth"};
        Print(cam,"air",640,376,2,3,i=>{ Frame(nav,names[i]); f.Apply(); });
        using(var g=new Gauge.Measure(cam,proof,1920,1080,4,8,7,5,"Light")){
            foreach(var name in new[]{"bank","steps","bank"}){
                Frame(nav,name);
                f.atmosphere=0;f.Apply();g.Probe(name,"noAdditions");
                f.atmosphere=1;f.Apply();g.Probe(name,"selective");
                sky.bounce=0;g.Probe(name,"singleBounce");
                sky.bounce=1;
            }
        }
    }
    public static void Bounce(){
        Begin();
        var nav=Opening.Check(false);
        var cam=nav.GetComponent<Camera>();
        WireSky(cam);
        var sky=cam.GetComponent<Skyfield>();
        var f=cam.GetComponent<Focus>();
        var angles=new[]{"steps","court","mouth","silk"};
        f.atmosphere=1;f.Apply();
        sky.aerial=sky.understory=0;
        Print(cam,"indirect",632,342,2,4,i=>{
            sky.bounce=i%2;
            Frame(nav,angles[i/2]);f.Apply();
        });
        Compare();
    }
}
