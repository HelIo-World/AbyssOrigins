using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using UnityEditor.SceneManagement;
using static Studio;
using System.Linq;

public static class Optics{
    public static void LevelCheck(){
        Begin();
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Settings();Sun();
        var camera=Camera();
        var actor=Character("Traveler");
        var d=actor.GetComponent<TravelerDetail>();
        var focus=camera.gameObject.AddComponent<Focus>();
        focus.subject=actor;focus.thickness=1.25f;focus.Apply();
        foreach(int h in new[]{588,252}){
            for(int level=0;level<3;level++){
                d.test=level;
                Photograph(camera,"size"+h+"_"+level,h*2/3,h,3,2,j=>Aim(camera,new[]{0,33,-51,90,-145,180}[j],5,.607f,1.345f));
                Debug.Log("ORIGIN representation "+d.shown);
            }
        }
        d.test=-1;
        foreach(int h in new[]{732,408,207}){
            Photograph(camera,"auto"+h,h*2/3,h,1,1,j=>Aim(camera,0,0,.606f,1.321f));
            Debug.Log("ORIGIN height "+h+" uses "+d.shown);
        }
    }
    public static void Lenses(){
        Begin();
        var cam=ForestStudy.Build();
        var focus=cam.GetComponent<Focus>();
        var d=focus.subject.GetComponent<TravelerDetail>();
        var well=cam.GetComponent<Sunwell>();
        float softness=well.softness;
        var sky=cam.GetComponent<Skyfield>();
        var post=cam.GetUniversalAdditionalCameraData();
        var s=flag("SHOTS","1 12 18").Split(' ');
        int h=int.Parse(flag("HEIGHT","900")),w=h*16/9;
        foreach(string t in s){
            int id=int.Parse(t);ForestStudy.Frame(cam,id);
            foreach(var look in flag("MODES","direct basic wash").Split(' ')){
                d.test=look=="hero"?0:-1;
                post.renderPostProcessing=look!="direct";
                well.softness=look=="direct"||look=="basic"?0:softness;
                well.dapple=look!="roots";
                well.reflect=look!="flat";
                well.waves=well.caustics=look!="glass";
                well.brush=look!="material";
                well.air=look!="volume";
                sky.patterns=look!="canopy";sky.gather=look!="probes";sky.contact=look!="contact";
                focus.finish=look!="details";focus.incident=look!="incident";focus.feet=look!="feet";
                focus.thickness=look=="contour"?0:1.25f;
                if(look=="plain"){
                    focus.finish=focus.incident=focus.feet=false;
                    focus.thickness=0;
                    post.renderPostProcessing=false;
                    well.reflect=well.waves=well.caustics=well.air=well.brush=well.dapple=false;
                    well.softness=0;
                    sky.gather=sky.contact=sky.patterns=false;
                }
                Photograph(cam,ForestStudy.shots[id]+"-"+look,w,h,1,1,j=>{focus.Apply();well.Apply();sky.Evaluate();});
                Debug.Log("ORIGIN representation "+d.shown);
            }
        }
    }
}

