using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

// Two banks and nineteen walkable cups. Position arguments
// are along the cliff, height and depth toward the shaft, in world metres.
public static class RimRoute {
    public const int Mouth=0,Low=9,Return=15,Site=5;
    // Preserve the lower crossing's IDs. The five new shelves feed into
    // the first pool. The original upper bank is now a side trail.
    public const int High=16,Basin=18,LastStep=20,Pool=1;
    public const float Start=1168,End=1262,Reach=38;
    public static int Next(int node)=>node==LastStep?Pool:node+1;
    static int Previous(int node)=>node==Pool?LastStep:node-1;
    // Sort the approach before the pool, with the uphill bank at rank zero.
    static int Order(int node)=>node>=High?node-LastStep-1:node;
    static bool Reversing(int from,int to)=>Order(to)<Order(from);
    public static int Count=>beds.Length;
    public static bool Shore(int i)=>i==Mouth||i==Return;
    public static float StationAt(int i)=>i==Return?End:i==Mouth?Start:
        i>=High?At(Seat(i).x,Seat(i).z,Start):
        Lerp(Start,End,Clamp01(Vector3.Dot(Seat(i)-Seat(0),Along(Start))/101f));
    public static Vector3 BankHook(float s)=>TerracesShape.LedgeGrip(s);

    readonly struct Crown {
        public readonly Vector3 center,axis;
        public readonly float scale,field;
        public Crown(float station,float field){
            axis=Out(station);
            center=Surface(station,2.25f-Cross(station).l);
            scale=0;
            this.field=field;
        }
        public Crown(float x,float h,float z,float scale,float degrees,float field){
            center=Stop(Site)+Along(Start)*x+Vector3.up*h-Out(Start)*z;
            axis=Along(Start)*Cos(degrees*Deg2Rad)-Out(Start)*Sin(degrees*Deg2Rad);
            this.scale=scale;
            this.field=field;
        }
    }
    static readonly Crown[] beds={
        new(Start,.16f),
        new(-3f,-4.5f,24f,0.52f,63f,0.22f),  // 1
        new(16.8f,-11.5f,35f,0.5f,55f,0.19f),  // 2
        new(20.8f,-18f,58f,0.59f,106f,0.18f),  // 3
        new(2f,-25.5f,78.5f,0.68f,1f,0.27f),  // 4
        new(20f,-20.5f,99f,0.48f,85f,0.17f),  // 5
        new(31f,-19.5f,81f,0.5f,147f,1.45f),  // 6
        new(39f,-24f,57f,0.545f,89f,0.29f),  // 7
        new(29.4f,-29f,31.7f,0.53f,97f,0.38f),  // 8
        new(42f,-33.5f,14.1f,0.63f,176f,0.28f),  // 9
        new(63.5f,-28.2f,17.6f,0.47f,48f,0.21f),  // 10
        new(64.3f,-27.5f,37f,0.51f,67f,0.545f),  // 11
        new(81f,-26.2f,58.5f,0.47f,45f,0.38f),  // 12
        new(96.5f,-24f,70.4f,0.54f,81f,0.175f),  // 13
        new(108.95f,-21.4f,51.9f,0.51f,99f,0.155f),  // 14
        new(End,.34f),
        // The upper cups bend out from the fault, skirt the existing
        // waterfall at (-44,55), then turn back toward the old pool.
        new(-94f,22f,54f,.79f,45f,.19f),
        new(-73f,15.3f,75f,.55f,39f,.26f),
        // A broad shallow between the falls, clear for the encounter.
        // Keep the outlet nearly level so the far bank cannot hide it.
        new(-48f,8.75f,84f,1.38f,2f,.17f),
        new(-22f,8.18f,71.25f,.53f,-42f,.23f),
        new(-20f,2.4f,44f,.56f,-74f,.16f)
    };
    public static Vector3 Seat(int i)=>beds[i].center;
    public static float Scale(int i)=>beds[i].scale;
    public static Vector3 Axis(int i)=>beds[i].axis;
    public static float WalkRadius(int id)=>9.11f*Scale(id);

    // Ground contact for the future descent shot. Keep the party one
    // stride inside the shallows, facing the first visible spillway.
    public static Vector3 FaultLanding=>Seat(High)+
        Vector3.ProjectOnPlane(Link(High,Next(High)).Target-Seat(High),Vector3.up).normalized*
        (WalkRadius(High)-1.44f);

    // Each side has a real grip. Choose one of the two open mouths on the
    // target crown, keeping hands clear of its spillways and raised lip.
    public readonly struct Leg {
        public readonly int from,to;
        public readonly Vector3 Target,B,Inward;
        public bool Valid=>from!=to;
        public Vector3 A=>Seat(from);
        public float Rise=>Max(0,B.y-A.y);
        public float field=>beds[to].field;
        public float Cost=>Journey.Load(4,Rise,field);
        public int FieldBand=>field<.35f?0:field<1?1:2;
        public int LoadBand=>Cost<30?0:Cost<75?1:2;
        public float Frequency=>.175f+.33f*field+.27f*SmoothStep(0,1,InverseLerp(.27f,.385f,field));
        internal Leg(int a,int b){
            from=a;to=b;
            Vector3 n=Axis(b);
            if(Shore(b)){
                Inward=n;B=Seat(b);Target=BankHook(StationAt(b));
            }else{
                var towards=Vector3.ProjectOnPlane(Seat(b)-Seat(a),Vector3.up).normalized;
                if(Vector3.Dot(n,towards)<0)n=-n;
                Inward=Vector3.RotateTowards(n,towards,12*Deg2Rad,0).normalized;
                Target=Seat(b)-Inward*(11.39f*Scale(b))+Vector3.up*.006f;
                // Let the run-out from the vault carry across the shallows
                // before a drop. The next crown clears the near lip in view.
                // At a choice stop short, leaving both shelves in sight.
                bool back=Reversing(a,b)&&b!=High;
                int next=back?Previous(b):Next(b);
                bool fork=back?(b==6||b==11):(b==4||b==9);
                var d=Seat(next)-Seat(b);
                // Stop on the arrival side and give control back before the
                // centre of the basin. No automatic sprint through the clearing.
                if(b==Basin)B=Seat(b)-Inward*(WalkRadius(b)*.46f);
                else if(!fork&&d.y<-.5f)
                    B=Seat(b)+Vector3.ProjectOnPlane(d,Vector3.up).normalized*
                        Min(WalkRadius(b)-1.68f,1.4f-.19f*d.y);
                else B=Seat(b)-Inward*Min(WalkRadius(b)-1.55f,2.4f);
            }
        }
    }
    static readonly Leg[] edges=Connect();
    static Leg[] Connect(){
        // The two chord edges skip one shelf each. All links are reversible
        // without unlocking anything or having used them in either direction.
        var list=new Leg[(Return+2+LastStep-High+1)*2];
        int n=0;
        void Pair(int a,int b){list[n++]=new(a,b);list[n++]=new(b,a);}
        for(int i=Mouth;i<Return;i++)Pair(i,i+1);
        for(int i=High;i<=LastStep;i++)Pair(i,Next(i));
        Pair(4,6);
        Pair(9,11);
        return list;
    }
    public static System.ReadOnlySpan<Leg> Edges=>edges;
    public static Leg Link(int from,int to){
        foreach(var e in edges)if(e.from==from&&e.to==to)return e;
        return default;
    }
    public static bool NearDoor(int bank,Vector3 p,float s)=>
        Abs(s-StationAt(bank))<6&&Vector3.Distance(p,Seat(bank))<=4.7f;
    public static int Origin(int cup,float s)=>cup>0?cup:(s>(Start+End)*.5f?Return:Mouth);
    public static bool Allowed(int node,Leg link,int hero,Vector3 p,float s){
        if(!link.Valid||node!=link.from)return false;
        if(Shore(node)?!NearDoor(node,p,s):Vector3.Distance(p,Seat(node))>WalkRadius(node)+.12f)return false;
        if(hero!=1&&!(hero==0&&link.Rise>.01f))return false;
        return (link.Target-p).sqrMagnitude<=Reach*Reach;
    }
    public static float YawOf(Vector3 d)=>Atan2(d.x,d.z)*Rad2Deg;
    // Frame both choices together at a fork. Returning along the chain
    // faces the previous section, so every reverse hop remains discoverable.
    public static Vector3 Sight(int node,Vector3 feet,bool reverse=false){
        Vector3 sum=default;
        foreach(var e in edges){
            if(e.from!=node||Reversing(e.from,e.to)!=reverse)continue;
            if(node==Pool&&e.to==Mouth)continue;
            sum+=(e.Target-feet).normalized;
        }
        return sum.normalized;
    }
    public static float ViewPitch(Vector3 sight)=>Clamp(10-Asin(Clamp(sight.y,-1,1))*Rad2Deg,-11,43);
    public static float EntryYaw=>YawOf(Sight(0,Stop(Site)));
    public static float EntryPitch=>38;
    public static void FrameLanding(Leg leg,out float yaw,out float pitch,out float range){
        if(Shore(leg.to)){
            yaw=Yaw(StationAt(leg.to))+(leg.to==Mouth?180:0);
            pitch=13;range=4.12f;return;
        }
        FrameCup(leg.to,leg.B,leg.to!=High&&Reversing(leg.from,leg.to),out yaw,out pitch,out range);
    }
    public static void FrameCup(int node,Vector3 feet,bool back,out float yaw,out float pitch,out float range){
        var sight=Sight(node,feet,back);
        range=4.12f;
        yaw=YawOf(sight);
        pitch=ViewPitch(sight);
        if(sight.y>-.013f)return;
        // Keep the next far lip above the near bank. Leave headroom for
        // the marker and avoid pointing the camera into the water.
        var drop=Link(node,back?Previous(node):Next(node)).Target-feet;
        float run=Vector3.ProjectOnPlane(drop,Vector3.up).magnitude;
        float h=Max(0,-drop.y);
        range=node==Basin?6.85f:Clamp(4.48f+.37f*(h-2),4.25f,6.85f);
        // On the opening steps keep the next halo just above the
        // leader's silhouette, within easy reach of the centre.
        float margin=node==Basin?12f:node>=High?10.65f:18.6f;
        for(int i=0;i<4;i++){
            float t=pitch*Deg2Rad;
            pitch=Min(56f,margin+Rad2Deg*Atan2(.725f+h+range*Sin(t),run+range*Cos(t)));
        }
    }
}
