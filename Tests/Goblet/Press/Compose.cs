using System;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Linq;
using UnityEngine;
using Bitmap=System.Drawing.Bitmap;
using Graphics=System.Drawing.Graphics;
using C=System.Drawing.Color;
public partial class Press {
    const string Output="Proof/Goblet/Press";
    static void Photo(string name,int width,int height,int here,int selection,int hero=2,bool trace=false){
        Screen.width=width;Screen.height=height;
        using var scene=new FieldBook();
        Input.key=KeyCode.V;
        scene.Controls(false,here>=0,here>=0?Descent.Book[here].s:0,hero);
        Input.key=KeyCode.DownArrow;
        for(int k=0;k<(selection-Math.Max(0,here)+27)%27;k++){
            Time.unscaledTime+=.51f;
            scene.Controls(false,here>=0,0,hero);
        }
        if(trace){
            Input.key=KeyCode.None;
            var metrics=FieldBook.Frame.Fit(width,height,false);
            Input.mousePosition=new Vector2(metrics.List+61*metrics.scale,height-metrics.y-(metrics.Tail-32)*metrics.scale);
            Input.click=0;
            scene.Controls(false,here>=0,0,hero);
            Input.click=-1;
        }
        using var b=new Bitmap(width,height);
        using var gfx=Graphics.FromImage(b);
        GUI.output=gfx;
        using var background=new LinearGradientBrush(new System.Drawing.Rectangle(0,0,width,height),C.FromArgb(153,180,130),C.FromArgb(40,84,81),90f);
        gfx.FillRectangle(background,0,0,width,height);
        gfx.CompositingQuality=CompositingQuality.HighQuality;
        gfx.SmoothingMode=SmoothingMode.AntiAlias;
        gfx.InterpolationMode=InterpolationMode.HighQualityBicubic;
        gfx.PixelOffsetMode=PixelOffsetMode.HighQuality;
        scene.Paint();
        b.Save(Path.Combine(Output,name+".png"),ImageFormat.Png);
    }
    static void DialSample(int width,int height,string name){
        Screen.width=width;Screen.height=height;
        using var scene=new FieldBook();
        using var b=new Bitmap(width,height);
        using var gfx=Graphics.FromImage(b);
        GUI.output=gfx;
        gfx.Clear(C.FromArgb(55,86,83));
        gfx.InterpolationMode=InterpolationMode.HighQualityBicubic;
        gfx.PixelOffsetMode=PixelOffsetMode.HighQuality;
        for(int i=0;i<27;i++){
            var e=Descent.Book[i];
            gfx.Clear(C.FromArgb(55,86,83));
            scene.Invite(1);
            scene.Guide(e.s,111,true,1,0,true);
            scene.Guide(e.s,1,false,1,1,false);
            scene.Guide(e.s,i*15-149,i==26,0,0,false);
            if(!gfx.Transform.IsIdentity)throw new InvalidDataException("Compass matrix drift");
        }
        if(height>=540){
            gfx.Clear(C.FromArgb(46,77,72));
            for(int i=0;i<4;i++){
                var state=gfx.Save();
                gfx.TranslateTransform(0,i*height*.17f);
                scene.Guide(Descent.Book[new[]{0,8,20,26}[i]].s,new[]{0,-87,130,77}[i],i==3,0,0,false);
                gfx.Restore(state);
            }
            scene.Guide(Descent.Hut,0,false,0,1,false);
            b.Save(Path.Combine(Output,name+".png"),ImageFormat.Png);
        }
    }
    static int Main(string[] args){
        Directory.CreateDirectory(Output);
        if(!args.Contains("--verify"))Plates("Assets/Resources/FieldBook");
        BookTests();
        DialSample(416,268,"DialNarrow");
        DialSample(470,744,"DialPhone");
        DialSample(1280,720,"DialNormal");
        DialSample(1920,1080,"DialWide");
        Photo("Entry",1280,720,-1,0);
        Photo("Hideout",1280,720,8,8,0);
        Photo("Garden",1920,1080,8,17,1);
        Photo("Sea",1200,680,17,26);
        Photo("Tablet",800,450,23,20);
        Photo("Narrow",640,360,14,1);
        Photo("Phone",470,744,12,16);
        Photo("Chart",640,360,14,24,0,true);
        Photo("CompactMap",488,755,7,9,1,true);
        Photo("Wide",2560,1080,2,11);
        Console.WriteLine("Sampled 10 layouts");
        return 0;
    }
}
