using System.IO;
using UnityEditor;
using UnityEngine;

// Paired 2x plates with transparent lettering and fine hatch strokes.
// Preserve the artist's pixel grid and sRGB wash across all build targets.
public sealed class FieldBookPages : AssetPostprocessor {
    void OnPreprocessTexture(){
        if(!assetPath.StartsWith("Assets/Resources/FieldBook/",System.StringComparison.Ordinal))return;
        var t=(TextureImporter)assetImporter;
        t.textureType=TextureImporterType.Default;
        t.sRGBTexture=true;
        t.alphaIsTransparency=true;
        t.wrapMode=TextureWrapMode.Clamp;
        t.mipmapEnabled=true;
        t.mipmapFilter=TextureImporterMipFilter.KaiserFilter;
        t.filterMode=FilterMode.Trilinear;
        t.npotScale=TextureImporterNPOTScale.None;
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.maxTextureSize=4096;
        t.isReadable=false;
    }

    // Optional batch check for imported plates. No play mode, camera,
    // hardware input queries or extra scene are required.
    public static void Check(){
        Texture2D Plate(string key){
            var t=Resources.Load<Texture2D>("FieldBook/"+key);
            if(!t||t.mipmapCount<2||t.wrapMode!=TextureWrapMode.Clamp||t.filterMode!=FilterMode.Trilinear)
                throw new InvalidDataException("FieldBook texture "+key);
            return t;
        }
        var map=Plate("Strata");
        var ledger=Plate("Ledger");
        var marks=Plate("Ink");
        var index=Resources.Load<TextAsset>("FieldBook/Index");
        using var f=new BinaryReader(new MemoryStream(index.bytes));
        if(f.ReadInt32()!=0x314B4246||f.ReadInt32()!=Descent.Book.Length)
            throw new InvalidDataException("Missing book index");
        foreach(var site in Descent.Book){
            if(site.label!=f.ReadString()||site.depth!=f.ReadInt32())
                throw new InvalidDataException("Reprint "+site.label);
        }
        int count=f.ReadInt32();
        var bounds=new RectInt[count];
        for(int i=0;i<count;i++)
            bounds[i]=new RectInt(f.ReadUInt16(),f.ReadUInt16(),f.ReadUInt16(),f.ReadUInt16());
        int width=f.ReadUInt16(),height=f.ReadUInt16();
        if(width!=marks.width||height!=marks.height||map.width!=1000||map.height!=1320||
           ledger.width!=1168||ledger.height!=1320)throw new InvalidDataException("Import resampled the travel book");
        foreach(var rect in bounds)if(rect.xMax>width||rect.yMax>height)throw new InvalidDataException("Crop outside ink plate");
        Debug.Log($"FIELD BOOK {Descent.Book.Length} stations, {width} × {height} ink plate, import OK");
    }
}
