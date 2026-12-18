using System;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

// Directed pressure checks. Position is chosen only once at the start,
// including for a sweep from rest close to a wall or stair support.
public static partial class WalkSurvey{
    static StreamWriter swings,places,capture;
    static void Arrive(int id,int i){
        Vector3 start=Stop(i);
        float s=Clamp(Book[i].s,2,Length-2);
        Place(id,s,start,Bearing(i));ShotTag="held forward";
        for(int f=0;f<90;f++)StepInput(Vector2.up,true,1f/30,default);
        for(int f=0;f<9;f++)StepInput(default,false,1f/30,default);
        Vector3 at=motor.Position;
        float facing=orbit.Yaw;
        places.WriteLine($"{id}\t{i}\t{Book[i].english}\t{facing:F1}\t{Flat(start,at):F3}\t{gap:F3}\t{Row(at)}");
        To(start,"held return",false);
        Check(Abs(motor.Position.y-start.y)<.095f,"unexpected stop elevation");
        stops++;
    }
    static void Grove(int id,bool run){
        Place(id,Hut,Stop(Home),Yaw(Hut)+90);
        Vector3 P(float x,float z)=>Local(Door,Hut,x,z);
        void Gate(float x,float z,string tag)=>To(P(x,z),tag,run);
        Gate(0,4.2f,"entry");
        Gate(2.68f,6.95f,"back exit");
        Gate(5.8f,10.30f,"bridge");
        Gate(5.8f,12.20f,"terrace");
        Gate(1.0f,14.5f,"approach");
        Gate(0,19.50f,"arch");
        Gate(.2f,21.35f,"beacon");
        Spin("grove",108);
        Gate(0,19.50f,"arch back");
        Gate(1.0f,14.5f,"grove back");
        Gate(5.8f,12.20f,"return");
        Gate(5.8f,10.30f,"bridge back");
        Gate(2.68f,6.95f,"back entry");
        Gate(0,4.2f,"main");
        To(Stop(Home),"entrance return",run);
    }
    static void South(int id){
        Place(id,Cave+148,Surface(Cave+148),Yaw(Cave+148)+180);
        foreach(int ds in new[]{140,132,125,116,125,132,140,148}){
            To(Surface(Cave+ds),"south portal",true);
            if(ds==116)Spin("south look",108);
        }
    }
    static void WaterRim(int id){
        Place(id,Ford,Surface(Ford),Yaw(Ford));
        for(int sector=0;sector<4;sector++){
            float turn=180f+90f*sector;
            orbit.Step(motor.Position,default,motor.Yaw,new Vector2(DeltaAngle(orbit.Yaw,Yaw(Ford)+turn),0),0,.05f);
            // Test a broad edge, the slender neck and a left/right return.
            ShotTag="bank pressure";
            int ticks=CeilToInt(10/(motor.Scale*TrailMotor.RunSpeed)*30);
            for(int f=0;f<ticks;f++)StepInput(Vector2.up,true,1f/30,default);
            for(int f=0;f<8;f++)StepInput(default,false,1f/30,default);
            Spin("bank",108);
            To(Surface(Ford),"bowl return",true);
        }
    }
    static void Swing(int id,float s,Vector3 p,string name,float aspect){
        float start=s==Hut?Yaw(s)+90:Yaw(s);
        lens.aspect=aspect;
        var g=new FourthGround(s);
        p.y=g.Height(p.x,p.z);
        Place(id,s,p,start);
        for(int mode=0;mode<4;mode++){
            float slope=mode==0?12:mode==1?-13:mode==2?56:4;
            float rotate=(mode%2==0?1:-1)*1.75f;
            float zoom=mode==0?0:mode==1||mode==2?12:-12;
            orbit.Reset(p,start);
            ShotTag=name+"."+mode;
            float maxMovement=0,maxDegrees=0,maxField=0,minDistance=99,ratio=0,drift=0;
            int face=0,top=0,near=0;
            var old=lens.position;
            float prior=-12,oldFov=lens.fieldOfView,at=0;
            for(int frame=-32;frame<206;frame++){
                StepInput(default,false,1f/60,new Vector2(frame<0?0:rotate,frame<0?(slope-12)/32:0),frame==-30?zoom:0);
                Vector3 aim=lens.rotation*Vector3.forward,up=lens.rotation*Vector3.up;
                float rise=Asin(aim.y)*Rad2Deg;
                if(frame>=0){
                    float move=(old-lens.position).magnitude;
                    capture?.WriteLine($"{name}\t{id}\t{mode}\t{frame}\t{orbit.Yaw:F3}\t{move:F4}\t{rise:F3}\t{lens.fieldOfView:F3}\t{Row(lens.position)}\t{orbit.Trace}");
                    if(move>maxMovement){maxMovement=move;at=orbit.Yaw;}
                    maxDegrees=Max(maxDegrees,Abs(prior-rise));
                    maxField=Max(maxField,Abs(oldFov-lens.fieldOfView));
                    Vector3 look=p+Vector3.up*eyeLevel-lens.position;
                    float length=look.magnitude;
                    minDistance=Min(minDistance,length);
                    if(ground.CameraDistance(lens.position,look.normalized,length,.022f)<length-.0005f)face++;
                    float t=Tan(.5f*lens.fieldOfView*Deg2Rad);
                    float extent=.04f*Sqrt(1+t*t*(1+aspect*aspect));
                    if(ground.CameraDistance(lens.position,look.normalized,.01f,extent)<.0099f)near++;
                    Vector3 ankle=p-lens.position,cap=ankle+Vector3.up*actorHeight;
                    float Foot(Vector3 v)=>Abs(Vector3.Dot(v,up))/Max(1e-4f,t*Vector3.Dot(v,aim));
                    float r=Max(Foot(ankle),Foot(cap));ratio=Max(ratio,r);
                    if(r>.984f)top++;
                    drift=Max(drift,Abs(DeltaAngle(orbit.Yaw,Aim(aim))));
                }
                old=lens.position;prior=rise;oldFov=lens.fieldOfView;
            }
            swings.WriteLine($"{name}\t{id}\t{s}\t{aspect:F3}\t{mode}\t{minDistance:F3}\t{ratio:F3}\t{top}\t{face}\t{near}\t{maxMovement:F4}\t{maxDegrees:F2}\t{maxField:F2}\t{at:F2}\t{drift:F3}");
        }
        lens.aspect=16f/9;
    }
    static void RunStress(){
        using var intro=new StreamWriter(Output+"initial.tsv");
        places=intro;
        places.WriteLine("hero\tsite\tname\tbearing\tforwardMetres\tminGap\tfinal");
        for(int i=0;i<Book.Length;i++)for(int id=0;id<3;id++)Region($"forward.{i:D2}.hero{id}",()=>Arrive(id,i));
        for(int id=0;id<3;id++){
            for(int k=0;k<2;k++)Region($"hiddenGrove.{id}.{k}",()=>Grove(id,k==1));
            Region($"cave.south.{id}",()=>South(id));
            Region($"rim.{id}",()=>WaterRim(id));
        }
    }
    static void Repro(){
        using var a=new StreamWriter(Output+"test-pan.tsv");
        using var b=new StreamWriter(Output+"test-frames.tsv");
        swings=a;capture=b;
        capture.WriteLine("name\thero\tmode\tframe\tyaw\tmove\tpitch\tfov\teye\trange\tfree\tfuture\tmid\tahead\tlift\ttarget\tclear\tarm");
        for(int id=0;id<2;id++){
            Region("lintel."+id,()=>Swing(id,Hut,Local(Door,Hut,.22f,-.08f),"lintel",16f/9));
            Region("back."+id,()=>Swing(id,Hut,Local(Door,Hut,2.68f,6.95f),"back",16f/9));
            Region("tunnel."+id,()=>Swing(id,Cave,Surface(Cave,-Cross(Cave).l+.84f),"tunnel",16f/9));
        }
    }
    static void CameraStress(){
        using var pane=new StreamWriter(Output+"pan-detail.tsv");
        swings=pane;
        swings.WriteLine("tag\thero\tsite\taspect\tmode\tminEye\tmaxCropRatio\tframing\tblocked\tnearClip\tmetresPerFrame\tpitchPerFrame\tfovPerFrame\tworstYaw\tdrift");
        foreach(var shape in new[]{16f/9,9f/16,32f/9}){
            for(int id=0;id<(shape>1.7f&&shape<2?3:1);id++){
                void SpinAt(string name,float station,Vector3 at)=>Region($"spin.{name}.{id}.{shape:F2}",()=>Swing(id,station,at,name,shape));
                void House(string tag,float x,float z)=>SpinAt(tag,Hut,Local(Door,Hut,x,z));
                House("riser",.36f,-2.55f);
                House("lintel",.22f,-.08f);
                House("bed",-2.36f,3.55f);
                House("wing",5.46f,3.55f);
                House("back",2.68f,6.95f);
                House("walkway",4.20f,8.60f);
                SpinAt("hot",Bath,BathOrigin);
                SpinAt("lip",Ford,Surface(Ford,8.55f));
                SpinAt("tunnel",Cave,Surface(Cave,-Cross(Cave).l+.84f));
                int plaza=Cave-130;
                var ridge=new FourthGround(plaza);
                Vector3 rim=default;
                for(float u=Cross(plaza).h-.84f;u>0;u-=.08f){
                    rim=Surface(plaza,u);
                    if(ridge.Clearance(rim.x,rim.z)>.04f)break;
                }
                SpinAt("mouth",plaza,rim);
                SpinAt("shore",Length-2,Stop(End));
            }
        }
    }
}
