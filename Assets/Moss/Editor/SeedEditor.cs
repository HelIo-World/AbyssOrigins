using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering.Universal;
using System.Collections.Generic;
using static Studio;
using System.Linq;
public static class SeedEditor{
    public static T Install<T>() where T:ScriptableRendererFeature{
        var renderer=Read<UniversalRendererData>("Forward.asset");
        var feature=renderer.rendererFeatures.OfType<T>().FirstOrDefault();
        if(feature!=null)return feature;
        feature=ScriptableObject.CreateInstance<T>();
        feature.name=typeof(T).Name;
        AssetDatabase.AddObjectToAsset(feature,renderer);
        renderer.rendererFeatures.Add(feature);
        SerializedObject so=new SerializedObject(renderer);
        var list=so.FindProperty("m_RendererFeatureMap");
        if(list!=null){
            int n=renderer.rendererFeatures.Count;
            list.arraySize=n;
            for(int j=0;j<n;j++){
                AssetDatabase.TryGetGUIDAndLocalFileIdentifier(renderer.rendererFeatures[j],out string g,out long id);
                list.GetArrayElementAtIndex(j).longValue=id;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        renderer.SetDirty();EditorUtility.SetDirty(feature);EditorUtility.SetDirty(renderer);
        AssetDatabase.SaveAssets();
        return feature;
    }
    public static Planting Place(Transform land){
        Install<GardenDraw>();
        var plants=New<Planting>("Living carpet",land);
        plants.culling=Read<ComputeShader>("Sieve.compute");
        plants.material=Mat("Herbs");
        plants.material.enableInstancing=true;
        List<Planting.Bed> beds=new();
        void Add(string name,float a,float b,float c,float d,int group){
            var bed=new Planting.Bed{title=name,range=new Vector4(a,b,c,d),wandering=group==2,group=group};
            bed.swath=Read<TextAsset>("Models/"+name+".bytes");
            if(!bed.swath)throw new System.IO.FileNotFoundException("Seed positions: "+name);
            bed.meshes=new Mesh[3];
            for(int i=0;i<3;i++){
                Mesh mesh=Read<Mesh>("Models/"+name+i+".meshbin");
                if(!mesh)throw new System.IO.FileNotFoundException("Species: "+name+i);
                bed.meshes[i]=mesh;
            }
            beds.Add(bed);
        }
        Add("Fescue",3.9f,8.7f,19.4f,.27f,0);
        Add("Spike",4.6f,8.9f,20.4f,.31f,0);
        Add("Eden",3.56f,9.6f,29.9f,.261f,1);
        Add("Bold",3.92f,10.6f,32.1f,.31f,1);
        Add("Lilac",3.56f,10.2f,30.5f,.23f,1);
        Add("Bay",5.9f,12.8f,32.1f,.516f,0);
        Add("Calm",4.9f,11.9f,26.2f,.114f,2);
        Add("Cushion",3.2f,8.8f,22.3f,.33f,3);
        Add("Sedge",3.6f,9.6f,30.6f,.56f,4);
        Add("Withe",7.8f,18.3f,40.4f,1.53f,4);
        Add("Bract",5.6f,14.4f,44.2f,.841f,4);
        Add("Osmund",4.4f,13.4f,27.4f,.87f,3);
        plants.beds=beds.ToArray();plants.Allocate();
        return plants;
    }
    public static void Count(string label){
        var bank=Planting.active;
        if(!bank)return;
        long planted=0,visible=0,triangles=0;
        uint[] counts=new uint[15];
        foreach(var row in bank.groups){
            if(!bank.Enabled(row.spec.group))continue;
            planted+=row.count;
            row.args.GetData(counts);
            for(int i=0;i<15;i+=5){visible+=counts[i+1];triangles+=(long)counts[i]*counts[i+1]/3;}
        }
        Debug.Log("ORIGIN "+label+" instances="+planted+" selected="+visible+" triangles="+triangles);
    }
}

