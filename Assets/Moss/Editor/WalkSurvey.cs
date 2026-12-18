using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
#if REACH_STANDALONE
using SurveyLens=LensBuffer;
#else
using SurveyLens=UnityEngine.Camera;
#endif

// No scene load, player, rendering, UI or simulated device input. Unity batch
// uses the real registered door colliders. Tests/ReachWalk/Run.py also runs the
// same scenarios off-editor, with full uninterrupted descents and ascents.
public static partial class WalkSurvey {
    const string Output="Proof/WalkSurvey/";
    static StreamWriter report,issues;
    static int failures,trials,stops,frames,sights,crops,occluded,insideWall;
    static string scenario;
    static int hero;
    static float actorHeight,eyeLevel;
    static SurveyLens lens;
    static FourthGround ground;
    static TrailMotor motor;
    static OrbitRig orbit;
    static Ornaments fixtures;
    static float gap,stepRise,stepPitch,closest,widest;
    static double distance;
    static int traced;
    static string ShotTag;
    static string Row(Vector3 p)=>FormattableString.Invariant($"({p.x:F3},{p.y:F3},{p.z:F3})");
    static float Flat(Vector3 a,Vector3 b)=>new Vector2(a.x-b.x,a.z-b.z).magnitude;
    static float Aim(Vector3 d)=>Atan2(d.x,d.z)*Rad2Deg;
    static float Bearing(int i)=>Yaw(Book[i].s)+Book[i].dir;
    static void Check(bool pass,string detail){if(!pass)throw new InvalidDataException(detail);}
    static void Region(string label,Action test){
        scenario=label;
        trials++;
        int pre=frames,shots=sights,occ=occluded,clip=crops,wall=insideWall;
        gap=closest=99;stepRise=stepPitch=widest=traced=0;
        distance=0;
        string status="PASS";
        try{test();}
        catch(Exception ex){
            failures++;
            string state=motor==null?"":$" at s={ground.Station:F3} {Row(motor.Position)}";
            status="FAIL "+ex.Message+state;
            issues.WriteLine(label+"\t"+status+"\t"+ex.StackTrace);
        }
        finally{
            report.WriteLine($"{label}\t{frames-pre}\t{distance:F3}\t{gap:F4}\t{stepRise:F4}\t{stepPitch:F3}\t{sights-shots}\t{(sights==shots?"-":closest.ToString("F3"))}\t{widest:F2}\t{crops-clip}\t{occluded-occ}\t{insideWall-wall}\t{status}");
            report.Flush();issues.Flush();
#if !REACH_STANDALONE
            fixtures?.Dispose();
#endif
            fixtures=null;motor=null;ground=null;
        }
    }
    static void Place(int id,float s,Vector3 p,float yaw){
        hero=id;
        float scale=GalleryWalk.TravelScale(id);
        actorHeight=GalleryWalk.HeightFor(id);
        eyeLevel=GalleryWalk.EyesFor(id);
        ground=new FourthGround(s);
        motor=new TrailMotor(ground){Scale=scale};
        Check(ground.CanStand(p),"invalid spawn "+Row(p));
        motor.Reset(p,yaw);ground.Follow(motor.Position);
        Check(Flat(motor.Position,p)<.001f,"motor reset fallback");
        Check(Abs(motor.Position.y-p.y)<.012f,"spawn vertical snap "+Row(p));
        if(Abs(s-Hut)<35||Abs(s-Bath)<33){
#if REACH_STANDALONE
            fixtures=new Ornaments();
            fixtures.Tick(ground.Station);
#else
            fixtures=new Ornaments(lens.transform.parent,lens,ground);
            fixtures.Tick(motor.Position,0);
            Check(fixtures.CameraSurfaces>0,"No Ornaments sight collider. Run Unity batch with graphics.");
#endif
        }
        orbit=new OrbitRig(lens,ground){Height=actorHeight};
        orbit.Reset(motor.Position,yaw);
        Probe("arrival");
    }
    // The same camera-relative input conversion as GalleryWalk.Drive.
    // Use the world aim only to choose a stick direction. Never write root
    // or orbit transforms to impose a target position after Place().
    static void StepInput(Vector2 move,bool run,float dt,Vector2 look,float zoom=0,bool camera=true){
        float angle=(orbit.Yaw+look.x)*Deg2Rad;
        float a=Sin(angle),b=Cos(angle);
        var world=new Vector2(move.x*b+move.y*a,move.y*b-move.x*a);
        Vector3 old=motor.Position;
        motor.Step(world,run,dt);
        Vector3 p=motor.Position;
        ground.Follow(p);
        ++frames;
        float g=ground.Clearance(p.x,p.z);
        gap=Min(gap,g);
        if(!(g>=-.00025f)||float.IsNaN(p.y))throw new InvalidDataException($"clearance {g:F6}");
        float h=Abs(p.y-old.y),m=Flat(p,old);
        if(m>TrailMotor.RunSpeed*motor.Scale*dt+.001f)throw new InvalidDataException($"unexpected displacement {m}");
        if(h>.043f+m*.95f)throw new InvalidDataException($"floor jump {h:F4} across {m:F4}");
        stepRise=Max(stepRise,h);
        if(m>.006f)stepPitch=Max(stepPitch,h/m);
        distance+=m;
        if(!camera)return;
#if REACH_STANDALONE
        fixtures?.Tick(ground.Station);
#else
        fixtures?.Tick(p,frames*dt);
#endif
        orbit.Step(p,motor.Velocity,motor.Yaw,look,zoom,dt);
        Probe(ShotTag);
    }
    static void Probe(string tag){
        Vector3 p=motor.Position;
        var pose=lens.transform;
        var eye=pose.position;
        var forward=pose.rotation*Vector3.forward;
        var up=pose.rotation*Vector3.up;
        var right=pose.rotation*Vector3.right;
        float tangent=Tan(.5f*lens.fieldOfView*Deg2Rad);
        float Fit(Vector3 point){
            Vector3 v=point-eye;float z=Vector3.Dot(forward,v);
            if(z<=lens.nearClipPlane)return 99;
            return Max(Abs(Vector3.Dot(up,v)),Abs(Vector3.Dot(right,v))/lens.aspect)/(z*tangent);
        }
        float screen=Max(Fit(p),Fit(p+Vector3.up*actorHeight));
        Vector3 face=p+Vector3.up*eyeLevel;
        float range=(eye-face).magnitude;
        Check(range>0.0001f&&range<8f&&!float.IsNaN(screen),"invalid camera");
        closest=Min(closest,range);widest=Max(widest,screen);sights++;
        float corner=lens.nearClipPlane*Sqrt(1+tangent*tangent*(1+lens.aspect*lens.aspect));
        // Framing and visibility are recorded separately. An intentional
        // close view should not invalidate a physically reachable waypoint.
        bool lost=screen>1.002f;
        bool hidden=range>.23f&&ground.CameraDistance(eye,(face-eye)/range,range-.18f,.008f)<range-.194f;
        bool intrudes=ground.CameraDistance(eye,forward,.02f,corner)<.0195f;
        if(lost)crops++;if(hidden)occluded++;if(intrudes)insideWall++;
        if((lost||hidden||intrudes)&&traced++<14){
            var q=Inside(p,Hut,Door);
            issues.WriteLine($"{scenario}\t{hero}\t{tag}\t{ground.Station:F3}\t{Row(p)}\t{q.x:F3},{q.y:F3}\t{orbit.Yaw:F2}\t{Row(eye)}\t{lens.fieldOfView:F2}\t{screen:F3}\t{range:F3}\t{hidden}\t{intrudes}");
        }
    }
    // Hold forward and rotate by at most the keyboard turn rate. Release
    // before a sharp corner. The motor keeps inertial braking and steering.
    static void To(Vector3 target,string tag,bool run=false,float dt=1f/30,float tol=.080f){
        ShotTag=tag;
        float previous=Flat(motor.Position,target);
        float timeout=3+previous/(motor.Scale*(run?1f:.56f));
        float still=0;
        bool stop=false;
        for(float t=0;t<=timeout;t+=dt){
            float error=Flat(motor.Position,target),speed=motor.Velocity.magnitude;
            float desired=Aim(target-motor.Position);
            float diff=DeltaAngle(orbit.Yaw,desired);
            if(error<Max(.038f,speed*speed/(2*TrailMotor.Braking)+speed*dt*.45f))stop=true;
            if(stop&&speed<.001f){
                if(error<=tol)return;
                stop=false;
            }
            float turn=stop?0:Clamp(diff,-105*dt,105*dt);
            bool push=!stop&&Abs(diff-turn)<6.5f;
            var move=push?Vector2.up:Vector2.zero;
            StepInput(move,run,dt,new Vector2(turn,0));
            still=push&&previous-error<.0001f?still+dt:0;
            previous=error;
            if(still>.93f)break;
        }
        throw new InvalidDataException(tag+" cannot reach "+Row(target)+" remaining "+Flat(motor.Position,target).ToString("F3"));
    }
    static void Spin(string tag,int n,float pitch=0,float zoom=0){
        float begin=orbit.Yaw;
        ShotTag=tag;
        for(int i=0;i<n;i++)StepInput(default,false,1f/30,new Vector2(360f/n,i==0?pitch:0),i==0?zoom:0);
        Check(Abs(DeltaAngle(begin,orbit.Yaw))<.02f,"orbit did not return");
    }
    static void Site(int id,int k,int turns){
        Vector3 p=Stop(k);
        float s=Clamp(Book[k].s,2,Length-2);
        Place(id,s,p,Bearing(k));
        Check(Closest(ground.Station)==k,"wrong entry");
        Spin("stop",turns);
        int dir=k==End?-1:1;
        float u=k>=2&&k<=6?-2.1f:0;
        To(Surface(s+dir*3f,u),"out",false,1f/20);
        To(p,"return",true,1f/30);
        Check((motor.Position-p).magnitude<.1f,"return elevation");
        ++stops;
    }

    static void Hall(int id,bool run,bool detail){
        Place(id,Hut,Stop(Home),Yaw(Hut)+90);
        Vector3 P(float x,float z)=>Local(Door,Hut,x,z);
        void Gate(float x,float z,string tag,bool sweep=false){
            To(P(x,z),tag,run);
            if(detail&&sweep)Spin(tag+".look",96);
        }
        Gate(0,-5.6f,"stairs",true);
        Gate(0,-2.6f,"steps",true);
        Gate(0,.32f,"door",true);
        Check(ground.InRoom(motor.Position),"front door did not enter");
        Gate(0,3.55f,"hall",true);
        Gate(-2.34f,3.55f,"bed",true);
        Gate(5.47f,3.55f,"wing",true);
        Gate(0,3.55f,"turn");
        Gate(0,4.2f,"bend");
        Gate(1.5f,5.69f,"kitchen",true);
        Gate(2.68f,6.95f,"back",true);
        Gate(5.8f,10.30f,"bridge",true);
        Gate(5.8f,12.20f,"terrace");
        Check(!ground.InRoom(motor.Position),"rear door did not exit");
        Gate(5.8f,10.30f,"bridge return");
        Gate(2.68f,6.95f,"rear entry");
        Gate(1.5f,5.69f,"bend return");
        Check(ground.InRoom(motor.Position),"rear door did not enter");
        Gate(0,4.2f,"hall return");
        Gate(0,-.4f,"front exit");
        Gate(0,-5.6f,"stairs return");
        To(Stop(Home),"home return",run);
        Check(!ground.InRoom(motor.Position),"still inside");
    }
    static void Water(int id,bool run,bool detail){
        Place(id,Ford-13,Surface(Ford-13),Yaw(Ford));
        To(Surface(Ford-8),"near lip",run);
        To(Surface(Ford),"center",run);
        Check(Abs(motor.Position.y-1405)<.01f,"water level");
        if(detail)Spin("bowl",96);
        To(Surface(Ford,-7.24f),"left shallows",run);
        To(Surface(Ford,7.24f),"right shallows",run);
        To(Surface(Ford),"shallows return",run);
        To(Surface(Ford+8),"far lip",run);
        To(Surface(Ford+13),"across",run);
        To(Surface(Ford+8),"back lip",run);
        To(Surface(Ford),"back center",run);
        To(Surface(Ford-8),"return lip",run);
        To(Surface(Ford-13),"water return",run);
    }
    static void Springs(int id,bool run){
        Place(id,Bath,Stop(7),Yaw(Bath)+90);
        To(BathOrigin,"shore",run);
        Spin("shore",72);
        To(Stop(7),"shore return",run);
    }
    static void Portals(int id){
        Place(id,Cave-142,Surface(Cave-142),Yaw(Cave-142));
        foreach(float s in new[]{Cave-132,Cave-121,Cave-132,Cave-142}){
            To(Surface(s),"north portal",true);
            if(s==Cave-121)Spin("reef",72);
        }
    }
    static void Compact(){
        for(int k=0;k<Book.Length;k++)Region($"site.{k:D2}.hero{k%3}",()=>Site(k%3,k,12));
        for(int id=0;id<3;id++){
            Region($"shelter.hero{id}",()=>Hall(id,id==1,false));
            Region($"ford.hero{id}",()=>Water(id,id!=0,false));
        }
        Region("spring",()=>Springs(1,true));
        Region("cave.north",()=>Portals(0));
    }
    static int Execute(string mode){
        Directory.CreateDirectory(Output);
        string stem=Output+mode;
        CultureInfo before=CultureInfo.CurrentCulture;
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        failures=trials=stops=frames=sights=crops=occluded=insideWall=0;
        var watch=System.Diagnostics.Stopwatch.StartNew();
        using var a=new StreamWriter(stem+".tsv");
        using var b=new StreamWriter(stem+"-review.tsv");
        report=a;issues=b;
        report.WriteLine("route\tframes\tmetres\tminGap\tmaxRise\tmaxGrade\tviews\tminEye\tmaxCropRatio\tcropped\tfaceObstructed\tnearContact\ttravel");
        issues.WriteLine("route\thero\tlocation\tstation\tfeet\troomXZ\tyaw\tcamera\tfov\tcropRatio\teyeDistance\tfaceObstructed\tnearContact");
#if REACH_STANDALONE
        lens=new SurveyLens();
#else
        var owner=new GameObject("Walk survey • isolated"){hideFlags=HideFlags.HideAndDontSave};
        var body=new GameObject("Disabled test lens"){hideFlags=HideFlags.HideAndDontSave};
        body.transform.SetParent(owner.transform,false);
        lens=body.AddComponent<Camera>();
        lens.enabled=false;lens.nearClipPlane=.04f;lens.aspect=16f/9f;
#endif
        try{
#if REACH_STANDALONE
            Extended(mode);
#else
            Compact();
#endif
            string summary=$"WALK {mode} routes={trials} failures={failures} stops={stops} frames={frames} views={sights} cropped={crops} faceObstructed={occluded} nearContact={insideWall} elapsed={watch.Elapsed.TotalSeconds:F2}s";
            File.WriteAllText(stem+".txt",summary+Environment.NewLine);
#if REACH_STANDALONE
            Console.WriteLine(summary);
#else
            Debug.Log(summary);
#endif
            return failures;
        }
        finally{
#if !REACH_STANDALONE
            UnityEngine.Object.DestroyImmediate(owner);
#endif
            lens=null;report=issues=null;CultureInfo.CurrentCulture=before;
        }
    }
    public static void Run(){
        if(Execute("unity")!=0)throw new InvalidOperationException("Walk survey failed. Review "+Output+"unity.tsv");
    }
}
