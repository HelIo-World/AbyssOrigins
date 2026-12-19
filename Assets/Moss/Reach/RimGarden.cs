using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static RimRoute;

internal sealed class RimGarden:System.IDisposable {
    readonly GameObject group;
    readonly Material cable,silk;
    readonly Mesh tether=new Mesh{name="Motor arm"},veil=new Mesh{name="Field"};
    readonly GameObject screen,line;
    readonly Brush wire=new Brush();
    readonly Vector3 up=Vector3.up;
    public bool Sensing=>screen.activeSelf;
    public bool Taut=>line.activeSelf;
    public bool Active {get=>group.activeSelf;set{if(value!=Active)group.SetActive(value);}}
    // Keep potential grips in full detail independently of camera yaw.
    // The two meshes come from the same authoring pass and material.
    struct Bank {
        public MeshRenderer near,far;
        public DetailBlend phase;
        public bool reduced;
        public float last;
    }
    readonly Bank[] banks=new Bank[RimRoute.Count];
    readonly MaterialPropertyBlock inkPair=new MaterialPropertyBlock();
    int frame;
    public void Detail(Vector3 eye,float time){
        frame++;
        for(int i=1;i<banks.Length;i++){
            if(Shore(i))continue;
            ref var bank=ref banks[i];
            float radius=12f*Scale(i);
            float edge=Vector3.Distance(eye,Seat(i))-radius;
            // Hysteresis outside the longest cast. Blend only while moving
            // between detail levels, never leave a stopped view dithered.
            bank.reduced=edge>(bank.reduced?Reach+4:Reach+10);
            float fraction=bank.phase.Select(bank.reduced?1:0,frame,time,out _,.47f);
            float mix=bank.reduced?-fraction:fraction;
            if(mix==bank.last && bank.far.enabled==(bank.reduced||mix!=0))continue;
            bank.near.enabled=!bank.reduced||mix!=0;
            bank.far.enabled=bank.reduced||mix!=0;
            if(mix!=0||bank.last!=0){
                inkPair.SetFloat(DetailBlend.Property,mix);
                bank.near.SetPropertyBlock(mix==0?null:inkPair);
                inkPair.SetFloat(DetailBlend.Property,-mix);
                bank.far.SetPropertyBlock(mix==0?null:inkPair);
            }
            bank.last=mix;
        }
    }
    public RimGarden(){
        group=new GameObject("Giant cups • Echo crossing");
        cable=new Material(Resources.Load<Shader>("Rim/Filigree"));
        silk=new Material(Resources.Load<Shader>("Rim/Membrane"));
        // Share the main trail's living cup, including its own grass,
        // flowing rim and shallow water. The UI alone marks the grip.
        var levels=Resources.Load<GameObject>("Goblet/Shallow").GetComponent<LODGroup>().GetLODs();
        var lip=levels[0].renderers[0];
        var crown=lip.GetComponent<MeshFilter>().sharedMesh;
        var far=levels[1].renderers[0].GetComponent<MeshFilter>().sharedMesh;
        for(int i=1;i<RimRoute.Count;i++){
            if(Shore(i))continue;
            var cup=Place("Shallow",crown,lip.sharedMaterial);
            cup.transform.SetPositionAndRotation(Seat(i),Quaternion.LookRotation(Axis(i),up));
            cup.transform.localScale=new Vector3(Scale(i),.85f,Scale(i));
            var ridge=Place("ShallowFar",far,lip.sharedMaterial);
            ridge.transform.SetParent(cup.transform,false);
            banks[i].near=cup.GetComponent<MeshRenderer>();
            banks[i].far=ridge.GetComponent<MeshRenderer>();
            banks[i].far.enabled=false;
        }
        tether.MarkDynamic();
        line=Place("Mechanical forearm",tether,cable);line.SetActive(false);
        Curtain();screen=Place("Nanachi • sounding",veil,silk);screen.SetActive(false);
    }
    GameObject Place(string name,Mesh mesh,Material ink){
        var o=new GameObject(name);
        o.transform.SetParent(group.transform,false);
        o.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=o.AddComponent<MeshRenderer>();
        r.sharedMaterial=ink;r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        r.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
        r.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
        return o;
    }
    void Curtain(){
        // One continuous open membrane. Only the selected rise has a renderer.
        var b=new Brush();
        for(int row=0;row<=66;row++)for(int k=0;k<=84;k++){
            int j=b.Count;
            b.V(new Vector3(k/42f-1,0,row/33f-1),Color.white);
            if(row*k>0){b.Face(j-86,j-85,j);b.Face(j-86,j,j-1);}
        }
        b.Finish(veil);
        veil.bounds=new Bounds(Vector3.zero,Vector3.one*4);
    }
    public void Sense(RimRoute.Leg leg,float time){
        var d=leg.Target-leg.A;
        var basePoint=leg.A;
        basePoint.y+=d.y*.405f;
        d.y=0;
        screen.transform.SetPositionAndRotation(basePoint+d*.52f,Quaternion.LookRotation(d,up));
        screen.transform.localScale=new(5.75f,1,d.magnitude*.37f);
        silk.SetFloat("_Density",leg.field);
        silk.SetFloat("_Frequency",leg.Frequency);
        silk.SetFloat("_Revealed",time);
        screen.SetActive(true);
    }
    public void ClearSight(){if(screen)screen.SetActive(false);}
    public void Stow()=>line.SetActive(false);
    public void Sling(Vector3 wrist,Vector3 tip){
        var d=tip-wrist;
        if(d.sqrMagnitude<.0009f){Stow();return;}
        wire.Clear();
        int n=Clamp((int)(d.magnitude/.19f),3,196);
        var axis=d.normalized;
        var x=Vector3.Cross(axis,Abs(axis.y)<.99f?up:Vector3.forward).normalized;
        var z=Vector3.Cross(x,axis);
        for(int i=0;i<=n;i++){
            float f=(float)i/n;
            var root=Vector3.Lerp(wrist,tip,f);
            int j=wire.Count;
            wire.Loop(root,x,z,.021f,new(.18f,.21f,.26f),8);
            if(i>0)wire.Join(j-8,j,8);
            if(i<n&&d.magnitude/n>.045f){
                wire.Loop(root+axis*.006f,x,z,.025f,new(.054f,.058f,.082f),8);
                wire.Join(j,j+8,8);
                wire.Loop(root+axis*.032f,x,z,.025f,new(.66f,.63f,.56f),8);
                wire.Join(j+8,j+16,8);
                wire.Loop(root+axis*.04f,x,z,.021f,new(.114f,.128f,.16f),8);
                wire.Join(j+16,j+24,8);
            }
        }
        wire.Finish(tether);
        line.SetActive(true);
    }
    public void Dispose(){
        foreach(var o in new UnityEngine.Object[]{group,tether,veil,silk,cable}){
            if(!o)continue;
            if(Application.isPlaying)UnityEngine.Object.Destroy(o);else UnityEngine.Object.DestroyImmediate(o);
        }
    }
    sealed class Brush {
        readonly List<Vector3> pos=new();
        readonly List<Color> color=new();
        readonly List<int> ix=new();
        public int Count=>pos.Count;
        public void V(Vector3 p,Color c){pos.Add(p);color.Add(c);}
        public void Face(int a,int b,int c){ix.Add(a);ix.Add(b);ix.Add(c);}
        public void Join(int a,int b,int n){
            for(int j=0;j<n;j++){
                int k=(j+1)%n;
                Face(a+j,a+k,b+j);Face(a+k,b+k,b+j);
            }
        }
        public void Loop(Vector3 p,Vector3 x,Vector3 y,float r,Color c,int n){
            for(int j=0;j<n;j++){
                float a=j*(2*PI/n);
                V(p+(x*Cos(a)+y*Sin(a))*r,c);
            }
        }
        public void Clear(){pos.Clear();color.Clear();ix.Clear();}
        public void Finish(Mesh m){
            m.Clear();
            if(Count>65534)m.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(pos);m.SetColors(color);m.SetTriangles(ix,0);m.RecalculateNormals();m.RecalculateBounds();
        }
    }
}
