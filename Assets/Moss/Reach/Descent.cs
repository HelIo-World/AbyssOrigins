using UnityEngine;
using static UnityEngine.Mathf;

// s runs downhill in 1/1024 turns. A second coordinate u is in metres,
// positive towards the outer wall. Every relief, sole, plant and horizon
// samples this same field. Height above the flower garden is world Y.
public static class Descent {
    public const int Turns=11, Length=Turns*1024, Step=32, Cells=Length/Step;
    public const float Winding=PI/512, Belt=1/Winding;
    public const int Eggs=570,Plates=774,Spikes=976,Bath=1504,Hut=1664;
    public const int Waves=2256,Ford=2720,Acid=3136,Cloud=3544,Ore=3952,Cave=4384,Blue=4976,PetalGate=5328;
    // The brook occupies a fixed world-space saddle on the west wall.
    public const int Field=5632,Glass=6432,Hanging=6880,Bones=7392,SlateGorge=8144;
    public const int Curtain=8832,Jets=9600,FrostRib=10368,SeaLip=Length-184;
    public const int ColdStart=Blue-202,ColdEnd=Blue+173,ForestStart=Hanging-74,
        GorgeStart=Curtain-218,ShoreStart=Length-332;
    public const int GardenStart=PetalGate-75,GardenEnd=Field+465;
    public const int Home=8,Meadow=17,End=26;
    public struct Site {
        public readonly int s,depth,pad,grain;
        public readonly string label,english;
        public readonly float dir;
        public Site(int at,int m,int flat,string display,string name,float yaw=-15,int grain=0){
            s=at;depth=m;pad=flat;label=display;english=name;dir=yaw;this.grain=grain;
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
        new(Waves,7370,25,"万年浪峰","Eternal Wave Crests",64,10),
        new(Ford,7595,19,"涉水杯","The Shallows",-63,19),
        new(Acid,7800,24,"酸瀑","Acid Fall",74,28),
        new(Cloud,8010,23,"黏云","Sticky Clouds",-64,36),
        new(Ore,8220,21,"钢化石群","Steel Fossils",52,42),
        new(Cave,8430,39,"死晶洞","Dead Crystal Cave",-12,48),
        new(Blue,8740,19,"螺旋冰柱","Spiral Ice Pillars",-62,58),
        new(PetalGate,8900,22,"花海崖门","Arc of Petals",-94,61),
        new(Field,9000,65,"不屈花园","Garden of Fortitude",-77,64),
        new(Glass,9430,25,"光井岩桥","The Lightwell",-44,86),
        new(Hanging,9670,17,"垂根径","The Hanging Grove",-8,99),
        new(Bones,9950,43,"歪石柱之森","Crooked Stone Forest",-16,115),
        new(SlateGorge,10365,23,"青片岩峡","Slate Gorge",14,138),
        new(Curtain,10740,18,"岩帘栈道","The Fluted Shelf",-52,156),
        new(Jets,11160,22,"喷气岩床","Gas Plumes",69,178),
        new(FrostRib,11620,22,"霜脊","Frost Rib",-51,204),
        new(SeaLip,12000,21,"五层界口","The Lip of the Sea",-72,224),
        new(Length,12020,22,"亡骸之海 · 岸","Sea of Corpses",-98,224)
    };
    public static int Closest(float s){
        int i=0;
        while(i+1<Book.Length&&s>(Book[i].s+Book[i+1].s)*.5f)i++;
        return i;
    }
    // Grain offsets are art seeds (in whole cells), never coordinates for
    // physics or distance. Moving a landing must not reroll its vegetation.
    public static int ArtCell(int cell)=>cell+Book[Closest(cell*Step+Step/2)].grain;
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
        float t=Clamp(s*2,0,Length*2);
        int i=Min((int)t,Length*2-1);
        return 9000-Lerp(cache[i].y,cache[i+1].y,t-i);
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
        202,1936,-2090,2492,2930,-3352,3734,4152,4656,5134,
        5886,-6128,6662,7138,7610,7868,8420,8670,-9032,
        9356,9786,-10064,10566,10826
    };
    public static int ShelfAt(float s){
        int l=0,h=Shelves.Length;
        while(l<h){
            int mid=(l+h)>>1;
            if(Abs(Shelves[mid])<s-58)l=mid+1;else h=mid;
        }
        return l<Shelves.Length&&Abs(Shelves[l])<=s+58?l:-1;
    }
    // Sample two native-scale patches and feather their values in the
    // middle of a long grade. Warping noise coordinates would squeeze the
    // rock and send the path zigzagging, particularly below the garden.
    readonly struct Grain {
        public readonly float offset,next,mix;
        public Grain(float s){
            int i=0;
            while(i<End-1&&Book[i+1].s<s)i++;
            Site a=Book[i],b=Book[i+1];
            offset=a.grain*Step;next=b.grain*Step;
            float k=offset==next?0:Fade(.35f,.65f,(s-a.s)/(b.s-a.s));
            if(k>=1){offset=next;k=0;}
            mix=k;
        }
        public float Sample(float s,float scale,float line){
            float v=Noise((s+offset)*scale,line);
            return mix==0?v:Lerp(v,Noise((s+next)*scale,line),mix);
        }
        public float Bend(float s){
            static float BendAt(float t){
                float q=Noise(t*.0169f,53.61f),r=Noise(t*.0411f,20.73f);
                return 3.82f*q+2.74f*r+1.27f*Sin(.145f*t+.8f*q)+.34f*Sin(.242f*t+r);
            }
            float v=BendAt(s+offset);
            return mix==0?v:Lerp(v,BendAt(s+next),mix);
        }
        public float Radius(float s){
            static float RadiusAt(float t)=>172+11.8f*Sin(.0116f*t)+7.4f*Sin(.0198f*t+1.4f)+2.4f*Sin(.054f*t)+11f*Noise(.004f*t,.4f);
            float v=RadiusAt(s+offset);
            return mix==0?v:Lerp(v,RadiusAt(s+next),mix);
        }
    }
    public struct Strip {
        public float y,r,l,h,bank,cave,trail,pocket,stepDown,fan;
        // Offset of each patch and the blend evaluated once per half metre.
        public float offset,next,mix;
        // Move the line of least resistance around the spurs without moving
        // both cliff edges with it. Keep the transition slopes continuous.
        static float Writhe(float s,Grain grain,float left,float right,float ceiling){
            float open=Fade(28,63,s)*Fade(Length-34,Length-78,s);
            if(open<=0)return 0;
            var landing=Book[Closest(s)];
            float preserve=landing.s switch {
                Hut=>50,Bath=>19,Ford=>20,Field=>57,Acid or Jets=>16,
                376 or Eggs or Spikes or Plates=>14,_=>5
            };
            open*=Fade(preserve,preserve+21,Abs(s-landing.s));
            int ledge=ShelfAt(s);
            if(ledge>=0)open*=Fade(4,19,Abs(s-Abs(Shelves[ledge])));
            if(open<=0)return 0;
            float k=grain.Bend(s);
            float limit=Min(5.25f,Max(0,(k>0?right:left)-2.34f));
            return open*Lerp(1,.39f,ceiling)*k*limit/Sqrt(8f+k*k+limit*limit*.46f);
        }
        internal Strip(float s) {
            var grain=new Grain(s);
            offset=grain.offset;next=grain.next;mix=grain.mix;
            y=0; // Graded once both neighbours are known.
            cave=Near(s,Cave,88,173);
            float well=Near(s,Field,79,195);
            float shelter=Near(s,Hut,34,88);
            float broad=Near(s,Bones,42,147);
            r=grain.Radius(s);
            r=Lerp(r,172,Max(shelter,Near(s,Bath,17,44)));
            r=Lerp(r,Belt,Near(s,Ford,21,83));
            r=Lerp(r,179,cave);
            r=Lerp(r,167,well*.75f);
            r=Lerp(r,152,Fade(Length-312,Length-20,s));
            r=Lerp(r,181+.68f*Sin(.13f*s),Fade(60,24,s));
            float islands=grain.Sample(s,.029f,4.3f);
            float neck=Fade(.28f,.93f,grain.Sample(s,.0091f,11.7f));
            l=9.5f+4.7f*islands+2.1f*grain.Sample(s,.072f,7)+1.8f*grain.Sample(s,.161f,14.1f);
            l=Max(4.5f,l);
            h=Max(5,13+5.9f*grain.Sample(s,.0203f,.23f)+3.2f*grain.Sample(s,.091f,27)+1.9f*islands);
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
            l+=42*well+20*Near(s,Field,46,103)+13*cave+18*broad+11*Near(s,Blue,33,156);
            h+=40*well+8*cave+15*broad+9*Near(s,Blue,37,160);
            float shoal=Near(s,Ford,11,21);
            l=Lerp(l,1.52f,shoal);h=Lerp(h,1.52f,shoal);
            float coast=Fade(Length-234,Length-12,s);
            h+=15*coast;l=Lerp(l,5.2f+2.7f*islands,coast);
            l=Lerp(l,7.52f+.96f*islands,Near(s,SeaLip,10,31));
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
            }
            bank=Clamp01(.94f-.87f*neck+.2f*grain.Sample(s,.043f,1.7f)-.83f*shoal);
            trail=Writhe(s,grain,l,h,cave);
            r+=trail;l+=trail;h-=trail;
            fan=Fade(-.56f,.83f,grain.Sample(s,.036f,38.44f)+.31f*grain.Sample(s,.105f,2.31f));
        }
    }
    static readonly Strip[] cache=MakeTable();
    static Strip[] MakeTable(){
        var tab=new Strip[Length*2+1];
        for(int k=0;k<tab.Length;k++)tab[k]=new Strip(k*.5f);
        // The station measures angle. The distance travelled per degree
        // changes with the radius of the trail. Distribute the vertical
        // drop over real horizontal arc length to avoid steep inner bends.
        // Preserve the exact landing heights and ease in/out at their feet.
        for(int i=0;i<End;i++){
            var a=Book[i];var b=Book[i+1];
            int top=(a.s+a.pad)*2,bottom=(b.s-b.pad)*2;
            float ramp=Min(48,(bottom-top)*.22f);
            float height=9000-a.depth;
            for(int k=a.s*2;k<=top;k++)tab[k].y=height;
            float sum=0;
            for(int k=top+1;k<=bottom;k++){
                float rise=Min(1f,Min(k-top-.5f,bottom-k+.5f)/ramp);
                float arc=(tab[k].r+tab[k-1].r)*(.5f*Winding);
                // Preserve the upper fault, the hideout and the shore.
                float run=i<Home||i==End-1?1f:arc;
                sum+=rise*run;
                tab[k].y=sum;
            }
            float drop=(b.depth-a.depth)/sum;
            for(int k=top+1;k<bottom;k++)tab[k].y=height-drop*tab[k].y;
            for(int k=bottom;k<=b.s*2;k++)tab[k].y=9000-b.depth;
        }
        // The two charted landmarks sit on the same contour. Fold the
        // rock path down to a lower pool between them, easing into both
        // existing flats. World props and collision sample this table too.
        for(int k=2*1186;k<=2*1324;k++){
            float s=k*.5f;
            tab[k].y-=19.5f*Fade(1186,1256,s)*Fade(1324,1264,s);
        }
        foreach(int shelf in Shelves){
            int c=2*Abs(shelf);
            for(int k=Max(0,c-38);k<=Min(2*Length,c+38);k++)
                tab[k].stepDown=Clamp(tab[c].y-tab[k].y,-1.8f,1.8f);
        }
        return tab;
    }
    public static Strip Cross(float s){
        float t=Clamp(s*2,0,Length*2);int i=Min(Length*2-1,(int)t);
        Strip a=cache[i],b=cache[i+1];t-=i;
        a.r+=(b.r-a.r)*t;a.y+=(b.y-a.y)*t;a.l+=(b.l-a.l)*t;
        a.h+=(b.h-a.h)*t;a.bank+=(b.bank-a.bank)*t;a.cave+=(b.cave-a.cave)*t;a.trail+=(b.trail-a.trail)*t;
        a.pocket+=(b.pocket-a.pocket)*t;a.fan+=(b.fan-a.fan)*t;
        a.stepDown+=(b.stepDown-a.stepDown)*t;
        // When the second patch takes over it becomes the new first.
        a.mix+=((a.offset==b.offset?b.mix:1f)-a.mix)*t;
        return a;
    }
    public static Vector3 Radial(float s,float u,float y){return Out(s)*(Cross(s).r+u)+Vector3.up*y;}
    public static Vector3 Square(float s,float u,float dy=0)=>Radial(s,u,Cross(s).y+dy);
    static float Roll(float t,float u)=>Noise(t*.15f,.15f*u)*.13f+Noise(t*.43f,u*.43f)*.031f;
    static float Relief(float s,float t,float u,Strip a) {
        float d=Abs(u);
        float inland=Fade(.45f,7.6f,d);
        float roll=Roll(t,u);
        float low=Noise(.054f*t+4,.053f*u)*1.18f+Noise(.018f*t,.032f*u)*1.74f;
        float y=.72f*roll+inland*(low*.64f+roll*.65f+.011f*u);
        y+=Fade(.64f,1.08f,u/a.h)*a.bank*(1.15f+Noise(t*.119f,u*.2f))*.57f;
        y-=Fade(.65f,1.08f,-u/a.l)*(.5f+.3f*island(t,u));
        // Low shelves break across the trail. Their exposed ends mark the
        // inside of a bend. Erosion softens the toes, leaving a shallow saddle.
        if(Abs(a.trail)>.001f){
            float bank=-u*Sign(a.trail),face=Abs(a.trail);
            float toe=Fade(.16f,3.4f,bank)*(1-Fade(4.6f,11.3f,bank));
            y+=toe*Fade(0,2.15f,face)*(.23f+.91f*a.fan+.33f*low);
            y+=.21f*Fade(0,.92f,face)*Fade(.08f,2.9f,d)*Noise(.22f*t+.094f*u,.28f*u+1.6f);
            y+=.067f*Fade(0,1.2f,face)*Noise(.32f*t+.128f*u,.07f*u+5.89f);
        }
        if(s>FrostRib-364){
            // Wind deposits snow in the lee of a spur. A long bank breaks
            // into short flutes, strongest off the walking line and clear of
            // the sea lip so the ledge blends with the ice below.
            float v=u+a.trail;
            float crosswind=.081f*t+.135f*v+.37f*Noise(.043f*t,.15f*v);
            float wind=Noise(crosswind,v*.062f+.043f*t);
            float ridge=Fade(-.28f,.76f,wind)*(.54f+.61f*a.fan);
            float lip=Fade(1.1f,3.7f,Min(a.l+u,a.h-u));
            float drift=Fade(FrostRib-364,FrostRib+376,s)*Fade(Length,Length-11,s)*lip;
            float flutes=Noise(crosswind*2.73f+.37f*wind,.167f*t);
            y+=drift*Fade(.24f,4.76f,d)*(ridge+.223f*flutes-.113f);
            y+=drift*Fade(.31f,1.92f,d)*(.077f*wind+.083f*flutes);
        }
        y*=1-.78f*a.cave;
        if(a.pocket!=0)y=Lerp(y,a.stepDown+.3f*roll+.114f*low,Abs(a.pocket)*Fade(1.7f,10,u*Sign(a.pocket)));
        y+=Near(s,Field,73,215)*Fade(1,29,d)*(1.87f*Sin(.081f*t+u*.044f)+1.65f*Noise(.032f*t,.035f*u));
        return y;
    }
    public static float Rise(float s,float u,Strip a) {
        float y=Relief(s,s+a.offset,u,a);
        if(a.mix>0)y=Lerp(y,Relief(s,s+a.next,u,a),a.mix);
        // Wind-gathered folds in the flower field. Leave the through lane
        // untouched, with successive hills visible from standing height.
        if(Abs(s-Field)<112){
            float r=s-Field;
            float ridge=.88f*Cos(.085f*r+.149f*u+.67f)+.52f*Sin(.137f*r-.095f*u);
            float valley=Fade(1,9,-u)*(1-Fade(8,19,-u));
            float shoulder=Fade(9,24,-u)*(1-Fade(26,46,-u));
            y+=Near(s,Field,60,112)*(-.77f*valley+(.49f+ridge)*shoulder);
        }
        if(s>SeaLip-48){
            float rim=Max(Near(s,SeaLip,11,31),Near(s,Length-16,10,19));
            y=Lerp(y,.27f*Roll(s+a.offset,u)-1.36f*Fade(.4f,a.l+.74f,-u),rim*Fade(0,2,-u));
        }
        // The third-layer lip is a lookout. Flatten the apron enough to
        // see over the turf without taking a dangerous last step.
        float beak=Near(s,376,9,24);
        if(beak>0)y=Lerp(y,.085f*Roll(s,u)-.54f*Fade(1,a.l+.38f,-u),beak);
        y*=1-Near(s,Ford,12,21);
        y*=1-Near(s,Bath,9,17)*Fade(21,17,u);
        if(Abs(s-Hut)<83) {
            float x=-Sin((s-Hut)*Winding)*(a.r+u);
            float z=Cos((s-Hut)*Winding)*(a.r+u)-186;
            float mesa=4.59f*Fade(6.8f,10.36f,z);
            // Keep the front at stair-foot height and blend a second meadow
            // into the upper landing. The walkable room floats above the rock.
            y=Lerp(y,mesa+.29f*Roll(s,u)*Fade(11,16,z),Near(x,0,19,34)*Fade(-16,-10,z));
        }
        y*=1-Near(s,Acid,14,33)*Fade(4,12,u);
        y-=Near(s,Acid,14,33)*Fade(5,15,u)*3.8f;
        y*=1-Near(s,Jets,11,26)*Fade(2,9,u);
        if(Abs(s-Field)<72){
            var p=Out(s)*(a.r+u);
            return BrookField.Join(p.x,p.z,a.y+y);
        }
        return a.y+y;
    }
    static float island(float s,float u)=>Noise(s*.17f,u*.46f);
    public static Vector3 Surface(float s,float u=0){
        Strip f=Cross(s);return Out(s)*(f.r+u)+Vector3.up*Rise(s,u,f);
    }
    // The exposed spires and their fallen chips share the same survey.
    internal static readonly (float ds,float u,float size,float turn)[] Geodes={
        (-18.31f,4.92f,.47f,142),
        (-17.17f,4.56f,.177f,-75),
        (-8.11f,-4.69f,.321f,57),
        (-6.87f,-4.24f,.189f,10),
        (1.58f,-3.7f,.372f,103),
        (2.06f,-3.07f,.136f,156),
        (2.74f,-4.34f,.217f,-161),
        (3.63f,3.94f,.238f,-23),
        (4.16f,3.45f,.129f,41),
        (5.12f,4.27f,.163f,179),
        (8.98f,-5.31f,.294f,-111),
        (10.72f,-5.94f,.55f,-93),
        (11.39f,-4.72f,.135f,-50),
        (17.57f,3.77f,.182f,-141),
        (18.83f,4.58f,.29f,39),
        (25.99f,-6.87f,.316f,89),
    };
    // Habitats use distance along the descent. A world XZ coordinate
    // repeats on the next turn, sometimes hundreds of metres below.
    public static bool MineralOnly(float s)=>s>Cave-209 && s<Cave+193;
    public static bool Mycelium(float s,float margin=0)=>
        Abs(s-Plates)<76-margin || Abs(s-Hanging)<64-margin;
    public static string Understory(float s){
        if(MineralOnly(s)||s<366||s>GorgeStart||Zone(s)==6)return null;
        if(Mycelium(s))return "Glow";
        if(Abs(s-Bath)<95||Abs(s-Ford)<207||Abs(s-1168)<132||Abs(s-Cloud)<109)return "Dewbell";
        if(Abs(s-Hut)<130||Abs(s-Glass)<192||s>Glass+190&&s<Bones+40)return "Nightspray";
        if(Abs(s-Ore)<350||Abs(s-Waves)<277||s>Bones||Abs(s-Eggs)<118)return "Saltstar";
        if(Zone(s)==7)return "Fortitude";
        return "Emberpod";
    }
    public static int Zone(float s){
        if(s<348)return 1;
        if(s>1445&&s<1880)return 3;
        if(s>Cave-196&&s<Cave+178)return 5;
        if(s>ColdStart&&s<ColdEnd)return 6;
        if(s>GardenStart&&s<GardenEnd)return 7;
        if(s<ForestStart)return 2;
        if(s<GorgeStart)return 8;
        return s<ShoreStart?9:10;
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

// The flower bowl and the headwater share one coordinate frame. The table
// is prepared from the exact Vale & Brook triangles by Art/Reach/CreekBank.py.
// Keep this immutable CPU copy available to the terrace and foliage workers.
public static class BrookField {
    public const float X=-133;
    const int Side=1025;
    static short[] data;
    public static bool Ready=>data!=null;
    public static void Load(){
        if(data!=null)return;
#if !UNITY_5_3_OR_NEWER || TERRACE_OFFLINE
        var raw=System.IO.File.ReadAllBytes("Assets/Resources/Reach/BrookFloor.bytes");
        var samples=new short[raw.Length/2];
        System.Buffer.BlockCopy(raw,0,samples,0,raw.Length);
#else
        var source=Resources.Load<TextAsset>("Reach/BrookFloor");
        if(!source)throw new System.IO.InvalidDataException("Run Art/Reach/CreekBank.py");
        var samples=source.GetData<short>().ToArray();
        Resources.UnloadAsset(source);
#endif
        if(samples.Length!=Side*Side*4)throw new System.IO.InvalidDataException("Bad BrookFloor size");
        data=samples;
    }
    public static float Edge(float x,float z)=>Min(24-Abs(x-X),Min(z+17,30-z));
    static int Nearest(float x,float z)=>
        (Clamp(RoundToInt((x-X+32)*16),0,Side-1)+Side*Clamp(RoundToInt((z+24)*16),0,Side-1))*4;
    static float Read(float x,float z,int lane){
        float fx=Clamp((x-X+32)*16,0,Side-1),fz=Clamp((z+24)*16,0,Side-1);
        int i=Min(Side-2,(int)fx),j=Min(Side-2,(int)fz);
        int k=(j*Side+i)*4+lane,b=k+4*Side;
        return .001f*Lerp(Lerp(data[k],data[k+4],fx-i),Lerp(data[b],data[b+4],fx-i),fz-j);
    }
    public static float Join(float x,float z,float y){
        float d=Edge(x,z);
        if(d<=-14||data==null)return y;
        float a=Read(x,z,0);
        // Wind the swale out into open flowers. The western shoulder is
        // deliberately shallow so the entrance is visible from the terrace.
        float saddle=Descent.Near(z,-4.8f,2.6f,9.5f)*Descent.Fade(-20,-24,x-X);
        float turf=.059f+.68f*Descent.Fade(-38,-26,x-X)+.046f*Sin(.61f*x+.48f*z);
        y=Lerp(y,turf,saddle*Descent.Fade(-14,-6,d));
        // Let both shoulders of the western inlet run out into the meadow.
        // Taper the two corners radially: min(dx,dz) made a straight ridge
        // with a mitre on either side of the entrance. Leave the measured
        // stream bed and the centreline of the main route alone.
        float w=x-X;
        if(w<-18&&d<-.75f){
            float along=Descent.Fade(-18,-24,w);
            float side=Max(0,-w-24.75f);
            float end=Max(0,Max(z-30.75f,-17.75f-z));
            float apron=Sqrt(side*side+end*end);
            float facet=Descent.Noise(z*.213f,w*.143f);
            float spread=9.93f+1.43f*Sin(.428f*z+.54f)+1.51f*facet;
            float lobe=1-Descent.Fade(0,spread,apron);
            float shelf=lobe*(1-lobe);
            // Sample the heights at the actual crest. Most of the old outer
            // apron belongs to the backdrop and climbed for another 8 m.
            float x1=X+Max(-25.45f,w),z1=Clamp(z,-18.4f,31.6f);
            float lip=Lerp(a,Read(x1,z1,0),Descent.Fade(.7f,4.9f,apron));
            float cut=Descent.Noise(.432f*z+.185f*w,.312f*w);
            float hill=Lerp(y,lip,lobe)+shelf*(1.11f*facet+.62f*cut);
            return Lerp(Lerp(y,a,Descent.Fade(-7,-.75f,d)),hill,along);
        }
        return Lerp(y,a,Descent.Fade(-7,-.75f,d));
    }
    public static void SeatGrass(ref Vector4 p,ref Vector4 n){
        if(p.x>=-12.16f||p.z<-13.4f||p.z>4.5f)return;
        float x=p.x+X,z=p.z,h=Read(x,z,0);
        if(Abs(p.y-h)<.057f)return;
        p.y=h-.008f;
        var up=new Vector3(Read(x-.09f,z,0)-Read(x+.09f,z,0),.18f,
            Read(x,z-.09f,0)-Read(x,z+.09f,0)).normalized;
        n.x=up.x;n.y=up.y;n.z=up.z;
    }
    public static float Room(float x,float z,float gap)=>
        Edge(x,z)>-4&&data!=null?Min(gap,Read(x,z,1)):gap;
    public static bool Blocks(Vector3 p,float height,float radius){
        if(height>4+radius||Edge(p.x,p.z)<-4||data==null)return false;
        int first=Clamp(FloorToInt((height-radius)*4),0,15);
        int last=Clamp(FloorToInt((height+radius)*4),first,15);
        int bits=(2<<last)-(1<<first);
        int k=Nearest(p.x,p.z)+2;
        if((data[k]&bits)!=0)return true;
        int d=Max(1,CeilToInt(radius*16))*4;
        return (((ushort)data[k-d]|(ushort)data[k+d]|(ushort)data[k-Side*d]|(ushort)data[k+Side*d])&bits)!=0;
    }
    public static Vector3 Return(Vector3 p){
        int q=data[Nearest(p.x,p.z)+3];
        return p+new Vector3(unchecked((sbyte)q),0,unchecked((sbyte)(q>>8)))*(1f/16);
    }
}
