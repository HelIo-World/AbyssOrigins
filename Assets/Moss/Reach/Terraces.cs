using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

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
    bool disposed;
    public int ResidentTriangles {get;private set;}
    public int Cells=>loader.Active;
    public int Waiting=>loader.Waiting;
    public int Uploads=>loader.Uploads;
    public bool Settled=>!disposed&&loader.Settled;
    public Terraces(Transform parent,Camera lens){
        this.lens=lens;
        material=Resources.Load<Material>("Reach/Bank");
        if(!material)throw new InvalidOperationException("Run TerraceBake.Build() to create the bank material.");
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
    void Accept(TerracesShape data){
        int i=data.Cell;
        var rock=resident[i];
        if(rock==null){
            if(spares.Count>0)rock=spares.Pop();
            else {rock=new Rock(ridges,material);owned.Add(rock);}
            resident[i]=rock;
        }
        ResidentTriangles-=rock.faces;
        rock.Apply(data);
        ResidentTriangles+=rock.faces;
    }
    void Return(int i){
        var rock=resident[i];
        if(rock==null)return;
        ResidentTriangles-=rock.faces;
        rock.faces=0;
        rock.surface.enabled=false;
        rock.shape.Clear(false);
        resident[i]=null;spares.Push(rock);
    }
    public void Tick(Vector3 feet,float s,float time){
        if(disposed||!lens||!ridges)return;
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
        owned.Clear();spares.Clear();
        Array.Clear(resident,0,resident.Length);
    }
}
