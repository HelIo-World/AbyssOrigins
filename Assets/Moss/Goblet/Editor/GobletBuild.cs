using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

// A single material for the whole landmark library. The two source meshes
// stay in the art folder and are referenced from Resources by the prefab.
public static partial class GobletBuild
{
    public const string Source = "Assets/Moss/Goblet/";
    public const string Folder = "Assets/Resources/Goblet/";
    public static readonly string[] Names = {
        "Basin", "Shallow", "Fan", "Bud", "Hideout", "Crystal",
        "Spiral", "Crooked", "Chute", "Tide", "Fortitude", "Fern", "Glow", "Marker", "Resting",
        "Elder", "Vault", "Coil", "Spore",
        "Slate", "Lichen", "Spring",
        "Wave", "Fossil", "Support",
        "Dewbell", "Emberpod", "Saltstar", "Nightspray", "Mistwing", "Cinderwing"
    };

    static T Read<T>(string file) where T : Object
    {
        var obj = AssetDatabase.LoadAssetAtPath<T>(file);
        if (!obj) throw new InvalidDataException("Landmark import failed at " + file);
        return obj;
    }

    [MenuItem("Moss/Landmarks/Build available models")]
    public static void Build()
    {
        if (!AssetDatabase.IsValidFolder(Folder.TrimEnd('/')))
            AssetDatabase.CreateFolder("Assets/Resources", "Goblet");
        var shader = Read<Shader>(Source + "Watershed.shader");
        if (ShaderUtil.ShaderHasError(shader))
        {
            foreach (var error in ShaderUtil.GetShaderMessages(shader)) Debug.LogError(error.message);
            throw new InvalidDataException("Check Watershed shader");
        }
        var atlas = TerraceBake.Outcrop();
        string file = Source + "Watershed.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(file);
        if (!mat)
        {
            mat = new Material(shader);
            AssetDatabase.CreateAsset(mat, file);
        }
        if (mat.shader != shader) mat.shader = shader;
        mat.enableInstancing = true;
        mat.SetTexture("_Bristles", Read<Texture2D>("Assets/Moss/Pigment.asset"));
        mat.SetTexture("_Outcrop", atlas);
        EditorUtility.SetDirty(mat);
        int total = 0;
        foreach (string id in Names)
        {
            string mesh = Source + "Mesh/" + id;
            if (!File.Exists(mesh + ".meshbin") || !File.Exists(mesh + "Far.meshbin")) continue;
            Assemble(id, Read<Mesh>(mesh + ".meshbin"), Read<Mesh>(mesh + "Far.meshbin"), mat);
            total++;
        }
        AssetDatabase.SaveAssets();
        Debug.Log($"GOBLET imported {total}/{Names.Length} landmarks");
    }

    static Renderer Child(string label, Transform parent, Mesh m, Material mat)
    {
        var obj = new GameObject(label);
        obj.transform.SetParent(parent, false);
        obj.AddComponent<MeshFilter>().sharedMesh = m;
        var r = obj.AddComponent<MeshRenderer>();
        r.sharedMaterial = mat;
        r.lightProbeUsage = LightProbeUsage.Off;
        r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        r.shadowCastingMode = ShadowCastingMode.On;
        r.receiveShadows = true;
        r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
        return r;
    }

    public static void Understory()
    {
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Material mat=Read<Material>(Source+"Watershed.mat");
        foreach(var id in new[]{"Dewbell","Emberpod","Saltstar","Nightspray","Mistwing", "Cinderwing","Lichen","Slate","Crystal","Spring"}){
            var file=Source+"Mesh/"+id;
            Assemble(id,Read<Mesh>(file+".meshbin"),Read<Mesh>(file+"Far.meshbin"),mat);
        }
        AssetDatabase.SaveAssets();
    }

    static void Assemble(string id, Mesh high, Mesh far, Material mat)
    {
        if (high.vertexCount <= far.vertexCount || far.vertexCount < 3)
            throw new InvalidDataException("Unusable LOD pair at " + id);
        var root = new GameObject(id);
        try
        {
            Renderer close = Child("Near", root.transform, high, mat);
            Renderer reduced = Child("Far", root.transform, far, mat);
            var group = root.AddComponent<LODGroup>();
            float distance = id switch
            {
                "Basin" or "Shallow" or "Fan" => .73f,
                "Bud" => .53f,
                "Hideout" => .271f,
                "Mistwing" or "Cinderwing" => .081f,
                "Dewbell" or "Emberpod" or "Nightspray" or "Saltstar" => .175f,
                "Fortitude" or "Fern" or "Glow" or "Marker" => .205f,
                "Resting" => .327f,
                "Elder" or "Vault" => .79f,
                "Coil" or "Spore" => .338f,
                "Slate" or "Lichen" => .479f,
                "Spring" => .56f,
                "Wave" or "Support" => .623f,
                "Fossil" => .534f,
                _ => .596f
            };
            group.fadeMode = LODFadeMode.None;
            group.SetLODs(new[]{
                new LOD(distance, new[] {close}),
                new LOD(.002f, new[] {reduced})
            });
            group.RecalculateBounds();
            // The visual anchor is the head of a goblet and not its long,
            // often partially underground stem. Shift LOD evaluation there.
            if (id == "Basin" || id == "Shallow" || id == "Fan" || id == "Bud")
            {
                group.size = Mathf.Max(high.bounds.size.x, high.bounds.size.z);
                group.localReferencePoint = Vector3.down * (.134f * group.size);
            }
            string dst = Folder + id + ".prefab";
            PrefabUtility.SaveAsPrefabAsset(root, dst, out bool ok);
            if (!ok) throw new IOException(dst);
            Debug.Log($"GOBLET {id} {high.GetIndexCount(0)/3}/{far.GetIndexCount(0)/3} triangles. Bounds {high.bounds}");
        }
        finally { Object.DestroyImmediate(root); }
    }

    public static void UpdateWash()
    {
        var atlas = TerraceBake.Outcrop();
        var mat = Read<Material>(Source + "Watershed.mat");
        mat.SetTexture("_Outcrop", atlas);
        EditorUtility.SetDirty(mat);
        AssetDatabase.SaveAssetIfDirty(mat);
        AssetDatabase.ImportAsset(Source + "Watershed.mat",ImportAssetOptions.ForceSynchronousImport);
        if (!Read<Material>(Source+"Watershed.mat").GetTexture("_Outcrop"))
            throw new InvalidDataException("Outcrop texture did not survive material reload");
    }

    // Refresh the bounds used by the streaming renderer without rebuilding
    // the material or replacing unrelated prefabs after an art revision.
    public static void RefreshBounds()
    {
        if (!Application.isBatchMode) throw new InvalidOperationException("Batch only");
        string list = System.Environment.GetEnvironmentVariable("MOSS_LANDMARKS");
        foreach (string id in (list ?? "").Split(','))
        {
            if (System.Array.IndexOf(Names,id)<0 || id is "Basin" or "Shallow" or "Fan" or "Bud")
                throw new InvalidDataException("Expected a landmark with automatic bounds: "+id);
            string path=Folder+id+".prefab";
            var root=PrefabUtility.LoadPrefabContents(path);
            try
            {
                var group=root.GetComponent<LODGroup>();
                group.RecalculateBounds();
                PrefabUtility.SaveAsPrefabAsset(root,path,out bool ok);
                if(!ok)throw new IOException(path);
                Debug.Log($"DETAIL bounds {id} = {group.size:F2} m around {group.localReferencePoint}");
            }
            finally { PrefabUtility.UnloadPrefabContents(root); }
        }
        Validate();
    }

    // Use this stricter check immediately before building the standalone player.
    [MenuItem("Moss/Landmarks/Verify library")]
    public static void Validate()
    {
        var seen = new HashSet<Mesh>();
        var mat = Read<Material>(Source + "Watershed.mat");
        if (!mat.enableInstancing || !mat.GetTexture("_Bristles") || !mat.GetTexture("_Outcrop") || ShaderUtil.ShaderHasError(mat.shader))
        {
            foreach (var error in ShaderUtil.GetShaderMessages(mat.shader)) Debug.LogError(error.message);
            throw new InvalidDataException($"Landmark material {mat.name}, instancing {mat.enableInstancing}, pigments {mat.GetTexture("_Bristles")}, outcrop {mat.GetTexture("_Outcrop")}");
        }
        foreach (string id in Names)
        {
            var root = Read<GameObject>(Folder + id + ".prefab");
            var levels = root.GetComponent<LODGroup>().GetLODs();
            if (levels.Length != 2 || root.transform.childCount != 2)
                throw new InvalidDataException(id + " LOD count");
            for (int i = 0; i < 2; ++i)
            {
                Renderer r = levels[i].renderers[0];
                var m = r.GetComponent<MeshFilter>().sharedMesh;
                if (!m || !seen.Add(m) || r.sharedMaterial != mat || levels[i].renderers.Length != 1 ||
                    m.subMeshCount != 1 || m.GetIndexCount(0) < 3 || root.transform.GetChild(i) != r.transform ||
                    m.name != id + (i == 0 ? "" : "Far") || r.transform.localPosition.sqrMagnitude > 0)
                    throw new InvalidDataException(id + " LOD " + i);
            }
        }
        Debug.Log("GOBLET verified " + Names.Length + " prefabs, " + seen.Count + " meshes.");
    }
}