using UnityEditor;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using static UnityEngine.Mathf;

public static partial class LayerSkyBuild {
    static Mesh Carved(FaultCarving a){
        var mesh=new Mesh();
        mesh.SetVertices(a.p);
        mesh.SetNormals(a.n);
        mesh.SetUVs(0,a.lift);
        mesh.SetUVs(1,a.grain);
        if(a.travel.Count>0)mesh.SetUVs(2,a.travel);
        mesh.SetTriangles(a.faces,0,false);
        // Vertices are GPU-deformed in a sector centred at the transform.
        // The drawing instance also has a tighter AABB in the visibility test.
        mesh.bounds=new Bounds(Vector3.zero,new Vector3(472,362,472));
        return mesh;
    }
    static void Faults(){
        var field=new Texture2D(FaultWall.MapX,FaultWall.MapY,
            GraphicsFormat.R16G16B16A16_SFloat,TextureCreationFlags.None);
        field.name="Escarpment";
        field.wrapModeU=TextureWrapMode.Repeat;
        field.wrapModeV=TextureWrapMode.Clamp;
        field.filterMode=FilterMode.Bilinear;
        field.anisoLevel=0;
        Color[] map=FaultRelief.Map();
        ushort[] packed=new ushort[map.Length*4];
        for(int i=0;i<map.Length;i++){
            packed[i*4]=FloatToHalf(map[i].r);packed[i*4+1]=FloatToHalf(map[i].g);
            packed[i*4+2]=FloatToHalf(map[i].b);packed[i*4+3]=FloatToHalf(map[i].a);
        }
        field.SetPixelData<ushort>(packed,0);
        field.Apply(false,false);
        Texture2D relief=Keep(field,"Escarpment.asset");
        var cliff=Ink("Fault");
        cliff.SetTexture("_RimHeight",relief);
        EditorUtility.SetDirty(cliff);
        Keep(Carved(new FaultCarving(-1,0,0)),"FaultShell.asset");
        int triangles=0;
        for(int i=0;i<FaultWall.Regions;i++)for(int j=0;j<FaultWall.Variants;j++){
            var tiers=FaultCarving.Tiers(i,j);
            for(int k=0;k<3;k++){
                Mesh tile=Carved(tiers[k]);
                triangles+=(int)tile.GetIndexCount(0)/3;
                Keep(tile,FaultWall.Key(i,j,k)+".asset");
            }
        }
        Debug.Log("ORIGIN wall library "+triangles+" shared triangles, "+map.Length+" escarpment stations");
    }
}
