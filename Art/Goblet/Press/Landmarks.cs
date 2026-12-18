using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Linq;
using static System.Math;

public partial class Press {
    const int Flint=0x695848,Rind=0x4b6660,Sand=0xdac08c,Grey=0x8d9891,Basil=0x698158,
        Glass=0x85bdb0,Sea=0x476479,Flour=0xfff6dc,Air=0xd5dec1,Char=0x463e36;
    void Traces(int c,double x,double y,double length,double angle,int n,double strength=.62){
        var state=Push(x,y,angle);
        for(int j=0;j<n;j++){
            double q=j*1.4+J(.5),t=J(1.3),k=length*R(1.28,.47);
            Line(c,R(.62,.26),strength*R(1,.38),q,t,q+.3,t+.61*k,q+J(1),t+k);
        }
        Pop(state);
    }
    // Three overlapping lobes, an offset midrib and dry-brush tips.
    void Herb(double x,double y,double scale,double turn=0,int tint=Basil){
        var old=Push(x,y,turn,scale);
        for(int i=0;i<5;i++){
            var z=Push(0,0,(i-2)*23+J(6),R(1,.62));
            int color=Tone(tint,Flour,R(.39));
            Silhouette(color,Flint,.71,.96,0,0,-4.2,-3,-3.6,-11.5,3,-18,1,-11,4,-4.8,0,0);
            Curl(Char,.48,.75,0,-1,-2,-5,0,-11,2,-15);Pop(z);
        }
        Pop(old);
    }
    void Whirlpool(double x,double y,double k,int c=Rind){
        var state=Push(x,y,0,k);
        Curl(c,.77,.92,0,0,-19,-6,-7,-35,10,-26,19,-20,12,-7,6,-11,3,-13,6,-19,9,-17);
        Curl(c,.62,.73,-3,0,-17,-9,-12,-25,-1,-28);Pop(state);
    }
    void Plume(double x,double y,double k,int c=Grey){
        var z=Push(x,y,0,k);
        Wash(Flour,.44,0,-24,14,35);
        Curl(c,.88,.94,-4,3,-9,-2,2,-7,-4,-12,-13,-12,-16,-20,-9,-21,
            -7,-31,4,-24,3,-21,6,-20,9,-23,9,-27);
        Curl(c,.78,.9,4,0,9,-8,1,-16,6,-18,12,-16,16,-21,16,-27,9,-36,6,-27,12,-26);
        Curl(c,.74,.9,-1,-12,1,-20,-9,-17,-6,-21);Pop(z);
    }
    void Rill(double x,double y,double r,double h,int tint=Glass){
        Fill(tint,.7,x-r,y,x+r,y,x+r*.8,y+h*.5,x+r*1.45,y+h,x-r*1.7,y+h,x-r*.87,y+h*.6);
        for(int i=-4;i<=4;i++){
            double a=x+i*.225*r;
            Curl(i%2==0?Flour:Sea,R(.8,.28),R(.82,.3),a,y+J(4),a+J(2),y+h*.35,a+J(1.6),y+h*.78,a+J(r*.35),y+h*R(1,.85));
        }
        Wash(Flour,.55,x,y+h,r*3,7);
        Arc(Sea,.74,.85,x,y+h,r*2.7,3,15,155);
        Arc(Flour,.88,.85,x,y+h+2,r*1.7,1.5,184,140);
    }
    // At this scale the shape is carried by the hollow lip, root veins,
    // scalloped underside and the narrow contrail of overflowing water.
    void Chalice(double x,double y,double width,double h,double angle,int c=Jade,bool fall=false){
        var t=Push(x,y,angle);double a=width*.5;
        double radius=a*.177;
        double stem=a*.115;
        if(fall)Rill(.87*a,1,1.66,h*1.13,Pool);
        Silhouette(c,Rind,.79,.96,-a,0,-a*.77,a*.59,-stem,a*.38,-stem,.386*h,
            -stem,h*.69,-a*.23,h*.94,-a*.45,h, -a*.23,h*.94,a*.29,h*.99,a*.46,h,
            a*.24,h*.87,stem*.56,.65*h,stem,.32*h,stem*1.1,.42*a,.83*a,.53*a,a,0);
        for(int i=-5;i<=5;i++){
            double q=i*.188;
            double d=a*q;
            double m=h*R(.98,.77);
            Curl(i%3==0?Flour:Rind,R(.82,.28),R(.93,.51),d,2+J(1),d,.34*a,stem*q,.14*h,stem*.67*q,.38*h,
                  stem*q,.58*h,stem*q,m*.9,stem*q*2,m);
        }
        Ring(Air,Rind,.8,0,0,a,radius);
        Ring(Tone(c,Sea,.34),Rind,.56,0,0,a*.854,radius*.73);
        Arc(Flour,.62,.92,0,-.4,.7*a,radius*.46,180,137);
        Arc(Flour,.92,.96,-.13*a,.76,.49*a,radius*.36,0,166);
        if(a>15){
            for(int i=0;i<6;i++){
                double z=a*R(.92,.66)*(i%2==1?-1:1);
                Line(Rind,.43,.8,z,radius*.3,z+.4,radius+R(a*.24,.1));
            }
        }
        Pop(t);
    }
    void Needle(double x,double y,double k,double angle,int c=Glass){
        var s=Push(x,y,angle,k);
        Border(c,Flint,.92,.96,-3,0,-6,-32,-1,-43,4,-34,4,3);
        Fill(Flour,.75,-5.2,-32,-1,-41,.5,-31,-1,0,-2,0);
        Fill(Sea,.34,1,-30,3.5,-33,3.5,-2,0,0);
        Line(Flint,.62,.91,-6,-32,.4,-29,4,-34);
        Line(Flint,.55,.86,.4,-29,-.7,-3);
        Traces(Rind,-3.8,-7,4.5,41,4);Pop(s);
    }
    void Shards(double x,double y,double width,double range,double k,int n,int tint=Glass){
        for(int j=0;j<n;j++){
            double m=(j+.5)/n-.5;
            Needle(x+m*width,y+J(4),R(1,.3)*k,range*m+J(13),Tone(tint,Mica,R(.21)));
        }
    }
    void Crossing(double x,double y,double k,double tilt,int stone=Grey){
        var z=Push(x,y,tilt,k);
        Border(stone,Flint,.87,.98,-6,0,-5,-34,-8,-50,-5,-84,1,-90,8,-84,6,-64,11,-35,6,1);
        Fill(Flour,.42,-5,0,-4,-33,-7,-51,-5,-83,0,-87,-2,-48,1,-33,-1,0);
        Line(Flint,.71,.86,-5,-84,1,-80,8,-84);
        Line(Flint,.88,.91,0,-5,2,-36,-2,-54,1,-80);
        Line(Flint,.42,.89,-4,-5,-2,-29,-5,-50,-4,-64);
        Line(Flint,.6,.77,4,-14,6,-33,3,-48);
        Traces(Flint,0,-68,8,39,4);Traces(Flint,-1,-26,10,28,6);Traces(Flint,-4,-8,7,-8,5);
        Pop(z);
    }
    void Block(double x,double y,double w,double h,double pitch,int c=Rock,bool dark=false){
        var z=Push(x,y,pitch,w/38,h/29);
        Border(c,dark?Char:Flint,.74,.92,-21,1,-16,-9,-1,-13,21,-11,19,1,12,5,2,18,-9,8);
        Fill(Flour,.36,-19,1,-14,-9,2,-10,16,-11,11,-5);
        Fill(Flint,.31,-20,.8,10,-4,18,-10,18,0,12,4,0,17,-9,7);
        Line(Flint,.61,.84,-20,0,11,-5,20,-11);Line(Nut,.49,.72,11,-5,8,3,1,17);
        Traces(Nut,-10,-.6,6,-35,9,.56);
        Pop(z);
    }
    void MossHome(double x,double y,double k){
        var z=Push(x,y,-5,k);
        Wash(Basil,.45,0,0,36,24);
        for(int i=0;i<7;i++)Herb(R(38,-29),8+J(1),R(.75,.34),J(47));
        // A wind-brushed sphagnum ball resting above a suspended timber annex.
        for(int i=0;i<4;i++)Line(Char,1.1,.96,11+i*4,2,11+i*4,16);
        Line(Flint,1.2,.88,8,6,27,17,8,16,27,5);
        Border(Paper,Flint,.8,.98,8,-9,19,-11,31,-13,28,-7,31,-1,26,-1,21,8,17,1,9,2);
        Line(Nut,.6,.83,24,-6,31,-13);Line(Nut,.6,.83,24,-6,30,-2);
        Line(Nut,.6,.83,24,-6,21,7);
        Ring(0x789456,Char,1.06,-1,-5,18,18);
        Fill(0x5a7948,.81,-19,-7,-14,-4,-9,3,4,7,13,5,6,10,-4,12,-12,8,-17,3);
        for(int i=0;i<8;i++){
            var t=Push(-1,-5,i*43);
            Traces(Rind,-3,-17,5,2,4,.64);
            Pop(t);
        }
        Border(0x789456,Flint,.71,.88,-15,-15,-8,-20,-3,-22,10,-26,5,-21,12,-22,7,-18,14,-18,12,-14,5,-15);
        Traces(0xcbd374,-9,-16,7,38,8);
        Arc(0xd0d692,.83,.96,2,-11,12,5,191,116);
        Ring(Nut,0x4f4034,.91,-11,-9.5,3.8,3.7);
        Ring(0x263d2f,Nut,.69,-11,-9.5,2.6,2.5);
        Arc(Paper,.7,.91,-11,-9,3.1,2.3,215,115);
        Ring(Nut,Char,.87,1,5,5,7.2);
        Border(0x3a5143,Char,.98,1,-3,11,-3,3,1,1,5,3,5,11);
        Fill(0xffcf70,1,1,4,3,8,3,10,0,10);
        Line(Flint,1.31,.92,-4,10,-8,21);Line(Flint,1.16,.95,5,10,1,21);
        for(int j=0;j<5;j++)Line(Char,.9,.94,-5-.8*j,10+2.5*j,6-.8*j,10+2.5*j);
        Pop(z);
    }
    void Florets(double x,double y,double r){
        var z=Push(x,y,12,r);
        for(int i=0;i<6;i++){
            var b=Push(0,0,i*60+2);
            Silhouette(Flour,Nut,.62,.97,0,0,-3,-3.3,-4,-7,0,-9,3,-6.5,3,-2,0,0); Pop(b);
        }
        Ring(Ochre,Nut,.7,0,0,2.45,2.45);Pop(z);
    }
    void SealVine(double x,double y,double turn,double k){
        var s=Push(x,y,turn,k);
        Curl(Rind,1.1,.98,0,0,28,9,33,-11,51,-4,64,2,68,21,75,13);
        Curl(Rind,.7,.94,12,2,32,0,31,-19,50,-12,56,-10,53,-4,48,-9);
        for(int j=0;j<4;j++){
            var z=Push(10+j*7,1.5-j*.93,82+j*7,.75,.7);
            Silhouette(Tone(Rind,Basil,R()),Flint,.76,.96,0,0,-2,5,-12,8,-12,16,-7,8,-2,11,0,0);Pop(z);
        }
        Herb(48,-4,.63,55);Herb(60,1,.47,-38);Florets(45,-4,1.36);Florets(62,6,.88);
        Pop(s);
    }
    void Compass(double x,double y){
        var z=Push(x,y,-14);
        Arc(Nut,.65,.9,0,0,20,20);Arc(Nut,.95,.93,0,0,18,18);
        Arc(Nut,.52,.78,0,0,11,11);
        for(int i=0;i<36;i++){
            var t=Push(0,0,i*10);Line(Flint,i%3==0?.91:.58,.9,-.1,-19,0,i%3==0?-14.7:-16.5);Pop(t);
        }
        for(int j=0;j<8;j++){
            var t=Push(0,0,j*45);
            double r=j==0?27:j%2==0?23:16;
            Border(j==0?Garnet:j%2==0?Malachite:Ochre,Nut,.82,1,-3.8,0,0,-r,3.8,0);
            Fill(Flour,.77,0,-r+3,.28,0,3,0);Pop(t);
        }
        Ring(Ochre,Nut,.79,0,0,3,3);Pop(z);
    }
}
