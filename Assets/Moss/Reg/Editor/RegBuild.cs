using UnityEditor;

// Compatibility for the party menu and existing studio scripts.
// Never overwrite a current actor with a retired authoring rig.
public static class RegBuild {
    public const string PathName="Assets/Resources/Party/Reg/Reg.prefab";
    [MenuItem("Moss/Party/Build Reg")]
    public static void Build()=>Expedition.Build("Reg");
}
