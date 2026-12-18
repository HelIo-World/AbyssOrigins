using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Collections.Generic;
using System.Linq;
using static System.Math;

public partial class Press {
    // A survey, not a metric altimeter. The long seven-thousand-one-hundred
    // contour is deliberately opened out. Landing heights come from Book.
    void MapArt(){
        Wash(Ochre,.19,235,327,193,265);
        VerticalWalls();
        Ceiling();
        GobletField();
        DeadCrystal();
        FlowerDoor();
        Forest();
        Drowned();
        Ruler();
        Hiking();
        Header();
    }
    void VerticalWalls(){
        // Shadowed void behind the paired flanks. Visible in a narrow
        // central ribbon between the specimens and grooved mineral shelves.
        var center=Points(120,95,192,84,220,98,257,89,305,86,352,103,
            406,155,406,216,394,253,400,292,415,323,401,371,403,405,421,459,
            414,499,422,526,376,560,335,571,268,579,183,573,123,560,101,545,
            83,512,89,465,82,425,102,380,94,345,105,312,93,284,108,229,87,164);
        using var baseRock=Region(center);
        using var ink=new LinearGradientBrush(Bounds(79,82,360,504),Dye(Sand),Dye(Sea),90);
        ink.InterpolationColors=new ColorBlend{
            Positions=new float[]{0,.09f,.27f,.45f,.55f,.73f,.91f,1},
            Colors=new[]{0xe7d8ab,0xb5d8cb,0x93bab0,0xe6ddbd,0xd4d9ba,0x978f91,0xa6bdc1,0x4e7288}.Select(q=>Dye(q,.82)).ToArray()
        };
        g.FillPath(ink,baseRock);
        var st=Push();g.SetClip(baseRock);
        for(int i=0;i<104;i++){
            double x=R(403,89),y=R(554,85);
            Line(R()<.5?Flour:Sea,R(1.1,.29),R(.47,.06),x,y,x+J(4),y+R(124,20));
        }
        for(int i=0;i<15;i++)Wash(i%2==0?Flour:0x8fb7b0,.28,R(291,189),R(530,130),R(62,27),R(88,24));
        for(int s=0;s<2;s++){
            var slot=Push(s==0?83:421,0,0,s==0?1:-1,1);
            int[] color={0xba9f74,0x9eb38a,0x7ea4a0,0x829888,0x9ca095,0x9b8d84,0x8b8488,0x777b84,0x727e83,0x8f9ca5};
            for(int n=0;n<10;n++){
                int c=color[n];double y=84+n*48;
                double edge=67+J(19),t=y+J(9);
                Border(c,Flint,.54,.82,-10,t-18,edge-24,t-1,edge,t+14,edge+3,t+26,edge-20,t+62,-9,t+63);
                for(int j=0;j<13;j++){
                    double xx=R(edge-12,2), yy=y+R(41,-3);
                    var d=Push(xx,yy,J(24));
                    Line(Nut,.36,.53,0,0,1,12,0,R(27,13));Traces(Flint,1,1,R(18,6),6+J(15),3,.54);
                    Pop(d);
                }
                Fill(Flour,.13,2,t,edge-11,t+8,edge,t+26,9,t+27);
            }
            for(int i=0;i<43;i++){
                double y=111+10.05*i;
                int c=color[Min(9,i/4)];double pct=y<270?.84:y<356?.77:.71;
                Block(R(67,9),y+J(7),R(116,41)*pct,R(50,16),y<287?R(24,3):R(-8,-32),Tone(c,Flour,R(.14)));
            }
            Pop(slot);
        }
        // Vertical needle shadows stutter into the white distance.
        for(int i=0;i<44;i++){
            double x=J(75)+250;
            double h=R(114,32);
            Fill(Sea,.24,x,235,x+R(3),287,x-J(2),302+h,x-1,268);
            Line(Flour,.46,.39,x+2,286,x+2,323+h);
        }
        Pop(st);
        using var pen=Quill(Bark,.88,.63);g.DrawPolygon(pen,center);
        for(int i=0;i<63;i++){
            double k=R(1,.21);
            double y=R(513,131),x=i%2==0?88:410;
            double p=(x<100?1:-1);
            double m=x+J(7);
            Line(Nut,.43,.6,m,y,m+6*p*k,y+k*2,m+11*p*k,y+k*7);
        }
    }
    void Ceiling(){
        // Ends of the exposed hanging shaft and rain-slick lower lip.
        for(int j=0;j<2;j++){
            var s=Push(j==0?118:358,j==0?89:94,0,j==0?1:-1,1);
            Border(0xb09664,Flint,.96,.94,0,12,20,2,38,1,49,-4,61,2,74,-2,85,0,80,18,73,16,75,32,65,42,32,31,15,33);
            Fill(Sand,.79,1,11,31,1,54,2,74,-2,70,8,49,11,23,7);
            Line(Flint,.72,.89,2,11,22,7,45,12,57,9,73,5,82,7);
            for(int i=0;i<11;i++){
                var u=Push(12+i*6,11+J(3),J(4),R(1,.45));
                Border(Tone(Wood,Pool,R(.39)),Flint,.87,.94,-6,1,1,-1,4,1,4,12,0,R(34,17),-3,14);
                Traces(Nut,-3,1,13,-6,3);
                Pop(u);
            }
            Herb(39,5,.84,-31); Herb(63,2,.58,39);
            Traces(Flint,38,14,26,-22,4);Pop(s);
        }
        Rill(222,98,5.1,59);
        Rill(264,95,3,42);
        for(int j=0;j<4;j++){
            double x=205+R(71),y=R(104,90);
            Curl(Nut,.97,.94,x-4,y,x-1,y+.5,x,y+2,x,y+3,x+1,y+1,x+3,y+1,x+5,y);
        }
    }
    void GobletField(){
        for(int j=0;j<14;j++)Chalice(167+j*12.5,125+J(14),R(33,18),R(100,72),J(3),Tone(Jade,Glass,R()));
        for(int j=0;j<12;j++)Chalice(162+j*15.7,175+J(25),R(38,23),R(137,96),J(2),Tone(Jade,Pool,R()));
        for(int j=0;j<6;j++)Chalice(199+j*21,211+J(25),R(42,26),R(132,115),J(3),Glass);
        for(int j=0;j<2;j++){
            var pos=Push(j==0?87:424,135,0,j==0?1:-1,1);
            for(int h=0;h<9;h++){
                int c=h>4?Wave:Jade;
                double x=31+R(34),y=R(18)+18*h;
                for(int m=0;m<3;m++)Block(x+R(23),y+4*m,75+J(9),21+J(7),31+J(18),Tone(c,Air,R(.38)),true);
                Herb(x,y-6,R(1,.52),33);
                Herb(x+37,y+4,R(.8,.41),85);
                Whirlpool(x+27,y-4,R(.54,.22));
                Traces(Rind,x-17,y-7,20,27,9);
            }
            Pop(pos);
        }
        // The hero cups visibly rise above smaller trumpet stems.
        Chalice(211,122,43,128,3,0x80aa8b,true);
        Chalice(275,137,52,151,-2,0x648c7a,true);
        Chalice(333,200,47,89,-3,0x799e86,true);
        Chalice(239,183,57,151,1,0x5a9186,true);
        Chalice(187,203,49,105,3,0x96b596,false);
        Chalice(286,218,45,80,-2,0x668e80);
        for(int i=0;i<6;i++)Chalice(175+27*i,R(318,266),R(42,29),R(121,53),J(6),Tone(Wave,Jade,R()));
        Block(129,157,65,19,-4,Basil);Herb(154,150,1.1,-4);
        MossHome(125,137,1.03);
        Plume(179,174,.71);
        Stamp(2,320,109,.83);
        Stamp(3,370,124,.92);
        Herb(398,149,.76,-18);Herb(400,151,1.1,24);
        Block(123,226,44,16,-11,0x809788);
        for(int i=0;i<3;i++){
            var z=Push(125+12*i,219+5*i,-24,1.1);
            Whirlpool(0,0,.71,Rind);Whirlpool(-4,2,.42,Sea);Pop(z);
        }
        Rill(287,243,4,49,0xbfc779);
        Plume(341,281,.85);Plume(325,283,.48);
        Stamp(13,375,289,1.29);
    }
    void DeadCrystal(){
        Wash(Sea,.73,319,340,75,55);
        for(int j=0;j<5;j++)Block(340+J(31),337+J(13),75,44,-24+J(16),Mica);
        Ring(0x665c65,Char,1.1,321,323,22,21);
        Arc(Flint,1.1,.77,320,326,24,22,170,242);
        Shards(356,332,37,112,1.16,11,Mica);
        Shards(298,328,34,91,.8,7,0xb9cee2);
        Shards(333,344,38,39,.78,7,Mica);
        for(int i=0;i<3;i++){
            double x=255+24*i,y=379+J(12);
            Needle(x,y,1.49,-6,Glass);
            for(int j=0;j<7;j++){
                var z=Push(x+3,y-8*j-9,-23);
                Arc(Flour,1.96,.8,0,0,10,4,7,182);
                Arc(Rind,.89,.86,.3,1,10,4,7,182);Pop(z);
            }
        }
        Wash(Flour,.39,239,307,18,35);
    }
    void FlowerDoor(){
        Fill(Flint,.74,114,336,199,336,221,377,151,398,100,384);
        for(int j=0;j<3;j++)Block(144+31*j,352+J(3),64,28,0,0xa4aa70);
        Stamp(16,210,331,1.3);
        for(int i=0;i<13;i++)Herb(R(210,97),R(357,325),R(.96,.41),J(42));
        for(int i=0;i<35;i++){
            var s=Push(172+J(65),339+J(17),J(80));
            Florets(0,0,R(.79,.27)); Pop(s);
        }
        Florets(132,334,1.04);
        Florets(167,348,.99);
        Line(Basil,.94,.92,115,360,145,359,181,355,215,356);
        for(int i=0;i<16;i++){
            double x=R(191,111),extent=R(41,12);
            Curl(Rind,R(1.1,.61),.87,x,361,x-J(14),369,x+J(11),377,x+J(9),370+extent);
        }
        Rill(214,358,3.3,57);
    }
    void Forest(){
        Wash(Flour,.41,250,413,38,84);
        for(int j=0;j<2;j++){
            var edge=Push(j==0?85:417,389,0,j==0?1:-1,1);
            for(int m=0;m<5;m++){
                double y=m*28+J(6);
                Block(38+J(5),y,61+J(12),42+J(13),-22+J(21),Tone(Rock,0x906f78,R()));
                Block(43+J(8),y+10,85+J(16),33+J(12),-31+J(17),Tone(Grey,Mica,R()));
                Traces(Flint,3,y,28,27,9);
                Traces(Char,11,y+6,35,28,13);
                Traces(Sea,60,y+18,18,16,8);
            }
            for(int i=0;i<4;i++){
                Whirlpool(54+i*12,90+J(32),R(.85,.49),Flint);
                Crossing(R(99,57),122+J(7),R(1.41,.81),R(25,-17),Tone(Grey,Sand,R()));
            }
            Crossing(47,122,1.35,38,Tone(Grey,Glass,.29));
            Crossing(53,114,j==0?1.51:1.32,j==0?37:28,Tone(Grey,Air,.41));
            Crossing(j==0?117:97,112,j==0?1.12:1.33,j==0?-26:-17,Tone(Grey,Rock,.36));
            Crossing(63,123,1.36,j==0?12:33,Tone(Mica,Air,.52));
            for(int m=0;m<3;m++){
                Traces(Flint,23+m*13,15+20*m,31,7,8,.67);
                Traces(Char,49+m*15,48+16*m,21,-29,6,.81);
            }
            Pop(edge);
        }
        // Crossing light-well above the pillars, then hanging remains.
        Border(0x9e9675,Char,.84,.88,161,383,198,377,269,370,317,370,314,378,276,378,200,386,168,389);
        Line(Flour,.73,.87,170,383,246,375,306,372);
        for(int i=0;i<25;i++){
            double x=R(313,197),y=379-(x-210)*.06;
            Curl(Flint,.69,.89,x,y,x+J(9),y+10,x+J(7),y+24,x+J(4),y+R(52,11));
            if(i%3==0)Herb(x,y-4,R(.39,.13));
        }
        Rill(241,382,2.1,89);
        for(int i=0;i<14;i++){
            double from=R(279,221),high=R(503,455);
            double sway=R(9,6)*(i%2==0?1:-1);
            int color=i%3==0?Mica:i%3==1?Grey:Air;
            Fill(color,.86,from-3,388,from+.5*sway-3,413,from+sway,high,from+.5*sway+4,413,from+3,389);
            Curl(Rind,R(.81,.56),.82,from-3,384,from+.5*sway-3,402,from+sway-1,high-22,from+sway,high);
        }
        for(int j=0;j<4;j++){
            var place=Push(224+15*j,434+J(9));
            for(int k=0;k<6;k++){
                Line(Flint,.72,.77,-7,k*4,0,k*4+6,7,k*4);
                Line(Flour,.82,.83,-6,k*4-.8,0,k*4+4,6,k*4-.8);
            }
            Pop(place);
        }
        for(int i=0;i<14;i++){
            double xx=R(32,4)*(i%2==0?-1:1)+247;
            Curl(Sea,.79,.82,xx,432,xx-8,453,xx+6,462,247+J(6),493);
        }
        for(int i=0;i<4;i++)Block(353+J(5),459+i*8,51,14,-18,Wave);
        Plume(228,508,.83);Plume(281,501,1.07);
        Plume(286,456,.91);Plume(213,453,.88);
        for(int j=0;j<2;j++){
            var edge=Push(j==0?105:389,452,j==0?-14:16,j==0?1:-1,1);
            for(int h=0;h<3;h++){
                var s=Push(16*h,h*8,0,.67);
                Border(0x77787b,Char,.96,.86,-3,23,-6,-18,-2,-35,4,-29,8,19);
                Line(Air,1.7,.88,-4,-18,-.1,-30,1,16);Traces(Flint,-1,-24,17,9,4);Pop(s);
            }
            Pop(edge);
        }
    }
    void Drowned(){
        for(int j=0;j<2;j++){
            var z=Push(j==0?96:414,488,0,j==0?1:-1,1);
            Shards(68,40,107,61,1.15,18,0xb6c5d1);
            for(int n=0;n<7;n++){
                var s=Push(11+n*17,31+J(5),J(17));
                Block(0,0,26,23,-16,0x9cb1ad);
                Pop(s);
            }
            Pop(z);
        }
        var seaEdge=Points(100,531,149,523,215,529,287,521,338,526,404,524,380,540,392,549,340,557,
            319,571,270,577,201,573,161,568,137,554,117,552);
        using var bed=Region(seaEdge);
        var state=Push();g.SetClip(bed);Fill(Sea,.83,seaEdge);
        for(int i=0;i<90;i++){
            double x=R(411,85),y=R(577,517);
            Line(R()<.55?Pool:Flour,R(1,.3),R(.81,.38),x,y,x+R(14,3),y+J(.59),x+R(38,16),y+J(1.3));
        }
        for(int n=0;n<4;n++){
            double y=515+14*n;
            double start=136+n*19,end=373-n*17;
            Fill(0x3c5361,.61,start,y,end,y,end-3,y+10,start+7,y+12);
            Line(Flour,1.32,.88,start,y,end,y);
            for(double x=start;x<end;x+=R(7,3)){
                double v=R(9,3);
                Line(Pool,R(1.7,.76),.96,x,y,x-.15,y+v);
                Line(Flour,.59,.85,x+1,y+1,x+1,y+v-1);
            }
        }
        Pop(state);
        Line(Nut,.91,.88,seaEdge);
        for(int i=0;i<9;i++){
            double x=R(370,142),y=525+J(2);
            Arc(Paper,1,.86,x,y,9,2.8,8,160);
        }
        Whirlwind(139,540);Whirlwind(378,540);
        void Whirlwind(double x,double y){Whirlpool(x,y,.88,Flint);Whirlpool(x+6,y,.57,Sea);}
    }
    void Ruler(){
        int[] rows={112,264,354,424,494,547};
        Line(Nut,.72,.63,85,95,85,553);
        for(int j=0;j<rows.Length;j++){
            double y=rows[j];
            if(j+1<rows.Length)for(int i=1;i<5;i++){
                double yy=y+i*(rows[j+1]-y)/5.0;
                Line(Bark,.58,.82,80,yy,85,yy);
            }
            Line(Nut,.97,.91,78,y,90,y);
            Fill(Nut,.82,82,y,85,y-3,88,y,85,y+3);
            StrataLine(Nut,.74,.61,2.2,2.8,89,y,114,y);
            Text(Digits(7000+j*1000),Roman,13.7,Nut,73,y,1);
        }
        Text("m",Roman,13.5,Nut,72,93,1);
        for(int i=0;i<3;i++){
            double y=i==0?88:i==1?303:560;
            double sz=i==1?1.36:.92;
            var z=Push(435,y,0,sz);Oval(Paper,.73,0,0,12,9);
            Text(i==0?"III":i==1?"IV":"V",Roman,14.1,Bark,0,0,.5);
            Line(Edge,.67,.85,-9,9,9,9);
            Pop(z);
        }
    }
    void Header(){
        Ribbon(Rust,.93,33,24,42,43,.6);
        Line(Paper,.69,.89,36,28,72,28,72,64,36,64,36,28);
        Text("深界",Face,15.8,Paper,54,37.5,.5);
        Text("四层",Face,15.8,Paper,54,54,.5);
        Text("巨人之杯","STXingkai",46,Ink,86,45);
        SealVine(272,46,-4,1.19);
        Compass(404,52);
        // Marginal specimen sketches flank the measuring scale.
        SealVine(48,144,72,.87);
        var branch=Push(50,481,163,.5);
        Curl(Rind,1.26,.81,0,0,-13,27,25,40,-6,72);
        Herb(7,49,.94,25);Herb(5,38,.83,-49);Florets(2,74,1.27);
        Herb(3,18,.81,-13);Florets(-6,54,.74);Pop(branch);
        Line(Nut,.83,.66,27,581.5,444,581.5);
        Fill(Bark,.98,27,581.5,33,578,39,581.5,33,585);
        Fill(Bark,.98,433,581.5,439,578,445,581.5,439,585);
    }
    void Hiking(){
        var dots=FieldBook.Marks.Select(a=>P(a.x,a.y)).ToArray();
        using var white=Quill(Flour,5.3,.79);
        g.DrawCurve(white,dots,.45f);
        using var guide=Quill(Rust,1.96,.96);
        guide.DashStyle=DashStyle.Custom;guide.DashPattern=new[]{2.34f,1.94f};
        g.DrawCurve(guide,dots,.45f);
        for(int j=0;j<dots.Length;j++){
            var p=dots[j];
            Oval(Flint,.44,p.X+.7,p.Y+1.1,9.8,9.8);
            Ring(Flour,Nut,1.09,p.X,p.Y,9,9);
            Text((j+1).ToString(),Roman,11.85,Ink,p.X,p.Y,.5);
        }
    }
}
