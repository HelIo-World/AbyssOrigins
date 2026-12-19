// Offline planning sweep. No Unity load, colliders or draw calls here.
using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

public readonly struct Quaternion {
    readonly UnityEngine.Quaternion q;
    Quaternion(float yaw) {
        double angle=yaw*Math.PI/360;
        q=new UnityEngine.Quaternion(0,(float)Math.Sin(angle),0,(float)Math.Cos(angle));
    }
    public static Quaternion Euler(float x,float y,float z) {
        if(x!=0||z!=0)throw new InvalidDataException("Expected a yaw");
        return new Quaternion(y);
    }
    public static Vector3 operator *(Quaternion a,Vector3 p)=>a.q*p;
    public static implicit operator UnityEngine.Quaternion(Quaternion a)=>a.q;
}
public sealed partial class Ornaments {
    static readonly Dictionary<string,float[]> metrics=new();
    static void Register(Form f) {
        float[] m=metrics[f.id];
        f.threshold=m[0];f.high=(int)m[1];f.low=(int)m[2];
        f.focus=new Vector3(m[3],m[4],m[5]);
        var a=new Vector3(m[6],m[7],m[8]);var b=new Vector3(m[9],m[10],m[11]);
        f.bounds=new Bounds(.5f*(a+b),b-a+Vector3.one*.247f);
    }
    static float Distance(Bounds b,Vector3 p) {
        Vector3 v=p-b.center;var e=b.extents;
        v.x=Max(Abs(v.x)-e.x,0);v.y=Max(Abs(v.y)-e.y,0);v.z=Max(Abs(v.z)-e.z,0);
        return v.sqrMagnitude;
    }
    public static Matrix4x4 Pose(Vector3 p,float a,float k) {
        var m=Matrix4x4.identity;
        m.m00=m.m22=Cos(a*Deg2Rad)*k;
        m.m02=Sin(a*Deg2Rad)*k;m.m20=-m.m02;m.m11=k;
        m.m03=p.x;m.m13=p.y;m.m23=p.z;
        return m;
    }
    struct Clip {
        public Vector3 n,extent;
        public float d;
        public Vector3 normal=>n;
        public float GetDistanceToPoint(Vector3 p)=>Vector3.Dot(p,n)-d;
        public Clip(Vector3 eye,Vector3 normal,float offset=0) {
            n=normal.normalized;extent=new Vector3(Abs(n.x),Abs(n.y),Abs(n.z));d=Vector3.Dot(eye,n)+offset;
        }
    }
    static bool InFrame(Clip[] clip,Bounds b) {
        foreach(Clip p in clip)if(Vector3.Dot(b.center,p.n)+Vector3.Dot(p.extent,b.extents)<p.d)return false;
        return true;
    }
    void Frustum(Vector3 eye,Vector3 look,float fov,float aspect){
        var n=look.normalized;
        var x=Vector3.Cross(Vector3.up,n).normalized;
        var y=Vector3.Cross(n,x);
        float t=Tan(.5f*fov*Deg2Rad);
        // Lateral planes first, as in GeometryUtility.CalculateFrustumPlanes.
        planes[0]=new Clip(eye,n*(t*aspect)+x);planes[1]=new Clip(eye,n*(t*aspect)-x);
        planes[2]=new Clip(eye,n*t+y);planes[3]=new Clip(eye,n*t-y);
        planes[4]=new Clip(eye,n,.03f);planes[5]=new Clip(eye,-n,-320f);
    }

    static int Main(string[] args) {
        System.Threading.Thread.CurrentThread.CurrentCulture=System.Globalization.CultureInfo.InvariantCulture;
        foreach(string line in File.ReadLines(args[0])){
            string[] values=line.Split(' ');
            float[] m=new float[values.Length-1];
            for(int j=1;j<values.Length;j++)m[j-1]=float.Parse(values[j]);
            metrics.Add(values[0],m);
        }
        BrookField.Load();
        var ground=new FourthGround(0);
        var walker=new Ornaments(null,null,ground);
        // Check the rotated clearing and the added crystal shoulders using 
        // the actual production movement and planting API, before sampling.
        int checks=0;
        float outer=0;
        var yard=new FourthGround(Hut);
        var cave=new FourthGround(Cave);
        for(int i=0;i<40;i++)foreach(float radius in new[]{0,.57f,.985f,1.74f}){
            float angle=PI*2*i/40;
            float a=1.62f*radius*Cos(angle),b=1.14f*radius*Sin(angle);
            var p=Local(Door,Hut,.2f+.970296f*a-.241922f*b,23.4f+.241922f*a+.970296f*b);
            int soil=yard.Soil(p.x,p.z,out float height,out float density);
            // Understory leaves natural gaps outside the memorial. Keep the pad clear at every sample.
            if(radius>1)outer+=density;
            if(soil!=4||radius<=1&&density>.0001f)
                throw new InvalidDataException($"Memorial sample {i} at r={radius}: soil {soil}, density {density}");
            checks++;
        }
        var test=Surface(Cave+1.58f,-3.7f);
        if(cave.Clearance(test.x,test.z)>-.15f)throw new InvalidDataException("Crystal collision lost");
        for(int i=-220;i<=220;i++){
            var p=Surface(Cave+i*.153f);
            // The narrowest planted shoulder before the shorter route was 0.673 m.
            if(cave.Clearance(p.x,p.z)<.67f)throw new InvalidDataException($"Crystal aisle at {i} gap={cave.Clearance(p.x,p.z)}");
        }
        if(outer/40<.5f)throw new InvalidDataException($"Memorial outer ring coverage {outer/40:F4}");
        Console.WriteLine($"Memorial {checks} soil probes, 441 central crystal clearance checks and 1 root check");
        using var spots=new StreamWriter(args[1]);
        using var placements=new StreamWriter(args[2]);
        using var track=new BinaryWriter(File.Create(args[3]));
        int checkedStands=0;
        for(int cell=0;cell<Cells;cell++){
            walker.Shift(cell);
            var page=walker.Slot(cell);
            for(int j=0;j<page.count;j++){
                var item=page.items[j];
                var m=item.matrix;
                var shape=item.art.bounds;
                for(int side=0;side<8;side++){
                    var corner=new Vector3((side&1)==0?shape.min.x:shape.max.x,
                        (side&2)==0?shape.min.y:shape.max.y,(side&4)==0?shape.min.z:shape.max.z);
                    var world=m.MultiplyPoint3x4(corner);
                    if(Distance(item.box,world)>1e-6f||Distance(page.box,world)>1e-6f)
                        throw new InvalidDataException($"Clipped {item.art.id} crown at {cell}");
                }
                var p=new Vector3(m.m03,m.m13,m.m23);
                float t=At(p.x,p.z,cell*Step+16);
                float groundY=FloorAt(p.x,p.z,t);
                placements.WriteLine($"{cell} {j} {item.art.id} {p.x:R} {p.y:R} {p.z:R} {m.m00:R} {m.m02:R} {m.m11:R} {m.m20:R} {m.m22:R} {t:R} {groundY:R} {Cross(t).h:R} {Cross(t).l:R} {Cross(t).r:R} {(cell==Cells-1?CoastReach:Reach)} {item.range:R} {m.m01:R} {m.m21:R}");
                checkedStands++;
            }
            for(int i=0;i<Step;i++){
                float s=cell*Step+i;
                for(int u=0;u<4;u++){
                    var point=Surface(s+.25f*u);
                    track.Write(point.x);track.Write(point.y);track.Write(point.z);
                }
                var feet=Surface(s);ground.Follow(feet);
                if(i%4!=0)continue;
                var right=Out(s);var forward=Along(s);
                for(int j=0;j<8;j++){
                    var dir=forward*Cos(j*PI/4)+right*Sin(j*PI/4);
                    var eye=feet+Vector3.up*1.85f-dir*3.28f;
                    walker.Observe(eye,dir-Vector3.up*.178f,53,16f/9);
                    spots.WriteLine($"{s} {j} {walker.LastTriangles} {walker.LastShadowTriangles} {walker.LastDraws} {walker.LastVisible} {walker.LastNear} {walker.Streamed}");
                }
            }
        }
        // Trace the doorway, bedroom and gallery from the Grove camera sheet.
        int main=walker.Frames;
        walker.Shift(Hut/Step);
        walker.inside=true;
        walker.ground.Follow(Surface(Length-1));
        while(walker.ground.Station>Hut+390)walker.ground.Follow(Surface(walker.ground.Station-360));
        walker.ground.Follow(Door);
        void Room(Vector3 a,Vector3 b,float fov){
            Vector3 LocalPoint(Vector3 p)=>Local(Door,Hut,p.x,p.z,p.y);
            walker.Observe(LocalPoint(a),LocalPoint(b)-LocalPoint(a),fov,724f/413);
            if(walker.LastNear<1||walker.LastTriangles<355000)throw new InvalidDataException("Interior missed its master detail");
            Console.WriteLine($"Lodge colour {walker.LastTriangles} shadows {walker.LastShadowTriangles} near {walker.LastNear}");
        }
        Room(new Vector3(0,.81f,-.74f),new Vector3(0,.92f,4.71f),73);
        Room(new Vector3(-.48f,1.19f,3.61f),new Vector3(-3.41f,.96f,3.35f),72);
        Room(new Vector3(1.5f,1.14f,3.55f),new Vector3(3.82f,1,3.84f),78);
        Console.WriteLine($"Ornaments: {main} view estimates, peak {walker.MaximumCost}, {checkedStands} placements.");
        return 0;
    }
}
