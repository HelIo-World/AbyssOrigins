using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// Cream paper travel atlas for GalleryWalk. All illustrations and lettering
// are press plates so builds need neither a platform font nor an OS locale.
// Press source: Art/Goblet/Press. Sections match the order in Descent.Book.
public sealed partial class FieldBook : IDisposable {
    internal const int Leaf=476,Log=560,Height=640,Short=472,Rows=9;
    const int Back=27,Quit=28,Go=29,Fold=30,Tab=31,Here=34;
    internal static readonly Vector2[] Marks={
        new(228,86),new(255,112),new(299,127),new(342,137),new(385,167),
        new(315,176),new(255,164),new(193,180),new(130,168),
        new(158,213),new(211,230),new(267,244),new(326,264),
        new(345,300),new(302,322),new(263,339),new(208,351),new(148,354),
        new(194,389),new(251,403),new(305,424),new(345,455),new(303,483),
        new(254,498),new(209,516),new(242,548),new(299,558)
    };
    internal struct Frame {
        public float scale,x,y;
        
        public bool solo,shorter,map;
        public float List=>x+(solo?0:Leaf*scale);
        public int Top=>shorter?60:85;
        public int Line=>shorter?36:44;
        public int Tail=>shorter?Short:Height;
        public int Bottom=>shorter?388:486;
        public static Frame Fit(float w,float h,bool inspect){
            float room=Min(.957f*w,w-8),tall=Min(.95f*h,h-7);
            float s=Min(room/(Leaf+Log),tall/Height);
            bool single=s<.658f||w<h*1.35f;
            bool map=single&&inspect;
            bool small=single&&!map&&Min(room/Log,tall/Height)<.735f;
            int width=single?(map?Leaf:Log):Leaf+Log;
            int height=small?Short:Height;
            s=Min(room/(width+16),tall/(height+10));
            return new Frame{scale=s,x=Round(.5f*(w-width*s)),y=Round(.5f*(h-height*s)),
                solo=single,shorter=small,map=map};
        }
        public int Hit(Vector2 mouse,int current){
            float v=(mouse.y-y)/scale;
            if(v<0||v>=Tail)return -1;
            if(!solo||map){
                float u=(mouse.x-x)/scale;
                if(u>=0&&u<Leaf){
                    if(map&&v<85&&u>=366)return Fold;
                    if(v>581)return map?Go:Here;
                    float best=22*22;int nearest=-1;
                    for(int i=0;i<Marks.Length;i++){
                        float a=u-Marks[i].x,b=v-Marks[i].y;
                        float d=a*a+b*b;
                        if(d<best){nearest=i;best=d;}
                    }
                    return nearest;
                }
                if(map)return -1;
            }
            float px=(mouse.x-List)/scale;
            if(px<0||px>=Log)return -1;
            if(v<Top){
                if(v<(shorter?5:15)||v>(shorter?56:69))return -1;
                if(px>=478&&px<535)return Quit;
                if(px<25||px>467)return -1;
                return Tab+Min(2,(int)((px-25)/148));
            }
            if(v<Top+Line*Rows&&px>18&&px<Log-18)
                return current/Rows*Rows+(int)((v-Top)/Line);
            if(v>Tail-53&&v<Tail-12){
                if(px>=407)return Back;
                if(solo&&px<138)return Fold;
                return -1;
            }
            if(v>Bottom&&v<Tail-53&&px>=382&&px<536)return Go;
            return -1;
        }
    }

    Texture2D leaf,paper,marks;
    float atlasWidth,atlasHeight;
    readonly Rect[] plate=new Rect[160];
    bool visible,inspect,disposed,keyboard;
    float nextRepeat,hoverSince;
    int lastDirection,hover=-1,pending=-1,selected,here,depth,party;
    Vector2 mouse;
    public bool IsOpen=>visible;
    public int Pop(){int value=pending;pending=-1;return value;}
    public void Dispose(){
        disposed=true;
        leaf=paper=marks=null;
        visible=false;pending=-1;
    }
    void Read(){
        if(marks&&atlasHeight>0)return;
        leaf=Resources.Load<Texture2D>("FieldBook/Strata");
        paper=Resources.Load<Texture2D>("FieldBook/Ledger");
        marks=Resources.Load<Texture2D>("FieldBook/Ink");
        var file=Resources.Load<TextAsset>("FieldBook/Index");
        if(!leaf||!paper||!marks||!file)throw new InvalidDataException("Missing FieldBook plates");
        using var input=new BinaryReader(new MemoryStream(file.bytes));
        if(input.ReadInt32()!=0x314B4246||input.ReadInt32()!=Descent.Book.Length)
            throw new InvalidDataException("FieldBook / Descent index");
        for(int i=0;i<Descent.Book.Length;i++){
            if(input.ReadString()!=Descent.Book[i].label||input.ReadInt32()!=Descent.Book[i].depth)
                throw new InvalidDataException("Reprint FieldBook after renaming station "+i);
        }
        int count=input.ReadInt32();
        if(count>plate.Length)throw new InvalidDataException("FieldBook plate count");
        for(int i=0;i<count;i++)plate[i]=new Rect(input.ReadUInt16(),input.ReadUInt16(),input.ReadUInt16(),input.ReadUInt16());
        // These are authoring dimensions. Hardware texture limits must not
        // shift crop coordinates when Unity imports a smaller mip level.
        bool shaped=input.BaseStream.Position+4<=input.BaseStream.Length;
        atlasWidth=shaped?input.ReadUInt16():marks.width;
        atlasHeight=shaped?input.ReadUInt16():marks.height;
    }
    int DestinationDepth=>selected==RimRoute.Site?RoundToInt(9000-RimRoute.Seat(RimRoute.High).y):Descent.Book[selected].depth;
    void Begin(bool onLayer,float s,int hero,float currentDepth){
        here=onLayer?Descent.Closest(s):-1;
        depth=onLayer?RoundToInt(currentDepth):0;
        selected=here<0?0:here;
        party=Clamp(hero,0,2);
        visible=true;inspect=false;keyboard=true;
        mouse=Input.mousePosition;mouse.y=Screen.height-mouse.y;
        hover=pending=-1;lastDirection=0;
    }
    void Choose(int id){
        pending=id;visible=false;inspect=false;hover=-1;lastDirection=0;
    }
    void Flip(int index){
        selected=(index+Back)%Back;
        hover=-1;keyboard=true;
    }
    void Click(int hit){
        if(hit<0)return;
        if(hit<=Back){Choose(hit);return;}
        switch(hit){
            case Quit: Choose(-1);break;
            case Go: Choose(selected);break;
            case Fold: inspect=!inspect;hover=-1;break;
            case Here: if(here>=0)Flip(here);break;
            default: Flip((hit-Tab)*Rows+selected%Rows);break;
        }
    }

    // Update polls the mouse and keyboard only while focused. No cursor
    // changes. Paint remains read-only so layout and repaint cannot jump twice.
    public bool Controls(bool studio,bool onLayer,float station,int hero,float currentDepth){
        if(disposed)return false;
        if(studio){visible=false;pending=-1;return false;}
        if(!Application.isFocused||Application.isBatchMode)return visible;
        if(Input.GetKeyDown(KeyCode.V)){
            if(visible)Choose(-1);
            else Begin(onLayer,station,hero,currentDepth);
            return true;
        }
        if(!visible)return false;
        if(Screen.width<64||Screen.height<64)return true;
        if(Input.GetKeyDown(KeyCode.Escape)||Input.GetMouseButtonDown(1)){
            Choose(-1);return true;
        }
        if(Input.GetKeyDown(KeyCode.F)){Choose(Back);return true;}
        for(int j=0;j<Rows;j++){
            if(Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha1+j))||Input.GetKeyDown((KeyCode)((int)KeyCode.Keypad1+j))){
                Choose(selected/Rows*Rows+j);return true;
            }
        }
        var layout=Frame.Fit(Screen.width,Screen.height,inspect);
        if(!layout.solo)inspect=false;
        Vector2 pointer=Input.mousePosition;
        pointer.y=Screen.height-pointer.y;
        bool click=Input.GetMouseButtonDown(0);
        if((mouse-pointer).sqrMagnitude>1f||click){keyboard=false;mouse=pointer;}
        int hit=layout.Hit(pointer,selected);
        if(hit!=hover)hoverSince=Time.unscaledTime;
        hover=keyboard?-1:hit;
        if(click){Click(hit);return true;}
        // Traversing the list on the way to the red button should not drag
        // the selection behind the pointer. Direct clicks stay immediate.
        if(hover>=0&&hover<Back&&Time.unscaledTime-hoverSince>.14f)selected=hover;
        if(Input.GetKeyDown(KeyCode.Return)||Input.GetKeyDown(KeyCode.KeypadEnter)){
            Choose(selected);return true;
        }
        int step=Input.GetKey(KeyCode.DownArrow)?1:Input.GetKey(KeyCode.UpArrow)?-1:
                 Input.GetKey(KeyCode.RightArrow)?Rows:Input.GetKey(KeyCode.LeftArrow)?-Rows:0;
        float wheel=Input.mouseScrollDelta.y;
        if(Abs(wheel)>.001f)Flip(selected+(wheel<0?1:-1));
        else if(step!=0&&(step!=lastDirection||Time.unscaledTime>=nextRepeat)){
            Flip(selected+step);
            nextRepeat=Time.unscaledTime+(step!=lastDirection?.34f:.103f);
        }
        lastDirection=step;
        return true;
    }

    float left,top,k;
    static Rect Pixel(float x,float y,float w,float h){
        float l=Round(x),t=Round(y);
        return new Rect(l,t,Round(x+w)-l,Round(y+h)-t);
    }
    Rect At(float x,float y,float w,float h)=>Pixel(left+x*k,top+y*k,w*k,h*k);
    void Art(int id,float x,float y,float factor=1,float stretch=1){
        Rect r=plate[id];
        GUI.DrawTextureWithTexCoords(At(x,y,r.width*.5f*factor,r.height*.5f*factor*stretch),marks,
            new Rect(r.x/atlasWidth,1f-r.yMax/atlasHeight,r.width/atlasWidth,r.height/atlasHeight));
    }
    void Number(int metres,float x,float y,float factor=1){
        int n=metres,digits=0;
        Art(92,x,y,factor);
        do{
            int d=n%10;n/=10;
            x-=12*factor;
            Art(81+d,x,y,factor);
            if(n>0&&++digits==3){x-=6*factor;Art(91,x,y,factor);}
        }while(n>0);
    }
    void Sheet(Texture2D tex,int width,int height){
        GUI.DrawTexture(At(-12,-10,width+24,height+20),tex);
    }
    void DrawChart(in Frame q){
        left=q.x;
        Sheet(leaf,Leaf,Height);
        if(here>=0){
            var a=Marks[here];
            Art(115,a.x-14,a.y-14);
        }
        var d=Marks[selected];
        Art(here==selected?126:114,d.x-18,d.y-18);
        if(q.map){
            Art(hover==Fold?125:124,367,21);
            if(hover==Go)Art(139,23,585);
            Art(141,27,594);
            Art(54+selected,164,595,.88f);
            Number(DestinationDepth,415,597);
            return;
        }
        if(hover==Here&&here>=0)Art(139,23,585);
        Art(116,30,593);
        Art(93+party,68,598);
        Art(97,party==0?142:126,598);
        if(here<0)Art(96,party==0?163:146,596);
        else Art(54+here,party==0?163:146,595,.88f);
        if(here>=0)Number(depth,415,597);
    }
    void DrawLedger(in Frame q){
        left=q.List;
        Sheet(paper,Log,q.Tail);
        int tab=selected/Rows;
        float head=q.shorter?7:18;
        for(int i=0;i<3;i++)
            Art((tab==i?103:hover==Tab+i?130:100)+i,28+i*148,head);
        Art(hover==Quit?111:110,483,head);
        int row=selected%Rows;
        for(int i=0;i<Rows;i++){
            int id=tab*Rows+i;
            float middle=q.Top+(i+.5f)*q.Line;
            if(i>0)Art(140,38,middle-q.Line*.5f-1);
            if(row==i)Art(112,18,middle-.5f*q.Line,1f,q.Line/44f);
            else if(hover==id)Art(139,76,middle-.5f*q.Line,1f,q.Line/44f);
            Art(id,31,middle-17);
            if(here==id)Art(113,502,middle-12);
            else if(row==i)Art(133,502,middle-12);
        }
        Art(143,29,q.Bottom-1);
        Art(143,29,q.shorter?422:577);
        if(!q.shorter){
            Art(27+selected,40,535);
            int relative=here<0?DestinationDepth:DestinationDepth-depth;
            Art(here<0?134:relative==0?(here==selected?142:137):relative>0?135:136,40,500);
            if(relative!=0)Number(Abs(relative),207,500);
            Art(hover==Go?107:106,389,502);
        }else{
            Art(27+selected,40,393);
            Art(hover==Go?138:127,389,387);
        }
        if(q.solo){
            Art(hover==Fold?120:119,27,q.Tail-48);
            Art(118,144,q.Tail-44);
        }else Art(117,32,q.Tail-44);
        Art(hover==Back?109:108,405,q.Tail-50);
    }
    public void Paint(){
        if(!visible||disposed||Screen.width<64||Screen.height<64||Event.current.type!=EventType.Repaint)return;
        Read();
        var q=Frame.Fit(Screen.width,Screen.height,inspect);
        k=q.scale;top=q.y;
        var old=GUI.color;
        try{
            GUI.color=new Color(.048f,.088f,.084f,.67f);
            GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),Texture2D.whiteTexture);
            GUI.color=Color.white;
            if(!q.solo||q.map)DrawChart(q);
            if(!q.map)DrawLedger(q);
        }finally{GUI.color=old;}
    }
}

