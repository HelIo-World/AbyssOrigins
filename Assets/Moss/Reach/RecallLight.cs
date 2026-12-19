using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// One shared batch for all recalls, awake only for the short arrival.
// The party motors are already in their normal reachable slots.
public sealed partial class GalleryWalk {
    RecallLight returning;
    void Summon(int id){
        returning??=new RecallLight();
        returning.Begin(id,Member(id),focus.time);
    }
    sealed class RecallLight : System.IDisposable {
        static readonly int Home=Shader.PropertyToID("_HomeLight");
        readonly MaterialPropertyBlock paint=new();
        readonly GameObject haze;
        readonly Mesh dust;
        readonly Material light;
        readonly List<Vector3> pos=new(400);
        readonly List<Vector2> uv=new(400);
        readonly List<Color> tint=new(400);
        readonly List<int> ix=new(600);
        readonly float[] start=new float[Members];
        readonly Transform[] target=new Transform[Members];
        readonly Renderer[][] parts=new Renderer[Members][];
        bool active;
        public RecallLight(){
            dust=new Mesh{name="Returning spores"};dust.MarkDynamic();
            light=new Material(Resources.Load<Shader>("Rim/Recall"));
            haze=new GameObject("Party • drifting light");
            haze.AddComponent<MeshFilter>().sharedMesh=dust;
            var r=haze.AddComponent<MeshRenderer>();
            r.sharedMaterial=light;
            r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            r.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
            r.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
            haze.SetActive(false);
        }
        public void Begin(int id,Transform member,float now){
            if(parts[id]==null||parts[id].Length==0||!parts[id][0]||!parts[id][0].transform.IsChildOf(member))
                parts[id]=member.GetComponentsInChildren<Renderer>(true);
            target[id]=member;
            start[id]=now;
            active=true;
        }
        void Reveal(int id,Vector4 front){
            foreach(var r in parts[id])if(r){
                r.GetPropertyBlock(paint);
                paint.SetVector(Home,front);
                r.SetPropertyBlock(paint);
            }
        }
        void Mote(Vector3 center,Vector3 right,Vector3 up,Color color){
            int i=pos.Count;
            pos.Add(center-right-up);pos.Add(center+right-up);
            pos.Add(center+right+up);pos.Add(center-right+up);
            uv.Add(new(-1,-1));uv.Add(new(1,-1));uv.Add(new(1,1));uv.Add(new(-1,1));
            for(int j=0;j<4;j++)tint.Add(color);
            ix.Add(i);ix.Add(i+1);ix.Add(i+2);ix.Add(i);ix.Add(i+2);ix.Add(i+3);
        }
        public void Render(float time,Transform view){
            if(!active)return;
            active=false;
            var x=view.right;
            var y=view.up;
            pos.Clear();uv.Clear();tint.Clear();ix.Clear();
            for(int i=0;i<Members;i++){
                var who=target[i];
                if(!who)continue;
                float age=time-start[i];
                if(age>.73f||age<0){Reveal(i,Vector4.zero);target[i]=null;continue;}
                active=true;
                float h=i==0?1.43f:1.18f;
                float t=Clamp01((age-.018f*i)/.395f);
                var p=who.position;
                Reveal(i,t>=1?Vector4.zero:new Vector4(p.x,p.y,p.z,Max(.001f,t)));
                float shine=Curve(0,.075f,age)*(1-Curve(.29f,.55f,age));
                var origin=p+Vector3.up*Lerp(.16f,h*.77f,t);
                var foam=new Color(.48f,.88f,.76f,.245f*shine);
                Mote(origin-x*.09f,x*.44f,y*.58f,foam);
                Mote(origin+x*.102f,x*.42f,y*.44f,foam);
                for(int k=0;k<28;k++){
                    float u=Repeat(.6879f*k+.126f*i,1),v=Repeat(.344f*k+.431f,1);
                    float seed=u*6.2832f+age*(v*2-1)*.9f;
                    float r=(.096f+.195f*v)*(1+.31f*age);
                    float life=Clamp01((age-.31f*Repeat(k*.513f,1))/(.26f+.16f*v));
                    if(life<=0||life>=1)continue;
                    float z=.027f+.37f*life+h*.87f*Repeat(.521f*k,1);
                    var center=p+new Vector3(r*Cos(seed),z,r*Sin(seed));
                    var c=k%3==0?new Color(1.12f,.87f,.46f):new Color(.58f,1.08f,.92f);
                    c.a=Sin(life*PI);
                    float size=(.015f+.022f*u)*(.6f+.47f*c.a);
                    Mote(center,x*size,(y+x*.18f*Sin(seed))*size*(1.46f+v),c);
                }
            }
            if(haze.activeSelf!=active)haze.SetActive(active);
            if(!active)return;
            dust.Clear();
            dust.SetVertices(pos);dust.SetColors(tint);
            dust.SetUVs(0,uv);dust.SetTriangles(ix,0);
        }
        public void Reset(){
            if(!active)return;
            for(int i=0;i<Members;i++){
                if(target[i])Reveal(i,Vector4.zero);
                target[i]=null;
            }
            if(haze)haze.SetActive(false);
            active=false;
        }
        public void Dispose(){
            Reset();
            foreach(var o in new UnityEngine.Object[]{haze,dust,light}){
                if(!o)continue;
                if(Application.isPlaying)UnityEngine.Object.Destroy(o);else UnityEngine.Object.DestroyImmediate(o);
            }
        }
    }
}
