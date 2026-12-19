using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
using static Descent;

// The same streaming object is used in play and by the still-image survey.
// The parent owns the whole local world. Mesh coordinates are world metres.
public sealed class Terraces : IDisposable {
    const MeshUpdateFlags Flags=MeshUpdateFlags.DontRecalculateBounds|
        MeshUpdateFlags.DontValidateIndices|MeshUpdateFlags.DontResetBoneBounds;
    static readonly VertexAttributeDescriptor[] Format={
        new(VertexAttribute.Position,VertexAttributeFormat.Float32,3),
        new(VertexAttribute.Normal,VertexAttributeFormat.Float32,3),
        new(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,4)
    };
    sealed class Rock {
        public readonly MeshRenderer surface;
        public readonly Mesh shape;
        public int faces;
        public TerracesShape.Pebble[] feet=Array.Empty<TerracesShape.Pebble>();
        public int contacts;
        public bool current;
        public Rock previous;
        public float started;
        public Rock(Transform parent,Material mat){
            var o=new GameObject("Bank and overhang"){hideFlags=HideFlags.DontSave};
            o.transform.SetParent(parent,false);
            shape=new Mesh{name="Cut bank",hideFlags=HideFlags.DontSave};
            shape.MarkDynamic();
            o.AddComponent<MeshFilter>().sharedMesh=shape;
            surface=o.AddComponent<MeshRenderer>();
            surface.sharedMaterial=mat;
            surface.receiveShadows=true;
            surface.lightProbeUsage=LightProbeUsage.Off;
            surface.reflectionProbeUsage=ReflectionProbeUsage.Off;
            surface.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        }
        public void Apply(TerracesShape data){
            var min=data.Low; var max=data.High;
            var box=new Bounds((min+max)*.5f,max-min+Vector3.one*.03f);
            shape.SetVertexBufferParams(data.Nv,Format);
            shape.SetIndexBufferParams(data.Nt,IndexFormat.UInt16);
            shape.SetVertexBufferData(data.V,0,0,data.Nv,0,Flags);
            shape.SetIndexBufferData(data.T,0,0,data.Nt,Flags);
            shape.subMeshCount=1;
            shape.SetSubMesh(0,new SubMeshDescriptor(0,data.Nt,MeshTopology.Triangles){
                bounds=box,firstVertex=0,vertexCount=data.Nv
            },Flags);
            shape.bounds=box;
            faces=data.Nt/3;
            current=true;
            contacts=data.impressionCount;
            if(feet.Length<contacts)Array.Resize(ref feet,contacts);
            Array.Copy(data.impressions,feet,contacts);
            surface.shadowCastingMode=data.Level<2?ShadowCastingMode.On:ShadowCastingMode.Off;
            surface.enabled=true;
        }
    }
    readonly Transform ridges;
    readonly Camera lens;
    readonly Material material;
    readonly TerracesLoader loader;
    readonly Rock[] resident=new Rock[TerracesShape.Count];
    readonly Stack<Rock> spares=new Stack<Rock>(160);
    readonly List<Rock> owned=new List<Rock>(160);
    readonly List<Rock> swapping=new List<Rock>(16);
    readonly MaterialPropertyBlock pass=new MaterialPropertyBlock();
    static readonly int Pair=Shader.PropertyToID("_ReliefPair");
    float clock=-1;
    bool disposed,advancing;
    public int Blends=>swapping.Count;
    public int ResidentTriangles {get;private set;}
    public int Cells=>loader.Active;
    public int Waiting=>loader.Waiting;
    public int Uploads=>loader.Uploads;
    public bool Settled=>!disposed&&loader.Settled;
    public Terraces(Transform parent,Camera lens){
        this.lens=lens;
        material=Resources.Load<Material>("Reach/Bank");
        if(!material)throw new InvalidOperationException("Run TerraceBake.Build() to create the bank material.");
        // Place habitat washes by the same landmarks as the footpath. Keep
        // the texture coordinates in metres so grain size never changes.
        Shader.SetGlobalVector("_BankUpper",new Vector4(Acid,Cave,Blue,PetalGate));
        Shader.SetGlobalVector("_BankMiddle",new Vector4(Field,Hanging,SlateGorge,Curtain));
        Shader.SetGlobalVector("_BankLower",new Vector4(Jets,FrostRib,SeaLip,Length));
        ridges=new GameObject("The Fourth • suspended terraces"){hideFlags=HideFlags.DontSave}.transform;
        ridges.SetParent(parent,false);
        try{
            foreach(var name in new[]{"Burrow","Pipes","Glacier","Brash"}){
                var m=Resources.Load<Mesh>("Reach/"+name);
                if(!m)throw new InvalidOperationException("Carve "+name+" first.");
                var part=new GameObject(name){hideFlags=HideFlags.DontSave};
                part.transform.SetParent(ridges,false);
                part.AddComponent<MeshFilter>().sharedMesh=m;
                var coat=part.AddComponent<MeshRenderer>();
                coat.sharedMaterial=material;
                coat.lightProbeUsage=LightProbeUsage.Off;
                coat.reflectionProbeUsage=ReflectionProbeUsage.Off;
                coat.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
            }
            loader=new TerracesLoader(Accept,Return);
        }
        catch{Destroy(ridges.gameObject);throw;}
    }
    internal void Footprints(LeafShade atlas,Vector3 eye){
        foreach(var rock in owned){
            if(rock.faces==0||rock.contacts==0||!rock.current)continue;
            if(rock.shape.bounds.SqrDistance(eye)>18*18)continue;
            for(int i=0;i<rock.contacts;i++){
                ref var item=ref rock.feet[i];
                var f=item.foot;
                atlas.Ellipse(f.x,f.y,f.z,f.w,item.dx,item.dz,2.2f);
            }
        }
    }
    Rock Rent(){
        if(spares.Count>0)return spares.Pop();
        var fresh=new Rock(ridges,material);
        owned.Add(fresh);
        return fresh;
    }
    void Recycle(Rock old){
        ResidentTriangles-=old.faces;
        old.faces=0;
        old.surface.enabled=false;
        old.surface.SetPropertyBlock(null);
        old.shape.Clear(false);
        spares.Push(old);
    }
    void Finish(Rock current){
        if(current.previous==null)return;
        Recycle(current.previous);
        current.previous=null;
        current.surface.SetPropertyBlock(null);
        swapping.Remove(current);
    }
    void Cover(Rock rock,float t){
        pass.SetFloat(Pair,t);
        rock.surface.SetPropertyBlock(pass);
        pass.SetFloat(Pair,-t);
        rock.previous.surface.SetPropertyBlock(pass);
    }
    void Accept(TerracesShape data){
        int i=data.Cell;
        Rock old=resident[i];
        if(old!=null)Finish(old);
        var rock=resident[i]=old==null||advancing?Rent():old;
        ResidentTriangles-=rock.faces;
        rock.Apply(data);
        ResidentTriangles+=rock.faces;
        if(old==null||rock==old)return;
        // A sector swap comes from the loader, not the camera. Reuse the old
        // strip until all of its samples have been handed to the new mesh.
        // Keep the outgoing caster until the colour, depth and shadow masks
        // agree. A distant level without a shadow now fades out of the atlas.
        old.current=false;
        rock.previous=old;
        rock.started=clock;
        swapping.Add(rock);
        Cover(rock,.00025f);
    }
    void Return(int i){
        var rock=resident[i];
        if(rock==null)return;
        Finish(rock);
        Recycle(rock);
        resident[i]=null;
    }
    public void Tick(Vector3 feet,float s,float time){
        if(disposed||!lens||!ridges)return;
        float dt=time-clock;
        advancing=clock>=0&&dt>0&&dt<=.24f;
        clock=time;
        for(int i=swapping.Count-1;i>=0;i--){
            var rock=swapping[i];
            float u=(time-rock.started)/.42f;
            if(u>=1||dt>.24f||dt<0)Finish(rock);
            else Cover(rock,Mathf.Clamp(Mathf.SmoothStep(0,1,u),.00025f,.99975f));
        }
        loader.Update(feet,Mathf.Clamp(s,0,Descent.Length),lens.farClipPlane);
    }
    static void Destroy(Object obj){
        if(!obj)return;
        if(Application.isPlaying)Object.Destroy(obj);
        else Object.DestroyImmediate(obj);
    }
    public void Dispose(){
        if(disposed)return;
        disposed=true;
        loader.Dispose();
        if(ridges)ridges.gameObject.SetActive(false);
        foreach(var strip in owned)Destroy(strip.shape);
        if(ridges)Destroy(ridges.gameObject);
        owned.Clear();spares.Clear();swapping.Clear();
        Array.Clear(resident,0,resident.Length);
    }
}
