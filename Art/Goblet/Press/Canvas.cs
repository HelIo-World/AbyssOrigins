using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.Linq;
using static System.Math;

// Vector plates are authored at book size. Every brush uses the same
// binder, warm iron lines and mineral tints. Rasterize at twice play size.
public partial class Press : IDisposable {
    public readonly Bitmap image;
    readonly Graphics g;
    readonly Random random;
    const int Ink=0x283e36,Nut=0x6a5037,Bark=0x896445,Edge=0xa18452,Malachite=0x23534a,
              Rust=0x9e4226,Garnet=0xb55331,Ochre=0xc7974f,Paper=0xfaf0d0,Robin=0x558f89;
    const string Face="STZhongsong",Brush="STKaiti",Sans="Noto Sans SC Medium",Roman="Georgia";
    readonly Dictionary<string,Font> fonts=new();
    public Press(int w,int h,int seed=317){
        image=new Bitmap(w*2,h*2,PixelFormat.Format32bppArgb);
        random=new Random(seed);
        g=Graphics.FromImage(image);
        g.ScaleTransform(2,2);
        g.CompositingQuality=CompositingQuality.HighQuality;
        g.SmoothingMode=SmoothingMode.AntiAlias;
        g.PixelOffsetMode=PixelOffsetMode.HighQuality;
        g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
    }
    public void Save(string path){g.Flush();image.Save(path,ImageFormat.Png);}
    public void Dispose(){foreach(var f in fonts.Values)f.Dispose();g.Dispose();image.Dispose();}
    float R(double x=1,double y=0)=>(float)(y+random.NextDouble()*(x-y));
    float J(double k)=>R(k,-k);
    static int Byte(double x)=>(int)Min(255,Max(0,x+.5));
    static Color Dye(int c,double opacity=1)=>Color.FromArgb(Byte(255*opacity),(c>>16)&255,(c>>8)&255,c&255);
    static int Tone(int a,int b,double k)=> (Byte((a>>16)*(1-k)+(b>>16)*k)<<16)
        +(Byte(((a>>8)&255)*(1-k)+((b>>8)&255)*k)<<8)+Byte((a&255)*(1-k)+(b&255)*k);
    static SolidBrush Paint(int c,double opacity=1)=>new(Dye(c,opacity));
    static Pen Quill(int c,double weight,double alpha=1)=>new Pen(Dye(c,alpha),(float)weight){
        StartCap=LineCap.Round,EndCap=LineCap.Round,LineJoin=LineJoin.Round};
    static PointF P(double x,double y)=>new((float)x,(float)y);
    static PointF[] Points(params double[] coords){
        var p=new PointF[coords.Length/2];
        for(int i=0;i<p.Length;i++)p[i]=P(coords[i*2],coords[i*2+1]);
        return p;
    }
    static RectangleF Bounds(double x,double y,double w,double h)=>new((float)x,(float)y,(float)w,(float)h);
    static GraphicsPath Region(PointF[] a){
        var p=new GraphicsPath();p.AddPolygon(a);p.CloseFigure();return p;
    }
    GraphicsState Push(double x=0,double y=0,double turn=0,double k=1,double ky=0){
        var saved=g.Save();
        g.TranslateTransform((float)x,(float)y);g.RotateTransform((float)turn);g.ScaleTransform((float)k,(float)(ky==0?k:ky));
        return saved;
    }
    void Pop(GraphicsState state)=>g.Restore(state);
    void Square(int dye,double a,double x,double y,double w,double h){
        using var p=Paint(dye,a);g.FillRectangle(p,Bounds(x,y,w,h));
    }
    void Oval(int dye,double a,double x,double y,double rx,double ry){
        using var p=Paint(dye,a);g.FillEllipse(p,Bounds(x-rx,y-ry,2*rx,2*ry));
    }
    void Arc(int c,double w,double a,double x,double y,double rx,double ry,double start=0,double run=360){
        using var p=Quill(c,w,a);g.DrawArc(p,Bounds(x-rx,y-ry,2*rx,2*ry),(float)start,(float)run);
    }
    void Ring(int c,int edge,double w,double x,double y,double rx,double ry,double a=1){
        Oval(c,a,x,y,rx,ry);Arc(edge,w,a,x,y,rx,ry);
    }
    void Fill(int c,double a,params double[] xy){
        using var p=Paint(c,a);g.FillPolygon(p,Points(xy));
    }
    void Fill(int c,double a,PointF[] xy){
        using var p=Paint(c,a);g.FillPolygon(p,xy);
    }
    void Line(int c,double w,double a,params double[] xy){
        using var p=Quill(c,w,a);g.DrawLines(p,Points(xy));
    }
    void Line(int c,double w,double a,PointF[] xy){
        using var p=Quill(c,w,a);g.DrawLines(p,xy);
    }
    void StrataLine(int c,double w,double a,double dash,double space,params double[] xy){
        using var p=Quill(c,w,a);p.DashStyle=DashStyle.Custom;p.DashPattern=new[]{(float)(dash/w),(float)(space/w)};
        g.DrawLines(p,Points(xy));
    }
    void Curl(int c,double w,double a,params double[] xy){
        using var p=Quill(c,w,a);g.DrawBeziers(p,Points(xy));
    }
    void Silhouette(int tint,int c,double w,double a,params double[] xy){
        using var path=new GraphicsPath();
        if(xy.Length%6==2)path.AddBeziers(Points(xy));else throw new ArgumentException("Curves require three points per arc");
        path.CloseFigure();using var p=Paint(tint,a);using var pen=Quill(c,w,a);g.FillPath(p,path);g.DrawPath(pen,path);
    }
    void Border(int tint,int c,double w,double a,params double[] xy){
        var points=Points(xy);Fill(tint,a,points);using var p=Quill(c,w,a);g.DrawPolygon(p,points);
    }
    void Ribbon(int dye,double a,double x,double y,double w,double h,double wear=1){
        var pts=new List<PointF>();
        for(int i=0;i<=w;i+=3)pts.Add(P(x+i+J(.34),y+J(wear*.7)+wear*(Sin(.045*i)+.36*Cos(.08*i))));
        for(int i=0;i<=h;i+=1)pts.Add(P(x+w+J(1.7*wear),y+i+J(.36)));
        for(int i=0;i<=w;i+=3)pts.Add(P(x+w-i+J(.26),y+h+J(wear*.75)+wear*(Sin(.042*i)+.25*Cos(.06*i))));
        for(int i=0;i<=h;i++)pts.Add(P(x+J(1.8*wear),y+h-i+J(.37)));
        Fill(dye,a,pts.ToArray());
        for(int i=0;i<14;i++){
            double edge=R()>.5?1:0;
            double d=y+edge*h+J(1.7*wear);
            double t=x+R(.9,.13)*w;
            Line(dye,R(.94,.22),a*R(.53,.13),t,d,t+R(.073)*w,d+J(1));
        }
    }
    Font Typeface(string family,float size,bool bold){
        string key=family+size+(bold?"b":"");
        if(!fonts.TryGetValue(key,out var f)){
            f=new Font(family,size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel);
            if(f.Name=="Microsoft Sans Serif"||f.Name=="Arial"||f.Name=="DejaVu Sans")
                throw new InvalidDataException("Missing local font "+family+" -> "+f.Name);
            fonts.Add(key,f);
        }
        return f;
    }
    void Text(string s,string face,double size,int c,double x,double y,double align=0,double a=1,bool bold=false){
        var font=Typeface(face,(float)size,bold);
        using var fmt=(StringFormat)StringFormat.GenericTypographic.Clone();
        fmt.Alignment=align==0?StringAlignment.Near:align==1?StringAlignment.Far:StringAlignment.Center;
        fmt.LineAlignment=StringAlignment.Center;
        fmt.FormatFlags=StringFormatFlags.NoWrap|StringFormatFlags.NoClip;
        using var b=Paint(c,a);
        g.DrawString(s,font,b,P(x,y),fmt);
    }
    void Wash(int color,double alpha,double x,double y,double rx,double ry,int edges=19){
        for(int k=0;k<6;k++){
            var pts=new PointF[edges];
            for(int j=0;j<edges;j++){
                double angle=2*PI*j/edges,s=(1-.122*k)*(1+J(.19));
                pts[j]=P(x+rx*Cos(angle)*s,y+ry*Sin(angle)*s);
            }
            Fill(color,alpha*.22,pts);
        }
    }
    void Fleck(double x,double y,double w,double h,int n){
        for(int i=0;i<n;i++){
            var r=R();
            int c=r<.16?Paper:r<.4?Bark:Edge;
            Oval(c,R(.16,.023),x+R(w),y+R(h),R(.64,.09),R(.51,.11));
        }
    }
    void Grain(int seed,double amount){
        g.Flush();
        var box=image.LockBits(new Rectangle(0,0,image.Width,image.Height),ImageLockMode.ReadWrite,PixelFormat.Format32bppArgb);
        var buf=new byte[box.Stride*image.Height];
        Marshal.Copy(box.Scan0,buf,0,buf.Length);
        var rng=new Random(seed);
        for(int i=0;i<buf.Length;i+=4){
            if(buf[i+3]==0)continue;
            double offset=(rng.NextDouble()+rng.NextDouble()-1)*amount;
            for(int k=0;k<3;k++)buf[i+k]=(byte)Byte(buf[i+k]+offset);
        }
        Marshal.Copy(buf,0,box.Scan0,buf.Length);
        image.UnlockBits(box);
    }
    void PaperEdges(int width,bool front){
        const int height=640;
        for(int j=0;j<7;j++)Square(0x0a201c,.108,3-j,6-j,width+2*j-5,height+2*j-4);
        using var cover=Paint(0x493529);
        g.FillRectangle(cover,new RectangleF(-5,-2,width+9,height+9));
        for(int j=4;j>0;j--)Square(j%2==0?0xac8a58:0xe1cb99,1,front?-j*.7:-1,j*.9,width+j,height);
        var points=new List<PointF>();
        for(int i=0;i<width;i+=4)points.Add(P(i,1+J(.48)+.64*Sin(i*.031)));
        for(int i=0;i<height;i+=5)points.Add(P(width-.53+J(.37),i));
        for(int i=width;i>0;i-=4)points.Add(P(i,height-.9+J(.46)+.61*Cos(i*.04)));
        for(int i=height;i>0;i-=4)points.Add(P(.32+J(.31),i));
        using var paper=Region(points.ToArray());
        using var shade=new LinearGradientBrush(Bounds(0,0,width,height),Dye(0xf8e9bd),Dye(0xe0c798),3f);
        shade.InterpolationColors=new ColorBlend{
            Positions=new float[]{0,.047f,.24f,.7f,.927f,1},
            Colors=(front?new[]{0xe9d19f,0xf5e5bc,0xfaedcd,0xf9ebc8,0xe6cd9f,0xb69567}
                        :new[]{0xba9764,0xebd5a8,0xf8eac7,0xf9eecf,0xf5e8c2,0xebd59f}).Select(a=>Dye(a)).ToArray()
        };
        g.FillPath(shade,paper);var save=Push();g.SetClip(paper);
        for(int i=0;i<160;i++)Wash(R()<.5?Ink:Ochre,.025,R(width),R(height),R(82,12),R(68,9));
        for(int i=0;i<1840;i++){
            double x=R(width),y=R(height);
            Line(R()<.49?Paper:Edge,R(.62,.19),R(.13,.035),x,y,x+R(7),y+J(2));
        }
        Fleck(0,0,width,height,5100);Pop(save);
        // Saddle-stitch holes and muted flax thread at the binding.
        float end=front?width-9:8;
        for(int i=25;i<height-13;i+=19){
            double t=end+J(.8);
            Oval(Nut,.6,t,i,1.05,1.42);
            if(i%2==1&&i<612){
                Curl(Nut,1.47,.55,t,i,t+1.28,i+5,t+.6,i+17,t,i+19);
                Curl(0xecd59d,.77,.83,t,i,t+.7,i+5,t+.13,i+17,t,i+18);
            }
        }
        double x0=front?13:17,x1=front?width-17:width-13;
        Line(Edge,.7,.6,x0,12,x1,12,x1,height-13,x0,height-13,x0,12);
        for(int j=0;j<2;j++)for(int l=0;l<2;l++){
            var rot=Push(j==0?x0:x1,l==0?12:height-13,0,1-2*j,1-2*l);
            Line(Edge,.9,.83,0,17,17,0);
            Fill(Edge,.6,0,0,0,7,7,0);Oval(Nut,.55,7,7,1,1);
            Pop(rot);
        }
    }
}
