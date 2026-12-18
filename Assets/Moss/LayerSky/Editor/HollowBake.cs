using UnityEngine;
using UnityEditor;
using System.IO;

public static partial class LayerSkyBuild {
    [MenuItem("Moss/Build/Dead Crystal Cave")]
    public static void DeadCrystal(){
        Directory.CreateDirectory(Output);
        if(!File.Exists(Output+"Silk.asset")||!File.Exists(Output+"Convection.asset"))Fields();
        Ink("Aster");
        Ink("Skylight");
        int[] cost=new int[3];
        var crust=Geode.SurveyCrust();
        for(int k=0;k<Hollow.Count;k++)for(int kind=0;kind<3;kind++){
            if(kind==2&&!Hollow.Shaft(k))continue;
            Geode band=kind==0?crust[k]:new Geode(k,kind);
            var m=new Mesh();
            if(band.points.Count>=65535)throw new InvalidDataException("Geode "+k+" exceeded 16-bit indices.");
            m.SetVertices(band.points);m.SetNormals(band.normals);
            m.SetUVs(0,band.brush);m.SetUVs(1,band.pigment);
            if(kind==1)m.SetUVs(2,band.basepoint);
            m.SetTriangles(band.indices,0,true);
            Bounds b=m.bounds;b.Expand(.37f);m.bounds=b;
            Keep(m,Hollow.Name(k,kind)+".asset");
            cost[kind]+=band.indices.Count/3;
        }
        AssetDatabase.SaveAssets();
        Debug.Log("ORIGIN Dead Crystal "+cost[0]+" crust, "+cost[1]+" short-range, "+cost[2]+" lights");
    }
}
