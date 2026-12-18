using UnityEngine;

// Index is also baked into root.w in every mesh. Do not reorder.
public enum FaunaKind { Piercer, Bear, Hammer, Ribbon, Mimic, Demon, Hama, Squid }
public sealed class WildCatalog : ScriptableObject {
    public const int Species=7;
    public Mesh[] near,far;
    public Material gouache,outline,contact;
    public Mesh oval;
    public static WildCatalog Project(){
        var all=Resources.Load<WildCatalog>("Wildlife/Ledger");
        if(!all||!all.gouache||!all.outline||!all.contact||!all.oval||all.near.Length!=Species||all.far.Length!=Species)
            throw new System.InvalidOperationException("Run WildlifeBake.Build after exporting the wildlife.");
        return all;
    }
}
