using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Native-free storage. All OrbitRig easing, clipping, framing and FOV work
// remains in the production class. These are the only camera fields it writes.
public sealed class LensBuffer {
    public LensBuffer transform=>this;
    public bool orthographic;
    public float aspect=16f/9f,nearClipPlane=.04f,fieldOfView;
    public Vector3 position;
    public Quaternion rotation;
    public void SetPositionAndRotation(Vector3 p,Quaternion q){position=p;rotation=q;}
    public static Quaternion Euler(float x,float y,float z){
        if(z!=0)throw new ArgumentOutOfRangeException(nameof(z));
        x*=.5f*Deg2Rad;y*=.5f*Deg2Rad;
        return new Quaternion(Cos(y)*Sin(x),Sin(y)*Cos(x),-Sin(y)*Sin(x),Cos(y)*Cos(x));
    }
}

// Reuse the engine project's swept-ball implementation against GobletSight's
// actual points and faces. This is the only substitute for native PhysX.
// It intentionally reports initial overlaps as contact even if PhysX would
// ignore one. Compare borderline findings with the in-editor run.
public partial class TrailGround{
    Node[] sight;
    Face[] facets;
    Vector3[] verts;
    Vector3 Center(Face f)=>(verts[f.a]+verts[f.b]+verts[f.c])*(1f/3f);
    void Split(List<Node> tree,int lo,int count){
        Node here=new Node{low=verts[facets[lo].a],high=verts[facets[lo].a]};
        void Extend(Vector3 v){
            here.low=Vector3.Min(here.low,v);
            here.high=Vector3.Max(here.high,v);
        }
        for(int i=lo;i<lo+count;i++){
            Face f=facets[i];Extend(verts[f.a]);Extend(verts[f.b]);Extend(verts[f.c]);
        }
        int start=tree.Count;tree.Add(default);
        if(count<=8){here.link=lo;here.count=count;}
        else{
            Vector3 e=here.high-here.low;
            int dim=e.x>=e.z?0:2;
            if(e.y>e[dim])dim=1;
            Array.Sort(facets,lo,count,Comparer<Face>.Create((a,b)=>Center(a)[dim].CompareTo(Center(b)[dim])));
            int n=count/2;
            Split(tree,lo,n);
            Split(tree,lo+n,count-n);
            here.link=tree.Count;
        }
        tree[start]=here;
    }
    static TrailGround BuildSight(List<Vector3> points,List<int> indices){
        // GobletSight emits each winding twice. TrailGround.Sweep already
        // uses a two-sided triangle, so index one triangle per pair.
        var t=new TrailGround(false){verts=points.ToArray(),facets=new Face[indices.Count/6]};
        for(int i=0,j=0;i<t.facets.Length;i++,j+=6)
            t.facets[i]=new Face{a=indices[j],b=indices[j+1],c=indices[j+2]};
        var table=new List<Node>();
        t.Split(table,0,t.facets.Length);
        t.sight=table.ToArray();
        return t;
    }
    public int SightCount=>facets.Length;
    public float Cast(Vector3 p,Vector3 dir,float length,float radius){
        var inv=new Vector3(Reciprocal(dir.x),Reciprocal(dir.y),Reciprocal(dir.z));
        for(int i=0;i<sight.Length;){
            var n=sight[i++];
            if(!Intersects(n,p,inv,radius,length)){
                if(n.count==0)i=n.link;
                continue;
            }
            for(int j=n.link;j<n.link+n.count;j++){
                Face f=facets[j];
                Sweep(verts[f.a],verts[f.b],verts[f.c],p,dir,radius,ref length);
                if(length<=0)return 0;
            }
        }
        return length;
    }
}

static class Sight{
    public static readonly bool[] Active=new bool[2];
    static readonly TrailGround[] Mesh=new TrailGround[2];
    static readonly Vector3[] Place=new Vector3[2];
    static readonly Quaternion[] WorldToLocal=new Quaternion[2];
    public static void Install(int i,string name,Vector3 origin,Quaternion side){
        string id=System.IO.File.ReadAllText("Assets/Resources/Goblet/"+name+"Sight.gbsight").Trim();
        if(id!=name)throw new InvalidOperationException("Mismatched fixture "+id);
        if(Mesh[i]==null){
            Mesh[i]=TrailGround.Decode(id);
            Console.WriteLine("Sight mesh "+id+" "+Mesh[i].SightCount+" unique triangles.");
        }
        Place[i]=origin;
        WorldToLocal[i]=new Quaternion(-side.x,-side.y,-side.z,side.w);
    }
    public struct Contact{public float distance;}
    public static bool SphereCast(Vector3 p,float r,Vector3 d,out Contact hit,float distance,int mask,QueryTriggerInteraction mode){
        if(mask!=1<<FourthGround.DoorLayer||mode!=QueryTriggerInteraction.Ignore)
            throw new InvalidOperationException("Review sight layer.");
        float length=distance;
        for(int i=0;i<2;i++){
            if(!Active[i])continue;
            var q=WorldToLocal[i];
            length=Mesh[i].Cast(q*(p-Place[i]),q*d,length,r);
        }
        hit=new Contact{distance=length};
        return length<distance;
    }
}
