using UnityEngine;
using static UnityEngine.Mathf;

// Both the shaft and the garden use absolute locations. Turning the camera,
// relaunching a sector or pausing playback must not relocate any creature.
public static class FourthFlight {
    public const int Sectors=16;
    public const float Tier=64f, BirdRange=133f, BugRange=14f;
    public struct Flyer {
        public Vector3 at,heading;
        public float scale,bank;
        public Flyer(Vector3 p,Vector3 travel,float roll,float extent){
            at=p;heading=travel;bank=roll;scale=extent;
        }
    }
    public struct Loft {
        public Vector3 across,outward,center;
        public float longAxis,shortAxis,phase,speed;
        public int count;
        public uint key;
    }
    static uint Mix(uint x){
        unchecked{
            x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;
            return x^(x>>16);
        }
    }
    static uint Cell(int x,int y){
        unchecked {return Mix((uint)x*0xace13289u^(uint)y*0x5956e579u^0xac07ec27u);}
    }
    static float Unit(uint x)=>(Mix(x)>>8)*(1f/16777216f);
    static float Ease(float a,float b,float x){
        float t=Clamp01((x-a)/(b-a));
        return t*t*(3-2*t);
    }
    // Persistent flight corridors. Bake the changes offline against the
    // wet forest and the lower vault before constructing the camera rig.
    // The 56 elevation bands and 16 sectors use 2,688 bytes in total.
    static readonly sbyte[] Path=Clearance();
    static sbyte[] Clearance(){
        var path=new sbyte[56*Sectors*3];
        void Turn(int tier,int sector,sbyte radial,sbyte lateral,sbyte rise){
            int j=3*((tier+22)*Sectors+sector);
            path[j]=radial;path[j+1]=lateral;path[j+2]=rise;
        }
        // Tests/LayersFlora/Skylanes.py --emit
        Turn( -9,14,  1,  0,  0);
        Turn( -8, 2,  3,  0,  0);
        Turn( -8, 7,  2,  0,  0);
        Turn( -8,14,  7,  0,  0);
        Turn( -6, 1, -6,  0,  0);
        Turn( -4, 4,-18,  0,  0);
        Turn( -3, 9, -6,  0,  0);
        Turn( -2,10,  4,  0,  0);
        Turn( -1,10,-12, 20,-15);
        Turn( -1,11,  0, 12,-10);
        Turn( -1,12,  0,  0, -5);
        Turn( -1,15,-10,  0,  0);
        Turn(  0, 0,  6,  8,  0);
        Turn(  0, 1,-19,  0,  0);
        Turn(  0, 2,  9,  4,  0);
        Turn(  0,11,  0,  0,  5);
        Turn(  0,12,-24,-70, 15);
        Turn(  0,13,-19, 30,  6);
        Turn(  1, 0,  0, 12, -5);
        Turn(  3, 9,-15,  0,  0);
        Turn(  4, 6, -5,  0,  0);
        Turn(  6,10,-11,  0,  0);
        Turn(  6,11,-12,-24, 15);
        Turn(  6,13, -1,  0,  0);
        Turn(  7,14, -1,  0,  0);
        Turn(  8,14,-16,  0,  0);
        Turn(  9, 4,  9,  0, -5);
        Turn( 10, 3,-21,  8,  5);
        Turn( 10, 5,  3,  0,  0);
        Turn( 11, 3,  1,  0,  0);
        Turn( 11, 6, 10,  0,  0);
        Turn( 11, 8,  3,  0,  0);
        Turn( 12, 4,  0,  0,  5);
        Turn( 12, 5, -6,  0, 15);
        Turn( 12, 8,  6, 24, -5);
        Turn( 12, 9, -3,  0,  0);
        Turn( 13, 9, -3, -4, 10);
        Turn( 13,12,  1,  0,  0);
        Turn( 14,12, -2,  0,  0);
        Turn( 15,15, 10,  0,  0);
        Turn( 16, 1,  4,  0,  0);
        Turn( 16, 2,  9,  0,  0);
        Turn( 16, 3, 14,  0,  0);
        Turn( 16,13,-17,  0,  0);
        Turn( 16,15,-15,  4,  0);
        Turn( 17, 1, -4,-36,  0);
        Turn( 17, 3,  6,  0,  0);
        Turn( 17, 4,  0, -4,  0);
        Turn( 17, 5, 12,  0,  0);
        Turn( 17, 6,  6,  0,  0);
        Turn( 18, 1,  0,  0, 15);
        Turn( 18, 2, -9, 24,  0);
        Turn( 18, 7,  3,  0,  0);
        Turn( 19, 7, -3, -4,-10);
        Turn( 20, 8,  7,  0,  0);
        Turn( 20, 9,-24,  0,  0);
        Turn( 22, 8,-10,  0,  0);
        Turn( 22,13,-12,  0,  0);
        Turn( 22,15, -7,  0,  0);
        Turn( 23,15,  4,  0,  0);
        Turn( 25, 1,-10, 30,  0);
        Turn( 26, 2, -9,-20,  0);
        Turn( 26, 3,  2,  0, 24);
        Turn( 26, 4, -6,  8,  0);
        Turn( 27, 0,-12,  0,  0);
        Turn( 27, 1, -7,  0,  0);
        Turn( 28, 2, -8,  0,  0);
        Turn( 28, 9,  3,  0,  0);
        Turn( 28,10,  0,  4, -5);
        Turn( 28,14,  1,  0,  0);
        Turn( 29, 4, -4, 42,  0);
        Turn( 29, 6, 18,-12,-10);
        Turn( 29, 9, -9,  0,  0);
        Turn( 29,10,-12,  0,  0);
        Turn( 29,13,  3, 20,-10);
        Turn( 29,15, -9,  8,  0);
        Turn( 30,10,-21,  0,  0);
        Turn( 30,11,  3,-12,  5);
        Turn( 30,12,-18,-50,-12);
        return path;
    }
    public static bool TryLoft(int tier,int sector,out Loft loft){
        if(!SeedLoft(tier,sector,out loft))return false;
        if(tier< -22 || tier>33 || sector<0 || sector>=Sectors)return false;
        int j=3*((tier+22)*Sectors+sector);
        if(Path[j]==127)return false;
        loft.center+=loft.outward*Path[j]+loft.across*Path[j+1]+Vector3.up*Path[j+2];
        return true;
    }
    internal static bool SeedLoft(int tier,int sector,out Loft loft) {
        loft=default;
        uint id=Cell(sector,tier);
        // Neighboring anchors are roughly 43 m apart. The longest
        // orbits overlap in plan, so the odd-numbered sectors fly higher.
        float y=Tier*tier+((sector&1)==0?-8.3f:8.3f)+5f*(Unit(id+1)-.5f);
        if(y < -1450 || y>2120 || Unit(id+2)<.581f)return false;
        float a=(2*PI/Sectors)*(sector+.186f*(Unit(id+3)-.5f));
        Vector3 rad=new Vector3(Sin(a),0,Cos(a));
        loft=new Loft{
            key=id,center=rad*(108f+12.6f*Unit(id+4))+Vector3.up*y,
            outward=rad,across=new Vector3(rad.z,0,-rad.x),
            shortAxis=12f+4.34f*Unit(id+5),longAxis=22f+5.7f*Unit(id+6),
            phase=2*PI*Unit(id+7),speed=(.212f+.048f*Unit(id+8))*((id&1)==0?1:-1),
            count=2+(int)(3f*Unit(id+9))
        };
        return true;
    }
    public static Flyer Bird(in Loft loft,int member,float t){
        uint seed=loft.key+(uint)(member*31);
        float pair=(member+1)/2;
        float off=(member%2==0?1:-1)*pair;
        float beat=loft.phase+loft.speed*t-Sign(loft.speed)*pair*.193f;
        float shift=Unit(seed+56)*2*PI+t*.387f;
        float angle=beat+.018f*Sin(shift);
        float r=loft.shortAxis+off*2.373f;
        float w=loft.longAxis+off*2.23f;
        float c=Cos(angle),s=Sin(angle),heave=angle*2+loft.phase;
        Vector3 at=loft.center+loft.outward*(r*c)+loft.across*(w*s);
        at.y+=2.4f*Sin(heave)+.214f*Sin(shift)+member*.397f;
        float omega=loft.speed+.006966f*Cos(shift);
        Vector3 direction=(loft.across*(w*c)-loft.outward*(r*s))*omega;
        direction.y=4.8f*Cos(heave)*omega+.082818f*Cos(shift);
        float stability=Max(.001f,direction.magnitude);
        float lateral=r*w*omega*omega*omega/stability;
        float roll=-Atan(lateral/9.81f)*Rad2Deg;
        return new Flyer(at,direction,roll,.854f+.274f*Unit(seed+11));
    }
    public static int Drift(int tx,int tz,int habitat){
        if(habitat!=7&&habitat!=2&&habitat!=3&&habitat!=4)return 0;
        uint seed=Cell(tx,tz);
        float density=habitat==7?.246f:.151f;
        if(Unit(seed+23)>density)return 0;
        return 1+(int)(2.31f*Unit(seed+41));
    }
    public static Flyer Hover(int tx,int tz,int n,float y,float time){
        // Distinct 120-degree anchor sectors. Each oval stays inside a
        // 0.258 m radius, preserving clearance at every phase of a turn.
        uint roost=Cell(tx,tz);
        uint seed=roost+(uint)(n*71);
        float a=6.283185f*Unit(roost+18)+n*2.0943951f;
        float b=6.283185f*Unit(seed+19);
        float rate=.71f+.67f*Unit(seed+20);
        float t=time*rate;
        float v=t+a+2.23f*Unit(seed+16)+.29f*Sin(t*.893f+b);
        float dv=rate*(1f+.25897f*Cos(t*.893f+b));
        float shift=.485f+.069f*Unit(seed+28);
        float r=.203f+.021f*Unit(seed+33);
        float rx=r+.033f,rz=r-.020f;
        float x=tx*4f+2+shift*Cos(a)+rx*Cos(v);
        float z=tz*4f+2+shift*Sin(a)+rz*Sin(v);
        float climb=1.923f*v+b;
        float pause=Sin(.585f*t+a);
        float lift=.594f+.287f*pause+.087f*Sin(climb)+.192f*Unit(seed+27);
        float dy=.167895f*rate*Cos(.585f*t+a)+.167301f*Cos(climb)*dv;
        var direction=new Vector3(-rx*Sin(v)*dv,dy*.516f,rz*Cos(v)*dv);
        return new Flyer(new Vector3(x,y+lift,z),direction,12.7f+9f*Sin(v+b),.522f+.461f*Unit(seed+21));
    }
    public static float Fade(float range,float start,float end) => 1f-Ease(start,end,range);
}