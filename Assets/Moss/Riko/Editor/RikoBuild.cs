using UnityEditor;

// Compatibility for the party menu and existing studio scripts.
// Never overwrite a current actor with a retired authoring rig.
public static class RikoBuild {
    public const string Asset="Assets/Resources/Party/Riko/Riko.prefab";
    [MenuItem("Moss/Party/Build Riko")]
    public static void Build()=>Expedition.Build("Riko");
}
