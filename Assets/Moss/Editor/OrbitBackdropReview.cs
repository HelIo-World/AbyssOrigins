using System;
using System.IO;
using UnityEngine;
using static Studio;

// Left column is the unmodified Dawn scene. The right column switches on
// only the two in-memory background groups. No serialized assets are saved.
public static class OrbitBackdropReview {
    public static void Run(){
        if(!Application.isBatchMode||Application.isPlaying)
            throw new InvalidOperationException("Use an isolated editor batch");
        string old=Environment.GetEnvironmentVariable("MOSS_TAG");
        string tag=string.IsNullOrEmpty(old)?"OrbitBackdrop-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fff"):old;
        if(Path.GetFileName(tag)!=tag||!tag.StartsWith("Orbit",StringComparison.Ordinal))
            throw new ArgumentException("Choose an Orbit proof name");
        Environment.SetEnvironmentVariable("MOSS_TAG",tag);
        try{
            Begin();
            if(OrbitBackdrop.Attach(Opening.Check(true).GetComponent<Camera>()))
                throw new InvalidOperationException("A background was attached in Study");
            Compare(Opening.Check(false));
        }finally{Environment.SetEnvironmentVariable("MOSS_TAG",old);}
    }
    static void Compare(GalleryWalk nav){
        var lens=nav.GetComponent<Camera>();
        var focus=nav.GetComponent<Focus>();
        var pond=lens.GetComponent<Sunwell>();
        var prior=pond.reflected;
        var actor=focus.subject.gameObject;
        bool active=actor.activeSelf;
        float clock=focus.time;
        var grove=OrbitBackdrop.Attach(lens);
        if(!grove)throw new InvalidOperationException("Missing Dawn background");
        try{
            if(OrbitBackdrop.Attach(lens)!=grove||pond.reflected.Length!=prior.Length+2||pond.reflected[0]!=prior[0])
                throw new InvalidOperationException("Duplicate background or reflection mismatch");
            var pieces=grove.GetComponentsInChildren<MeshFilter>();
            int vertices=0,faces=0;
            foreach(var piece in pieces){
                vertices+=piece.sharedMesh.vertexCount;
                faces+=(int)piece.sharedMesh.GetIndexCount(0)/3;
            }
            Debug.Log($"ORIGIN Orbit backdrop {pieces.Length} meshes / {vertices} points / {faces} triangles");
            using var csv=new StreamWriter(Path.Combine(proof,"views.csv"));
            csv.WriteLine("sheet,row,x,y,z,dx,dy,dz,fov,time");
            void Pair(string name,Action<int> place){
                Plate.Print(lens,name,800,450,2,3,i=>{
                    if(i%2==0){
                        place(i/2);
                        var p=lens.transform.position;var f=lens.transform.forward;
                        csv.WriteLine(FormattableString.Invariant($"{name},{i/2+1},{p.x:R},{p.y:R},{p.z:R},{f.x:R},{f.y:R},{f.z:R},{lens.fieldOfView:R},{focus.time:R}"));
                    }
                    grove.Show(i%2==1);
                    focus.Apply();
                });
            }
            actor.SetActive(false);
            void At(string name,float phase){
                int k=Array.FindIndex(OrbitSurvey.Paths,v=>v.name==name);
                var path=OrbitSurvey.Paths[k];
                path.At(phase,out var eye,out var forward);
                ForestStudy.AimAt(lens,eye,eye+forward,path.vertical);
                focus.time=7.55f+phase*OrbitSurvey.Seconds;
            }
            foreach(string name in new[]{"west","outer","crest"})Pair(name,j=>At(name,.5f*j));
            Pair("control",j=>{
                if(j==0){nav.Choose(0);focus.time=clock;}
                else At(j==1?"canopy":"lip",.5f);
            });
            actor.SetActive(true);
            var ground=new TrailGround();
            Pair("play",j=>{
                float x=new[]{-12.7f,-12.4f,-11.2f}[j],z=j==2?-6.38f:-5.78f;
                float yaw=new[]{287.3f,317.1f,320.94f}[j];
                var feet=new Vector3(x,ground.Height(x,z),z);
                if(!ground.CanStand(feet))throw new InvalidOperationException("West station "+j);
                nav.Choose(0);focus.time=clock;nav.Explore(yaw);
                if(!nav.Exploring)throw new InvalidOperationException("Missing playable rig");
                nav.Traveler.Reset(feet,yaw);
                for(int t=0;t<30;t++)nav.Drive(default,false,new Vector2(0,t==0?-22:0),0,.05f);
                if(Vector3.Distance(nav.Traveler.Position,feet)>.0001f)
                    throw new InvalidOperationException("West viewpoint changed");
            });
        }finally{
            grove.Remove();
            actor.SetActive(active);focus.time=clock;nav.Choose(0);focus.Apply();
        }
        if(!ReferenceEquals(prior,pond.reflected))throw new InvalidOperationException("Reflection set not restored");
        Debug.Log("ORIGIN Orbit backdrop restored / Studio bypassed / "+proof);
    }
}
