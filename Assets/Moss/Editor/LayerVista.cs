using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using System;
using System.IO;

public static partial class LayerReview {
    public static void Vista(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        try{
            string arg=Studio.flag("STOPS","1,8,10,14,16,17,18,19,20,22,24,25,26");
            foreach(string line in arg.Split(',')){
                int i=int.Parse(line);float s=Book[i].s;
                Land(g,i,1);
                var motor=g.Traveler;
                Plate.Print(cam,"vista-"+i.ToString("D2"),608,342,2,3,k=>{
                    float angle=Yaw(s)+new[]{-90f,-40,0,55,97,-115}[k];
                    var view=Quaternion.Euler(k==5?23:k==4?0:k==2?7:-3,angle,0);
                    var p=k==5?Square(s,-Cross(s).l-1,10):Stop(i)+Vector3.up*1.4f;
                    cam.transform.SetPositionAndRotation(p,view);cam.fieldOfView=k==5?61:57;
                    g.Landscape.View(motor.Position,3);
                });
            }
        }finally{g.ReturnToGarden();}
    }
}