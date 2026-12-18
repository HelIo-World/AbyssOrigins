using System;
using UnityEngine;
using UnityEditor;
using static Studio;
using static UnityEngine.Mathf;

public static class Folio {
    public static void FacesAndCavern(){
        Begin();
        RikoBuild.Build();RegBuild.Build();
        PartyCheck.Sample();
        FieldBookPages.Check();
        LayerSkyBuild.DeadCrystal();
        LayerSkyBuild.HollowLook();
    }
    public static void ProofHeads(){
        Begin();
        RikoBuild.Build();RegBuild.Build();
        PartyCheck.Sample();
        LayersFloraBuild.CascadeLook();
    }
    public static void Round(){
        Begin();
        RikoBuild.Build();RegBuild.Build();
        PartyCheck.Sample();
        Nanachi();
    }
    public static void Nanachi(){
        Begin();
        var g=Opening.Check(true);var c=g.GetComponent<Camera>();var f=c.GetComponent<Focus>();
        void Picture(string label,int cols,int rows,int w,int h,Action<int> act){
            Plate.Print(c,"Nanachi-"+label,w,h,cols,rows,i=>{act(i);f.Apply();});
        }
        g.Tick(.02f);
        Picture("six",3,2,452,599,i=>g.Choose(i));
        Picture("face",3,1,592,464,i=>Aim(c,new[]{0f,-41f,-90f}[i],1,.789f,.339f));
        Picture("trim",3,2,521,422,i=>{
            if(i==0)Aim(c,132,2,.827f,.348f);
            if(i==1)Aim(c,43,21,.953f,.45f);
            if(i==2)Aim(c,-24,-5,.454f,.349f,1.18f,-.11f);
            if(i==3)Aim(c,86,15,.261f,.244f,.8f,.156f);
            if(i==4)Aim(c,176,3,.421f,.634f);
            if(i==5)Aim(c,31,1,.137f,.326f);
        });
        g.BeginGesture();
        Picture("cue",4,1,413,446,i=>{g.Seek(new[]{.44f,1.36f,2.10f,4.15f}[i]);Aim(c,-18,2,.68f,.652f,1.611f);});
        g.StopPath();
        g=Opening.Check(false);c=g.GetComponent<Camera>();f=c.GetComponent<Focus>();g.Tick(.037f);
        Picture("brook",2,1,712,784,i=>{
            Aim(c,i==0?-23:137,6,.606f,1.39f,2.4f);c.transform.position+=f.subject.position;
        });
        Picture("look",1,1,960,722,i=>{
            Aim(c,16,3,.797f,.426f,1.22f);c.transform.position+=f.subject.position;
        });
    }
}
