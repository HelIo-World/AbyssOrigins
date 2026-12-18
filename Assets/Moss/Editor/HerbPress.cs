using System;
using UnityEngine;
using UnityEditor;
using static Studio;
public static partial class Plate{
    static void Stem(Camera c,int k){
        switch(k){
        case 0:ForestStudy.AimAt(c,new(-1.147f,.864f,-1.11f),new(-1.013f,.69f,-.87f),44);break;
        case 1:ForestStudy.AimAt(c,new(.99f,.531f,.476f),new(1.25f,.29f,1.012f),42);break;
        case 2:ForestStudy.AimAt(c,new(5.923f,3.73f,8.54f),new(5.967f,3.31f,9.38f),43);break;
        case 3:ForestStudy.AimAt(c,new(-6.16f,1.626f,3.603f),new(-6.51f,1.18f,4.414f),35);break;
        case 4:ForestStudy.AimAt(c,new(-2.71f,1.72f,-1.371f),new(-2.03f,.633f,1.223f),47);break;
        case 5:ForestStudy.AimAt(c,new(1.661f,.554f,2.144f),new(1.281f,.228f,1.124f),38);break;
        }
    }
    public static void Plants(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        Link();
        if(flag("FLOOR","0")=="1"){ForestStudy.Underlight();AssetDatabase.SaveAssets();}
        var nav=Opening.Check(false);
        var c=nav.GetComponent<Camera>(); var f=c.GetComponent<Focus>();
        int plants=0;
        foreach(var p in Planting.active.groups)plants+=p.count;
        Debug.Log("ORIGIN plant total "+plants);
        string[] angles={"bank","ford","back","steps","star","edge"};
        Print(c,"meadow",632,356,2,3,i=>{Frame(nav,angles[i]);f.Apply();});
        Print(c,"plant",632,356,2,3,i=>{Stem(c,i);f.Apply();});
        if(flag("FLOOR","0")=="1"){
            foreach(int k in new[]{0,1,2,3}){
                Print(c,"at"+k,720,432,2,1,j=>{Stem(c,k);f.wilds=j;f.Apply();});
            }
        }
    }
}
