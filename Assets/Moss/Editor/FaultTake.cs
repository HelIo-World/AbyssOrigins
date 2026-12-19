using UnityEngine;
using static UnityEngine.Mathf;
using System.IO;

public static partial class LayerReview {
    public static void FaultFilm(){
        Studio.Begin();
        var game=Opening.Check(false);
        var cam=game.GetComponent<Camera>();
        game.Tick(.015f);
        Need(game.SelectHero(1)&&game.VisitSite(RimRoute.Site),"Enter high cup");
        Fill(game);
        Need(game.BeginPrologue(),"Begin film");
        Need(!game.Member(0).gameObject.activeInHierarchy,"Third explorer in film");
        var dest=RimRoute.FaultLanding;
        Debug.Log($"ABSEIL actors present {game.Member(1).name} + {game.Member(2).name} high={dest:F3}");
        const int rate=30;
        var cast=new[]{game.Member(1).GetComponent<ExpeditionActor>(),game.Member(2).GetComponent<ExpeditionActor>()};
        var planted=new Vector3[4];
        float drift=0;
        var bones=new MaterialPropertyBlock();
        float maxBend=0;
        void Sample(float t){
            game.SamplePrologue(t);
            Need(game.InPrologue&&!game.Member(0).gameObject.activeInHierarchy,"Unexpected party "+t);
            // The extended hand and the dark cylinder share a straight
            // axis. Read the matrices used by the live skin, after posing.
            if(t>=8.34f&&t<=19.29f){
                var arm=cast[0];arm.paint[0].GetPropertyBlock(bones);
                var pose=bones.GetMatrixArray("_Wayfarer");
                var elbow=pose[7].MultiplyPoint3x4(arm.joints[7]);
                var cuff=pose[7].MultiplyPoint3x4(arm.joints[8]);
                var palm=pose[8].MultiplyPoint3x4(arm.joints[8]);
                maxBend=Mathf.Max(maxBend,Vector3.Angle(cuff-elbow,palm-cuff));
            }
            if(t<5.02f)for(int i=0;i<4;i++){
                var who=cast[i/2];
                var sole=who.transform.TransformPoint((i&1)==0?who.FootLeft:who.FootRight);
                if(planted[i]==Vector3.zero)planted[i]=sole;
                drift=Mathf.Max(drift,Vector3.Distance(planted[i],sole));
            }
            if(t>=18.6f)Need(Vector3.Distance(dest,game.Member(1).position)<.01f,"Touchdown");
        }
        string encoder=Studio.flag("ENCODER");
        if(encoder!=""){
            int width=int.Parse(Studio.flag("REEL_WIDTH","1600"));
            var path=Path.GetFullPath(Studio.proof+"/UnderTheMist.mp4");
            LookStudy.Record(cam,encoder,path,width,width*9/16,RoundToInt(GalleryWalk.PrologueLength*rate),i=>{
                Sample(i/(float)rate);
                if(i%90==0)Debug.Log($"ABSEIL film {i/rate}s");
            },"",rate);
            Debug.Log("ABSEIL video "+path);
        }else{
            string shots=Studio.flag("SHOTS","08 25 31 40 52 70 77 84 90 97 103 112 114 125 133 145 156 160 170 176 182 187 194 199 204 220");
            foreach(var code in shots.Split(' ')){
                float t=int.Parse(code)*.1f;
                Sample(t);
                Debug.Log($"ABSEIL {t:F2} at {game.Member(1).position:F3} camera {cam.transform.position:F3}");
                Plate.Print(cam,"f"+code,1024,576,1,1,k=>{});
                if(code=="145"&&Studio.flag("POSES")=="1"){
                    var x=game.Member(1);
                    for(int i=0;i<6;i++){
                        var target=x.TransformPoint(new Vector3(.10f,.628f,-.053f));
                        var pos=target+x.rotation*Quaternion.Euler(8,60*i,0)*Vector3.back*1.72f;
                        cam.fieldOfView=31;
                        cam.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(target-pos));
                        Plate.Print(cam,"fA"+i,912,512,1,1,k=>{});
                    }
                }
            }
        }
        Debug.Log($"ABSEIL cuff and cable {maxBend:F3} degrees");
        Need(maxBend<.6f,"Wrist and tether axes");
        Debug.Log($"ABSEIL ledge shoe drift {drift*1000:F2} mm");
        Need(drift<.002f,"Sliding at the ledge");
        game.SamplePrologue(GalleryWalk.PrologueLength);
        Need(!game.InPrologue&&game.Member(0).gameObject.activeInHierarchy&&game.Cup==RimRoute.High,"Restore party");
        Need(game.BeginPrologue(),"Replay");
        game.SamplePrologue(13.41f);
        game.EndPrologue();
        game.Drive(default,false,default,0,1f/60);
        Need(!game.InPrologue&&game.Member(0).gameObject.activeInHierarchy&&game.InteractWithRim(),"Replay exit and next cast");
        Debug.Log("ABSEIL PASS two travellers, end, replay, skip, cast");
        if(Studio.flag("SCARP")=="1")FaultOutcrop(game,cam);
        if(Studio.flag("LIGHT_PROOFS")=="1")FacesInShade();
    }
    // Inspect the same rock in the arrival film and from the playable bank.
    static void FaultOutcrop(GalleryWalk g,Camera cam){
        // The preceding replay check starts a grapple. Return to the cup
        // before asking the in-game travel menu to switch districts.
        Need(g.VisitSite(RimRoute.Site),"Return to the source cup");
        Fill(g);
        Land(g,0,1);
        Plate.Print(cam,"entrance",1088,612,1,1,i=>{});
        void Survey(string file,float a,float b,float range){
            var eye=Descent.Square(a,0,2.13f);
            var look=Descent.Square(b,range,1.04f);
            cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(look-eye));
            cam.fieldOfView=58;
            g.Landscape.View(eye,6);
            Plate.Print(cam,file,1088,612,1,1,i=>{});
        }
        Survey("exit",10,18,0);
        Survey("return",23,13,0);
        Survey("flank",41,56,-2);
        Land(g,1,1);
        Plate.Print(cam,"mouth",1088,612,1,1,i=>{});
        Need(g.VisitSite(RimRoute.Site),"Check the cliff from the high cup");
        Fill(g);
        var eye=RimRoute.FaultLanding+Vector3.up*1.45f;
        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(Descent.Square(39,0,0)-eye));
        cam.fieldOfView=56;
        g.Landscape.View(eye,6);
        Plate.Print(cam,"upstream",1088,612,1,1,i=>{});
    }
    // One neutral pose at the same angle in the studio, the upper pools
    // and the flowers. Only the clock and the scene's actual lights change.
    static void FacesInShade(){
        foreach(bool study in new[]{true,false}){
            var g=Opening.Check(study);
            g.Tick(.01f);
            var cam=g.GetComponent<Camera>();
            var focus=g.GetComponent<Focus>();
            void Draw(int id){
                Need(g.SelectHero(id),"Check portrait "+id);
                var item=g.CurrentActor;
                var person=item.GetComponent<ExpeditionActor>();
                item.rotation=Quaternion.identity;
                if(person){person.ResetPose();person.Perform(0,Vector3.zero,0,null,-1,0);}
                else item.GetComponent<Wayfarer>().Idle(0);
                focus.Apply();
                var p=item.position;
                Studio.Aim(cam,9,0,p.y+g.EyeLevel-.016f,.368f,1.6f,p.x,p.z);
            }
            foreach(var station in study?new[]{-1}:new[]{5,17}){
                if(!study)Land(g,station,2);
                var times=study?new[]{720}:new[]{720,1170,1380};
                foreach(int minute in times){
                    if(!study){DialReviewMinute(g,minute);g.Tick(0);}
                    Plate.Print(cam,"skin-"+station+"-"+minute,424,374,3,1,i=>Draw(2-i));
                    // The face, paws and ear fur meet different materials.
                    // Check their continuity in one still from either side.
                    var pos=g.CurrentActor.position;
                    Plate.Print(cam,"paws-"+station+"-"+minute,410,612,2,1,i=>
                        Studio.Aim(cam,i==0?-16:56,3,pos.y+.6f,1.36f,2.7f,pos.x,pos.z));
                }
            }
        }
    }
}
