using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.AssetImporters;
using UnityEngine;

// Build a compact, readable camera collider from the surveyed far geometry.
// Render meshes stay GPU-only. Reimport automatically after a new bake.
[ScriptedImporter(1,"gbsight")]
public sealed class GobletSight : ScriptedImporter {
    public override void OnImportAsset(AssetImportContext ctx){
        string id=File.ReadAllText(ctx.assetPath).Trim();
        if(id!="Hideout"&&id!="Spring")throw new InvalidDataException("Unknown sight surface "+id);
        string path="Assets/Moss/Goblet/Mesh/"+id+"Far.meshbin";
        ctx.DependsOnSourceAsset(path);
        using var input=File.OpenRead(path);
        using var reader=new BinaryReader(input);
        if(reader.ReadUInt32()!=0x3148534d)throw new InvalidDataException(path);
        int n=reader.ReadInt32(),faces=reader.ReadInt32();
        if(n<=0||faces<=0||reader.ReadInt32()!=40)throw new InvalidDataException("Expected MSH1");
        var pts=new Vector3[n];
        var keep=new bool[n];
        for(int i=0;i<n;i++){
            pts[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            input.Position+=20;
            // Exact integers 101..119, represented by binary16 values.
            int paint=(reader.ReadUInt16()-0x5400)/16+64;
            ushort mark=reader.ReadUInt16();
            input.Position+=4;
            keep[i]=id=="Spring"?paint==108||paint==102:
                paint==102||paint==103||paint==108||paint==112||paint==114||
                paint==113&&mark!=0xc200;
        }
        var points=new List<Vector3>();
        var index=new List<int>();
        var map=new Dictionary<Vector3Int,int>();
        var distinct=new HashSet<(int,int,int)>();
        int Vertex(Vector3 p){
            var c=Vector3Int.RoundToInt(p*500);
            if(!map.TryGetValue(c,out int k)){
                k=points.Count;
                points.Add((Vector3)c*.002f);
                map.Add(c,k);
            }
            return k;
        }
        for(int i=0;i<faces;i++){
            int ia=reader.ReadInt32(),ib=reader.ReadInt32(),ic=reader.ReadInt32();
            if(!keep[ia])continue;
            var a=pts[ia];var b=pts[ib];var c=pts[ic];
            if(Mathf.Min(a.y,b.y,c.y)>5.2f||Mathf.Max(a.y,b.y,c.y)<(id=="Spring"?-.28f:-4.12f))continue;
            // Ignore tiny toys, moss flakes and thin book ornamentation.
            if(Vector3.Cross(b-a,c-a).sqrMagnitude<.00000324f)continue;
            int x=Vertex(a),y=Vertex(b),z=Vertex(c);
            if(y<x)(x,y)=(y,x);
            if(z<y)(y,z)=(z,y);
            if(y<x)(x,y)=(y,x);
            if(x==y||y==z||!distinct.Add((x,y,z)))continue;
            if(Vector3.Cross(points[y]-points[x],points[z]-points[x]).sqrMagnitude<1e-9f)continue;
            // Thin walls work from inside and outside. Do not change the
            // global Physics.queriesHitBackfaces setting for other systems.
            index.Add(x);index.Add(y);index.Add(z);
            index.Add(y);index.Add(x);index.Add(z);
        }
        if(points.Count<64||points.Count>=65535||index.Count<512)
            throw new InvalidDataException("Invalid camera shape "+id);
        var mesh=new Mesh{name=id+"Sight"};
        mesh.SetVertices(points);
        mesh.SetTriangles(index,0);
        ctx.AddObjectToAsset("Sight",mesh);
        ctx.SetMainObject(mesh);
        Debug.Log($"GOBLET sight {id} {points.Count} positions, {index.Count/6} surfaces.");
    }
}
