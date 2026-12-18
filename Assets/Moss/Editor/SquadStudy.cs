using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Studio;
using static Descent;

public static partial class LayerReview {
    const float squadStep=1f/30;
    // The wall separates two otherwise valid points less than recall range
    // apart. The moving floor test exercises the actual fourth-layer ground.
    sealed class Divided:TrailGround {
        public Divided():base(false){}
        public override float Clearance(float x,float z)=>Abs(x)-.3f;
        public override float Height(float x,float z)=>.11f*z;
    }
    static void CheckRecall(){
        var floor=new Divided();
        var m=new TrailMotor(floor);m.Reset(Vector3.right*1.4f,0);
        var t=new PartyTrail(floor,0,m);
        t.Arrive(0);
        foreach(float x in new[]{15f,-1.1f}){
            t[1].Reset(Vector3.right*x,0);
            Need(t.Follow(1,squadStep,out _)&&t[1].Position.x>.3f,"failed recall "+x);
            Need(Vector3.Distance(m.Position,t[1].Position)<2f&&Vector3.Distance(t[1].Position,t[2].Position)>.5f,"blocked recall landing");
        }
        Debug.Log("SQUAD far and disconnected recall passed");
    }
    static void CheckThree(GalleryWalk g){
        Need(g.Team!=null&&g.Team.Leader==g.Hero&&g.Team[g.Hero]==g.Traveler&&g.CurrentActor==g.Member(g.Hero),"ownership");
        for(int i=0;i<3;i++){
            var p=g.Team[i].Position;
            Need(g.Member(i).gameObject.activeInHierarchy&&Vector3.Distance(g.Member(i).position,p)<.002f,"actor "+i);
            Need(Vector3.Distance(g.Traveler.Position,p)<PartyTrail.RecallRange+.05f,"leash "+i);
        }
    }
    static void Swap(GalleryWalk g,int hero){
        var t=g.Team;
        var p=t[hero].Position;
        var v=t[hero].Velocity;
        var r=g.Bearing;
        Need(g.SelectHero(hero)&&g.Hero==hero,"select "+hero);
        Need(t==g.Team&&g.Traveler.Position==p&&g.Traveler.Velocity==v&&Abs(DeltaAngle(r,g.Bearing))<.001f,"warp on switch");
        CheckThree(g);
    }
    public static void SquadViews(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);OrbitBackdrop.Attach(cam);
        var way=new WalkTheCreek();
        void Turn(float angle){
            for(int j=0;j<30;j++)g.Drive(default,false,new Vector2(angle/30,0),0,squadStep);
        }
        try{
            g.WalkFromBrook();Fill(g);
            Photograph(cam,"Angles",640,360,3,3,i=>{
                if(i==1)Turn(180);
                if(i==2)Turn(44);
                if(i==3){
                    g.WalkFromBrook();Fill(g);
                    for(int j=0;j<100;j++)way.Exit(g,squadStep);
                }
                if(i==4)for(int j=0;j<100;j++)way.Exit(g,squadStep);
                if(i==5){
                    Land(g,Home,2);
                    g.Surveying(Local(Door,Hut,0,-3.71f),Hut,Yaw(Hut)+90);
                    for(int j=0;j<123;j++)g.Drive(Vector2.up,false,default,0,squadStep);
                }
                if(i==6)Land(g,Meadow,1);
                if(i==7)Turn(180);
                if(i==8)Turn(-39);
                CheckThree(g);
            });
        }finally{g.ReturnToGarden();}
    }
    // Same public controls and normal player camera, no desktop input.
    public static void SquadFilm(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);OrbitBackdrop.Attach(cam);
        var way=new WalkTheCreek();
        int tick=0;
        float nearest=100,furthest=0;
        int switches=0;
        const float dt=1f/60;
        void Forward(){
            if(tick==0){
                Land(g,Meadow,0);
                for(int i=0;i<90;i++)g.Drive(default,false,new Vector2(2,0),0,dt);
            }
            if(tick==200||tick==420||tick==858){
                Swap(g,(g.Hero+1)%3);switches++;
                Debug.Log($"SQUAD switch frame={tick} to={g.Explorer}");
            }
            if(tick<660)g.Drive(tick<57||tick>=595?default:Vector2.down,tick>274,default,0,dt);
            else if(tick<1110){
                if(tick==660){g.WalkFromBrook();Fill(g);}
                if(tick<693)g.Drive(default,false,default,-.053f,dt);
                else way.Exit(g,dt);
            }else{
                if(tick==1110){
                    Land(g,Home,1);
                    g.Surveying(Local(Door,Hut,0,-4.8f),Hut,Yaw(Hut)+90);
                    Fill(g);
                }
                g.Drive(tick<1342?Vector2.up:default,true,default,0,dt);
            }
            CheckThree(g);
            for(int id=0;id<3;id++){
                nearest=Min(nearest,Vector3.Distance(g.Member(id).position,g.Member((id+1)%3).position));
                furthest=Max(furthest,Vector3.Distance(g.Member(id).position,g.CurrentActor.position));
            }
            tick++;
        }
        int w=int.Parse(flag("WIDTH","1280"));
        string encoder=flag("ENCODER");
        const int total=1440;
        try{
            if(encoder.Length==0){
                int[] moments={1,134,201,228,316,426,472,560,655,665,740,815,863,893,972,1073,1111,1186,1306,1440};
                Photograph(cam,"Frames",w,w*9/16,4,5,i=>{
                    while(tick<moments[i])Forward();
                });
            }else{
                int fps=int.Parse(flag("FPS","30"));
                LookStudy.Record(cam,encoder,Path.GetFullPath(proof+"/Squad.mp4"),w,w*9/16,total*fps/60,f=>{
                    for(int i=0;i<60/fps;i++)Forward();
                },"",fps);
            }
            Debug.Log($"SQUAD take ticks={tick} switches={switches} nearest={nearest:F3} farthest={furthest:F3} recalls={g.Team.Recalls}");
        }finally{g.ReturnToGarden();}
    }
    public static void Squad(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Begin();BrookField.Load();
        CheckRecall();
        var ground=new FourthGround(0);
        float landing=100;
        for(int i=0;i<Book.Length;i++){
            ground.Locate(Book[i].s);
            var m=new TrailMotor(ground);m.Reset(Stop(i),Yaw(Book[i].s)+Book[i].dir);
            var t=new PartyTrail(ground,i%3,m);
            t.Arrive(i%3);
            for(int j=0;j<3;j++){
                Vector3 p=t[j].Position;
                Need(ground.CanStand(p)&&Abs(p.y-ground.Height(p))<.01f&&Vector3.Distance(m.Position,p)<2.6f,"spawn "+i);
                landing=Min(landing,Vector3.Distance(p,t[(j+1)%3].Position));
            }
        }
        Debug.Log($"SQUAD {Book.Length} landings minimum spacing {landing:F3}");
        Need(landing>.5f,"stacked spawn");
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);OrbitBackdrop.Attach(cam);
        using var file=new StreamWriter(proof+"/party.tsv");
        file.WriteLine("trial\tframe\tmain\tid\tx\ty\tz\tspeed\tyaw\trecalls");
        int frame=0;
        float near=100,max=0;
        string trial="creek";
        void Observe(){
            CheckThree(g);
            for(int j=0;j<3;j++){
                var m=g.Team[j];
                var p=m.Position;
                near=Min(near,Vector3.Distance(p,g.Team[(j+1)%3].Position));
                max=Max(max,Vector3.Distance(p,g.Traveler.Position));
                file.WriteLine($"{trial}\t{frame}\t{g.Hero}\t{j}\t{p.x:F4}\t{p.y:F4}\t{p.z:F4}\t{m.Velocity.magnitude:F4}\t{m.Yaw:F2}\t{g.Team.Recalls}");
            }
            frame++;
        }
        void Summary(string next){
            Debug.Log($"SQUAD {trial} frames={frame} nearest={near:F3} farthest={max:F3} recoveries={g.Team.Recalls} pos={g.Traveler.Position:F2}");
            near=100;max=0;trial=next;frame=0;
        }
        void Move(Vector2 dir,int ticks,bool run=true){
            for(int i=0;i<ticks;i++){
                g.Drive(dir,run,default,0,squadStep);
                Observe();
            }
        }
        try{
            Need(g.WalkFromBrook(),"creek");Fill(g);
            var way=new WalkTheCreek();
            for(int i=0;i<940&&!WalkTheCreek.BackOnTrail(g);i++){
                way.Exit(g,squadStep);Observe();
            }
            Need(WalkTheCreek.BackOnTrail(g),"exit");
            Move(default,48);
            Summary("change");
            for(int j=1;j<=3;j++){
                Swap(g,j%3);
                Move(Vector2.up,34,false);
                Move(Vector2.up,47);
            }
            Move(Vector2.down,64);
            Move(default,55);
            g.FreezeMotion(true);
            Swap(g,1);Swap(g,2);
            g.FreezeMotion(false);
            g.BeginGesture();
            Move(default,21);
            Swap(g,0);
            Need(!g.Greeting,"gesture stuck");
            Summary("house");
            Land(g,Home,1);
            g.Surveying(Local(Door,Hut,0,-4f),Hut,Yaw(Hut)+90);
            Move(Vector2.up,107);
            Move(default,30);
            Move(Vector2.right,66);
            Move(default,72);
            for(int i=0;i<3;i++)Debug.Log($"SQUAD hall {i} q={Inside(g.Team[i].Position,Hut,Door):F3}");
            Summary("end");
            Need(g.Team.Recalls==0,"unnecessary recall on the continuous paths");
            // A floor below the upstairs room can be nearer than the leash
            // in world space, but cannot connect horizontally to the hall.
            g.Surveying(Local(Door,Hut,0,2.1f),Hut,Yaw(Hut)+90);
            ground.Locate(Hut);
            // Pick a standable patch beside the stairs, clear of procedural roots.
            Vector3 lower=default;
            for(int j=0;j<64;j++){
                var q=Local(Door,Hut,(j%2==0?1:-1)*(1.46f+.4f*(j/2%8)),-1.63f-(j/16)*.48f);
                if(ground.CanStand(q)&&ground.Height(q)<Door.y-2){
                    q.y=ground.Height(q);
                    if(Vector3.Distance(g.Traveler.Position,q)>=PartyTrail.RecallRange)continue;
                    lower=q;break;
                }
            }
            Need(lower!=default,"no lower bank");
            foreach(var target in new[]{Local(Door,Hut,0,-5.89f),lower}){
                var m=g.Team[2];
                var before=g.Traveler.Position;
                int prior=g.Team.Recalls;
                m.Reset(target,0);
                float d=Vector3.Distance(before,m.Position);
                Need(Vector2.Distance(Inside(m.Position,Hut,Door),Inside(target,Hut,Door))<.01f,"test point not walkable");
                g.Drive(default,false,default,0,squadStep);
                CheckThree(g);
                float after=Vector3.Distance(before,m.Position);
                Debug.Log($"SQUAD house recall {d:F3}m -> {after:F3}m in one tick, count={g.Team.Recalls-prior}");
                Need(target!=lower?d>PartyTrail.RecallRange:d<PartyTrail.RecallRange,"incorrect fixture");
                Need(after<2.1f&&after>.54f&&g.Team.Recalls==prior+1&&g.Traveler.Position==before,"house recall");
            }
            var parked=g.Traveler.Position;
            Swap(g,2);Move(default,64);
            Need(Vector3.Distance(parked,g.Team[1].Position)<.01f,"unnecessary shuffle after change");
            g.ReturnToGarden();
            Need(!g.OnLayer&&g.Team==null,"leave");
            for(int j=0;j<3;j++)Need(g.Member(j).gameObject.activeSelf==(j==g.Hero),"solo "+j);
            Need(g.WalkFromBrook(),"reentry");CheckThree(g);
            Debug.Log("SQUAD verified");
        }finally{g.ReturnToGarden();}
    }
}
