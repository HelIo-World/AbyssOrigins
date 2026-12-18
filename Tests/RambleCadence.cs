// Offline-only adapter for RambleCadence.py. No Unity player or editor runs.
// Engine vectors and math come from the installed player assemblies. The
// following wrappers replace calls whose implementations are native-only.
using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;

public struct Quaternion {
    public UnityEngine.Quaternion q;
    public Quaternion(UnityEngine.Quaternion value){q=value;}
    public static Quaternion identity=>new Quaternion(UnityEngine.Quaternion.identity);
    public static Quaternion operator *(Quaternion a,Quaternion b)=>new Quaternion(a.q*b.q);
    public static Vector3 operator *(Quaternion a,Vector3 b)=>a.q*b;
    public static Quaternion Inverse(Quaternion a)=>Make(-a.q.x,-a.q.y,-a.q.z,a.q.w);
    static Quaternion Make(float x,float y,float z,float w)=>new Quaternion(new UnityEngine.Quaternion(x,y,z,w));
    static Quaternion Axis(Vector3 axis,float angle){
        angle*=Deg2Rad*.5f; axis*=Sin(angle);
        return Make(axis.x,axis.y,axis.z,Cos(angle));
    }
    public static Quaternion Euler(Vector3 v)=>Euler(v.x,v.y,v.z);
    public static Quaternion Euler(float x,float y,float z)=>Axis(Vector3.up,y)*Axis(Vector3.right,x)*Axis(Vector3.forward,z);
    public static Quaternion FromToRotation(Vector3 a,Vector3 b){
        a.Normalize();b.Normalize();
        Vector3 axis=Vector3.Cross(a,b);float w=1+Vector3.Dot(a,b);
        float norm=Sqrt(axis.sqrMagnitude+w*w);
        if(norm<1e-6f)throw new ArithmeticException("Degenerate limb");
        return Make(axis.x/norm,axis.y/norm,axis.z/norm,w/norm);
    }
    public static Quaternion LookRotation(Vector3 ahead,Vector3 up){
        var z=ahead.normalized;
        var x=Vector3.Cross(up,z).normalized;
        var y=Vector3.Cross(z,x);
        float sum=x.x+y.y+z.z;
        if(sum>0){
            float d=2*Sqrt(sum+1);
            return Make((y.z-z.y)/d,(z.x-x.z)/d,(x.y-y.x)/d,.25f*d);
        }
        if(x.x>y.y&&x.x>z.z){
            float d=2*Sqrt(1+x.x-y.y-z.z);
            return Make(.25f*d,(x.y+y.x)/d,(x.z+z.x)/d,(y.z-z.y)/d);
        }
        if(y.y>z.z){
            float d=2*Sqrt(1+y.y-x.x-z.z);
            return Make((x.y+y.x)/d,.25f*d,(y.z+z.y)/d,(z.x-x.z)/d);
        }
        float h=2*Sqrt(1+z.z-x.x-y.y);
        return Make((x.z+z.x)/h,(y.z+z.y)/h,.25f*h,(x.y-y.x)/h);
    }
    public static Quaternion Slerp(Quaternion a,Quaternion b,float u){
        float co=UnityEngine.Quaternion.Dot(a.q,b.q);
        float ra=1-u,rb=u;
        if(Abs(co)<.99999f){
            float theta=Acos(Abs(co));ra=Sin((1-u)*theta)/Sin(theta);rb=Sin(u*theta)/Sin(theta);
        }
        rb*=Sign(co);
        return Make(ra*a.q.x+rb*b.q.x,ra*a.q.y+rb*b.q.y,ra*a.q.z+rb*b.q.z,ra*a.q.w+rb*b.q.w);
    }
}

public struct Matrix4x4 {
    UnityEngine.Matrix4x4 m;
    public float this[int i,int j]=>m[i,j];
    public Vector3 MultiplyPoint3x4(Vector3 v)=>m.MultiplyPoint3x4(v);
    public static Matrix4x4 TRS(Vector3 p,Quaternion r,Vector3 scale){
        if(scale!=Vector3.one)throw new InvalidOperationException("Unexpected scale");
        var m=new UnityEngine.Matrix4x4(r*Vector3.right,r*Vector3.up,r*Vector3.forward,new Vector4(p.x,p.y,p.z,1));
        return new Matrix4x4{m=m};
    }
}

public class MonoBehaviour { public Transform transform=new Transform(); }
public class TravelerDetail {}
public class Transform {
    public Vector3 position,eulerAngles,localPosition;
    public Quaternion rotation,localRotation;
    public static implicit operator bool(Transform t)=>t!=null;
    public Vector3 TransformPoint(Vector3 p)=>position+rotation*p;
    public void SetPositionAndRotation(Vector3 p,Quaternion q){
        position=p;rotation=q;
        Vector3 f=q*Vector3.forward;
        eulerAngles=new Vector3(0,Repeat(Atan2(f.x,f.z)*Rad2Deg,360),0);
    }
    public void SetLocalPositionAndRotation(Vector3 p,Quaternion q){localPosition=p;localRotation=q;}
}

public class MeshRenderer {
    public static implicit operator bool(MeshRenderer m)=>m!=null;
    public void SetPropertyBlock(MaterialPropertyBlock b){}
}
public static class Shader { public static int PropertyToID(string s)=>s.GetHashCode(); }
public class MaterialPropertyBlock {
    public void SetFloat(int id,float f){}
    public void SetMatrixArray(int id,Matrix4x4[] data){}
    public void SetVector(int id,Vector4 v){}
}

public sealed partial class Wayfarer {
    // The instrumented copy increments only these counters. This separates a
    // loaded foot from one that finished a whole step inside one slow draw.
    public int starts;
    public void MarkStart(int side){starts|=side<0?1:2;}
    float TrailingHeel(TrackFoot foot,int j,TrailGround ground){
        if(foot.swinging||(starts&(j==Minus?1:2))==0)return 0;
        // Probe the displayed heel against this frame's fully planted pose.
        var baseFoot=Fit(foot,transform.position,Quaternion.Inverse(transform.rotation),ground,out var axis);
        var heel=new Vector3(0,-.06f,.047f);
        return At(j+2,bind[j+2]+heel).y-(baseFoot.goal+axis*heel).y;
    }
    public void Log(BinaryWriter b,TrailGround ground){
        b.Write((float)starts);b.Write(ramble.clock);b.Write(ramble.due);
        b.Write((float)ramble.next);b.Write(ramble.pace);b.Write(ramble.run);
        b.Write(ramble.left.elapsed);b.Write(ramble.right.elapsed);
        b.Write(ramble.left.span);b.Write(ramble.right.span);
        b.Write(TrailingHeel(ramble.left,Minus,ground));b.Write(TrailingHeel(ramble.right,Plus,ground));
        for(int i=0;i<Count;i++)for(int r=0;r<3;r++)for(int c=0;c<4;c++)b.Write(palette[i][r,c]);
        for(int i=0;i<4;i++)b.Write(expression[i]);
    }
}

public sealed partial class GalleryWalk {
    sealed class Session {
        public TrailGround ground;
        public TrailMotor motor;
        public Heading orbit=new Heading();
        public float greet=-1,blend,clock;
    }
    sealed class Heading {
        public float Yaw;
        public void Step(Vector3 p,Vector3 v,float yaw,Vector2 turn,float zoom,float dt){Yaw+=turn.x;}
    }
    sealed class View {
        public float time;
        public void Apply(){}
    }
    Session outing=new Session();
    Wayfarer actor=new Wayfarer();
    View focus=new View();
    float elapsed;
    bool Exploring=>true;
    bool Greeting=>outing.greet>=0;
    bool studio=false,paused=false;

    // RambleCadence.py injects verbatim outdoor control methods and the
    // actual bind table here, taken from the working project's source files.
    // @@OUTDOOR@@

    GalleryWalk(TrailGround ground,Vector3 at,float yaw,float heading){
        if(!ground.CanStand(at))throw new ArgumentException("Unknown stand "+at);
        outing.motor=new TrailMotor(ground);
        outing.motor.Reset(at,yaw);
        outing.ground=ground;
        outing.orbit.Yaw=heading;
        actor.body=new MeshRenderer();actor.contour=new MeshRenderer();
        actor.joints=new Transform[Wayfarer.Count];
        for(int i=0;i<Wayfarer.Count;i++)actor.joints[i]=new Transform();
        // @@BIND@@
        actor.ResetRoam();
        PoseOutdoor(0,0);
    }
    void Sample(BinaryWriter b){
        var p=actor.transform.position;
        b.Write(p.x);b.Write(p.y);b.Write(p.z);
        b.Write(actor.transform.eulerAngles.y);
        b.Write(outing.motor.Velocity.magnitude);
        b.Write(actor.LeftPlanted?1f:0f);b.Write(actor.RightPlanted?1f:0f);
        b.Write(actor.footL.lift);b.Write(actor.footR.lift);
        b.Write(actor.highestMiss);b.Write(outing.greet);b.Write(outing.blend);b.Write(actor.blush);
        actor.Log(b,outing.ground);
    }
    public static void Main(string[] args){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var input=new BinaryReader(File.OpenRead(args[0]));
        using var b=new BinaryWriter(new BufferedStream(Console.OpenStandardOutput(),128*1024));
        var ground=new TrailGround();
        int count=input.ReadInt32();
        for(int ix=0;ix<count;ix++){
            Vector3 at=new Vector3(input.ReadSingle(),0,input.ReadSingle());
            var a=new GalleryWalk(ground,at,input.ReadSingle(),input.ReadSingle());
            int frames=input.ReadInt32();
            a.Sample(b);
            for(int i=0;i<frames;i++){
                var move=new Vector2(input.ReadSingle(),input.ReadSingle());
                int action=input.ReadInt32();
                float dt=input.ReadInt32()/300f;
                if((action&2)!=0)a.BeginGesture();
                a.actor.starts=0;
                a.Drive(move,(action&1)!=0,Vector2.zero,0,dt);
                a.Sample(b);
            }
        }
    }
}
