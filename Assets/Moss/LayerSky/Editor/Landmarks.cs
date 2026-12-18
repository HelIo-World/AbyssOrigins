using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
using RNG=System.Random;

public static partial class LayerSkyBuild {
    [Serializable] sealed class Nozzle {
        public float x=0, y=0, z=0, width=0, depth=0, phase=0;
    }
    [Serializable] sealed class Well {
        public Nozzle[] nozzles=null;
    }
    // One batch for the fine spray and all active jets of a formation. Seed
    // order is stable between bakes and independent from loading sequence.
    sealed class Ejections {
        readonly RNG rng=new RNG(97264);
        readonly List<Vector3> anchors=new List<Vector3>();
        readonly List<int> tris=new List<int>();
        readonly List<Vector4> atlas=new List<Vector4>();
        readonly List<Vector2> parameters=new List<Vector2>();
        public void Spray(Vector3 at,float size,float phase,int type,int count){
            for(int i=0;i<count;i++){
                int j=anchors.Count;
                float s=Draw(rng,.019f,.987f);
                for(int k=0;k<4;k++){
                    anchors.Add(at);
                    float u=(k==0||k==3)?-1:1;
                    float v=k<2?-1:1;
                    atlas.Add(new Vector4(u,v,size,s));
                    parameters.Add(new Vector2(type,Mathf.HalfToFloat(Mathf.FloatToHalf(phase))));
                }
                tris.Add(j);tris.Add(j+1);tris.Add(j+2);
                tris.Add(j);tris.Add(j+2);tris.Add(j+3);
            }
        }
        public Mesh Finish() {
            Mesh m=new Mesh();
            m.SetVertices(anchors);m.SetUVs(0,atlas);m.SetUVs(1,parameters);m.SetTriangles(tris,0,true);
            Bounds bounds=m.bounds;
            bounds.Expand(new Vector3(30,57,27));
            m.bounds=bounds;
            return m;
        }
    }
    static Mesh Bursts(string id){
        var a=new Ejections();
        if(id=="Fumarole"){
            var wells=JsonUtility.FromJson<Well>(File.ReadAllText("Art/LayerSky/Fumarole.json"));
            if(wells?.nozzles==null||wells.nozzles.Length!=5)throw new InvalidDataException("Nozzle sheet");
            foreach(var k in wells.nozzles){
                Vector3 p=new Vector3(k.x,k.y-.17f,k.z);
                float r=(k.width+k.depth)*.5f;
                a.Spray(p,r,k.phase,1,64);
                a.Spray(p,r,k.phase,2,77);
            }
            a.Spray(new Vector3(.81f,.21f,-4.17f),2.4f,.23f,3,30);
            a.Spray(new Vector3(-7.41f,.37f,-4.12f),1.6f,.84f,3,18);
            a.Spray(new Vector3(4.437f,.033f,-5.671f),1.3f,.17f,3,18);
        } else {
            Vector3[] outlets={new Vector3(-1.02f,.08f,-3.37f),new Vector3(-3.5f,.06f,-2.11f),
                new Vector3(2.27f,.09f,-2.26f),new Vector3(6.041f,.087f,-3.61f),new Vector3(-5.778f,.08f,-3.72f)};
            for(int i=0;i<outlets.Length;i++){
                float r=i==0?2.62f:i<3?1.084f:.819f;
                a.Spray(outlets[i],r,.071f*i,4,i==0?61:24);
                a.Spray(outlets[i],r,.071f*i,5,i==0?229:67);
            }
            a.Spray(new Vector3(-.18f,.41f,-5.29f),5.6f,.54f,6,31);
            a.Spray(new Vector3(.07f,35.217f,4.067f),2.86f,.18f,7,81);
        }
        return a.Finish();
    }
    static Mesh Volume(){
        var box=new Shape();
        var half=new Vector3(23.9f,33.33f,18.4f);
        for(int i=0;i<8;i++){
            var p=new Vector3((i&1)==0?-half.x:half.x,((i&2)==0?-half.y:half.y)+5,
                (i&4)==0?-half.z:half.z);
            box.Vertex(p,Vector4.zero);
        }
        box.Quad(0,2,3,1);box.Quad(4,5,7,6);
        box.Quad(0,4,6,2);box.Quad(1,3,7,5);
        box.Quad(2,6,7,3);box.Quad(0,1,5,4);
        return box.Finish(1);
    }
    static Material Ink(string id){
        Shader shader=AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath+id+".shader");
        if(!shader||ShaderUtil.ShaderHasError(shader))
            throw new InvalidDataException("LayerSky shader failed: "+id);
        var vein=AssetDatabase.LoadAssetAtPath<Texture3D>(Output+"Convection.asset");
        var silk=AssetDatabase.LoadAssetAtPath<Texture2D>(Output+"Silk.asset");
        if(!vein||!silk)throw new InvalidDataException("Missing LayerSky fields");
        Material paint=new Material(shader);
        paint.SetTexture("_CloudVein",vein);
        paint.SetTexture("_SilkField",silk);
        if(paint.HasProperty("_Bristles")){
            var pigments=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Moss/Pigment.asset");
            if(!pigments)throw new InvalidDataException("Missing project brushwork asset");
            paint.SetTexture("_Bristles",pigments);
        }
        return Keep(paint,id+".mat");
    }
    static void Insert(Transform parent,string label,Mesh mesh,Material paint) {
        if(!mesh)throw new InvalidDataException(parent.name+" "+label+" mesh missing");
        var obj=new GameObject(label);
        obj.transform.SetParent(parent,false);
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=obj.AddComponent<MeshRenderer>();
        r.sharedMaterial=paint;
        r.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        r.lightProbeUsage=LightProbeUsage.Off;
        r.shadowCastingMode=label=="Near"?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
        r.receiveShadows=label!="Plume";
        r.enabled=label!="Far";
    }
    static void Landmarks() {
        var rock=Ink("Stratum");
        var air=Ink("Cumulus");
        var steam=Ink("Spouts");
        foreach(string id in new[]{"Acid","Nimbus","Fumarole"}){
            GameObject root=new GameObject(id);
            try {
                string path=ShaderPath+"Mesh/"+id;
                Insert(root.transform,"Near",AssetDatabase.LoadAssetAtPath<Mesh>(path+".meshbin"),rock);
                Insert(root.transform,"Far",AssetDatabase.LoadAssetAtPath<Mesh>(path+"Far.meshbin"),rock);
                Mesh particles=Keep(id=="Nimbus"?Volume():Bursts(id),id+"Volume.asset");
                Insert(root.transform,"Plume",particles,id=="Nimbus"?air:steam);
                if(!PrefabUtility.SaveAsPrefabAsset(root,Output+id+".prefab"))
                    throw new InvalidDataException(id+" prefab write failed");
            } finally { Object.DestroyImmediate(root); }
        }
    }
}
