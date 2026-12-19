using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
public static partial class LayerReview {
    public static void Sounding(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        Land(g,5,1);
        var p=Stop(5);
        var floor=new FourthGround(1168);
        var book=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        using(var wr=new System.IO.StreamWriter(Studio.proof+"/cups.txt")){
            Vector3 Chart(Vector3 v)=>new(Vector3.Dot(v-p,Along(1168)),v.y-p.y,-Vector3.Dot(v-p,Out(1168)));
            wr.WriteLine($"Origin {p:F3} Bearing {g.Bearing} stations (along, up, inside)");
            for(int i=0;i<=174;i+=2){
                var s=1168+i;var a=Cross(s);
                var b=Surface(s,2.25f-a.l);
                wr.WriteLine($"{s}  {a.l:F1}  {Chart(b):F2} c={floor.Clearance(b.x,b.z):F2} hook={Chart(RimRoute.BankHook(s)):F2}");
            }
            for(int i=0;i<3;i++)wr.WriteLine($"mesh {i}: {book.table[i*3].bounds}");
            foreach(var a in book.cups){
                var v=Chart(new Vector3(a.x,a.y,a.z));
                if(v.x>=-42&&v.x<167&&v.z>-12&&v.z<159&&v.y>-85&&v.y<78)
                    wr.WriteLine($"{v:F1} k={a.kind}, scale {a.sx:F2}/{a.sy:F2}/{a.sz:F2}");
            }
        }
        Plate.Print(cam,"scout",864,486,1,2,k=>{
            if(k==1){cam.transform.SetPositionAndRotation(p+Along(1168)*61-Out(1168)*61+Vector3.up*145,
                Quaternion.LookRotation(Vector3.down,-Out(1168)));g.Landscape.View(p,2);}
        });
    }
    // Full game camera and party, with a separate high view for checking
    // sightlines and usable space. Record only when an encoder is requested.
    public static void CupWaterline(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        Need(g.SelectHero(1)&&g.VisitSite(RimRoute.Site),"Start at wall");
        Fill(g);
        const int w=1440,h=810,rate=30;
        const float dt=1f/rate;
        const int bowl=RimRoute.Basin;
        var centre=RimRoute.Seat(bowl);
        var axis=RimRoute.Axis(bowl);
        var side=Vector3.Cross(Vector3.up,axis);
        void Step(Vector2 move=default,bool run=false,Vector2 turn=default,float zoom=0){
            g.Drive(move,run,turn,zoom,dt);
        }
        void Still(string tag){
            Fill(g);
            Plate.Print(cam,tag,w,h,1,1,_=>g.PaintStatus(new Vector2(-1,-1),w,h));
        }
        void Hop(){
            int goal=RimRoute.Next(g.Cup);
            Need(g.InteractWithRim(),"Unframed hop "+goal);
            for(int i=0;g.Pulling&&i<440;i++)Step();
            Need(g.Cup==goal&&!g.Pulling,"Missed "+goal);
            for(int i=0;i<32;i++)Step();
        }
        void CheckRings(){
            var marks=Shader.GetGlobalVectorArray("_ShallowMarks");
            int n=RoundToInt(Shader.GetGlobalFloat("_ShallowCount"));
            for(int k=0;k<3;k++){
                float d=100;
                for(int i=0;i<n;i++)d=Min(d,Vector3.Distance(marks[i],g.Member(k).position));
                Need(d<.45f,"Missing ripple for "+k);
            }
            Debug.Log($"POOL hero {g.Hero} marks={n}, all three present");
        }
        for(int i=0;i<19;i++)Step();
        if(Studio.flag("WATER_FILM")=="close"){
            Hop();Hop();Fill(g);
            string closePath=System.IO.Path.GetFullPath(Studio.proof+"/Footfalls.mp4");
            Vector3 group=Vector3.zero;
            // Inspection camera only. The party, motor, sky and water run
            // at normal speed. Frame all three pairs of feet during the turn.
            LookStudy.Record(cam,Studio.flag("ENCODER"),closePath,w,h,rate*12,i=>{
                float t=i*dt;
                Step(t>=1.75f&&t<9.6f?Vector2.up:default,t>5.5f);
                Vector3 anchor=(g.Member(0).position+g.Member(1).position+g.Member(2).position)/3f;
                group=i==0?anchor:Vector3.Lerp(group,anchor,.45f);
                float pan=SmoothStep(148,214,InverseLerp(.3f,11.7f,t));
                float pitch=31+21*Sin(PI*t/12);
                var view=Quaternion.Euler(pitch,g.Bearing+pan,0);
                cam.transform.SetPositionAndRotation(group+Vector3.up*.34f+view*Vector3.back*4.5f,view);
                cam.fieldOfView=43;
                g.Landscape.View(g.Traveler.Position,g.GetComponent<Focus>().time);
            },"",rate);
            Debug.Log("POOL close "+closePath);
            return;
        }
        if(Studio.flag("WATER_FILM")=="1"){
            const int vw=1280,vh=720;
            string path=System.IO.Path.GetFullPath(Studio.proof+"/Waterline.mp4");
            int second=0,at=0;
            LookStudy.Record(cam,Studio.flag("ENCODER"),path,vw,vh,rate*31,i=>{
                if(i==65)Need(g.InteractWithRim(),"First cast");
                if(!g.Pulling&&g.Cup==bowl-1){
                    if(second==0)second=i+rate;
                    if(i==second)Need(g.InteractWithRim(),"Second cast");
                }
                if(!g.Pulling&&g.Cup==bowl){
                    at++;
                    float pitch=at>34&&at<=82?.56f:0;
                    float yaw=at>134&&at<=199?.36f:0;
                    Step(at>48&&at<192?Vector2.up:default,at>111,new Vector2(yaw,pitch));
                }else Step();
                g.PaintStatus(new Vector2(-1,-1),vw,vh);
            },"",rate,()=>at>250);
            Need(at>250,"Short recording");
            Debug.Log("POOL reel "+path);
            return;
        }
        void CheckBanks(){
            if(Studio.flag("CUP_EDGE")!="1")return;
            var grove=GameObject.Find("Giant cups • Echo crossing");
            int full=0,far=0;
            foreach(var model in grove.GetComponentsInChildren<MeshRenderer>()){
                if(!model.enabled)continue;
                if(model.name=="Shallow")full++;
                if(model.name=="ShallowFar"){
                    far++;
                    float d=Vector3.Distance(model.transform.position,g.Traveler.Position);
                    Need(d-11.39f*model.transform.lossyScale.x>RimRoute.Reach,"Reduced reachable cup");
                }
            }
            Need(full>0&&far>0&&full+far==RimRoute.Count-2,"Expected a settled pair on each cup");
            Debug.Log($"EDGE node={g.Cup} near={full} distant={far}");
        }
        CheckBanks();CheckRings();Still("opening");
        Hop();CheckBanks();Still("approach");Hop();CheckBanks();Still("landing");
        for(int i=0;i<28;i++)Step();
        CheckRings();
        var before=Shader.GetGlobalVectorArray("_ShallowMarks");
        foreach(int i in new[]{2,0,1}){
            Need(g.SelectHero(i),"Switch");
            CheckRings();
            var now=Shader.GetGlobalVectorArray("_ShallowMarks");
            for(int k=0;k<now.Length;k++)Need(now[k]==before[k],"Lead swap moved a ring");
        }
        var soil=new FourthGround(RimRoute.StationAt(bowl)){Perch=centre,PerchRadius=RimRoute.WalkRadius(bowl)};
        for(int i=0;i<72;i++){
            var p=centre+Quaternion.Euler(0,5*i,0)*axis*12f;
            Need(soil.CanStand(p),"Basin edge "+i);
        }
        Debug.Log($"POOL 24m disc verified, world={centre:F3}, radius={soil.PerchRadius:F2}");
        var pos=cam.transform.position;
        var rot=cam.transform.rotation;
        float angle=cam.fieldOfView;
        void Vista(string name,Vector3 eye,Vector3 target,float fov){
            Plate.Print(cam,name,w,h,1,1,_=>{
                cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(target-eye));
                cam.fieldOfView=fov;g.Landscape.View(g.Traveler.Position,g.GetComponent<Focus>().time);
            },true);
        }
        g.PaintStatus(default,0,0); // no screen-space markers on aerial views
        Vista("basin",centre+Vector3.up*19-side*27+axis*6,centre+axis*1.3f,54);
        Vista("survey",centre+Vector3.up*36-side*6,centre,55);
        if(Studio.flag("CUP_EDGE")=="1"){
            GobletBuild.Validate();
            // At a fixed elevation, compare the grip channel, high bank
            // and one spillway without moving the party or the light.
            void Bank(string tag,float angle,float d,float height,float swing,float target,float fov=43){
                Vector3 ray=Quaternion.Euler(0,angle,0)*axis;
                Vector3 right=Vector3.Cross(Vector3.up,ray);
                Vista(tag,centre+ray*(d*RimRoute.Scale(bowl))+right*swing+Vector3.up*height,
                    centre+ray*(target*RimRoute.Scale(bowl))+Vector3.up*.083f,fov);
            }
            Bank("gate",0,6.4f,2.32f,1.74f,10.48f,41);
            Bank("rise",30,8.54f,1.23f,-2.72f,10.47f);
            Bank("marsh",-68,7.37f,1.36f,2.68f,10.49f);
            Bank("falls",86,13.6f,1.98f,2.95f,10.91f);
            Bank("side",124,15.4f,-1.03f,1.5f,10.22f,39);
            Bank("low",177,7.3f,.89f,0,10.62f,38);
            Bank("glen",-154,9.81f,4.17f,-.17f,10.49f,56);
            Debug.Log("EDGE close angles ready");
        }
        cam.transform.SetPositionAndRotation(pos,rot);
        cam.fieldOfView=angle;
        for(int i=0;i<30;i++)Step(default,false,new Vector2(0,.83f),-.004f);
        Still("quiet");CheckRings();
        bool[] trails=new bool[3];
        for(int i=0;i<135;i++){
            Step(Vector2.up,i>=64);
            var active=Shader.GetGlobalVectorArray("_ShallowMarks");
            int count=RoundToInt(Shader.GetGlobalFloat("_ShallowCount"));
            for(int j=0;j<count;j++){
                if(active[j].w<=0||active[j].w>.37f)continue;
                for(int id=0;id<3;id++)
                    if(Vector3.Distance(active[j],g.Member(id).position)<.48f)trails[id]=true;
            }
            if(i==48)Still("walk");
            if(i==118)Still("run");
        }
        Need(trails[0]&&trails[1]&&trails[2],"Walking contacts");
        Debug.Log("POOL motion traces for all three");
        for(int i=0;i<65;i++)Step();
        CheckRings();Still("rest");
        for(int k=0;k<24;k++)Step(default,false,new Vector2(.76f,-.87f));
        for(int i=0;i<4;i++){
            g.StepSun(0,true);Step();
            if(i==0||i==3)Still(i==0?"noon":"night");
        }
        Debug.Log("POOL optics PASS");
    }
    // Survey the future approach from the wall without authoring a cutscene.
    public static void FaultDrop(){
        Studio.Begin();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        Need(g.SelectHero(1)&&g.VisitSite(RimRoute.Site),"Fresh landing");
        Fill(g);
        Vector3 mark=RimRoute.FaultLanding,up=Vector3.up;
        float station=At(mark.x,mark.z,0);
        var cliff=RimRoute.BankHook(station);
        var enter=cliff-Out(station)*6f;
        var axis=(enter-mark)/(enter.y-mark.y);
        // Shear the line of descent to vertical. A triangle whose projected
        // bounds stay outside the travel column cannot obstruct the shot.
        float free=100f;
        int triangles=0;
        Vector3 Relative(Vector3 v)=>v-mark-axis*(v.y-mark.y);
        foreach(var filter in Resources.FindObjectsOfTypeAll<MeshFilter>()){
            var mesh=filter.sharedMesh;
            if(!filter.gameObject.activeInHierarchy||!filter.gameObject.scene.isLoaded||
               !mesh||mesh.name!="Cut bank"||!filter.GetComponent<Renderer>().enabled)continue;
            var box=mesh.bounds;
            if(box.max.y<mark.y||box.min.y>enter.y||
               box.max.x<mark.x-20||box.min.x>enter.x+20||
               box.max.z<mark.z-20||box.min.z>enter.z+20)continue;
            var v=mesh.vertices;
            var ix=mesh.triangles;
            for(int i=0;i<ix.Length;i+=3){
                var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]];
                if(Mathf.Max(a.y,Mathf.Max(b.y,c.y))<mark.y||Mathf.Min(a.y,Mathf.Min(b.y,c.y))>enter.y)continue;
                var bounds=new Bounds(Relative(a),Vector3.zero);
                bounds.Encapsulate(Relative(b));bounds.Encapsulate(Relative(c));
                free=Mathf.Min(free,Mathf.Sqrt(bounds.SqrDistance(Vector3.zero)));
                triangles++;
            }
        }
        var book=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        float plants=100;
        foreach(var c in book.cups){
            var b=book.table[3*c.kind].bounds;
            if(c.y+c.sy*b.max.y<mark.y||c.y+c.sy*b.min.y>enter.y)continue;
            var pos=Relative(new Vector3(c.x,c.y,c.z));
            float radius=Mathf.Max(c.sx,c.sz)*new Vector2(b.extents.x,b.extents.z).magnitude;
            plants=Mathf.Min(plants,pos.magnitude-radius-Mathf.Abs(b.size.y*c.sy)*new Vector2(axis.x,axis.z).magnitude);
        }
        Debug.Log($"CREST approach station={station:F2} ledge={cliff:F2} from={enter:F2} to={mark:F2} fall={enter.y-mark.y:F2} bank clearance={free:F2} triangles={triangles} crowns={plants:F2}");
        void Look(string name,Vector3 eye,Vector3 target,float fov){
            Plate.Print(cam,name,1440,810,1,1,k=>{
                cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(target-eye));
                cam.fieldOfView=fov;g.Landscape.View(mark,2);
            },true);
        }
        var run=Along(RimRoute.Start);
        var into=-Out(RimRoute.Start);
        Look("from-above",enter+up*2,mark+run*22+into*9,42);
        Look("wall-side",mark+up*18+into*42-run*27,mark+run*20,55);
        Look("down",mark+axis*34+up*2,mark+run*11+into*8,58);
        Look("flight",mark+up*43-run*12-into*9,mark+run*42+into*18,53);
        Need(triangles>0&&free>2&&plants>2,"Check wall approach");
    }
}
