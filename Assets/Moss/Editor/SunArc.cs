using System;
using UnityEngine;
using UnityEditor;
using Object=UnityEngine.Object;
using static Studio;

public static partial class Plate{
    public static void Arc(){
        Compare();
        SunSweep();
    }
    static void SunSweep(){
        var nav=Opening.Check(true);
        var c=nav.GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        var sun=RenderSettings.sun?RenderSettings.sun:Object.FindAnyObjectByType<Light>();
        var save=sun.transform.rotation;
        var azimuth=new[]{ -70f, 0f, 111f };
        foreach(int side in new[]{0,1}){
            Print(c,side==0?"arc":"arc-side",464,456,3,2,j=>{
                focus.portrait=j/3;
                sun.transform.rotation=Quaternion.LookRotation(Quaternion.Euler(0,azimuth[j%3],0)*new Vector3(0,-.585f,1));
                Aim(c,side*36,3,.782f,.422f);
                focus.Apply();
            });
        }
        focus.portrait=1;sun.transform.rotation=save;focus.Apply();
        Print(c,"chase",340,281,4,3,j=>{
            sun.transform.rotation=Quaternion.LookRotation(Quaternion.Euler(0,j*30f-150f,0)*new Vector3(0,-.54f,1));
            Aim(c,18,0,.79f,.268f); focus.Apply();
        });
        sun.transform.rotation=save;
    }
}
