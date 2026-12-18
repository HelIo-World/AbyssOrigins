using UnityEngine;
using static UnityEngine.Mathf;

// s runs downhill in 1/1024 turns. A second coordinate u is in metres,
// positive towards the outer wall. Every relief, sole, plant and horizon
// samples this same field. Height above the flower garden is world Y.
public static class Descent {
    public const int Length=18432, Step=32, Cells=Length/Step;
    public const float Winding=PI/512, Belt=1/Winding;
    public const int Hut=1664,Bath=1504,Ford=3328,Cave=5920,Blue=6832,Field=7680,Bones=11072;
    public const int Eggs=570,Plates=774,Spikes=976,Waves=2576,Acid=4032,Cloud=4696,Ore=5296,Glass=9184,Jets=15296;
    public const int Home=8,Meadow=17,End=26;
    public struct Site {
        public readonly int s,depth,pad;
        public readonly string label,english;
        public readonly float dir;
        public Site(int at,int m,int flat,string display,string name,float yaw=-15){
            s=at;depth=m;pad=flat;label=display;english=name;dir=yaw;
        }
    }
    public static readonly Site[] Book={
        new(0,6920,9,"大断层 · 末端","The Great Fault",0),
        new(376,7000,14,"四层界口","Threshold",-87),
        new(Eggs,7040,13,"扁蔓鱿产卵地","Nursery",-93),
        new(Plates,7080,17,"扁蔓群落","Flat-creeper Cluster",-80),
        new(Spikes,7100,13,"棘刺带","Spike Stretch",-62),
        new(1168,7100,18,"巨人之杯","Goblets of Giants",-55),
        new(1336,7100,12,"雾岬","Rain Cape",-35),
        new(Bath,7100,28,"老兽秘汤","Old Beasts' Spring",90),
        new(Hut,7100,62,"娜娜奇的隐居处","The Hideout",85),
        new(Waves,7370,25,"万年浪峰","Eternal Wave Crests",64),
        new(Ford,7595,19,"涉水杯","The Shallows",-63),
        new(Acid,7800,24,"酸瀑","Acid Fall",74),
        new(Cloud,8010,23,"黏云","Sticky Clouds",-64),
        new(Ore,8220,21,"钢化石群","Steel Fossils",52),
        new(Cave,8430,39,"死晶洞","Dead Crystal Cave",-12),
        new(Blue,8740,19,"螺旋冰柱","Spiral Ice Pillars",-62),
        new(7280,8900,22,"花海崖门","Arc of Petals",-94),
        new(Field,9000,65,"不屈花园","Garden of Fortitude",-49),
        new(Glass,9430,25,"光井岩桥","The Lightwell",-44),
        new(10048,9670,17,"垂根径","The Hanging Grove",-8),
        new(Bones,9950,43,"歪石柱之森","Crooked Stone Forest",-16),
        new(12560,10365,23,"青片岩峡","Slate Gorge",14),
        new(13824,10740,18,"岩帘栈道","The Fluted Shelf",-52),
        new(Jets,11160,22,"喷气岩床","Gas Plumes",69),
        new(16896,11620,22,"霜脊","Frost Rib",-51),
        new(18248,12000,21,"五层界口","The Lip of the Sea",-72),
        new(Length,12020,22,"亡骸之海 · 岸","Sea of Corpses",-98)
    };
    public static int Closest(float s){
        int i=0;
        while(i+1<Book.Length&&s>(Book[i].s+Book[i+1].s)*.5f)i++;
        return i;
    }
    public static float Ease(float x){x=Clamp01(x);return x*x*(3-2*x);}
    public static float Fade(float a,float b,float x)=>Ease((x-a)/(b-a));
    public static float Near(float s,float k,float r,float ext)=>Fade(ext,r,Abs(s-k));
    public static float Yaw(float s)=>-(s%1024)*360f/1024;
    public static float Angle(float s)=>(s%1024)*Winding;
    public static Vector3 Out(float s){float a=Angle(s);return new Vector3(Cos(a),0,Sin(a));}
    public static Vector3 Along(float s){float a=Angle(s);return new Vector3(-Sin(a),0,Cos(a));}
    public static float At(float x,float z,float near){
        float a=Atan2(z,x)*Belt;
        return a+Round((near-a)/1024)*1024;
    }
    public static float Depth(float s){
        if(s<=0)return Book[0].depth;
        if(s>=Length)return Book[End].depth;
        int i=0;while(Book[i+1].s<s)i++;
        Site a=Book[i],b=Book[i+1];
        float d=b.s-b.pad-a.s-a.pad;
        float k=Clamp(s-a.s-a.pad,0,d);
        float e=Min(24,d*.22f);
        // Integrate a ramp rather than smoothing the entire descent. The
        // outside of a broad gallery never inherits a steep mid-run drop.
        float f=k<e?.5f*k*k/e:k>d-e?d-e-.5f*(d-k)*(d-k)/e:k-.5f*e;
        return a.depth+(b.depth-a.depth)*f/(d-e);
    }
    // Position-independent hash. The worker and main thread use identical
    // silhouettes even if window movement cancels an in-flight sector.
    public static uint Mix(uint x){
        unchecked{x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
    }
    public static float Random01(int band,int salt)=> (Mix(unchecked((uint)(band*16777619+salt)))&0xFFFFFF)*(1f/16777216f);
    public static float Noise(float x,float y){
        int i=FloorToInt(x),j=FloorToInt(y);float a=Ease(x-i),b=Ease(y-j);
        float p=Random01(i,j),q=Random01(i,j+1);
        return 2*((1-b)*(p+(Random01(i+1,j)-p)*a)+b*(q+(Random01(i+1,j+1)-q)*a))-1;
    }
    // Hand-spaced pockets in the longer climbs. Signed station denotes
    // which bank opens. Main-line elevation stays the same; only the shelf
    // away from the walking line spreads out into a quieter landing.
    public static readonly int[] Shelves={
        202,2084,-2320,2960,3684,-4382,4976,5586,6338,7032,
        8158,-8612,9628,10562,11502,12012,13066,13526,-14208,
        14830,15684,-16262,17272,17764
    };
    public static int ShelfAt(float s){
        int l=0,h=Shelves.Length;
        while(l<h){
            int mid=(l+h)>>1;
            if(Abs(Shelves[mid])<s-58)l=mid+1;else h=mid;
        }
        return l<Shelves.Length&&Abs(Shelves[l])<=s+58?l:-1;
    }
    public struct Strip {
        public float y,r,l,h,bank,cave,trail,pocket,stepDown;
        public Strip(float s) {
            y=9000-Depth(s);
            cave=Near(s,Cave,88,173);
            float well=Near(s,Field,79,195);
            float shelter=Near(s,Hut,34,88);
            float broad=Near(s,Bones,42,147);
            r=172+11.8f*Sin(.0116f*s)+7.4f*Sin(.0198f*s+1.4f)+2.4f*Sin(.054f*s)+11f*Noise(.004f*s,.4f);
            r=Lerp(r,172,Max(shelter,Near(s,Bath,17,44)));
            r=Lerp(r,Belt,Near(s,Ford,21,83));
            r=Lerp(r,179,cave);
            r=Lerp(r,167,well*.75f);
            r=Lerp(r,152,Fade(18120,18412,s));
            r=Lerp(r,181+.68f*Sin(.13f*s),Fade(60,24,s));
            float islands=Noise(s*.029f,4.3f);
            float neck=Fade(.28f,.93f,Noise(.0091f*s,11.7f));
            l=9.5f+4.7f*islands+2.1f*Noise(.072f*s,7)+1.8f*Noise(s*.161f,14.1f);
            l=Max(4.5f,l);
            h=Max(5,13+5.9f*Noise(.0203f*s,.23f)+3.2f*Noise(s*.091f,27)+1.9f*islands);
            l=Lerp(l,3,neck*.9f);
            h=Lerp(h,3.2f,neck*.82f);
            float nursery=Max(Near(s,Eggs,19,46),Max(Near(s,Plates,32,56),Near(s,Spikes,19,46)));
            float bath=Near(s,Bath,16,53);
            float view=Max(Near(s,1168,20,64),Near(s,Cloud,32,65));
            float lever=Max(Near(s,Waves,30,79),Max(Near(s,Ore,32,88),Near(s,Glass,24,80)));
            l=Lerp(l,5.4f+.58f*islands,nursery);
            l=Lerp(l,6.8f+islands,view);
            h+=18*bath+40*shelter+20*lever+31*Near(s,Acid,26,68)+19*Near(s,Jets,21,56);
            h=Max(h,51*shelter+6);l+=9*shelter+5*bath+9*lever;
            l+=42*well+13*cave+18*broad+11*Near(s,Blue,33,156);
            h+=40*well+8*cave+15*broad+9*Near(s,Blue,37,160);
            float shoal=Near(s,Ford,11,21);
            l=Lerp(l,1.52f,shoal);h=Lerp(h,1.52f,shoal);
            float coast=Fade(18198,18420,s);
            h+=15*coast;l=Lerp(l,5.2f+2.7f*islands,coast);
            l=Lerp(l,7.52f+.96f*islands,Near(s,18248,10,31));
            l=Lerp(l,7.18f+1.57f*islands,Near(s,Length-16,7,18));
            if(s<41){
                float chamber=Fade(41,18,s);
                l=Lerp(l,4.23f,chamber);h=Lerp(h,4.57f,chamber);
            }
            int ix=ShelfAt(s);
            pocket=stepDown=0;
            if(ix>=0){
                int k=Abs(Shelves[ix]);
                float q=Near(s,k,7,47+11*Random01(k,318));
                float amount=11.5f+9.7f*Random01(k,836);
                bool outer=Shelves[ix]>0;
                if(outer)h=Lerp(h,Max(h,Min(236-r,10+amount)),q);
                else l=Lerp(l,Max(l,7+amount*.71f),q);
                pocket=Near(s,k,7,19)*(outer?1:-1);
                stepDown=Clamp(Depth(s)-Depth(k),-1.8f,1.8f);
            }
            bank=Clamp01(.94f-.87f*neck+.2f*Noise(s*.043f,1.7f)-.83f*shoal);
            trail=1.2f+1.1f*Noise(s*.034f,1.8f);
        }
    }
    static readonly Strip[] cache=MakeTable();
    static Strip[] MakeTable(){
        var tab=new Strip[Length*2+1];
        for(int k=0;k<tab.Length;k++)tab[k]=new Strip(k*.5f);
        return tab;
    }
    public static Strip Cross(float s){
        float t=Clamp(s*2,0,Length*2);int i=Min(Length*2-1,(int)t);
        Strip a=cache[i],b=cache[i+1];t-=i;
        a.r+=(b.r-a.r)*t;a.y+=(b.y-a.y)*t;a.l+=(b.l-a.l)*t;
        a.h+=(b.h-a.h)*t;a.bank+=(b.bank-a.bank)*t;a.cave+=(b.cave-a.cave)*t;a.trail+=(b.trail-a.trail)*t;
        a.pocket+=(b.pocket-a.pocket)*t;
        a.stepDown+=(b.stepDown-a.stepDown)*t;
        return a;
    }
    public static Vector3 Radial(float s,float u,float y){return Out(s)*(Cross(s).r+u)+Vector3.up*y;}
    public static Vector3 Square(float s,float u,float dy=0)=>Radial(s,u,Cross(s).y+dy);
    public static float Rise(float s,float u,Strip a) {
        float d=Abs(u);
        float inland=Fade(1,8,d);
        float roll=Noise(s*.15f,.15f*u)*.13f+Noise(s*.43f,u*.43f)*.031f;
        float low=Noise(.054f*s+4,.053f*u)*1.18f+Noise(.018f*s,.032f*u)*1.74f;
        float y=.72f*roll+inland*(low*.64f+roll*.65f+.011f*u);
        y+=Fade(.64f,1.08f,u/a.h)*a.bank*(1.15f+Noise(s*.119f,u*.2f))*.57f;
        y-=Fade(.65f,1.08f,-u/a.l)*(.5f+.3f*island(s,u));
        y*=1-.78f*a.cave;
        if(a.pocket!=0)y=Lerp(y,a.stepDown+.3f*roll+.114f*low,Abs(a.pocket)*Fade(1.7f,10,u*Sign(a.pocket)));
        y+=Near(s,Field,73,215)*Fade(1,29,d)*(1.87f*Sin(.081f*s+u*.044f)+1.65f*Noise(.032f*s,.035f*u));
        // Wind-gathered folds in the flower field. Leave the through lane
        // untouched, with successive hills visible from standing height.
        if(Abs(s-Field)<112){
            float r=s-Field;
            float ridge=.88f*Cos(.085f*r+.149f*u+.67f)+.52f*Sin(.137f*r-.095f*u);
            float valley=Fade(1,9,-u)*(1-Fade(8,19,-u));
            float shoulder=Fade(9,24,-u)*(1-Fade(26,46,-u));
            y+=Near(s,Field,60,112)*(-.77f*valley+(.49f+ridge)*shoulder);
        }
        if(s>18200){
            float rim=Max(Near(s,18248,11,31),Near(s,Length-16,10,19));
            y=Lerp(y,.27f*roll-1.36f*Fade(.4f,a.l+.74f,-u),rim*Fade(0,2,-u));
        }
        // The third-layer lip is a lookout. Flatten the apron enough to
        // see over the turf without taking a dangerous last step.
        float beak=Near(s,376,9,24);
        y=Lerp(y,.085f*roll-.54f*Fade(1,a.l+.38f,-u),beak);
        y*=1-Near(s,Ford,12,21);
        y*=1-Near(s,Bath,9,17)*Fade(21,17,u);
        if(Abs(s-Hut)<83) {
            float x=-Sin((s-Hut)*Winding)*(a.r+u);
            float z=Cos((s-Hut)*Winding)*(a.r+u)-186;
            float mesa=4.59f*Fade(6.8f,10.36f,z);
            // Keep the front at stair-foot height and blend a second meadow
            // into the upper landing. The walkable room floats above the rock.
            y=Lerp(y,mesa+.29f*roll*Fade(11,16,z),Near(x,0,19,34)*Fade(-16,-10,z));
        }
        y*=1-Near(s,Acid,14,33)*Fade(4,12,u);
        y-=Near(s,Acid,14,33)*Fade(5,15,u)*3.8f;
        y*=1-Near(s,Jets,11,26)*Fade(2,9,u);
        return a.y+y;
    }
    static float island(float s,float u)=>Noise(s*.17f,u*.46f);
    public static Vector3 Surface(float s,float u=0){
        Strip f=Cross(s);return Out(s)*(f.r+u)+Vector3.up*Rise(s,u,f);
    }
    public static int Zone(float s){
        if(s<348)return 1;
        if(s>1445&&s<1880)return 3;
        if(s>Cave-196&&s<Cave+178)return 5;
        if(s>6530&&s<7110)return 6;
        if(s>7178&&s<8528)return 7;
        if(s<9930)return 2;
        if(s<13424)return 8;
        return s<18100?9:10;
    }
    public static Vector3 Door=>Square(Hut,14,3.95f);
    public static Vector3 BathOrigin=>Square(Bath,10.8f);
    public static Quaternion Side(float s)=>Quaternion.Euler(0,Yaw(s)+90,0);
    public static Vector2 Inside(Vector3 p,float s,Vector3 origin){
        p-=origin;return new Vector2(-Vector3.Dot(Along(s),p),Vector3.Dot(Out(s),p));
    }
    public static Vector3 Local(Vector3 origin,float s,float x,float z,float h=0)=>origin+Side(s)*new Vector3(x,h,z);
    public static Vector3 Stop(int i){
        var b=Book[Clamp(i,0,End)];
        float s=Clamp(b.s,2,Length-16);
        float u=i switch {
            1=>Min(-.82f,2.24f-Cross(s).l),Home=>-1.28f,
            25=>-2.87f,End=>Max(-4.52f,2.02f-Cross(s).l),
            >=2 and <=6=>-2.1f,_=>0
        };
        return Surface(s,u);
    }
}
