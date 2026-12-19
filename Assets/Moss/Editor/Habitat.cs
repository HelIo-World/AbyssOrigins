using System;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;

// Repeatable landscape plates. The camera is the Dawn player camera.
public static partial class LayerReview {
    public static void Habitat(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        Studio.Begin();
        if(Studio.flag("REPLANT","0")=="1"){
            GobletBuild.Understory();
            GobletBuild.Validate();
            LayerSkyBuild.DeadCrystal();
            RefreshBanks();
        }
        if(Studio.flag("WALK","0")=="1")WalkSurvey.Run();
        var census=new System.Collections.Generic.Dictionary<string,int>();
        int dry=0;
        for(int n=0;n<Cells;n++){
            var plot=new Boughs(n);
            void CheckSeat(Boughs.Plant v){
                float s=At(v.p.x,v.p.z,n*Step+Step*.5f);
                if(MineralOnly(s)){
                    Need(v.name is "Crystal" or "Slate","Green growth in cave "+v.name+" at "+s);
                    dry++;
                }
                if(v.name is "Spore" or "Glow")Need(Mycelium(s),"Mushroom outside habitat at "+s);
                census.TryGetValue(v.name,out int count);
                census[v.name]=count+1;
            }
            foreach(var v in plot.plants)CheckSeat(v);
            foreach(var v in plot.Details)CheckSeat(v);
        }
        foreach(string name in new[]{"Dewbell","Emberpod","Saltstar","Nightspray","Glow","Spore"}){
            Need(census.ContainsKey(name),"Missing "+name);
            Debug.Log($"HAB {name} {census[name]}");
        }
        Debug.Log("HAB mine minerals "+dry);
        var game=Opening.Check(false);
        var cam=game.GetComponent<Camera>();
        game.Tick(.015f);
        try{
            Vector3 PlaceAt(int n){
                Land(game,n,1);
                return game.Traveler.Position;
            }
            void Shot(string file,Vector3 from,Vector3 target,float fov){
                cam.transform.SetPositionAndRotation(from,Quaternion.LookRotation(target-from));
                cam.fieldOfView=fov;
                game.Landscape.View(game.Traveler.Position,6);
                Plate.Print(cam,file,1152,648,1,1,i=>{});
            }
            var up=Vector3.up;
            var at=PlaceAt(14);
            Shot("cave",at-Along(Cave)*3.8f+up*1.6f,at+Along(Cave)*3+up*.79f,56);
            Shot("stone",at+Along(Cave)*3.5f+up*1.7f,at-Along(Cave)*4+up*1.45f,57);
            at=PlaceAt(7);
            Shot("bath",at-Out(Bath)*3.6f+up*1.6f,at+Out(Bath)*5+up*2.41f,58);
            Shot("ledge",at+Along(Bath)*4+up*1.7f,at+Out(Bath)*8-Along(Bath)*4+up*3.2f,60);
            var l=Local(BathOrigin,Bath,8.31f,6.76f);
            float s=At(l.x,l.z,Bath);
            var strip=Cross(s);
            l.y=Rise(s,Sqrt(l.x*l.x+l.z*l.z)-strip.r,strip);
            Shot("road",l-Out(Bath)*4.8f-Along(Bath)*1.3f+up*1.7f,l+up*1.18f,54);
            Shot("ridge",at+Out(Bath)*1.3f+up*1.54f,at-Along(Bath)*9+up*3.37f,59);
            Shot("flank",at+Along(Bath)*3.1f+up*1.44f,at-Along(Bath)*8+Out(Bath)*9+up*2.85f,59);
            Shot("under",at-Out(Bath)*1.3f+up*1.21f,at-Along(Bath)*8+Out(Bath)*5+up*8.6f,62);
            Shot("over",at+up*23,at-Along(Bath)*12+Out(Bath)*25,69);
            at=PlaceAt(3);
            Shot("grove",at-Along(Plates)*3.9f+up*1.3f,at+Along(Plates)*3+up*.55f,56);
            void Bloom(int n,string name){
                PlaceAt(n);
                int chain=Book[n].s;
                float score=99999;
                Boughs.Plant best=default;
                for(int j=chain/Step-1;j<=chain/Step+1;j++)
                foreach(var v in new Boughs(j).plants)if(v.name==name){
                    float d=Vector3.Distance(v.p,Stop(n))-(v.size*5);
                    if(d<score){score=d;best=v;}
                }
                Need(best.size>0,name+" not found at "+n);
                var p=best.p;
                float k=best.size;
                var view=Vector3.ProjectOnPlane(Stop(n)-p,up).normalized;
                if(name=="Emberpod")view=Quaternion.Euler(0,118,0)*view;
                float h=name=="Saltstar"?.25f:.44f;
                Shot(name,p+(view*1.87f+up*.83f)*k,p+up*(k*h),49);
                if(name!="Saltstar"){
                    var matrix=Ornaments.Planted(best,chain/Step);
                    var org=matrix.MultiplyPoint3x4(name=="Dewbell"?new Vector3(.042f,.759f,.233f):
                        name=="Emberpod"?new Vector3(.243f,1.143f,.111f):new Vector3(.139f,.926f,.198f));
                    Shot("wing"+name,org+(view*1.21f+up*.87f),org+up*.141f,48);
                }
            }
            Bloom(7,"Dewbell");
            Bloom(4,"Emberpod");
            Bloom(9,"Saltstar");
            Bloom(18,"Nightspray");
            foreach(int site in new[]{6,11,20,21}){
                at=PlaceAt(site);
                int t=Book[site].s;
                Shot("wall"+site,at-Along(t)*3.6f+up*1.46f,at+Along(t)*6+Out(t)*4.81f+up*2.57f,58);
            }
            Debug.Log("HAB complete");
        }finally{game.ReturnToGarden();}
    }
}
