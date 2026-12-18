// Compare the final C# geometry to the recorded unmodified terrain. No
// render textures, native Camera or editor process are needed.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

public static class OrbitBackdropProbe {
    const string Folder="Proof/OrbitBackdrop/";
    static readonly TrailGround ground=new TrailGround();
    static Grove west,north;
    static int target,missed,sky,coveredSky;
    static void Check(bool ok,string item){if(!ok)throw new InvalidDataException(item);}

    sealed class Grove {
        struct Face{public Vector3 a,u,v,n;}
        struct Box{public Vector3 lo,hi;}
        const int Strip=32;
        readonly Face[] faces;
        readonly Box[] boxes;

        public Grove(string label,OrbitBackdropGrove mesh){
            var p=mesh.points;
            var t=mesh.triangles;
            int n=p.Count;
            Check(n>0&&mesh.normals.Count==n&&mesh.bark.Count==n&&mesh.ambient.Count==n&&mesh.pigment.Count==n,label+" attributes");
            for(int i=0;i<n;i++)Check(Abs(mesh.normals[i].sqrMagnitude-1)<.001f&&
                float.IsFinite(p[i].sqrMagnitude)&&mesh.bark[i].z==35,label+" vertex "+i);
            var edges=new HashSet<(int,int)>();
            void Edge(int i,int j){Check(edges.Add((i,j)),label+" repeated oriented edge");}
            faces=new Face[t.Count/3];
            boxes=new Box[(faces.Length+Strip-1)/Strip];
            for(int i=0;i<faces.Length;i++){
                int a=t[i*3],b=t[i*3+1],c=t[i*3+2];
                Edge(a,b);Edge(b,c);Edge(c,a);
                var f=new Face{a=p[a],u=p[b]-p[a],v=p[c]-p[a]};
                f.n=Vector3.Cross(f.u,f.v);
                Check(f.n.sqrMagnitude>1e-14f&&Vector3.Dot(f.n,mesh.normals[a]+mesh.normals[b]+mesh.normals[c])>0,label+" winding "+i);
                faces[i]=f;
                ref var box=ref boxes[i/Strip];
                if(i%Strip==0)box.lo=box.hi=p[a];
                for(int j=0;j<3;j++){
                    box.lo=Vector3.Min(box.lo,p[t[3*i+j]]);
                    box.hi=Vector3.Max(box.hi,p[t[3*i+j]]);
                }
            }
            foreach(var entry in edges)Check(edges.Contains((entry.Item2,entry.Item1)),label+" open boundary");
            Console.WriteLine($"{label} {n} vertices / {faces.Length} triangles / complete edge pairs.");
        }
        static float Inverse(float x)=>Abs(x)<1e-9f?1e12f:1/x;
        public float Hit(Vector3 eye,Vector3 f,float limit){
            Vector3 inv=new Vector3(Inverse(f.x),Inverse(f.y),Inverse(f.z));
            for(int k=0;k<boxes.Length;k++){
                var b=boxes[k];
                var a=Vector3.Scale(b.lo-eye,inv);var z=Vector3.Scale(b.hi-eye,inv);
                var low=Vector3.Min(a,z);var high=Vector3.Max(a,z);
                if(Max(Max(low.x,low.y),Max(low.z,.04f))>Min(Min(high.x,high.y),Min(high.z,limit)))continue;
                int end=Min((k+1)*Strip,faces.Length);
                for(int j=k*Strip;j<end;j++){
                    ref var tri=ref faces[j];
                    float rate=Vector3.Dot(f,tri.n);
                    if(Abs(rate)<1e-12f)continue;
                    var offset=eye-tri.a;
                    float d=-Vector3.Dot(offset,tri.n)/rate;
                    if(d<=.04f||d>=limit)continue;
                    var q=offset+f*d;
                    float u=Vector3.Dot(Vector3.Cross(q,tri.v),tri.n);
                    float v=Vector3.Dot(Vector3.Cross(tri.u,q),tri.n);
                    float norm=tri.n.sqrMagnitude,slack=norm*.000002f;
                    if(u>=-slack&&v>=-slack&&u+v<=norm+slack)limit=d;
                }
            }
            return limit;
        }
    }
    static float Added(Vector3 p,Vector3 f,float limit)=>north.Hit(p,f,west.Hit(p,f,limit));

    // Angular samples deliberately extend outside each frame. Count gaps
    // in the two measured cross sections and audit high sky independently.
    static void Window(StreamWriter output,string name,int frame,Vector3 eye){
        int waist=0,crown=0,side=0,fork=0;
        int clear=0,open=0,remaining=0,high=0,lost=0,extra=0;
        for(float yaw=255;yaw<=375;yaw+=.5f)for(float angle=-12;angle<=40;angle+=.5f){
            float y=Deg2Rad*yaw,a=Deg2Rad*angle;
            var f=new Vector3(Sin(y)*Cos(a),Sin(a),Cos(y)*Cos(a));
            if(ground.CameraDistance(eye,f,150,0)<149.9999f)continue;
            clear++;
            bool hit=Added(eye,f,150)<149.9999f;
            // Re-test both trunk gaps and the small angular slivers beside
            // them. Use fixed world sections, independent of the new mesh.
            bool gap=false;
            if(f.x<-.2f){
                Vector3 q=eye+f*((-54-eye.x)/f.x);
                if(q.z>15&&q.z<32&&q.y<32){waist++;gap=true;}
                if(q.z> -12&&q.z<0&&q.y<25){side++;gap=true;}
                if(q.z>35&&q.z<50&&q.y<36){fork++;gap=true;}
            }
            if(f.z>.2f){
                Vector3 q=eye+f*((59-eye.z)/f.z);
                if(q.x> -40&&q.x< -24&&q.y<26){crown++;gap=true;}
            }
            if(gap){open++;if(!hit)remaining++;}
            else if(hit)extra++;
            if(angle>27){high++;if(hit)lost++;}
        }
        output.WriteLine($"{name},{frame},{clear},{open},{remaining},{high},{lost},{extra},{waist},{crown},{side},{fork}");
        if(name!="lip")Check(open>0,"Missing aperture reference at "+name+" "+frame);
        target+=open;missed+=remaining;sky+=high;coveredSky+=lost;
    }

    static void Frame(StreamWriter output,string name,int frame,Vector3 eye,Vector3 forward,float fov){
        const int Width=80,Height=45;
        var right=Vector3.Cross(Vector3.up,forward).normalized;
        var up=Vector3.Cross(forward,right);
        float scale=Tan(fov*Deg2Rad*.5f)/(.5f*Height);
        int changed=0,open=0;
        float nearest=150;
        for(int x=0;x<Width;x++)for(int y=0;y<Height;y++){
            Vector3 ray=forward+scale*((x+.5f-Width*.5f)*right+(y+.5f-Height*.5f)*up);
            var f=ray.normalized;
            float far=ray.magnitude*150;
            float d=Added(eye,f,far);
            if(d>=far)continue;
            float before=ground.CameraDistance(eye,f,far,0);
            if(before<=d)continue;
            changed++;if(before>=far-.0001f)open++;
            nearest=Min(nearest,d);
        }
        output.WriteLine($"{name},{frame},{Width*Height},{changed},{open},{nearest:F3}");
        Check(nearest>20,"Unexpected foreground replacement at "+name+" "+frame);
    }


    // Scan the playable grid through the same camera arm. Changing a ray
    // that originally escaped upwards would make the canopy look closed.
    static void Bank(Camera lens,OrbitRig rig){
        int positions=0,views=0,tested=0,changed=0,beforeOpen=0,highOpen=0,lost=0;
        float nearest=150,maxElevation=-90;
        using var detail=new StreamWriter(Folder+"bank.csv");
        detail.WriteLine("x,z,yaw,eye_x,eye_y,eye_z,changed,open_changed,changed_high_sky,nearest_m_cap150");
        for(float x=-14;x<=3;x+=.75f)for(float z=-9;z<=7;z+=.75f){
            var feet=new Vector3(x,ground.Height(x,z),z);
            if(!ground.CanStand(feet))continue;
            positions++;
            for(float yaw=270;yaw<=330;yaw+=30){
                views++;
                rig.Reset(feet,yaw);
                for(int i=0;i<14;i++)rig.Step(feet,default,yaw,new Vector2(0,i==0?-25:0),0,.12f);
                float h=lens.aim.yaw*Deg2Rad,a=-lens.aim.down*Deg2Rad;
                Vector3 forward=new Vector3(Sin(h)*Cos(a),Sin(a),Cos(h)*Cos(a));
                var right=Vector3.Cross(Vector3.up,forward).normalized;
                var up=Vector3.Cross(forward,right);
                const int w=48,r=27;
                float scale=Tan(lens.fieldOfView*Deg2Rad*.5f)/(.5f*r),closest=150;
                int count=0,holes=0,covered=0;
                for(int col=0;col<w;col++)for(int row=r/3;row<r;row++){
                    var ray=forward+scale*((col+.5f-w*.5f)*right+(row+.5f-r*.5f)*up);
                    var f=ray.normalized;
                    float limit=ray.magnitude*150;
                    float d=Added(lens.eye,f,limit);
                    bool high=f.y>Sin(Deg2Rad*27);
                    tested++;
                    if(!high&&d>=limit)continue;
                    float origin=ground.CameraDistance(lens.eye,f,limit,0);
                    bool open=origin>=limit-.0001f;
                    if(high&&open)highOpen++;
                    if(d>=origin)continue;
                    closest=Min(closest,d);
                    count++;
                    if(open)holes++;
                    if(open&&high)covered++;
                    maxElevation=Max(maxElevation,Asin(f.y)*Rad2Deg);
                }
                if(count==0)continue;
                nearest=Min(nearest,closest);
                changed+=count;beforeOpen+=holes;lost+=covered;
                detail.WriteLine($"{x},{z},{yaw},{lens.eye.x:F4},{lens.eye.y:F4},{lens.eye.z:F4},{count},{holes},{covered},{closest:F3}");
            }
        }
        Console.WriteLine($"Bank {positions} stations / {views} views / {tested} rays. {changed} changed, {beforeOpen} open. Closest {nearest:F2} m, highest {maxElevation:F2} degrees, high sky covered {lost}/{highOpen}.");
        Check(views>0&&changed>0&&nearest>20&&lost==0,"Bank coverage regression");
    }

    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        west=new Grove("West",OrbitBackdropGrove.West());north=new Grove("North",OrbitBackdropGrove.North());
        using var windows=new StreamWriter(Folder+"windows.csv");
        using var frames=new StreamWriter(Folder+"frames.csv");
        windows.WriteLine("view,frame,open_angular_rays,target_original,target_remaining,upper_sky_original,upper_sky_covered,other_covered,west_waist,north_stem,west_side,north_fork");
        frames.WriteLine("view,frame,samples,changed,originally_open,closest_change_m_cap150");
        foreach(var path in OrbitSurvey.Paths)for(int k=0;k<3;k++){
            path.At(.5f*k,out var eye,out var forward);
            Frame(frames,path.name,90*k,eye,forward,path.vertical);
            if(path.name=="west"||path.name=="outer"||path.name=="crest"||path.name=="lip")
                Window(windows,path.name,90*k,eye);
        }
        var lens=new Camera{aspect=16f/9};
        var rig=new OrbitRig(lens,ground);
        for(int k=0;k<3;k++){
            float x=new[]{-12.7f,-12.4f,-11.2f}[k],z=k==2?-6.38f:-5.78f;
            float yaw=new[]{287.3f,317.1f,320.94f}[k];
            var feet=new Vector3(x,ground.Height(x,z),z);
            Check(ground.CanStand(feet),"Unreachable station "+k);
            rig.Reset(TrailGround.Spawn,yaw);
            for(int i=0;i<30;i++)rig.Step(feet,default,yaw,new Vector2(0,i==0?-22:0),0,.05f);
            float y=lens.aim.yaw*Deg2Rad,a=-lens.aim.down*Deg2Rad;
            var forward=new Vector3(Sin(y)*Cos(a),Sin(a),Cos(y)*Cos(a));
            Frame(frames,"play",k,lens.eye,forward,lens.fieldOfView);
            Window(windows,"play",k,lens.eye);
        }
        Bank(lens,rig);
        Console.WriteLine($"Target rays {target}, remaining {missed}, changed high sky {coveredSky} / {sky}.");
        Check(target>0&&missed==0&&coveredSky==0,"Target gap or high sky regression");
    }
}
