using System;
using System.IO;
using System.Linq;
using UnityEngine;
using static UnityEngine.KeyCode;

// Pure control and layout checks using in-memory input snapshots.
// The selectors are never forwarded to a Windows device or to Unity.
public partial class Press {
    static int checks;
    static void Expect(bool result,string subject){
        if(!result)throw new InvalidDataException(subject);
        checks++;
    }
    static bool Feed(FieldBook book,int here,KeyCode key=KeyCode.None,Vector2? pixel=null,int button=-1,float wheel=0,bool studio=false){
        Time.unscaledTime+=.55f;
        Input.key=key;Input.click=button;Input.mouseScrollDelta=new Vector2(0,wheel);
        if(pixel.HasValue)Input.mousePosition=new Vector2(pixel.Value.x,Screen.height-pixel.Value.y);
        bool used=book.Controls(studio,here>=0,here>=0?Descent.Book[here].s:0,here<0?0:here%3);
        Input.key=KeyCode.None;Input.click=-1;Input.mouseScrollDelta=Vector2.zero;
        return used;
    }
    static void Result(FieldBook book,int value,string context){
        int actual=book.Pop();
        Expect(value==actual,"Expected "+value+" found "+actual+" "+context);
        Expect(!book.IsOpen&&book.Pop()==-1,"Closed and consumed once "+context);
    }
    static void SweepBook(int width,int height){
        Screen.width=width;Screen.height=height;
        string label=width+"x"+height;
        using var book=new FieldBook();
        var grid=FieldBook.Frame.Fit(width,height,false);
        var view=FieldBook.Frame.Fit(width,height,grid.solo);
        Expect(grid.x>=0&&grid.y>=0&&grid.List+(FieldBook.Log+12)*grid.scale<width+1&&
            grid.y+(grid.Tail+10)*grid.scale<height+1,"Safe borders "+label);
        Vector2 LeafAt(float x,float y)=>new(view.x+x*view.scale,view.y+y*view.scale);
        Vector2 RowAt(float x,float y)=>new(grid.List+x*grid.scale,grid.y+y*grid.scale);
        void Click(Vector2 mouse,int n)=>Expect(Feed(book,n,pixel:mouse,button:0),"Pointer gated");
        void Open(int n){
            Expect(Feed(book,n,V),"V");
            Expect(book.IsOpen&&book.Pop()==-1,"Consumed initial "+label);
        }
        for(int n=0;n<27;n++){
            int p=(n+9)%27;Open(p);
            int tab=n/9,row=n%9;
            Click(RowAt(96+148*tab,34),p);
            var cell=RowAt(75,grid.Top+(row+.5f)*grid.Line);
            Expect(grid.Hit(cell,n)==n,"Row "+n);
            Click(cell,p);
            Result(book,n,"List "+label);
            Open(p);if(grid.solo)Click(RowAt(76,grid.Tail-32),p);
            var mark=FieldBook.Marks[n];
            var dot=LeafAt(mark.x,mark.y);
            Expect(view.Hit(dot,n)==n,"Register "+n);
            Click(dot,p);Result(book,n,"Map "+label);
            Open(n);Feed(book,n,Return);Result(book,n,"Enter "+label);
            Open(n);Feed(book,n,DownArrow);Feed(book,n,Return);
            Result(book,(n+1)%27,"Down "+label);
            Open(n);Feed(book,n,wheel:1);Feed(book,n,KeypadEnter);
            Result(book,(n+26)%27,"Wheel "+label);
            Open(n);Feed(book,n,RightArrow);Feed(book,n,Return);
            Result(book,p,"Next page "+label);
            Open(n);Feed(book,n,LeftArrow);Feed(book,n,Return);
            Result(book,(n+18)%27,"Previous page "+label);
            Open(n);Feed(book,n,(KeyCode)((int)Alpha1+8-row));Result(book,tab*9+8-row,"Numbers");
            Open(n);
            Feed(book,n,pixel:cell);
            Feed(book,n,UpArrow);
            Feed(book,n,pixel:cell);
            Click(RowAt(455,grid.shorter?403:531),n);
            Result(book,(n+26)%27,"Keyboard before stationary pointer "+label);
            if(grid.solo){
                Open(n);Click(RowAt(67,grid.Tail-32),n);
                Click(LeafAt(376,37),n);
                Click(cell,n);Result(book,n,"Fold "+label);
            }
        }
        Open(1);
        var next=RowAt(232,grid.Top+4.5f*grid.Line);
        Feed(book,1,pixel:next);
        Feed(book,1,pixel:next);
        Feed(book,1,Return);
        Result(book,4,"Hover to preview");
        Open(1);
        Feed(book,1,pixel:RowAt(270,grid.Top+6.5f*grid.Line));
        Click(RowAt(455,grid.shorter?403:531),1);
        Result(book,1,"Cross without dragging");
        if(grid.solo){
            Open(9);Click(RowAt(67,grid.Tail-32),9);
            var d=FieldBook.Marks[16];
            var pos=LeafAt(d.x,d.y);
            Feed(book,9,pixel:pos);Feed(book,9,pixel:pos);
            Click(LeafAt(206,607),9);
            Result(book,16,"Compact map choice");
        }else{
            Open(7);
            Feed(book,7,DownArrow);
            Click(LeafAt(250,610),7);
            Feed(book,7,Return);
            Result(book,7,"Locate player");
        }
        Open(-1);Feed(book,-1,Return);Result(book,0,"From shore");
        Open(12);Click(RowAt(468,grid.Tail-32),12);Result(book,27,"Creek");
        Open(12);Feed(book,12,F);Result(book,27,"F");
        Open(5);Click(RowAt(505,30),5);Result(book,-1,"Close X");
        Open(0);Feed(book,0,V);Result(book,-1,"V close");
        Open(11);Feed(book,11,Escape);Result(book,-1,"Escape");
        Open(14);Feed(book,14,button:1);Result(book,-1,"Secondary");
        Open(18);
        Application.isFocused=false;
        Expect(Feed(book,18,Return)&&book.IsOpen,"Hold focus loss");
        Application.isFocused=true;Feed(book,18,V);Result(book,-1,"Lost focus");
        Expect(!Feed(book,0,V,studio:true)&&!book.IsOpen,"Skip studio");
        Application.isBatchMode=true;
        Expect(!Feed(book,0,V)&&!book.IsOpen,"Skip batch mode");
        Application.isBatchMode=false;
        book.Dispose();
        Expect(!Feed(book,0,V)&&!book.IsOpen,"Disposed");
        Console.WriteLine("pass "+label+" s="+grid.scale.ToString("F3")+" "+(grid.shorter?"small":grid.solo?"portrait":"spread"));
    }
    static void CheckPlates(){
        using var f=new BinaryReader(File.OpenRead("Assets/Resources/FieldBook/Index.bytes"));
        Expect(f.ReadInt32()==0x314B4246&&f.ReadInt32()==Descent.Book.Length,"Ledger count");
        foreach(var site in Descent.Book)Expect(f.ReadString()==site.label&&f.ReadInt32()==site.depth,"Book and atlas agree");
        int count=f.ReadInt32();
        var frames=new System.Drawing.Rectangle[count];
        for(int i=0;i<count;i++)frames[i]=new(f.ReadUInt16(),f.ReadUInt16(),f.ReadUInt16(),f.ReadUInt16());
        int w=f.ReadUInt16(),h=f.ReadUInt16();
        using var ink=new System.Drawing.Bitmap("Assets/Resources/FieldBook/Ink.png");
        Expect(w>0&&h>0&&w<=2048&&h<=2048&&ink.Width==w&&ink.Height==h,"2K ink plate");
        for(int i=0;i<frames.Length;i++){
            var rect=frames[i];if(rect.Width==0)continue;
            Expect(rect.Right<=w&&rect.Bottom<=h,"Margin "+i);
            if(i>=54&&i<81){
                Expect(frames[i-54].Contains(rect),"Heading alias");
                for(int y=rect.Y;y<rect.Bottom;y++)
                    Expect(ink.GetPixel(rect.Right-1,y).A<8&&ink.GetPixel(rect.X,y).A<8,"Location name crop "+i);
                continue;
            }
            bool any=false;
            for(int x=rect.X;x<rect.Right&&!any;x++)
                for(int y=rect.Y;y<rect.Bottom;y++)if(ink.GetPixel(x,y).A>10){any=true;break;}
            Expect(any,"Blank plate "+i);
            for(int j=0;j<i;j++)if(j<54||j>=81)
                Expect(!rect.IntersectsWith(frames[j]),"Crop intersection "+i+", "+j);
        }
    }
    static void BookTests(){
        CheckPlates();
        int[] widths ={416,512,640,720,800,932,1024,1152,1280,1280,1366,1600,1920,2560,3440,3840,432,960};
        int[] heights={268,344,360,400,450,511,576,684,720,800,768,900,1080,1080,1440,2160,814,1160};
        for(int i=0;i<widths.Length;i++)SweepBook(widths[i],heights[i]);
        using(var active=new FieldBook()){
            Screen.width=1920;Screen.height=1080;
            Feed(active,17,V);Feed(active,17,DownArrow);
            Screen.width=570;Screen.height=380;
            Feed(active,17,Return);Result(active,18,"Window changed");
        }
        string message="Verified "+checks+" checks across "+widths.Length+" layout sizes and 27 destinations.";
        Console.WriteLine(message);
        File.WriteAllText(Path.Combine(Output,"Controls.txt"),message+Environment.NewLine);
    }
}
