using System;
using System.IO;
using UnityEditor;
using UnityEngine;
public static partial class LayersFloraBuild
{
    const string Root="Assets/Moss/LayersFlora/";
    const string Resource="Assets/Resources/LayersFlora/Meadow.asset";
    static T Read<T>(string path) where T:UnityEngine.Object =>
        AssetDatabase.LoadAssetAtPath<T>(path)??throw new InvalidDataException("Missing plant asset "+path);
    [Serializable] sealed class Grove {
        public FourthPlants.Crown[] crowns = Array.Empty<FourthPlants.Crown>();
        public string[] sections = Array.Empty<string>();
    }
    [Serializable] sealed class SpillBook {
        public string signature="";
        public FourthPlants.Landing[] contacts=Array.Empty<FourthPlants.Landing>();
    }
    static void InstallBanks(FourthPlants p){
        const string paint=Root+"Cold.mat";
        var shader=Read<Shader>(Root+"Cold.shader");
        var frost=AssetDatabase.LoadAssetAtPath<Material>(paint);
        if(!frost){
            frost=new Material(shader);
            AssetDatabase.CreateAsset(frost,paint);
        }
        frost.shader=shader;
        frost.enableInstancing=true;
        frost.SetTexture("_Bristles",Read<Texture2D>("Assets/Moss/Pigment.asset"));
        EditorUtility.SetDirty(frost);
        p.rimePaint=frost;
        string[] families={"Pearl","Tiers","Hoar","Teeth","Ledge","Spines","Scales","Hearth","Fleece"};
        p.rime=new Mesh[2*families.Length];
        for(int k=0;k<families.Length;k++)for(int i=0;i<2;i++){
            var mesh=Read<Mesh>(Root+"Mesh/"+families[k]+i+".meshbin");
            if(mesh.subMeshCount!=1||mesh.GetIndexCount(0)==0)throw new InvalidDataException(mesh.name);
            p.rime[k*2+i]=mesh;
        }
        p.frost=FrostLayout.Make("Art/LayersFlora/Saddles.tsv");
        Debug.Log("ORIGIN Cold banks: "+p.rime.Length+" relief meshes, "+p.frost.Length+" placement bytes.");
    }
    static void InstallForest(FourthPlants p){
        const string resin=Root+"Rainwood.mat";
        var shader=Read<Shader>(Root+"Rainwood.shader");
        var material=AssetDatabase.LoadAssetAtPath<Material>(resin);
        if(!material){
            material=new Material(shader);
            AssetDatabase.CreateAsset(material,resin);
        }
        material.shader=shader;
        material.enableInstancing=true;
        material.SetTexture("_Bristles",Read<Texture2D>("Assets/Moss/Pigment.asset"));
        EditorUtility.SetDirty(material);
        p.crownPaint=material;
        Grove grove=JsonUtility.FromJson<Grove>(File.ReadAllText("Art/LayersFlora/GroveLayout.json"));
        if(grove==null||grove.crowns.Length==0||grove.sections.Length==0)
            throw new InvalidDataException("Missing canopy placement");
        foreach(var c in grove.crowns)if(c.kind<0||c.kind>2||c.sx<=0||c.sy<=0||c.sz<=0)
            throw new InvalidDataException("Invalid crown transform");
        p.cups=grove.crowns;
        var ledger=JsonUtility.FromJson<SpillBook>(File.ReadAllText("Art/LayersFlora/RainContacts.json"));
        using(var sha=System.Security.Cryptography.SHA256.Create()){
            byte[] bytes=File.ReadAllBytes("Art/LayersFlora/GroveLayout.json");
            string hash=BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();
            if(ledger==null||hash!=ledger.signature)
                throw new InvalidDataException("Update the rain paths with RainContacts.py --publish");
        }
        p.rain=ledger.contacts;
        var assigned=new bool[p.cups.Length*4];
        var receiving=new int[p.cups.Length];
        foreach(var contact in p.rain){
            if(contact.source<0||contact.source>=p.cups.Length||p.cups[contact.source].kind!=0||
                contact.deck>=p.cups.Length||contact.lane<0||contact.lane>3||contact.depth<=0||
                assigned[contact.source*4+contact.lane]||contact.deck==contact.source||
                (contact.radius>0&&(contact.deck<0||++receiving[contact.deck]>2)))
                throw new InvalidDataException("Invalid rain path from "+contact.source+" to "+contact.deck);
            assigned[contact.source*4+contact.lane]=true;
        }
        p.stems=new Mesh[grove.sections.Length];
        p.table=new Mesh[9];
        p.principal=new Mesh[3];
        Mesh Asset(string path){
            var m=Read<Mesh>(path+".meshbin");
            if(m.subMeshCount!=1||m.GetIndexCount(0)==0)throw new InvalidDataException(path);
            return m;
        }
        for(int i=0;i<p.stems.Length;i++)p.stems[i]=Asset(Root+"Mesh/"+grove.sections[i]);
        string[] profile={"Basin","Fan","Bud"};
        for(int k=0;k<profile.Length;k++){
            var holder=Read<GameObject>("Assets/Resources/Goblet/"+profile[k]+".prefab");
            Mesh Component(string label){
                var child=holder.transform.Find(label);
                var filter=child?child.GetComponent<MeshFilter>():null;
                if(!filter||!filter.sharedMesh||filter.sharedMesh.subMeshCount!=1)throw new InvalidDataException(profile[k]+" "+label);
                return filter.sharedMesh;
            }
            p.principal[k]=Component("Near");
            p.table[3*k]=Component("Far");
            p.table[3*k+1]=Asset(Root+"Mesh/"+profile[k]+"Middle");
            p.table[3*k+2]=Asset(Root+"Mesh/"+profile[k]+"Ridge");
        }
        Debug.Log("ORIGIN rainwood: "+p.cups.Length+" crowns on "+p.stems.Length+" continuous trunk sections");
    }
    // Route-only rebuild. Preserve the painted meadow and the existing flora library.
    public static void RefreshForest(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        var planting=AssetDatabase.LoadAssetAtPath<FourthPlants>(Resource);
        if(!planting)throw new InvalidDataException("Missing forest library");
        InstallForest(planting);
        EditorUtility.SetDirty(planting);
        AssetDatabase.SaveAssetIfDirty(planting.crownPaint);
        AssetDatabase.SaveAssetIfDirty(planting);
        Debug.Log($"SHORT Forest {planting.cups.Length} crowns, {planting.rain.Length} outlets");
    }
    static void FitMeadow(FourthPlants planting){
        var links=new Mesh[3*FourthPlants.Count];
        string[] varieties={"Windgrass","Ivory","Groundleaf","Plume","Husk","Ouba","Fern","Glow","Calm","Sorrel","GoldenAwn"};
        for(int k=0;k<varieties.Length;k++){
            string prefix=(k==8?"Assets/Moss/Models/":k==6||k==7?"Assets/Moss/Goblet/Mesh/":Root+"Mesh/");
            for(int i=0;i<3;i++){
                string suffix=(k==6||k==7)?(i==0?"":"Far"):i.ToString();
                Mesh mesh=Read<Mesh>(prefix+varieties[k]+suffix+".meshbin");
                if(mesh.subMeshCount!=1||mesh.GetIndexCount(0)==0)throw new InvalidDataException(mesh.name);
                links[k*3+i]=mesh;
            }
        }
        planting.varieties=links;
    }
    public static void RefreshMeadow(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Offscreen only");
        var planting=Read<FourthPlants>(Resource);
        FitMeadow(planting);
        EditorUtility.SetDirty(planting);
        AssetDatabase.SaveAssetIfDirty(planting);
        Debug.Log("SCARP meadow library: "+planting.varieties[0].name+" and "+planting.varieties[6].name);
    }
    public static void Build(){
        const string pigment=Root+"Understory.mat";
        var shader=Read<Shader>(Root+"Understory.shader");
        var dye=AssetDatabase.LoadAssetAtPath<Material>(pigment);
        if(!dye){
            dye=new Material(shader);
            AssetDatabase.CreateAsset(dye,pigment);
        }
        dye.shader=shader;
        dye.enableInstancing=true;
        EditorUtility.SetDirty(dye);
        var planting=AssetDatabase.LoadAssetAtPath<FourthPlants>(Resource);
        if(!planting){
            planting=ScriptableObject.CreateInstance<FourthPlants>();
            AssetDatabase.CreateAsset(planting,Resource);
        }
        planting.divide=Read<ComputeShader>(Root+"Seedhead.compute");
        planting.dye=dye;
        if(!planting.divide.HasKernel("Sow")||!planting.divide.HasKernel("Thickets"))
            throw new InvalidDataException("Seedhead kernels failed to import.");
        FitMeadow(planting);
        const string vine=Root+"Tidevine.mat";
        var ink=AssetDatabase.LoadAssetAtPath<Material>(vine);
        var leaves=Read<Shader>(Root+"Tidevine.shader");
        if(!ink){
            ink=new Material(leaves);
            AssetDatabase.CreateAsset(ink,vine);
        }
        ink.shader=leaves;
        ink.SetTexture("_Bristles",Read<Texture2D>("Assets/Moss/Pigment.asset"));
        ink.enableInstancing=true;
        EditorUtility.SetDirty(ink);
        planting.creeper=ink;
        planting.beacons=new Mesh[6];
        string[] marks={"Cradle","Cluster","Thorns"};
        for(int k=0;k<marks.Length;k++)for(int i=0;i<2;i++){
            Mesh m=Read<Mesh>(Root+"Mesh/"+marks[k]+i+".meshbin");
            if(m.subMeshCount!=1||m.GetIndexCount(0)==0)throw new InvalidDataException(m.name);
            planting.beacons[2*k+i]=m;
        }
        planting.fliers=new Mesh[4];
        string[] flight={"Windbird","Leafwing"};
        for(int k=0;k<flight.Length;k++)for(int i=0;i<2;i++){
            Mesh m=Read<Mesh>(Root+"Mesh/"+flight[k]+i+".meshbin");
            if(m.subMeshCount!=1||m.GetIndexCount(0)==0)throw new InvalidDataException(m.name);
            planting.fliers[2*k+i]=m;
        }
        InstallBanks(planting);
        InstallForest(planting);
        EditorUtility.SetDirty(planting);
        AssetDatabase.SaveAssets();
        Debug.Log("ORIGIN Layer 4 flora: "+FourthPlants.Count+" families, three levels each. "+Resource);
    }
}