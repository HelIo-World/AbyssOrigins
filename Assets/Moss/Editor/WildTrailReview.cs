using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
using static Studio;

// Look along the actual descent, including the in-between stretches where a
// repeated distribution is more obvious than in the atlas' side-on vignettes.
public static partial class LayerReview {
    static readonly int[] walks={
        101,481,749,1054,1307,1496,1881,2162,2245,
        3119,3493,3943,4372,4958,5306,5630,5915,6418,
        6874,7386,7745,8126,8818,9585,10033,10356,10969
    };
    static void SiteAudit(){
        var ground=new FourthGround(0);
        int posts=0,total=0,center=0,solid=0;
        float lastArch=-1000,minSpan=Length;
        using var file=new StreamWriter(proof+"/plots.tsv");
        file.WriteLine("s\tu\tname\tsize");
        for(int i=0;i<Cells;i++){
            var set=ground.Lot(i);
            if(set.post.size>0)posts++;
            foreach(var v in set.plants){
                float s=At(v.p.x,v.p.z,i*Step+Step*.5f);
                float u=new Vector2(v.p.x,v.p.z).magnitude-Cross(s).r;
                file.WriteLine(FormattableString.Invariant($"{s:F2}\t{u:F2}\t{v.name}\t{v.size:F2}"));
                total++;
                if(v.name=="Vault"&&!v.anchor){
                    minSpan=Min(minSpan,s-lastArch);
                    lastArch=s;
                }
                if(Abs(u)<2){center++;if(v.name is not ("Fern" or "Fortitude" or "Glow" or "Coil" or "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar" or "Vault"))solid++;}
            }
        }
        Need(minSpan>Step*4,"Repeated tree arch at interval "+minSpan);
        Debug.Log($"BROOK closest pair of wild arches {minSpan:F1}");
        Debug.Log($"BROOK distribution plants={total} center={center} hard={solid} signals={posts} field={Stop(Meadow):F3}");
    }
    public static void Creek(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin(); BrookField.Load();
        const string terrain="Assets/Moss/Models/Vale.meshbin";
        if(!UnityEditor.AssetDatabase.LoadAssetAtPath<Mesh>(terrain).HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord2))
            UnityEditor.AssetDatabase.ImportAsset(terrain,UnityEditor.ImportAssetOptions.ForceUpdate);
        Need(UnityEditor.AssetDatabase.LoadAssetAtPath<Mesh>(terrain).HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord2),"Unfitted glade");
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();g.Tick(.015f);
        var backdrop=OrbitBackdrop.Attach(cam);
        var floor=new FourthGround(Field);
        int w=int.Parse(flag("WIDTH","624"));
        Vector3[] legs={
            new(-28,114,-2.5f),new(-23,96,-4.8f),new(-17.5f,123,-5.1f),
            new(-13,105,-8.25f),new(-9.3f,84,-9),new(-4,48,-7.35f),
            new(-.7f,3,-5),new(-1.25f,-21,-.05f),new(-1.25f,-151,-.05f)
        };
        try{
            Land(g,Meadow,0);
            Photograph(cam,"Garden",w*2,w*9/8,1,1,i=>{g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);});
            Inspect(g,Meadow);
            Photograph(cam,"WalkIn",w,w*9/16,3,3,i=>{
                var l=legs[i];
                float x=l.x+BrookField.X,z=l.z,s=At(x,z,Field);
                var p=new Vector3(x,floor.Height(x,z),z);
                Debug.Log($"CREEK {i} {p:F2} room {floor.Clearance(x,z):F3}");
                g.Surveying(p,s,l.y,6,3.5f);
                Fill(g);
                g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);
            });
            Photograph(cam,"Water",w*2,w*9/8,1,1,i=>{
                float x=BrookField.X-1.25f,z=-.05f;
                g.Surveying(new Vector3(x,floor.Height(x,z),z),At(x,z,Field),-21,4,3.15f);
                Fill(g);
                g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);
            });
            Land(g,End-1,1);Land(g,Meadow,2);
        }finally{g.ReturnToGarden();}
        Need(!g.OnLayer&&cam.GetComponent<Sunwell>().origin==Vector3.zero&&(!backdrop||backdrop.gameObject.activeSelf),"Creek return");
        Debug.Log("CREEK returned to original camera");
    }
    // Review the terrain between map locations while the normal character
    // motor, follow camera and streamer are moving. Only the cut sets a pose.
    public static void Paces(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        var sites=Array.ConvertAll(flag("SECTION",$"1880,{Blue-23},{Bones-15},{FrostRib-18}").Split(','),int.Parse);
        var soil=new FourthGround(0);
        const int frames=8*60;
        const float dt=1f/60;
        string encoder=flag("ENCODER");
        int at=0,route=0;
        float step=0,arm=0,gap=0,heading=0,bend=0;
        void Cut(int j){
            route=sites[j];
            Land(g,Closest(route),j%3);
            var pos=Surface(route);
            var v=Surface(route+7)-pos;
            heading=Atan2(v.x,v.z)*Rad2Deg;
            // Begin with the in-game follow pitch on a descent, as if already walking.
            soil.Locate(route);
            var pitch=12f+soil.RoadPitch(heading);
            g.Surveying(pos,route,heading,pitch,3.85f);
            Fill(g);

            at=0;step=bend=0;arm=gap=50;
        }
        void Tick(){
            float s=g.Station;
            var p=g.Traveler.Position;
            var v=Surface(s+1.16f)-p;
            var aim=Surface(s+6.2f)-p;
            float dir=Atan2(v.x,v.z)*Rad2Deg;
            float turn=Clamp(DeltaAngle(g.Bearing,Atan2(aim.x,aim.z)*Rad2Deg)*.056f,-.65f,.65f);
            float a=(dir-g.Bearing-turn)*Deg2Rad;
            g.Drive(new Vector2(Sin(a),Cos(a)),true,new Vector2(turn,0),0,dt);
            var q=g.Traveler.Position;
            step=Max(step,Abs(q.y-p.y));
            bend=Max(bend,Abs(DeltaAngle(heading,g.Bearing)));
            arm=Min(arm,Vector3.Distance(q+Vector3.up*.71f,cam.transform.position));
            gap=Min(gap,soil.Clearance(q.x,q.z));
            Need(g.OnLayer&&gap>=-.002f&&(p-q).magnitude<.062f,"Blocked at "+q);
            if(++at==frames){
                Debug.Log($"BROOK traverse {route} -> {g.Station:F2} gap={gap:F2} arm={arm:F2} rise={step:F3} turn={bend:F1}");
                Need(g.Station>route+10&&arm>1.35f,"Short leg "+route);
            }
        }
        try{
            if(string.IsNullOrEmpty(encoder)){
                Photograph(cam,"legs",368,207,3,sites.Length,i=>{
                    if(i%3==0)Cut(i/3);
                    int end=i%3==0?8:i%3==1?frames/2:frames;
                    while(at<end)Tick();
                });
            }else{
                int w=int.Parse(flag("WIDTH","1440"));
                LookStudy.Record(cam,encoder,Path.GetFullPath(proof+"/Hike.mp4"),w,w*9/16,frames*sites.Length,f=>{
                    if(f%frames==0)Cut(f/frames);
                    Tick();
                },"",60);
            }
        }finally{g.ReturnToGarden();}
    }
    public static void Transects(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();BrookField.Load();SiteAudit();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        g.Tick(.015f);
        try {
            Land(g,Meadow,0);
            int w=int.Parse(flag("WIDTH","448"));
            var soil=new FourthGround(0);
            string custom=flag("SECTION");
            var survey=string.IsNullOrEmpty(custom)?walks:Array.ConvertAll(custom.Split(','),int.Parse);
            int cols=Min(3,survey.Length),rows=Min(3,(survey.Length+cols-1)/cols),span=cols*rows;
            for(int page=0;page*span<survey.Length;page++){
                Photograph(cam,"hills"+page,w,w*9/16,cols,rows,i=>{
                    int s=survey[Min(survey.Length-1,page*span+i)];
                    Vector3 p=Surface(s),to=Surface(s+10)-p;
                    float yaw=Atan2(to.x,to.z)*Rad2Deg;
                    soil.Locate(s);
                    float pitch=12f+soil.RoadPitch(yaw);
                    g.Surveying(p,s,yaw,pitch,3.82f);
                    Fill(g);
                    g.Drive(Vector2.zero,false,Vector2.zero,0,1f/60);
                    Need(Abs(g.Station-s)<.04f,"Wrong route "+s);
                });
            }
            Debug.Log("BROOK transects="+survey.Length);
        }finally{g.ReturnToGarden();}
    }
}
