// Compile next to Art/Goblet/Press/Canvas.cs. No bundled system fonts.
using System;
using System.IO;
using static System.Math;
public partial class Press {
    public static void Main(string[] args){
        using var p=new Press(512,256,918);
        p.DrawCompass();
        p.Save(Path.Combine("Assets","Resources","FieldBook","Dial.png"));
    }
    void Key(double x,double y,string s,int width,int ink=Ink){
        Fill(ink,.96,x,y,x+width,y,x+width,y+20,x,y+20);
        Line(Paper,.54,.57,x+2,y+2,x+width-2,y+2,x+width-2,y+18,x+2,y+18,x+2,y+2);
        Text(s,Roman,13.3,Paper,x+width*.5,y+9.47,.5);
    }
    void Strip(double w,double h){
        double[] path={7,1.6,w-12,1.6,w-8,5,w-5,4,w-1,9,w-6,16,w-4,h*.55,w-9,h-10,w-8,h-4,w-17,h-2,4,h-2,1,h-8,5,h-18};
        var t=Push(0,2);
        Fill(0x000d18,.34,path);Pop(t);
        Fill(0xdbb985,.96,path);
        var b=Push(w*.009,h*.037,0,.982,.927);Fill(Paper,1,path);Pop(b);
        Line(Nut,.6,.7,10,5,w-14,5,w-10,9);
        Line(Nut,.6,.65,9,h-6,w-18,h-6,w-13,h-11);
        for(int i=0;i<195;i++){
            double x=R(w-29,14),y=R(h-13,6);
            Line(Ochre,.62,R(.18),x,y,x+R(6,1),y+J(.89));
        }
    }
    void DrawCompass(){
        // Ledger tab. A station name and the current reading go into the
        // spaces above the rule and to the left of the map key.
        var t=Push(4,4);
        Strip(259,73);
        Line(Nut,.68,.37,30,37,241,37);
        Fill(Rust,.77,24,37,27,34,30,37,27,40);
        Key(112,42,"V",20,Malachite);
        Text("图册",Sans,13.25,Ink,137,51.2);
        Key(176,42,"H",20,Nut);
        Text("收起",Sans,13.25,Ink,201,51.2);
        Pop(t);
        // Enamel compass with worn brass rim, two scales, cardinal studs.
        t=Push(322,46);
        Oval(0x111c1b,.36,.4,1.8,41.5,41.5);
        Ring(0xae7944,Ink,1.35,0,0,40,40);
        Ring(0x1e3733,0xf1cc81,1.74,0,0,37.7,37.7);
        Ring(0x234640,0x4f8973,1,0,0,33,33);
        Oval(0x112c2a,.88,0,1,24,24);
        Arc(0x89b799,.5,.44,0,0,21,21);
        for(int i=0;i<40;i++){
            var q=Push(0,0,i*9);
            if(i%10==0){
                Fill(Paper,.91,0,-33,2.6,-30,0,-23,-2.6,-30);
                Fill(Edge,.81,0,-33,2.6,-30,0,-23);
            }else Line(0xf3d48d,i%5==0?1.4:.74,i%5==0?.97:.62,0,-31,0,i%5==0?-26:-29);
            if(i%10==5)Oval(0xd2985c,.82,.3,-35,1.16,1.16);
            Pop(q);
        }
        Arc(Paper,1.37,.57,0,0,39,39,201,62);
        Arc(Paper,.92,.5,0,0,35,35,22,50);
        Pop(t);
        t=Push(433,46);
        Fill(0x111e15,.61,1,-30,8,3,1,22,-6,3);
        Fill(0xffd497,1,0,-32,7,0,0,21,-7,0);
        Fill(0xe35630,1,0,-29,5.9,0,-5.9,0);
        Fill(0xff9671,1,0,-29,0,0,-5.9,0);
        Fill(0x89ccb8,1,-5.7,0,0,19,5.7,0);
        Fill(Paper,1,0,0,0,19,5.7,0);
        Ring(0xe1b272,0x3b4134,1.2,0,0,4.8,4.8);
        Oval(0x33554d,1,0,0,2.13,2.13);Pop(t);
        t=Push(4,99);
        Strip(189,51);
        Key(15,15,"V",21,Malachite);
        Text("深界第四层图册",Face,17.3,Ink,45,24.2);
        Pop(t);
        t=Push(4,171);
        Strip(286,76);
        Key(26,44,"V",18,Malachite);
        Text("图册",Sans,13.9,Ink,52,53.6);
        Line(Edge,1,.7,102,44,102,61);
        Fill(Rust,1,121,45,126,60,121,57,116,60);
        Text("红针指向下行路线",Face,15,Malachite,134,53.2);
        Line(Nut,.65,.39,20,37,267,37);Pop(t);
        t=Push(307,113);
        Text("到岸",Face,15.4,Paper,20,12,.5);Pop(t);
    }
}