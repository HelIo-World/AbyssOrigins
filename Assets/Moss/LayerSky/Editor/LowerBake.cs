using UnityEngine;

public static partial class LayerSkyBuild {
    static void LowerRibs(){
        Ink("Lode");
        int lower=0,fine=0;
        for(int k=0;k<LowerAbyss.Levels*2;k++){
            int band=k%LowerAbyss.Levels;
            bool trim=k>=LowerAbyss.Levels;
            var a=new Lode(band,trim);
            var mesh=new Mesh();
            mesh.SetVertices(a.p);
            mesh.SetNormals(a.n);
            mesh.SetUVs(0,a.grain);
            mesh.SetUVs(1,a.tint);
            if(trim)mesh.SetUVs(2,a.anchor);
            mesh.SetTriangles(a.faces,0,true);
            var b=mesh.bounds;
            b.Expand(2);
            mesh.bounds=b;
            Keep(mesh,LowerAbyss.Name(band,trim)+".asset");
            if(trim)fine+=a.Count;else lower+=a.Count;
        }
        Debug.Log("ORIGIN lower abyss "+lower+" main and "+fine+" flake triangles in library");
    }
}
