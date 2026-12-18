using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Drawing.Drawing2D;
using static System.Math;

public partial class Press {
    static readonly string[] Notes={
        "贴着断壁走，听得见下方的水声。",
        "越过岩口，脚下便是大片杯盏。",
        "扁蔓的凹处，挤着一簇簇卵。",
        "一层层蔓叶，在雾里向外舒展。",
        "别挨得太近。叶缘也长着刺。",
        "盛不下的水，沿着杯沿落成瀑布。",
        "岬角迎风，雾有时会漫上小径。",
        "循着热气找，岩缝里藏着一汪泉。",
        "顺木梯上去，便到苔球下的门。",
        "一层浪叠着一层浪，许久不散。",
        "从最浅的地方过，脚下全是水纹。",
        "在岸边停步，远远看那道瀑布。",
        "云团悬得很低，仿佛黏在杯壁上。",
        "岩壁里露出一圈圈锈色的纹路。",
        "洞口的结晶，指向更深的暗处。",
        "抬头看，冰脊一圈圈绕向高处。",
        "越过崖门，风里已有零星花瓣。",
        "白花铺到崖边，一直铺进雾里。",
        "从桥中央，能望见岩缝里的一线光。",
        "树根垂得很长，快碰到脚下了。",
        "斜生的石柱交叠在一起，像一片林。",
        "青色岩片彼此错开，露出细窄的路。",
        "岩壁一褶一褶，像巨大的帘幕。",
        "岩床上腾起几缕白汽，转眼又散。",
        "沿着脊线，岩面一点点覆上霜色。",
        "再往前几步，视野就要开阔起来。",
        "第五层。海面一直没入远处的雾色。"
    };
    const int Atlas=1024;
    sealed class Cut {
        public int id,w,h;
        public Action art;
        public Cut(int id,int w,int h,Action art){this.id=id;this.w=w;this.h=h;this.art=art;}
    }
    sealed class Shelf{public int x=2,y,h;}
    readonly List<Cut> blocks=new();
    void Mount(int id,int w,int h,Action art)=>blocks.Add(new Cut(id,w,h,art));
    void Word(int id,int w,int h,string s,string f,double size,int color=Ink,bool center=false){
        Mount(id,w,h,()=>Text(s,f,size,color,center?w*.5:1,h*.5,center?.5:0));
    }
    static string Digits(int x)=>x.ToString("N0",CultureInfo.InvariantCulture);
    void Row(int id){
        var site=Descent.Book[id];
        Text((id+1).ToString("00"),Roman,15.7,Nut,21,17,.5,.94);
        Stamp(id,59,17,.978);
        Text(site.label,Face,22.5,Ink,91,17.25);
        double end=91+site.label.Replace(" ","").Length*22.6+14+6*site.label.Count(c=>c==' ');
        for(double l=end;l<346;l+=6.5)Oval(Nut,.46,l,20.8,.68,.68);
        Text(Digits(site.depth),Roman,20,Ink,427,17,1);
        Text("m",Roman,15,Nut,433,18.8);
    }
    void Seal(double x,double y,bool cut){
        int primary=cut?Garnet:Malachite;
        Oval(Paper,1,x,y,10.2,10.2);
        Ring(primary,Ink,.91,x,y,8.35,8.35);
        Line(Paper,1.45,1,x,y-4.3,x,y+4.8);
        Fill(Paper,1,x,y-4.8,x+5,y-2.4,x,y+.1);
    }
    void Pins(){
        Mount(139,414,44,()=>Ribbon(Ochre,.15,6,6,402,31,.65));
        Mount(140,486,2,()=>Line(Edge,.6,.33,1,1,485,1));
        Mount(141,123,32,()=>{
            Ribbon(Rust,.96,4,3,115,26,.75);
            Text("前往此处",Face,17.5,Paper,53,15,.5);
            Line(Paper,1.5,.98,94,16,108,16);Line(Paper,1.5,.98,103,11,108,16,103,21);
        });
        Word(142,179,26,"最近的落点",Sans,17.2,Malachite);
        Mount(143,502,2,()=>Line(Nut,.82,.61,1,1,501,1));
        Mount(113,24,24,()=>Seal(12,12,false));
        Mount(115,28,28,()=>{Arc(Paper,2.7,1,14,14,11.1,11.1);Arc(Ink,1.8,1,14,14,11,11);Seal(14,14,false);});
        Mount(116,36,36,()=>Seal(18,18,false));
        Mount(133,24,24,()=>Line(Rust,2.1,.96,9,6,15,12,9,18));
        foreach(int pin in new[]{114,126})Mount(pin,36,36,()=>{
            Oval(Nut,.24,18.7,19.2,14.3,14.3);
            Ring(Paper,Rust,1.36,18,18,13.2,13.2);
            Ring(Garnet,Garnet,.61,18,18,11,11);
            for(int j=0;j<4;j++){
                var t=Push(18,18,j*90);Fill(Rust,1,-2,12,0,17,2,12);Pop(t);
            }
            if(pin==126)Seal(18,18,false);
            else Fill(Paper,1,18,11.6,23.4,18,18,24.4,12.6,18);
        });
    }
    void Controls(){
        string[] tabs={"上 段","中 段","下 段"};
        for(int state=0;state<3;state++)for(int i=0;i<3;i++){
            int j=i,b=state;
            Mount((b==0?100:b==1?103:130)+j,144,48,()=>{
                bool active=b==1;
                if(active){
                    Ribbon(Malachite,.98,4,4,136,38,.83);
                    Ribbon(0x58917b,.21,4,21,136,19,.98);
                    Line(Paper,.72,.58,9,8,133,8);
                }else if(b==2)Ribbon(0xceb777,.61,3,4,136,38);
                int dye=active?Paper:Ink;
                Text(tabs[j],Face,21,dye,13,23.4);
                Text((j*9+1).ToString("00")+"–"+((j+1)*9).ToString("00"),Roman,15.1,active?0xe9dbb2:Nut,125,23.4,1);
                if(active)Fill(Malachite,1,65,41,72,46,79,41);
            });
        }
        for(int i=0;i<2;i++){
            bool hot=i==1;
            Mount(110+i,48,48,()=>{
                if(hot)Oval(Garnet,.17,24,24,18.8,18.8);
                Arc(hot?Rust:Nut,1.24,.9,24,24,15.4,15.4);
                Line(hot?Rust:Nut,1.7,1,18,18,30,30);Line(hot?Rust:Nut,1.7,1,30,18,18,30);
            });
            foreach(int h in new[]{36,56}){
                Mount((h==36?(hot?138:127):(hot?107:106)),142,h,()=>{
                    bool low=h==36;double mid=h/2;
                    var tint=hot?Garnet:Rust;
                    Ribbon(Nut,.28,5,6,133,h-8,.7);
                    Ribbon(tint,1,4,3,132,h-7,.82);
                    if(!low)Line(Paper,.6,.68,11,7,129,7,129,h-9,11,h-9,11,7);
                    Text("前 往",Face,low?20:22.7,Paper,22,mid-.5);
                    Line(Paper,1.73,.98,114,mid-7,114,mid+2,94,mid+2);
                    Line(Paper,1.73,.98,100,mid-4,94,mid+2,100,mid+8); 
                });
            }
            Mount(108+i,126,33,()=>{
                if(hot)Ribbon(Ochre,.31,4,2,118,28);
                Line(hot?Rust:Nut,1,.93,7,6,28,6,28,27,7,27,7,6);
                Text("F",Roman,15.3,hot?Rust:Ink,17.5,16,.5);
                Text("返回溪岸",Sans,16.3,hot?Rust:Malachite,41,16);
            });
            Mount(119+i,108,32,()=>{
                Ribbon(hot?Rust:Malachite,.95,4,3,99,25,.53);
                Text("看剖面图",Sans,16.8,Paper,53,15,.5);
            });
            Mount(124+i,87,56,()=>{
                Oval(Paper,.97,44,27,42,25);Ribbon(hot?Rust:Malachite,1,3,9,79,36,.62);
                Text("选 址",Face,18.8,Paper,43,26,.5);
            });
        }
        Mount(112,524,44,()=>{
            Ribbon(0xc59137,.23,4,4,516,36,.93);
            Ribbon(0xeaa94b,.18,13,7,488,29,.8);
            Fill(Rust,1,3,22,9,16,15,22,9,28);
            Line(Nut,.75,.47,21,40,499,40);
        });
        Mount(117,365,29,()=>{
            Line(Nut,1.55,.97,9,5,9,23);Line(Nut,1.55,.97,4,10,9,5,14,10);Line(Nut,1.55,.97,4,18,9,23,14,18);
            Text("或滚轮选址",Sans,15.2,Ink,23,14);
            Line(Nut,1.55,.97,126,14,148,14);Line(Nut,1.55,.97,131,9,126,14,131,19);
            Line(Nut,1.55,.97,143,9,148,14,143,19);
            Text("翻页",Sans,15.2,Ink,158,14);
            Line(Nut,1,.91,214,4,235,4,235,25,214,25,214,4);
            Text("V",Roman,15,Nut,224.5,14,.5);Text("收起",Sans,15.2,Ink,245,14);
        });
        Word(118,250,29,"滚轮选址  ·  左右翻页  ·  V 收起",Sans,14.9);
        Word(134,128,26,"目的地深度",Sans,17.2,Malachite);
        Word(135,128,26,"向下行进",Sans,17.2,Malachite);
        Word(136,128,26,"向上返回",Sans,17.2,Malachite);
        Word(137,179,26,"位于同一深度",Sans,17.2,Malachite);
        Pins();
    }
    int PrintMarks(string sheet){
        for(int i=0;i<27;i++){
            int j=i;
            Mount(i,462,34,()=>Row(j));
            Word(27+i,Notes[i].Length*19+8,26,Notes[i],"KaiTi",18.8,0x62452f);

        }
        for(int i=0;i<=9;i++)Word(81+i,13,26,i.ToString(),Roman,19.7,Malachite,true);
        Word(91,7,26,",",Roman,18,Malachite,true);
        Word(92,22,26,"m",Roman,16.1,Nut,true);
        Word(93,74,25,"娜娜奇",Face,19.7,Malachite);
        Word(94,74,25,"雷古",Face,19.7,Malachite);
        Word(95,74,25,"莉可",Face,19.7,Malachite);
        Word(96,159,28,"溪岸",Face,19.9,Ink);
        Word(97,14,25,"·",Face,20,Nut);
        Controls();
        var used=new Rectangle[144];var shelves=new List<Shelf>();
        int bottom=2;
        foreach(var op in blocks.OrderByDescending(x=>x.h).ThenByDescending(x=>x.w)){
            var row=shelves.FirstOrDefault(s=>s.h>=op.h&&s.x+op.w+2<=Atlas);
            if(row==null){row=new Shelf{y=bottom,h=op.h};shelves.Add(row);bottom+=op.h+3;}
            if(bottom*2>=image.Height)throw new InvalidDataException("Ink page overfull");
            int x=row.x,y=row.y;row.x+=op.w+3;
            if(!used[op.id].IsEmpty)throw new InvalidDataException("Duplicate plate");
            used[op.id]=new Rectangle(x*2,y*2,op.w*2,op.h*2);
            var old=Push(x,y);g.SetClip(Bounds(0,0,op.w,op.h));op.art();Pop(old);
        }
        // Crop the legend straight from the corresponding index row so
        // its tiny location heading is a second use of the same ink.
        for(int j=0;j<27;j++){
            var row=used[j];
            int count=Descent.Book[j].label.Replace(" ","").Length;
            int spaces=Descent.Book[j].label.Count(c=>c==' ');
            used[54+j]=new Rectangle(row.X+178,row.Y,(count*23+6+spaces*6)*2,row.Height);
        }
        if(bottom>1024)throw new InvalidDataException("Ink page must fit a 2k atlas");
        g.Flush();
        using(var trim=image.Clone(new Rectangle(0,0,image.Width,bottom*2),System.Drawing.Imaging.PixelFormat.Format32bppArgb))
            trim.Save(Path.Combine(sheet,"Ink.png"),System.Drawing.Imaging.ImageFormat.Png);
        using var output=new BinaryWriter(File.Create(Path.Combine(sheet,"Index.bytes")));
        output.Write(0x314B4246);
        output.Write(Descent.Book.Length);
        foreach(var site in Descent.Book){output.Write(site.label);output.Write(site.depth);}
        output.Write(used.Length);
        foreach(var r in used){
            output.Write((ushort)r.X);output.Write((ushort)r.Y);
            output.Write((ushort)r.Width);output.Write((ushort)r.Height);
        }
        output.Write((ushort)image.Width);output.Write((ushort)(bottom*2));
        return bottom*2;
    }
    public static void Plates(string folder){
        Directory.CreateDirectory(folder);
        using(var p=new Press(FieldBook.Leaf+24,FieldBook.Height+20,982)){
            p.Push(12,10);
            p.PaperEdges(FieldBook.Leaf,true);
            p.MapArt();
            p.Grain(19,7.8);
            p.Save(Path.Combine(folder,"Strata.png"));
        }
        using(var p=new Press(FieldBook.Log+24,FieldBook.Height+20,976)){
            p.Push(12,10);
            p.PaperEdges(FieldBook.Log,false);
            p.Line(Nut,.8,.55,30,74,530,74);



            p.Grain(47,7.4);
            p.Save(Path.Combine(folder,"Ledger.png"));
        }
        using(var ink=new Press(Atlas,1470,49))Console.WriteLine("Ink atlas 2048 x "+ink.PrintMarks(folder));
    }
}
