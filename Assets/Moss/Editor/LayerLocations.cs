using System;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

public static partial class LayerReview {
    // Evaluate important sightlines using the same surface and collision arm as Dawn.
    public static void Locations(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.016f);
        try{
            foreach(var token in Studio.flag("SETS","Capes,Shore,Bloom,Shelter,Along").Split(',')){
                int where=token switch{"Capes"=>25,"Shore"=>26,"Bloom"=>17,"Shelter"=>8,_=>18};
                Land(g,where,where==26?1:0);
                var soil=new FourthGround(Book[where].s);
                Plate.Print(cam,token,576,324,3,3,k=>{
                    void Look(float s,float u,float yaw,float pitch,float distance=4.4f){
                        var a=Cross(s);u=Clamp(u,1.45f-a.l,a.h-1.45f);soil.Locate(s);
                        var start=Surface(s,u);
                        if(!soil.CanStand(start)){Debug.Log("TRAVERSE skip u at "+token+" "+k);start=Surface(s);}
                        g.Surveying(start,s,Yaw(s)+yaw,pitch,distance);Fill(g);
                    }
                    if(token.StartsWith("Trail",StringComparison.Ordinal)){
                        int span=int.Parse(token.Substring(5))*9+k;
                        float a=Book[Min(span,End-1)].s;
                        float b=Book[Min(span+1,End)].s;
                        Look(Lerp(a,b,span==End?.85f:.5f),0,-10,9);
                        for(int n=0;n<64;n++)g.Drive(Vector2.up,false,default,0,1f/30);
                        Fill(g);
                    }
                    else if(token=="Shelter"){
                        float x=new float[]{0,0,0,0,0,0,-1.9f,2.19f,0}[k];
                        float z=new float[]{-15,-9,-5,-2,.75f,3.55f,3.55f,3.55f,17.8f}[k];
                        var spot=Local(Door,Hut,x,z);
                        soil.Locate(Hut);spot.y=soil.Height(spot.x,spot.z);
                        if(!soil.CanStand(spot)){Debug.Log("TRAVERSE off "+k);return;}
                        g.Surveying(spot,Hut,Yaw(Hut)+90+(k==5?-58:k==6?81:k==7?-98:0),k<4?-8:7,k<4?4.3f:2.74f);Fill(g);
                    }
                    else if(token=="Capes"){
                        int s=SeaLip+new[]{0,0,0,20,36,54,69,87,110}[k];
                        var look=LayerSky.Narrows-Square(s,0);
                        float yaw=Atan2(look.x,look.z)*Rad2Deg-Yaw(s);
                        Look(s,-8,k==1?-95:k==2?-63:yaw,11);
                    }
                    else if(token=="Shore"){
                        float s=Length-new[]{2,2,2,8,11,16,22,36,48}[k];
                        Look(s,-7,new[]{-160,-131,-94,-121,-109,-95,-81,-105,-91}[k],k<3?8:13);
                    }
                    else if(token=="Bloom"){
                        Look(Field+new[]{0,0,0,-8,-22,-40,8,21,37}[k],new[]{0,-10,-22,-25,-14,-8,-31,-3,8}[k],
                             new[]{-48,-105,-124,-87,-56,-33,-127,-65,-108}[k],k%3==1?1:7);
                    }else{
                        float s=new float[]{248,484,1201,2144,3261,4803,6610,8392,10611}[k];
                        Look(s,0,-19,10);
                    }
                    g.Drive(default,false,default,0,.016f);
                });
            }
        }finally{g.ReturnToGarden();}
    }
}
