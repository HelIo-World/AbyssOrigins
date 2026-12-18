using UnityEditor;
using UnityEngine;
using System.IO;
using System;
using System.Collections.Generic;
using UnityEngine.Rendering;
using System.Security.Cryptography;
using Object=UnityEngine.Object;

// Import one compound asset. Refresh each resident subasset in place so
// material and mesh references survive an iteration in Blender.
public static class WildlifeBake {
    const string path="Assets/Resources/Wildlife/Ledger.asset";
    [Serializable] class Signature { public string sha256=""; }
    static string Digest(string path){
        using var hash=SHA256.Create();
        using var stream=File.OpenRead(path);
        return BitConverter.ToString(hash.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
    }
    static Mesh Read(BinaryReader f,int kind,string title){
        int count=f.ReadInt32(),indices=f.ReadInt32();
        if(count<8||count>160000||indices<=0||indices>1600000)throw new InvalidDataException(title);
        var v=new Vector3[count];var n=new Vector3[count];var c=new Color32[count];
        var tag=new List<Vector4>(count);var root=new List<Vector4>(count);var brush=new List<Vector4>(count);
        float Next()=>f.ReadSingle();
        Vector3 Three()=>new(Next(),Next(),Next());
        Vector4 Four()=>new(Next(),Next(),Next(),Next());
        for(int i=0;i<count;i++){
            v[i]=Three();n[i]=Three();
            if(n[i].sqrMagnitude<.04f)n[i]=Vector3.up;
            c[i]=((Color)Four()).gamma;
            tag.Add(Four());
            var axis=Four();axis.w=kind;root.Add(axis);
            brush.Add(Four());
        }
        var a=new int[indices];
        for(int i=0;i<indices;i++)a[i]=f.ReadInt32();
        Mesh mesh=new Mesh{name=title,indexFormat=count>65534?IndexFormat.UInt32:IndexFormat.UInt16};
        mesh.vertices=v;mesh.normals=n;mesh.colors32=c;
        mesh.SetUVs(0,tag);mesh.SetUVs(1,root);mesh.SetUVs(2,brush);
        mesh.triangles=a;
        var bounds=mesh.bounds;
        bounds.Expand(bounds.size.magnitude*(kind==2?.88f:.48f));
        mesh.bounds=bounds;
        mesh.UploadMeshData(true);
        return mesh;
    }
    static Mesh Oval(){
        var m=new Mesh{name="Soft footprint"};
        m.vertices=new Vector3[]{new(-1,0,-1),new(-1,0,1),new(1,0,1),new(1,0,-1)};
        m.uv=new Vector2[]{new(-1,-1),new(-1,1),new(1,1),new(1,-1)};
        m.triangles=new[]{0,1,2,0,2,3};m.UploadMeshData(true);return m;
    }
    public static void Build(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offline bake only");
        if(!AssetDatabase.IsValidFolder("Assets/Resources/Wildlife"))AssetDatabase.CreateFolder("Assets/Resources","Wildlife");
        var book=AssetDatabase.LoadAssetAtPath<WildCatalog>(path);
        if(!book){
            book=ScriptableObject.CreateInstance<WildCatalog>();
            AssetDatabase.CreateAsset(book,path);
        }
        var nodes=AssetDatabase.LoadAllAssetsAtPath(path);
        T Bind<T>(T incoming) where T:Object{
            foreach(var node in nodes)if(node is T existing&&existing.name==incoming.name){
                EditorUtility.CopySerialized(incoming,existing);
                Object.DestroyImmediate(incoming);
                EditorUtility.SetDirty(existing);
                return existing;
            }
            AssetDatabase.AddObjectToAsset(incoming,book);return incoming;
        }
        Material Paint(string name){
            var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Moss/Wildlife/"+name+".shader");
            if(!shader||ShaderUtil.ShaderHasError(shader))throw new InvalidDataException("Shader "+name);
            return Bind(new Material(shader){name=name,enableInstancing=true});
        }
        book.gouache=Paint("Fauna");book.outline=Paint("Fringe");book.contact=Paint("PoolShadow");
        book.oval=Bind(Oval());
        book.near=new Mesh[WildCatalog.Species];book.far=new Mesh[WildCatalog.Species];
        for(int i=0;i<WildCatalog.Species;i++){
            string id=((FaunaKind)i).ToString();
            string folder="Art/Wildlife/";
            var sig=JsonUtility.FromJson<Signature>(File.ReadAllText(folder+id+".json"));
            if(sig.sha256!=Digest(folder+id+".blend"))throw new InvalidDataException("Blender edits not exported for "+id);
            using var f=new BinaryReader(File.OpenRead(folder+"Cast/"+id+".wild"));
            if(new string(f.ReadChars(4))!="RIM1")throw new InvalidDataException(id);
            book.near[i]=Bind(Read(f,i,id+" near"));book.far[i]=Bind(Read(f,i,id+" far"));
            if(f.BaseStream.Position!=f.BaseStream.Length)throw new InvalidDataException("Unconsumed bytes "+id);
            Debug.Log($"FAUNA {id} vertices {book.near[i].vertexCount} / {book.far[i].vertexCount}");
        }
        EditorUtility.SetDirty(book);AssetDatabase.SaveAssetIfDirty(book);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        LayerReview.Animals();
    }
}
