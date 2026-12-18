using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using System;
using System.IO;
using System.Linq;
using static Studio;

public static partial class Plate{
    [Serializable] class Chart{ public Pin[] bones=Array.Empty<Pin>(); }
    [Serializable] class Pin {public string label=""; public int parent=-1;public float[] at=Array.Empty<float>();}
    public static void Install(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline only");
        var table=JsonUtility.FromJson<Chart>(File.ReadAllText("Art/Bind.json")).bones;
        int count=table.Length;
        if(count!=Wayfarer.Count)throw new InvalidDataException("New rig shape");
        var root=PrefabUtility.LoadPrefabContents(Opening.costume);
        try{
            var detail=root.GetComponent<TravelerDetail>();
            foreach(var m in new[]{detail.close,detail.walk,detail.hill}){
                if(!m||m.GetVertexAttributeDimension(VertexAttribute.TexCoord5)!=4)throw new InvalidDataException("Missing weights");
            }
            var rig=root.GetComponent<Wayfarer>();
            if(!rig)rig=root.AddComponent<Wayfarer>();
            rig.joints=new Transform[count];rig.bind=new Vector3[count];rig.parents=new int[count];
            rig.body=detail.body.GetComponent<MeshRenderer>();rig.contour=detail.ink.GetComponent<MeshRenderer>();
            rig.ground=Read<TextAsset>("Models/Cove.bytes");
            for(int i=0;i<count;i++){
                var b=table[i];var p=b.parent;
                var parent=p<0?root.transform:rig.joints[p];
                var child=parent.Find(b.label);
                if(!child){
                    child=new GameObject(b.label).transform;
                    child.SetParent(parent,false);
                }
                rig.bind[i]=new Vector3(b.at[0],b.at[1],b.at[2]);
                rig.parents[i]=p;
                rig.joints[i]=child;
            }
            rig.Unpose();
            if(!rig.Ready||!rig.ground)throw new InvalidDataException("Cannot bind prefab");
            PrefabUtility.SaveAsPrefabAsset(root,Opening.costume,out bool saved);
            if(!saved)throw new IOException(Opening.costume);
        }finally{PrefabUtility.UnloadPrefabContents(root);}
        AssetDatabase.SaveAssets();
        Act();
    }
    public static Wayfarer Rig(GalleryWalk g){
        var f=g.GetComponent<Focus>();
        var a=f.subject.GetComponent<Wayfarer>();
        if(!a||!a.Ready||!a.ground||!a.joints[4]||a.joints[4].name!="Head")throw new Exception("Bad bones");
        return a;
    }
    static void Record(Wayfarer rig,string prefix="",int state=0){
        using var dst=new BinaryWriter(File.Open(Path.Combine(proof,prefix+"poses.bin"),FileMode.Create));
        using var summary=new StreamWriter(Path.Combine(proof,prefix+"contacts.csv"));
        summary.WriteLine("s,left_track_m,right_track_m,left_lift_m,right_lift_m,left_x_m,right_x_m,miss_m");
        float worst=0,drift=0,narrow=1000,step=100f;
        if(state>0)step=15f;
        int count=state==0?Mathf.FloorToInt(Wayfarer.Duration*step):300;
        dst.Write(count+1);dst.Write(Wayfarer.Count);dst.Write(step);
        for(int i=0;i<=count;i++){
            float t=i/step;
            if(state==0)rig.Sample(t);else rig.Idle(t,state==2);
            if(rig.blush!=0)throw new InvalidDataException("Unexpected cheek tint "+t);
            for(int k=0;k<Wayfarer.Count;k++){
                var m=rig.Joint(k);
                if(Vector3.Distance(rig.transform.InverseTransformPoint(rig.joints[k].position),rig.Local(k))>.00001f)
                    throw new Exception("Hierarchy drift "+k);
                for(int x=0;x<3;x++)for(int y=0;y<4;y++){
                    if(!float.IsFinite(m[x,y]))throw new InvalidDataException("Non-finite joint");
                    dst.Write(m[x,y]);
                }
            }
            for(int j=0;j<4;j++)dst.Write(rig.expression[j]);
            var a=rig.footL;var b=rig.footR;
            var left=rig.Local(Wayfarer.Minus+2);var right=rig.Local(Wayfarer.Plus+2);
            worst=Mathf.Max(worst,rig.highestMiss);
            float d=state==0?Wayfarer.Distance(t):Wayfarer.Length*(state==2?1:.5f);
            if(state!=1&&a.lift==0)drift=Mathf.Max(drift,Mathf.Abs(d-left.z-a.station));
            if(state!=1&&b.lift==0)drift=Mathf.Max(drift,Mathf.Abs(d-right.z-b.station));
            narrow=Mathf.Min(narrow,right.x-left.x);
            summary.WriteLine(FormattableString.Invariant($"{t:F3},{d-left.z:F6},{d-right.z:F6},{a.lift:F6},{b.lift:F6},{left.x:F6},{right.x:F6},{rig.highestMiss:F8}"));
        }
        Debug.Log("ORIGIN pose samples "+(count+1)+" ankle miss "+worst+" slide "+drift+" spacing "+narrow);
        if(!float.IsFinite(worst)||worst>.00025f||drift>.00025f||narrow<.163f)throw new InvalidDataException("IK rejection");
    }
    public static void Act(){
        Begin();
        if(!Application.isBatchMode)throw new InvalidOperationException();
        var g=Opening.Check(true);
        var c=g.GetComponent<Camera>();
        var rig=Rig(g);
        var f=c.GetComponent<Focus>();
        Record(rig);
        var phases=new[]{0f,.86f,1.24f,1.91f,2.456f,3.002f,3.58f,5.678f};
        var views=new[]{0f,-38f,-90f,90f,136f,180f};
        Print(c,"pose",372,568,4,2,j=>{
            rig.Sample(phases[j]);Aim(c,0,0,.604f,1.337f);f.Apply();
        });
        Print(c,"turn",414,643,3,2,j=>{
            rig.Sample(1.92f);Aim(c,views[j],0,.604f,1.347f);f.Apply();
        });
        Print(c,"eyes",454,361,3,2,j=>{
            rig.FeatureTest((j%3)*.5f,(j%3)*.5f,.128f*(j%3),-.059f*(j%3));
            Aim(c,j>=3?-42f:0,0,.763f,.281f);f.Apply();
        });
        Print(c,"sweep",402,437,4,2,j=>{
            rig.Sample(.52f+j*.204f);Aim(c,-47f,0,.566f,.622f);f.Apply();
        });
        Print(c,"track",428,512,4,2,j=>{
            rig.Sample(Wayfarer.Start+Wayfarer.Step*(j*.25f+2));Aim(c,-79f,0,.289f,.639f);f.Apply();
        });
        Print(c,"fall",425,425,3,2,j=>{
            rig.Sample(new[]{1.14f,1.77f,2.418f,3.63f,3.81f,4.65f}[j]);
            Aim(c,j<3?-14f:149f,1,j<3?.492f:.234f,j<3?.586f:.568f);f.Apply();
        });
        rig.Unpose();
    }
}

