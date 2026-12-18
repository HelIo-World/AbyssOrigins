using System;
using System.Linq;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using static Studio;
using Object=UnityEngine.Object;

// Reopen the actual scene, including LOD selection and its post stack.
// Read the same packed HDR target that exposed the subpixel overflow.
public static partial class Plate {
    public static void Print(Camera cam,string name,int w,int h,int cols,int rows,Action<int> place,bool diagnosticOnly=false) {
        int count=cols*rows;
        var before=cam.targetTexture;
        var active=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
        var tex=new Texture2D(w,h,TextureFormat.RGBAFloat,false,true);
        var png=new Texture2D(w*cols,h*rows,TextureFormat.RGBA32,false,false);
        float peak=0;
        try{
            if(rt.format!=RenderTextureFormat.RGB111110Float||rt.antiAliasing!=4)throw new InvalidOperationException("Need Windows HDR path");
            cam.targetTexture=rt;cam.aspect=(float)w/h;
            for(int n=0;n<count;n++){
                place(n);
                cam.Render();
                RenderTexture.active=rt;tex.ReadPixels(new Rect(0,0,w,h),0,0,false);tex.Apply();
                var px=tex.GetRawTextureData<Color>();
                var dst=png.GetRawTextureData<Color32>();
                int first=(rows-1-n/cols)*h*cols*w+(n%cols)*w;
                int clip=0;
                for(int y=0;y<h;y++){
                    int off=first+y*cols*w;
                    for(int x=0;x<w;x++){
                        var c=px[w*y+x];
                        if(!float.IsFinite(c.r+c.g+c.b)||c.maxColorComponent>6f)
                            throw new InvalidDataException("Out of range "+name+" at "+n+" "+x+","+y+" "+c);
                        if(c.r>.99f&&c.g>.99f&&c.b>.99f)clip++;
                        peak=Mathf.Max(peak,c.maxColorComponent);
                        dst[off+x]=c.gamma;
                    }
                }
                if(clip>w*h/20){
                    if(!diagnosticOnly)throw new InvalidDataException("Clipped "+name+" "+n+" "+clip);
                    Debug.LogWarning("REACH inspecting bright area "+name+" "+n+" "+clip);
                }
            }
            png.Apply(false);
            File.WriteAllBytes(Path.Combine(proof,name+".png"),png.EncodeToPNG());
            Debug.Log("ORIGIN plate "+name+" "+png.width+"x"+png.height+" peak "+peak);
        }finally{
            cam.targetTexture=before;cam.ResetAspect();RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(tex);Object.DestroyImmediate(png);
        }
    }
    static void Frame(GalleryWalk g,string id){
        var c=g.GetComponent<Camera>();
        int n=Array.FindIndex(g.views,k=>k.title.Replace(' ','_')==id);
        if(n>=0){g.Choose(n);return;}
        switch(id){
            case "bole":ForestStudy.AimAt(c,new(3.27f,1.97f,6.78f),new(6.23f,3.24f,9.3f),43);break;
            case "shards":ForestStudy.AimAt(c,new(-5f,1.8f,2.49f),new(-6.91f,1.46f,4.83f),31);break;
            case "rush":ForestStudy.AimAt(c,new(1.68f,1.52f,1.73f),new(3.25f,.11f,3.7f),39);break;
            case "pool":ForestStudy.AimAt(c,new(-9.74f,1.278f,18.51f),new(-10.74f,.551f,20.585f),61);break;
            case "jet":ForestStudy.AimAt(c,new(-12.76f,4.63f,17.94f),new(-10.693f,4.69f,21.31f),49);break;
            case "sidefall":ForestStudy.AimAt(c,new(-6.271f,3.26f,17.12f),new(-10.72f,2.84f,21.27f),57);break;
            case "eddy":ForestStudy.AimAt(c,new(1.753f,.671f,1.92f),new(1.434f,.06f,1.042f),53);break;
            case "pelt":Aim(c,143,0,.66f,.65f);break;
            case "face":Aim(c,-27,0,.764f,.471f);break;
            case "apron":Aim(c,-22,3,.369f,.605f);break;
            default:throw new ArgumentException(id);
        }
    }
    public static void Link(){
        TintReader.Wire("Forest","_Bast","Bast");
        TintReader.Wire("Actor","_Twine","Twine");
        TintReader.Wire("Actor","_Cheek","Prism");
        TintReader.Wire("Actor","_Companions","Companions");
        TintReader.Wire("Herbs","_Thallus","Thallus");
        TintReader.Wire("Forest","_Current","Current");
        TintReader.Wire("Water","_Current","Current");
        AssetDatabase.SaveAssets();
    }
    public static void Compare(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        Link();
        foreach(bool studio in new[]{false,true}){
            var nav=Opening.Check(studio);
            var cam=nav.GetComponent<Camera>();
            var f=cam.GetComponent<Focus>();
            if(!studio)WireSky(cam);
            string[] ids=studio?flag("CLOTH","apron pelt").Split(' '):flag("VIEWS","bole steps course vault").Split(' ');
            int w=studio?652:int.Parse(flag("WIDTH","736"));
            int h=studio?619:int.Parse(flag("HEIGHT","432"));
            if(ids[0]=="none")continue;
            int rows=int.Parse(flag("ROWS","2"));
            if(ids.Length%rows!=0)throw new ArgumentException("Rows");
            foreach(int first in Enumerable.Range(0,ids.Length/rows)){
                string label=ids[first*rows]+"-pair";
                Print(cam,label,w,h,2,rows,j=>{
                    Frame(nav,ids[first*rows+j/2]);
                    float setting=j%2;
                    switch(flag("CHANNEL","surface")){
                        case "surface": f.surfaces=setting; break;
                        case "face": f.portrait=setting;break;
                        case "light": f.atmosphere=setting;break;
                        case "wild": f.wilds=setting;break;
                        case "all": f.surfaces=f.portrait=f.atmosphere=f.wilds=setting;break;
                    }
                    f.Apply();
                });
            }
        }
    }
    public static void Sample(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        int h=int.Parse(flag("HEIGHT","630"));
        int columns=int.Parse(flag("COLS","1"));
        int rows=int.Parse(flag("ROWS","1"));
        bool studio=flag("STUDIO","0")=="1";
        int w=int.Parse(flag("WIDTH",(studio?h:h*16/9).ToString()));
        var nav=Opening.Check(studio);var cam=nav.GetComponent<Camera>();
        var focus=cam.GetComponent<Focus>();
        var list=flag("VIEWS",studio?"portrait face pelt apron":"bank vault silk star steps veil").Split(' ');
        if(list.Length%(columns*rows)!=0)throw new ArgumentException("Check count");
        for(int n=0;n<list.Length;n+=columns*rows){
            string file=columns*rows==1?list[n]:"sheet"+(n/(columns*rows));
            Print(cam,file,w,h,columns,rows,j=>{
                Frame(nav,list[n+j]);
                focus.Apply();
            });
        }
    }
    public static void Initial(){
        Begin();
        var nav=Opening.Check(false);
        var c=nav.GetComponent<Camera>();
        using(var cost=new Gauge.Measure(c,proof,1920,1080,4,8,7,5,"Initial")){
            foreach(string s in new[]{"bank","silk","steps","vault","veil","bank"}){
                Frame(nav,s);cost.Probe(s,"initial");
            }
        }
        foreach(string s in new[]{"bank","silk","vault","steps","star","bole","veil","vow","course","mouth","shoulder"})
            Print(c,s,1424,750,1,1,j=>Frame(nav,s));
        string[] names={"star","course","bole","steps","mouth","shards","veil","vault"};
        Print(c,"glade",640,348,2,4,j=>Frame(nav,names[j]));
        nav=Opening.Check(true);c=nav.GetComponent<Camera>();
        names=new[]{"portrait","face","pelt","apron"};
        Print(c,"traveler",660,638,2,2,j=>Frame(nav,names[j]));
    }
}
