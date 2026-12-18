using System;
using System.IO;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

[ScriptedImporter(5,"meshbin")]
public sealed class MeshReader : ScriptedImporter {
    // Position order is the original ring grid, also on reduced levels.
    // Fit a guide through ring centroids once, without screen-space derivatives.
    static byte[] Groom(byte[] raw,int count){
        byte[] comb=new byte[count*4];
        int Id(int n)=>(int)Mathf.HalfToFloat(BitConverter.ToUInt16(raw,n*40+32));
        int V(int n)=>BitConverter.ToUInt16(raw,n*40+30);
        Vector3 Point(int n)=>new Vector3(BitConverter.ToSingle(raw,n*40),BitConverter.ToSingle(raw,n*40+4),BitConverter.ToSingle(raw,n*40+8));
        byte Sn(float f)=>unchecked((byte)Mathf.RoundToInt(127*Mathf.Clamp(f,-1,1)));
        var rings=new System.Collections.Generic.List<(int a,int b,Vector3 c)>();
        for(int start=0;start<count;){
            int k=Id(start);
            if(k!=8&&k!=9&&k!=23&&k!=24&&k!=36){start++;continue;}
            rings.Clear();
            while(start<count&&Id(start)==k){
                int a=start,m=V(a);Vector3 center=Vector3.zero;
                do{center+=Point(start++);}while(start<count&&Id(start)==k&&V(start)==m);
                rings.Add((a,start,center/(start-a)));
                if(start==count||V(start)<m)break;
            }
            for(int r=0;r<rings.Count;r++){
                var span=rings[r];
                Vector3 tangent=(rings[Mathf.Min(r+1,rings.Count-1)].c-rings[Mathf.Max(0,r-1)].c).normalized;
                if(tangent.y>0)tangent=-tangent;
                for(int i=span.a;i<span.b;i++){
                    comb[4*i]=Sn(tangent.x);comb[4*i+1]=Sn(tangent.y);comb[4*i+2]=Sn(tangent.z);
                }
            }
        }
        return comb;
    }
    static byte[] Binding(AssetImportContext ctx,byte[] raw,int count){
        string path=Path.ChangeExtension(ctx.assetPath,null)+"Binding.bytes";
        ctx.DependsOnSourceAsset(path);
        using var file=File.OpenRead(path);
        using var src=new BinaryReader(file);
        if(new string(src.ReadChars(4))!="BND1"||src.ReadInt32()!=count||src.ReadInt32()!=Wayfarer.Count||file.Length!=44+16L*count)
            throw new InvalidDataException("Invalid skin "+path);
        using var signature=System.Security.Cryptography.SHA256.Create();
        foreach(byte v in signature.ComputeHash(raw))
            if(src.ReadByte()!=v)throw new InvalidDataException("Geometry and bind differ "+path);
        var skin=src.ReadBytes(16*count);
        for(int off=0;off<skin.Length;off+=16){
            int sum=0;
            for(int j=0;j<4;j++){
                if(skin[off+j]>=Wayfarer.Count)throw new InvalidDataException("Joint out of range "+path);
                sum+=skin[off+4+j];
            }
            if(sum!=255)throw new InvalidDataException("Unnormalized skin "+path);
        }
        return skin;
    }
    public override void OnImportAsset(AssetImportContext ctx){
        using var file=File.OpenRead(ctx.assetPath);
        using var b=new BinaryReader(file);
        if(new string(b.ReadChars(4))!="MSH1")throw new InvalidDataException("Not a MSH1 stream");
        int v=b.ReadInt32(),t=b.ReadInt32(),stride=b.ReadInt32();
        if(v<1||t<1||stride!=40||file.Length!=16L+40L*v+12L*t)throw new InvalidDataException("Bad array sizes "+ctx.assetPath);
        var obj=new Mesh{name=Path.GetFileNameWithoutExtension(ctx.assetPath)};
        var data=Mesh.AllocateWritableMeshData(1);var dst=data[0];
        var format=new System.Collections.Generic.List<VertexAttributeDescriptor>{
            new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),
            new VertexAttributeDescriptor(VertexAttribute.Normal,VertexAttributeFormat.Float32,3),
            new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float16,4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float16,2)};
        bool traveler=obj.name.StartsWith("Traveler",StringComparison.Ordinal);
        bool vale=obj.name=="Vale";
        if(vale)format.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord2,VertexAttributeFormat.Float16,2,1));
        if(traveler)format.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord2,VertexAttributeFormat.SNorm8,4,1));
        if(traveler){
            format.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord3,VertexAttributeFormat.UNorm8,4,2));
            format.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord4,VertexAttributeFormat.UNorm8,4,2));
            format.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord5,VertexAttributeFormat.Float16,4,2));
        }
        dst.SetVertexBufferParams(v,format.ToArray());
        dst.SetIndexBufferParams(t*3,IndexFormat.UInt32);
        var raw=b.ReadBytes(v*stride);
        dst.GetVertexData<byte>().CopyFrom(raw);
        if(vale){
            const string fit="Assets/Moss/Models/CreekFit.bytes";
            ctx.DependsOnSourceAsset(fit);
            byte[] offset=File.ReadAllBytes(fit);
            if(offset.Length!=v*4)throw new InvalidDataException("Rebake the saddle with Art/Reach/CreekBank.py");
            dst.GetVertexData<byte>(1).CopyFrom(offset);
        }
        if(traveler)dst.GetVertexData<byte>(1).CopyFrom(Groom(raw,v));
        if(traveler)dst.GetVertexData<byte>(2).CopyFrom(Binding(ctx,raw,v));
        dst.GetIndexData<byte>().CopyFrom(b.ReadBytes(t*12));
        dst.subMeshCount=1;
        dst.SetSubMesh(0,new SubMeshDescriptor(0,t*3),MeshUpdateFlags.DontRecalculateBounds);
        Mesh.ApplyAndDisposeWritableMeshData(data,obj);
        obj.RecalculateBounds();
        var box=obj.bounds;box.Expand(traveler?.412f:.122f);obj.bounds=box;
        obj.UploadMeshData(true);
        ctx.AddObjectToAsset("Geometry",obj);
        ctx.SetMainObject(obj);
    }
}
