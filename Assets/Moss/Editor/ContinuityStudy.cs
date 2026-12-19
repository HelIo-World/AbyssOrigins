using System;
using System.IO;
using UnityEngine;
using static Descent;
using static Studio;
using static UnityEngine.Mathf;

public static partial class LayerReview {
    // Diagnostic only. Count newly visible blooms well inside the frustum,
    // excluding the moving camera edge and any direct interaction at the feet.
    // Read back indirect draw counts, never estimate density from the CPU seed.
    sealed class FlowerAudit:IDisposable {
        readonly System.Collections.Generic.Dictionary<long,Vector4> previous=new(12000),current=new(12000);
        public struct Shoot { public Vector4 root,pose; }
        readonly Shoot[] data=new Shoot[214000];
        readonly uint[] args=new uint[15];
        readonly StreamWriter file=new(proof+"/flowers.tsv");
        readonly GalleryWalk g;
        readonly Camera cam;
        readonly LayersFlora flora;
        readonly GraphicsBuffer[] output;
        readonly GraphicsBuffer indirect;
        int changes,translated,peak,shifts,draws,steps;
        float maxDelta;
        public FlowerAudit(GalleryWalk g){
            this.g=g;
            cam=g.GetComponent<Camera>();
            static T Read<T>(object owner,string name){
                return (T)owner.GetType().GetField(name,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public).GetValue(owner);
            }
            flora=Read<LayersFlora>(g.Landscape,"herbs");
            object crop=Read<Array>(flora,"crops").GetValue(1);
            output=Read<GraphicsBuffer[]>(crop,"output");
            indirect=Read<GraphicsBuffer>(crop,"indirect");
            file.WriteLine("route\ttick\tfeetX\tfeetZ\tchangedTiles\thigh\tmid\tlow\tbirths\tjumps\tmaxDelta");
        }
        public void Scan(int route,int tick){
            indirect.GetData(args);
            int births=0,popped=0;
            float worst=0;
            var feet=g.Traveler.Position;
            var eye=cam.transform.position;
            var worldToClip=cam.projectionMatrix*cam.worldToCameraMatrix;
            current.Clear();
            for(int i=0;i<3;i++){
                int count=(int)args[5*i+1];
                Need(count<=output[i].count,"Overflow on flower buffer "+i);
                if(count==0)continue;
                output[i].GetData(data,0,0,count);
                draws+=count;
                for(int j=0;j<count;j++){
                    Vector4 plant=data[j].root;
                    Vector3 p=plant;
                    long key=((long)RoundToInt(p.x*8192)<<32)|(uint)RoundToInt(p.z*8192);
                    current[key]=plant;
                    var clip=worldToClip*new Vector4(p.x,p.y+.24f,p.z,1);
                    if(steps<1||(p-eye).sqrMagnitude>16*16||(p-feet).sqrMagnitude<1.8f*1.8f||
                       clip.w<3||Abs(clip.x)>.90f*clip.w||Abs(clip.y)>.84f*clip.w)continue;
                    if(!previous.TryGetValue(key,out var old)){
                        if(plant.w*Floor(data[j].pose.z)/512f>.32f)births++;
                        continue;
                    }
                    float jump=Abs(old.y-plant.y)+.268f*Abs(old.w-plant.w);
                    if(jump>.041f)popped++;
                    worst=Max(worst,jump);
                }
            }
            previous.Clear();
            foreach(var pair in current)previous.Add(pair.Key,pair.Value);
            steps++;changes+=births;translated+=popped;
            if(flora.Ground.Changed>0)shifts++;
            maxDelta=Max(maxDelta,worst);
            peak=Max(peak,births+popped);
            file.WriteLine(FormattableString.Invariant($"{route}\t{tick}\t{feet.x:F3}\t{feet.z:F3}\t{flora.Ground.Changed}\t{args[1]}\t{args[6]}\t{args[11]}\t{births}\t{popped}\t{worst:F5}"));
        }
        public void Print(int route){
            Debug.Log($"FLOW blooms {route}: samples={steps} grid changes={shifts} avgCount={draws/Max(1,steps)} entrances={changes} jumps={translated} peak={peak} worst={maxDelta:F3}");
            steps=shifts=changes=translated=peak=draws=0;
            maxDelta=0;
            previous.Clear();
        }
        public void Dispose()=>file.Dispose();
    }
    // Fixed-step samples of the real exploration camera. A stationary return
    // also reads the world anchors actually submitted to the spray shader.
    public static void Continuity(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Begin();BrookField.Load();
        var g=Opening.Check(false);
        var cam=g.GetComponent<Camera>();
        var clock=g.GetComponent<Focus>();
        g.Tick(.015f);OrbitBackdrop.Attach(cam);
        int w=int.Parse(flag("WIDTH","1280"));
        var sections=Array.ConvertAll(flag("SECTION",$"5,6,17,{PetalGate+3},{Field-15},{Field+25},1887,{Bones-20}").Split(','),int.Parse);
        string encoder=flag("ENCODER");
        int fps=int.Parse(flag("FPS","60"));
        int rate=flag("BUDGET")=="1"?Clamp(int.Parse(flag("RATE","60")),20,144):60;
        float dt=1f/rate;
        var block=new MaterialPropertyBlock();
        using var data=new StreamWriter(proof+"/trace.tsv");
        data.WriteLine("shot\ttick\tstation\teyeX\teyeY\teyeZ\tyaw\tsource\tradius\tdistance\tdot");
        MeshRenderer rain=null;
        int site=0,tick=0,checks=0;
        Vector4[] entry=null;
        float[] density=null;
        int sources=0;
        float heading=0;
        int frames(int s)=>s<100?4*rate:8*rate;
        T World<T>(string name)=>(T)typeof(FourthWorld).GetField(name,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(g.Landscape);
        void Start(int id){
            tick=0;site=id;
            clock.time=2.5f;
            Land(g,site<100?site:Closest(site),0);
            World<LayersFlora>("herbs").PreviewStreaming=true;
            if(site>=100){
                var p=Surface(site);
                var v=Surface(site+7)-p;
                heading=Atan2(v.x,v.z)*Rad2Deg;
                g.Surveying(p,site,heading,7,3.68f);
                Fill(g);
            }
            heading=g.Bearing;
            rain=GameObject.Find("Light through the Great Fault/Shower")?.GetComponent<MeshRenderer>();
            for(int j=0;j<rate;j++)g.Drive(default,false,default,0,dt);
            Debug.Log($"FLOW route {site} at {g.Traveler.Position} heading={heading:F1} found rain={rain!=null}");
        }
        void Sample(){
            if(!rain||!rain.enabled)return;
            rain.GetPropertyBlock(block);
            int n=RoundToInt(block.GetFloat("_SkyPlumeCount"));
            var list=block.GetVectorArray("_SkyPlumes");
            if(site<100){
                var weights=block.GetFloatArray("_SkyWeights");
                if(tick==0){entry=list;density=weights;sources=n;}
                Need(n==sources,"Mist count followed the lens");
                for(int k=0;k<n;k++){
                    Need(list[k]==entry[k]&&weights[k]==density[k],"Impact changed on rotation at "+site+" frame "+tick);
                    checks++;
                }
            }
            var eye=cam.transform.position;
            for(int k=0;k<n;k++){
                Vector3 at=list[k],d=at-eye;
                float dot=Vector3.Dot(d.normalized,cam.transform.forward);
                if(dot<.5f)continue;
                data.WriteLine(FormattableString.Invariant($"{site}\t{tick}\t{g.Station:F3}\t{eye.x:F4}\t{eye.y:F4}\t{eye.z:F4}\t{g.Bearing:F2}\t{at.ToString("F2")}\t{list[k].w:F4}\t{d.magnitude:F3}\t{dot:F4}"));
            }
        }
        void StepForward(){
            if(site<100){
                float pose=tick*(60f/rate);
                float yaw=heading+SmoothStep(0,180,InverseLerp(30,66,pose))*SmoothStep(1,0,InverseLerp(126,153,pose));
                g.Drive(default,false,new Vector2(DeltaAngle(g.Bearing,yaw),0),0,dt);
            }else{
                float s=g.Station;Vector3 p=g.Traveler.Position;
                var v=Surface(s+1.16f)-p;
                var aim=Surface(s+6.2f)-p;
                float dir=Atan2(v.x,v.z)*Rad2Deg;
                float turn=Clamp(DeltaAngle(g.Bearing,Atan2(aim.x,aim.z)*Rad2Deg)*.056f,-.65f,.65f)*(60f/rate);
                float a=(dir-g.Bearing-turn)*Deg2Rad;
                g.Drive(new Vector2(Sin(a),Cos(a)),true,new Vector2(turn,0),0,dt);
            }
            if(site<100||tick%8==0)Sample();
            tick++;
        }
        try{
            if(flag("BEDS")=="1"||flag("BUDGET")=="1"){
                var before=cam.targetTexture;
                var rt=RenderTexture.GetTemporary(w,w*9/16,24,RenderTextureFormat.RGB111110Float,RenderTextureReadWrite.Linear,4);
                try{
                    cam.targetTexture=rt;
                    cam.aspect=16f/9;
                    Start(sections[0]);
                    bool plants=flag("BEDS")=="1";
                    using var audit=plants?new FlowerAudit(g):null;
                    using var cost=new StreamWriter(proof+"/detail.tsv");
                    cost.WriteLine("route\tframe\tstation\tprops\tpropPairs\tpropInstant\tcups\tcupPairs\tcupInstant\trime\trimePairs\trimeInstant\tbanks\tbankFaces\tfaultFaces\tfaultPairs\tfaultInstant\tshadowFaces\tshadowPairs");
                    var walls=World<FaultWall>("walls");
                    var rocks=World<Terraces>("terraces");
                    var trunks=World<Ornaments>("landmarks");
                    var goblets=World<GobletForest>("forest");
                    var herbs=World<LayersFlora>("herbs");
                    foreach(int id in sections){
                        if(site!=id)Start(id);
                        int props=0,cups=0,ice=0,total=0,fallback=0;
                        for(int i=0;i<frames(id);i++){
                            StepForward();
                            cam.Render();
                            audit?.Scan(id,i);
                            props=Max(props,trunks.LastTriangles);
                            cups=Max(cups,goblets.LastTriangles);
                            ice=Max(ice,herbs.ColdTriangles);
                            total+=trunks.Blends+goblets.Blends+herbs.ColdBlends;
                            fallback+=trunks.Instant+goblets.Instant+herbs.ColdInstant;
                            cost.WriteLine(FormattableString.Invariant($"{id}\t{i}\t{g.Station:F2}\t{trunks.LastTriangles}\t{trunks.Blends}\t{trunks.Instant}\t{goblets.LastTriangles}\t{goblets.Blends}\t{goblets.Instant}\t{herbs.ColdTriangles}\t{herbs.ColdBlends}\t{herbs.ColdInstant}\t{rocks.Blends}\t{rocks.ResidentTriangles}\t{walls.Triangles}\t{walls.Blends}\t{walls.Instant}\t{trunks.LastShadowTriangles}\t{trunks.ShadowPairs}"));
                            Need(walls.Triangles<=FaultWall.Budget,"Fault triangle budget");
                        }
                        audit?.Print(id);
                        Debug.Log($"BLEND route {id} overlap samples {total}, no room {fallback}, max costs {props}/{cups}/{ice}");
                        Need(props<=Ornaments.HomeLimit&&cups<=GobletForest.TriangleLimit&&ice<=FrostGlen.Budget,"Triangle budget at "+id);
                    }
                }finally{
                    cam.targetTexture=before;cam.ResetAspect();
                    RenderTexture.ReleaseTemporary(rt);
                }
            }else if(string.IsNullOrEmpty(encoder)){
                Photograph(cam,"Sample",w,w*9/16,3,sections.Length,i=>{
                    if(i%3==0)Start(sections[i/3]);
                    int end=(site<100?new[]{26,154,234}:new[]{12,240,470})[i%3];
                    while(tick<end)StepForward();
                });
            }else{
                int total=0,j=0;
                foreach(int s in sections)total+=frames(s);
                LookStudy.Record(cam,encoder,Path.GetFullPath(proof+"/Route.mp4"),w,w*9/16,total*fps/60,f=>{
                    if(f==0||tick==frames(site))Start(sections[j++]);
                    for(int n=0;n<60/fps;n++)StepForward();
                },"",fps);
            }
            Debug.Log($"FLOW stable source samples {checks}");
        }finally{g.ReturnToGarden();}
    }
}
