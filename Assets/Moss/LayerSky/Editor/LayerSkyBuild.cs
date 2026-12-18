using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Experimental.Rendering;
using System;
using System.Collections.Generic;
using System.IO;
using Object=UnityEngine.Object;

// Authored geometric water profiles and tileable fields become ordinary
// Unity assets. No runtime asset generation, readback or writable textures.
public static partial class LayerSkyBuild {
    const string Output="Assets/Resources/LayerSky/";
    const string ShaderPath="Assets/Moss/LayerSky/";
    static T Keep<T>(T value,string file) where T:Object {
        string path=Output+file;
        T current=AssetDatabase.LoadAssetAtPath<T>(path);
        value.name=Path.GetFileNameWithoutExtension(path);
        if(current){
            EditorUtility.CopySerialized(value,current);
            EditorUtility.SetDirty(current);
            Object.DestroyImmediate(value);
            return current;
        }
        AssetDatabase.CreateAsset(value,path);
        return value;
    }
    static byte[] Field(string name,int byteCount) {
        byte[] raw=File.ReadAllBytes("Art/LayerSky/"+name+".raw");
        if(raw.Length!=byteCount)throw new InvalidDataException("Invalid field "+name);
        return raw;
    }
    static void Fields(){
        Texture3D volume=new Texture3D(96,64,96,GraphicsFormat.R8G8B8A8_UNorm,TextureCreationFlags.MipChain);
        volume.wrapMode=TextureWrapMode.Repeat;
        volume.filterMode=FilterMode.Trilinear;
        volume.SetPixelData<byte>(Field("Convection",96*64*96*4),0);
        volume.Apply(true,false);
        Keep(volume,"Convection.asset");
        Texture2D ink=new Texture2D(512,512,TextureFormat.RGBA32,true,true);
        ink.wrapMode=TextureWrapMode.Repeat;
        ink.filterMode=FilterMode.Trilinear;
        ink.anisoLevel=4;
        ink.SetPixelData<byte>(Field("Silk",512*512*4),0);
        ink.Apply(true,false);
        Keep(ink,"Silk.asset");
    }
    static void Piece(string id,Mesh mesh) {
        Ink(id);
        Keep(mesh,id+"Mesh.asset");
    }
    sealed class Shape {
        readonly List<Vector3> points=new List<Vector3>();
        readonly List<Vector4> uv=new List<Vector4>();
        readonly List<int> indices=new List<int>();
        public int Count=>points.Count;
        public void Vertex(Vector3 p,Vector4 q){points.Add(p);uv.Add(q);}
        public void Triangle(int a,int b,int c){indices.Add(a);indices.Add(b);indices.Add(c);}
        public void Quad(int a,int b,int c,int d){Triangle(a,b,c);Triangle(a,c,d);}
        public void Quad(Vector3 centre,float radius,float seed){
            int k=Count;
            Vertex(centre,new Vector4(-1,-1,radius,seed));
            Vertex(centre,new Vector4( 1,-1,radius,seed));
            Vertex(centre,new Vector4( 1, 1,radius,seed));
            Vertex(centre,new Vector4(-1, 1,radius,seed));
            Quad(k,k+1,k+2,k+3);
        }
        public Mesh Finish(float margin) {
            Mesh m=new Mesh();
            if(Count>65534)m.indexFormat=IndexFormat.UInt32;
            m.SetVertices(points);
            m.SetUVs(0,uv);
            m.SetTriangles(indices,0,true);
            Bounds b=m.bounds;
            b.Expand(2*margin);
            m.bounds=b;
            return m;
        }
    }
    static partial void Tides();
    static partial void Drift();
    [MenuItem("Moss/Build/Layer Sky")]
    public static void Build(){
        Directory.CreateDirectory(Output);
        Fields();
        Mesh three=new Mesh();
        three.vertices=new[]{new Vector3(-1,-1,0),new Vector3(-1,3,0),new Vector3(3,-1,0)};
        three.triangles=new[]{0,1,2};
        three.bounds=new Bounds(Vector3.zero,Vector3.one*24);
        Piece("Air",three);
        Tides();
        Drift();
        Landmarks();
        Faults();
        LowerRibs();
        DeadCrystal();
        AssetDatabase.SaveAssets();
    }
}
