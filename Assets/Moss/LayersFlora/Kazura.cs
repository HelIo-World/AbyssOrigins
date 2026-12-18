using System;
using UnityEngine;
using UnityEngine.Rendering;

// All distances are metres in the physical scene, title anchors are not
// automatically aligned to the terrain normal. The water must remain level.
public static class Kazura {
    public const int Spawn=0,Cluster=1,Thorns=2;
    static readonly string[] names={"Cradle","Cluster","Thorns"};
    static readonly Vector3[] centres={new Vector3(0,0,8.42f),new Vector3(0,1,19.3f),new Vector3(0,0,8f)};
    static readonly float[] spans={13.4f,32,17.3f};
    public static GameObject Install(Transform parent,int kind,Vector3 viewpoint,Vector3 toChasm) {
        if(!parent)throw new ArgumentNullException(nameof(parent));
        if(kind<0||kind>=names.Length)throw new ArgumentOutOfRangeException(nameof(kind));
        toChasm.y=0;
        if(toChasm.sqrMagnitude<.00001f)throw new ArgumentException("Expected a horizontal viewing direction.",nameof(toChasm));
        var art=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        if(!art||!art.creeper||art.beacons==null||art.beacons.Length!=6||
           !art.beacons[2*kind]||!art.beacons[2*kind+1])
            throw new InvalidOperationException("Rebuild the Kazura collection with LayersFloraBuild.Build().");
        var root=new GameObject("Kazura "+names[kind]){layer=parent.gameObject.layer};
        var tr=root.transform;
        tr.SetPositionAndRotation(viewpoint,Quaternion.LookRotation(toChasm.normalized,Vector3.up));
        tr.SetParent(parent,true);
        var levels=new LOD[2];
        for(int i=0;i<2;i++) {
            var node=new GameObject(i==0?"Crown":"Distant crown"){layer=root.layer};
            node.transform.SetParent(tr,false);
            node.AddComponent<MeshFilter>().sharedMesh=art.beacons[2*kind+i];
            var draw=node.AddComponent<MeshRenderer>();
            draw.sharedMaterial=art.creeper;
            draw.receiveShadows=true;
            draw.shadowCastingMode=ShadowCastingMode.On;
            draw.lightProbeUsage=LightProbeUsage.Off;
            draw.reflectionProbeUsage=ReflectionProbeUsage.Off;
            draw.motionVectorGenerationMode=MotionVectorGenerationMode.Camera;
            levels[i]=new LOD(i==0?.558f:.003f,new Renderer[]{draw});
        }
        var group=root.AddComponent<LODGroup>();
        group.fadeMode=LODFadeMode.CrossFade;
        group.animateCrossFading=true;
        group.SetLODs(levels);
        // The long stems extend far below this observation shelf. Measure the
        // visible rims, not the depth of the plant, for the level switch.
        group.localReferencePoint=centres[kind];
        group.size=spans[kind];
        return root;
    }
}