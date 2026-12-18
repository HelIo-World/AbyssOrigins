using UnityEditor;
using UnityEngine;
using static Studio;
using Object=UnityEngine.Object;
public static partial class CaravanCheck {
    static GameObject Draft(string name,out System.Action<float,float,float,float> pose){
        var prefab=Resources.Load<GameObject>("Party/"+name+"/"+name);
        if(!prefab)throw new System.IO.InvalidDataException(name);
        var root=Object.Instantiate(prefab);
        var actor=root.GetComponent<ExpeditionActor>();
        actor.ResetPose();
        pose=(blink,speak,u,v)=>actor.Expression(blink,speak);
        return root;
    }
    public static void Portraits(){
        if(!Application.isBatchMode)throw new System.InvalidOperationException("Offline shots only");
        Begin();
        bool field=flag("FIELD","0")=="1";
        var g=Opening.Check(!field);
        var f=g.GetComponent<Focus>();
        var c=g.GetComponent<Camera>();
        g.Tick(.01f);f.Apply();
        var standard=f.subject;
        standard.gameObject.SetActive(false);
        bool hats=flag("HATS","0")=="1";
        bool quick=flag("FAST","0")=="1";
        if(flag("PAIR","0")=="1"){
            var pair=new[]{Draft("Riko",out var riko),Draft("Reg",out var reg)};
            void Shoot(string key,int w,int h,int m,int n,System.Action<int,bool> draw){
                Plate.Print(c,key,w,h,m,n,i=>{
                    bool r=(i%2)==0;
                    var current=pair[i%2];
                    pair[1-i%2].SetActive(false);
                    current.SetActive(true);
                    current.transform.SetPositionAndRotation(standard.position,Quaternion.identity);
                    f.subject=current.transform; f.Apply();
                    draw(i,r);
                });
            }
            void Shot(bool r,float yaw,float pitch,float rise,float height,float zoom=1.64f){
                var p=standard.position;
                Aim(c,yaw,pitch,p.y+(r?.865f:.845f)+rise,height,zoom,p.x,p.z);
            }
            Shoot(field?"garden":"front",694,626,2,1,(i,r)=>Shot(r,field?(r?-18:22):0,field?1.7f:0,.042f,.314f));
            if(!field){
                Shoot("angles",564,498,2,2,(i,r)=>Shot(r,new[]{-32,34,39,-37}[i],new[]{3,-2,-6,3}[i],.043f,.343f));
                if(flag("SCULPT","0")=="1"){
                    Shoot("contours",580,468,2,3,(i,r)=>Shot(r,new[]{-44,44,-67,67,-90,90}[i],0,.002f,.234f,0));
                    Shoot("pitch",504,452,2,2,(i,r)=>Shot(r,r?-33:33,i<2?14:-12,.024f,.299f,1.45f));
                    Shoot("profiles",640,520,2,1,(i,r)=>Shot(r,r?-90:90,0,.024f,.347f,0));
                }
                Shoot("eyes",742,315,2,1,(i,r)=>Shot(r,0,0,.01f,.104f,0));
            }
            f.subject=standard;
            foreach(var a in pair)Object.DestroyImmediate(a);
            if(field&&flag("ALLVIEWS","0")!="1")return;
        }
        foreach(var name in new[]{"Riko","Reg"}){
            if(flag("ONLY",name)!=name)continue;
            bool reg=name=="Reg";float y=reg?.845f:.865f;
            var outfit=Draft(name,out var cue);
            outfit.transform.SetPositionAndRotation(standard.position,Quaternion.identity);
            f.subject=outfit.transform;
            f.Apply();
            y+=standard.position.y;
            void Print(string key,int w,int h,int m,int n,System.Action<int> draw){
                Plate.Print(c,name+"-"+key,w,h,m,n,draw);
            }
            void H(float yaw,float pitch,float elevation,float height,float zoom=0){
                Aim(c,yaw,pitch,y+elevation,height,zoom,standard.position.x,standard.position.z);
            }
            Shader.SetGlobalFloat("_Beauty",1);
            if(field){
                Print("field",526,486,3,2,j=>H(new[]{0,-38,90,-90,140,180}[j],1,.035f,.338f,1.48f));
                Object.DestroyImmediate(outfit);
                continue;
            }
            // Offline yaw plates for the local review page. Capture the
            // same posed object with the same camera and light at each yaw.
            if(hats&&flag("ORBIT","0")=="1"){
                for(int plate=0;plate<12;plate++){
                    int first=plate*6;
                    Print("orbit-"+plate.ToString("D2"),720,640,3,2,j=>{
                        float yaw=(first+j)*5f;
                        H(yaw>=180?yaw-360:yaw,0,.032f,.352f,1.64f);
                    });
                }
            }
            if(flag("INSPECT","0")=="1"){
                Print("detail",664,520,2,2,j=>H(new[]{-19,49,85,-64}[j],new[]{-8,8,5,-13}[j],-.01f,.191f,1.37f));
                if(!reg&&hats)Print("falls",406,660,3,1,j=>H(new[]{0,-83,171}[j],0,-.127f,.658f));
            }
            Print("features",486,425,3,1,j=>H(new[]{0,-38,90}[j],0,.006f,.263f));
            if(hats||!quick)Print("portrait",520,492,3,1,j=>H(new[]{0,39,-90}[j],0,.024f,.365f));
            if(!quick){
                Print("six",516,495,3,2,j=>H(new[]{0,38,90,-90,-137,180}[j],0,.029f,hats?.353f:.331f));
                Print("turn",412,380,4,2,j=>{
                    if(j==4)cue(0,1,.09f,-.06f);
                    H(new[]{-57,29,141,6,0,-40,73,-11}[j],new[]{4,-12,1,18,0,3,0,-17}[j],.019f,hats?.371f:.334f,1.62f);
                });
                Print("lid",396,261,4,1,j=>{
                    cue(new[]{.45f,1,1,0}[j],new[]{.05f,0,.46f,.27f}[j],0,0);
                    H(new[]{0,0,47,-65}[j],0,-.029f,.171f);
                });
                cue(0,0,0,0);
                Shader.SetGlobalFloat("_Beauty",0);
                Print("clay",444,430,3,1,j=>H(new[]{0,-42,90}[j],0,.025f,hats?.354f:.331f));
            }
            Object.DestroyImmediate(outfit);
        }
        f.subject=standard;
        Shader.SetGlobalFloat("_Beauty",1);
        Debug.Log("PARTY Caravan portraits "+proof);
    }
}
