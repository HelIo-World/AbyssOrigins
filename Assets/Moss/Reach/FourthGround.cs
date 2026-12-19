using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Resolve the current revolution using the last footfall. A floor directly
// under this one, or a canopy above it, cannot capture the player's feet.
public sealed class FourthGround : TrailGround, IFourthSoil {
    public const int DoorLayer=29;
    public float Station { get; private set; }
    public int Region=>Zone(Station);
    public float DepthHere=>Depth(Station);
    readonly Boughs[] lots=new Boughs[Cells];
    public FourthGround(float start):base(false){BrookField.Load();Locate(start);}
    public void Locate(float s)=>Station=Clamp(s,0,Length);
    public Boughs Lot(int cell)=>lots[cell]??(lots[cell]=new Boughs(cell));
    public Vector3? Perch {get;set;}
    public float PerchRadius {get;set;}
    public void Follow(Vector3 p){ if(!Perch.HasValue)Station=Clamp(At(p.x,p.z,Station),0,Length); }
    public float CaveWeight=>Near(Station,Cave,88,171);
    // The needle guides back through the same doorways a walker can use.
    // Behind the shelter, reach the terrace before turning onto the bridge.
    public Vector3 TowardDescent(Vector3 p){
        float s=Station;
        if(Abs(s-Field)<64&&BrookField.Edge(p.x,p.z)>-2.56f)return BrookField.Return(p);
        if(Abs(s-Hut)<18){
            var q=Inside(p,Hut,Door);
            if(q.y>10.22f&&Abs(q.x)<8.6f){
                if(q.y>16.1f)return Local(Door,Hut,1f,14.5f);
                if(q.y>12.4f||Abs(q.x-5.8f)>.36f)return Local(Door,Hut,5.8f,12.2f);
                if(q.y>10.43f)return Local(Door,Hut,5.8f,10.3f);
            }
            // Clear the root arch before turning downhill; the direct diagonal
            // after the final tread runs straight into the western buttress.
            if(q.y<=-5.6f&&q.y>-13.48f&&Abs(q.x)<1.68f)return Local(Door,Hut,0,-14.5f);
            if(q.y>-5.6f&&Lodge(q)>-.05f){
                if(q.y>4.32f)return Local(Door,Hut,0,4.2f);
                if(q.y>3.04f&&Abs(q.x)>.18f)return Local(Door,Hut,0,3.55f);
                return Local(Door,Hut,0,q.y>.21f?0:-6.64f);
            }
        }
        if(Abs(s-Bath)<9){
            var q=Inside(p,Bath,BathOrigin);
            if(Abs(q.x)<1.22f&&q.y>-5.55f)return Local(BathOrigin,Bath,0,-6.45f);
        }
        return Surface(Min(Length,s+6.5f));
    }
    public bool InRoom(Vector3 p){
        if(Abs(Station-Hut)>19)return false;
        var q=Inside(p,Hut,Door);
        return q.y>-.2f&&q.y<7.56f&&q.x>=-4.55f&&q.x<=8&&p.y>=Door.y-.6f;
    }
    static float Lane(float x,float z,float ax,float az,float bx,float bz,float width){
        float dx=bx-ax,dz=bz-az;
        float t=Clamp01(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz));
        dx=x-ax-t*dx;dz=z-az-t*dz;
        return width-Sqrt(dx*dx+dz*dz);
    }
    static float Box(float x,float z,float cx,float cz,float rx,float rz)=>Max(Abs(x-cx)-rx,Abs(z-cz)-rz);
    public static float Lodge(Vector2 q){
        float x=q.x,z=q.y;
        float stair=Lane(x,z,0,-5.69f,0,-.45f,.423f);
        float hall=Lane(x,z,0,-.62f,0,4.2f,.305f);
        float side=Lane(x,z,-2.39f,3.55f,5.51f,3.55f,.207f);
        float turn=Lane(x,z,0,4.2f,1.5f,5.69f,.31f);
        float back=Lane(x,z,1.5f,5.69f,2.68f,6.95f,.302f);
        float exit=Lane(x,z,2.68f,6.95f,5.8f,10.30f,.42f);
        return Max(Max(stair,hall),Max(Max(turn,side),Max(back,exit)));
    }
    static float WalkHeight(Vector2 q){
        if(q.y<0)return Door.y+Max(-3.95f,q.y*(3.95f/5.6f));
        if(q.y<6.95f)return Door.y;
        return Door.y+.64f*Clamp01((q.y-6.95f)/3.35f);
    }
    static float FordGap(float s,float u){
        float z=Abs(s-Ford),x=(Belt+u)*Cos((s-Ford)*Winding)-Belt;
        return Max(8.77f-Sqrt(x*x+z*z),1.39f-Abs(x));
    }
    public static float Sample(float x,float z,float s,float u,Strip f){
        if(Abs(s-Hut)<16){
            var q=Inside(new Vector3(x,0,z),Hut,Door);
            if(q.y>=-5.6f&&q.y<=10.54f&&Lodge(q)>=-.37f)return WalkHeight(q);
        }
        return Rise(s,u,f);
    }
    public override float Height(float x,float z){
        if(Perch is Vector3 flat)return flat.y;
        float s=At(x,z,Station);
        var f=Cross(s);
        return Sample(x,z,s,Sqrt(x*x+z*z)-f.r,f);
    }
    public Vector3 Up(float x,float z){
        const float h=.13f;
        return new Vector3(Height(x-h,z)-Height(x+h,z),2*h,Height(x,z-h)-Height(x,z+h)).normalized;
    }
    static float Outside(Vector2 q){
        // The wing and its posts stand outside the circular main chamber.
        float a=Box(q.x,q.y,0,4.1f,5.9f,5.46f);
        float b=Box(q.x,q.y,6.98f,3.73f,3.6f,3.29f);
        float c=Box(q.x,q.y,0,-3.16f,1.17f,2.43f);
        float d=Box(q.x,q.y,2.05f,8,4.84f,2.22f);
        return Min(Min(a,b),Min(c,d));
    }
    static float SpringClear(Vector2 q){
        return Max(Box(q.x,q.y,0,.12f,6.23f,5.43f),Lane(q.x,q.y,0,-5.9f,0,.55f,1.13f));
    }
    public override float Clearance(float x,float z){
        if(Perch is Vector3 flat)return PerchRadius-Sqrt((x-flat.x)*(x-flat.x)+(z-flat.z)*(z-flat.z));
        float s=At(x,z,Station),edge=Min(s-.75f,Length-.75f-s);
        if(edge<0)return edge;
        Strip a=Cross(s);
        float u=Sqrt(x*x+z*z)-a.r;
        if(Abs(s-Ford)<10.63f)return FordGap(s,u);
        float c=Min(edge,Min(a.l+u,a.h-u)-.49f);
        if(s<24)c=Min(c,Lerp(3.31f,13f,Fade(18,24,s))-Abs(u));
        if(c<-.4f)return c;
        if(Abs(s-Field)<66)c=BrookField.Room(x,z,c);
        if(Abs(s-Hut)<20){
            var q=Inside(new Vector3(x,0,z),Hut,Door);
            c=Min(c,Max(Outside(q),Lodge(q)));
        }
        if(Abs(s-Bath)<16)c=Min(c,SpringClear(Inside(new Vector3(x,0,z),Bath,BathOrigin)));
        if(Abs(s-Acid)<17)c=Min(c,7-u);
        if(Abs(s-Jets)<15)c=Min(c,7.3f-u);
        int cell=Clamp((int)(s/Step),0,Cells-1);
        for(int i=Max(cell-1,0);i<=Min(cell+1,Cells-1);i++)c=Lot(i).Space(x,z,c);
        return c;
    }
    public int Soil(float x,float z,out float y,out float fertility){
        fertility=0;y=0;
        float s=At(x,z,Station);
        if(s<0||s>Length||Abs(s-Ford)<11||MineralOnly(s))return 0;
        var a=Cross(s);
        float u=Sqrt(x*x+z*z)-a.r;
        if(u<.13f-a.l||u>a.h-.13f)return 0;
        int type=Zone(s);
        float cover=Fade(.2f,19,s);
        if(type==3){
            Vector3 p=new Vector3(x,0,z);
            if(Abs(s-Hut)<64){
                var q=Inside(p,Hut,Door);
                if(q.y>10.12f){
                    type=4;
                    // The bier has its own short white ring. Leave daylight
                    // between the cushion and tall flowers in the clearing.
                    float i=q.x-.2f,j=q.y-23.4f;
                    float along=(.970296f*i+.241922f*j)/1.62f;
                    float across=(.970296f*j-.241922f*i)/1.14f;
                    float rho=Sqrt(along*along+across*across);
                    if(rho<=1)cover=0;
                    else cover=Fade(.03f,.58f,Sqrt(i*i+j*j)*(1-1/rho));
                }
                if(Outside(q)<.07f)return 0;
            }
            if(Abs(s-Bath)<15&&SpringClear(Inside(p,Bath,BathOrigin))<=1.28f)return 0;
        }
        if((Abs(s-Acid)<18||Abs(s-Jets)<15)&&u>8)return 0;
        y=Rise(s,u,a);
        // Grass comes and goes in damp hollows. A faint wear mark survives on
        // exposed soil, breaking up entirely where ferns overgrow the saddle.
        float v=u+a.trail;
        float sheets=Noise(s*.116f+v*.085f,v*.188f);
        float colonies=Noise(s*.46f-v*.157f,v*.35f+4.4f);
        float damp=Fade(-.67f,.55f,sheets+.56f*colonies+.58f*(a.fan-.42f));
        float wear=(1-Fade(.08f,1.53f,Abs(u-.76f*sheets-.54f*colonies)))*(1-.83f*damp);
        fertility=Clamp01((.44f+.62f*damp+.23f*colonies+.12f*sheets)*(1-.5f*wear));
        if(type==7){
            fertility=Min(1,.21f+fertility*.94f);
            if(Abs(s-Field)<66){
                // The dense old meadow grows to x=-17.2. Run broken sweeps
                // of field flowers up to it along both sides of the saddle.
                float reach=Min(17.4f-Abs(x-BrookField.X),Min(z+12.3f,23.3f-z));
                fertility*=Fade(.37f,-2.32f,reach+.61f*colonies+.51f*sheets);
            }
        }
        // Keep the path in front of the ladder readable at ankle height.
        else if(Abs(s-Hut)<32f){
            var local=Inside(new Vector3(x,0,z),Hut,Door);
            fertility*=1f-Near(local.x,0,1.28f,2.36f)*Fade(-22,-18,local.y);
        }
        if(type>8)fertility*=Lerp(.78f,.26f,Fade(Curtain+90,ShoreStart,s));
        // The bare upper fault only traps grass in sheltered slits.
        // At the cup threshold, isolated tufts merge into meadow again.
        if(s<438){
            float pockets=Fade(.25f,.68f,sheets*.75f+colonies*.45f);
            float ledge=Fade(18,89,s)*(.04f+.39f*pockets);
            cover*=Lerp(ledge,1,Fade(245,438,s+sheets*45));
        }
        fertility*=cover;
        return type;
    }
    // Sample the underlying descent, not the animated foot height or local
    // ledges. The same hill viewed broadside must leave the horizon level.
    public float RoadPitch(float yaw){
        if(Perch.HasValue)return 0;
        float s=Station;
        float run=Depth(s+7)-Depth(s-7);
        float grade=Atan2(run,14f)*Rad2Deg*Cos((yaw-Yaw(s))*Deg2Rad);
        return Clamp(grade*(grade>0?.76f:.36f),-7,19);
    }
    public override float FramingDistance(Vector3 focus){
        if(Abs(Station-Hut)>=21)return 2.43f;
        var q=Inside(focus,Hut,Door);
        float interior=Near(q.x,1.4f,6.8f,9.5f)*Fade(-2.2f,.07f,q.y)*Fade(10.1f,7.3f,q.y);
        return Lerp(2.43f,1.27f,interior);
    }
    // Sweep against the detailed house and its two elevated floors. Stones
    // are represented by their planted footprints, away from the walking line.
    public override float CameraDistance(Vector3 pivot,Vector3 dir,float distance,float radius){
        if(distance<=0)return 0;
        if(Perch is Vector3 flat){
            if(dir.y>=-.0001f)return distance;
            return Clamp((pivot.y-flat.y-radius)/-dir.y,0,distance);
        }
        dir=dir.normalized;
        bool house=Abs(Station-Hut)<23;
        if(house||Abs(Station-Bath)<18){
            if(Physics.SphereCast(pivot,radius,dir,out var hit,distance,1<<DoorLayer,QueryTriggerInteraction.Ignore))
                distance=Min(distance,Max(.08f,hit.distance-.018f));
        }
        int n=Max(1,CeilToInt(distance/.126f));
        float stride=distance/n;
        for(int i=1;i<=n;i++){
            var v=pivot+dir*(i*stride);
            float s=At(v.x,v.z,Station);
            var a=Cross(s);
            float u=Sqrt(v.x*v.x+v.z*v.z)-a.r;
            float floor=Rise(s,u,a);
            if(v.y<floor+radius&&u>=-a.l&&u<=a.h)return (i-1)*stride;
            if(Abs(s-Field)<66&&BrookField.Blocks(v,v.y-floor,radius))return (i-1)*stride;
            if(s<20){
                float headroom=4.57f-1.92f*Fade(1.94f,3.68f,Abs(u))+4*Fade(17,20,s);
                if(s< -5.9f+radius||Abs(u)+radius>3.87f+5f*Fade(17,20,s)||
                   v.y-floor+radius>headroom)return (i-1)*stride;
            }
            if(a.cave>.001f&&Hollow.Clips(s,u,v.y,radius))return (i-1)*stride;
            if(Abs(s-Ford)<10.6f&&v.y<floor+radius&&FordGap(s,u)>-.3f)return (i-1)*stride;
            if(house){
                var q=Inside(v,Hut,Door);
                if(q.y>-.06f&&q.y<7&&q.x>-4.55f&&q.x<7.5f&&v.y<Door.y+radius&&Lodge(q)>-1)return (i-1)*stride;
            }
            int cell=Clamp((int)(s/Step),0,Cells-1);
            for(int j=Max(0,cell-1);j<=Min(Cells-1,cell+1);j++)if(Lot(j).Hits(v,radius))return (i-1)*stride;
        }
        return distance;
    }
}
