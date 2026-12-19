using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using Object = UnityEngine.Object;

// One batch per region, one row per landmark. These are actual instances of
// the game meshes and material, lit through Study's unmodified URP stack.
public static partial class GobletBuild
{
    static Dictionary<string,string[]> GroupPlan() => new(StringComparer.OrdinalIgnoreCase)
    {
        ["Cups"] = new[]{"Basin","Shallow","Fan"},
        ["Bank"] = new[]{"Bud","Elder","Vault"},
        ["Fern"] = new[]{"Fern","Coil","Spore"},
        ["Meadow"] = new[]{"Fortitude","Resting","Marker"},
        ["Rock"] = new[]{"Slate","Lichen","Spring"},
        ["Cave"] = new[]{"Crystal","Glow","Spiral"},
        ["Cliff"] = new[]{"Crooked","Chute","Wave"},
        ["Threshold"] = new[]{"Fossil","Support","Tide"},
        ["Wildflowers"] = new[]{"Dewbell","Emberpod","Nightspray"},
        ["Pollen"] = new[]{"Saltstar","Mistwing","Cinderwing"},
        ["Hideout"] = new[]{"Hideout"}
    };

    readonly struct SiteShot
    {
        readonly Vector3 eye, aim;
        readonly float angle;
        public SiteShot(float x,float y,float z,float tx,float ty,float tz,float fov)
        {
            eye=new Vector3(x,y,z); aim=new Vector3(tx,ty,tz); angle=fov;
        }
        public void Frame(Camera camera) => ForestStudy.AimAt(camera,eye,aim,angle);
    }

    static SiteShot[] Flower(float h)=>new SiteShot[] {
        new(.63f,h*.86f,-1.61f,0,h*.5f,0,48f),
        new(-.76f,h+.29f,.35f,0,h*.63f,0,56f),
        new(.1f,h+1.22f,.14f,0,h*.37f,0,44f)
    };
    static SiteShot[] Wings(float span)=>new SiteShot[] {
        new(.03f,span*1.5f,-.13f,0,0,0,42f),
        new(span,.64f*span,.52f*span,0,0,0,49f),
        new(0,span*.38f,-span*1.48f,0,0,0,45f)
    };

    static Dictionary<string,SiteShot[]> CameraPlan() => new()
    {
        ["Wave"] = new SiteShot[] {
            new(5.238f,6.522f,-29.81f,-0.511f,6.977f,0.116f,46.3f),
            new(-6.33f,1.42f,-10.1f,-2.15f,5.13f,1.18f,60f),
            new(17f,7.96f,-17f,1f,6f,0.6f,57.2f)
        },
        ["Fossil"] = new SiteShot[] {
            new(6.62f,5.618f,-24f,0f,4.728f,-0.311f,43.7f),
            new(-5.438f,1.42f,-8.34f,-2.641f,3.148f,-1f,55.4f),
            new(8f,4.11f,-12f,2.859f,5.228f,0.7f,54.5f)
        },
        ["Support"] = new SiteShot[] {
            new(8.473f,6.38f,-34.91f,0f,10.819f,0f,49.9f),
            new(3.911f,2.34f,-8.5f,0.784f,8.335f,0f,63.7f),
            new(-16f,9f,-14f,0.373f,14.69f,0f,58.1f)
        },
        ["Elder"] = new SiteShot[] {
            new(7.781f,8.162f,-28.3f,0.13f,9.04f,0f,47.2f),
            new(-3.33f,1.4f,-7.3f,-0.4f,3f,0f,60f),
            new(8.1f,4.18f,8f,0.31f,5.28f,0f,64.7f)
        },
        ["Vault"] = new SiteShot[] {
            new(1.53f,3.437f,-20.22f,0f,5.38f,0f,50.8f),
            new(-1.322f,1.3f,-6.2f,0.911f,4.73f,0.1f,64.7f),
            new(7.02f,2.657f,16f,0.5f,4.79f,0f,54.5f)
        },
        ["Coil"] = new SiteShot[] {
            new(1.81f,1.81f,-4.91f,0f,1.489f,0f,45.4f),
            new(-2.64f,2.33f,-1.96f,0f,1.922f,0f,56.3f),
            new(-1f,1.9f,1.83f,0.53f,3.07f,0.03f,49.9f)
        },
        ["Spore"] = new SiteShot[] {
            new(0.71f,1.57f,-3.91f,0f,1.072f,0f,46.3f),
            new(-1.71f,0.49f,2.27f,0f,1.267f,0f,62.8f),
            new(0.18f,1.62f,-2.11f,0.1f,1.143f,-0.457f,50.8f)
        },
        ["Slate"] = new SiteShot[] {
            new(3.21f,1.87f,-6.43f,0f,1.572f,0f,48.1f),
            new(-2.31f,1.39f,-4.773f,0.04f,1.029f,0f,57.2f),
            new(1.609f,3.116f,4.29f,0.13f,1.317f,0.18f,60f)
        },
        ["Lichen"] = new SiteShot[] {
            new(2.935f,2.027f,-6.05f,0f,1.167f,0f,46.3f),
            new(-2.428f,1.29f,-3.777f,0.19f,1.138f,0.2f,59.1f),
            new(2.39f,1.379f,3.53f,0.62f,1.21f,0.46f,49.9f)
        },
        ["Spring"] = new SiteShot[] {
            new(0.1f,3.717f,-11.81f,0f,1.693f,0f,52.7f),
            new(0.389f,1.34f,-3.924f,0f,1.344f,2.819f,67.5f),
            new(-4.71f,10.234f,-6.817f,0f,0.24f,0.03f,56.3f)
        },
        ["Basin"] = new SiteShot[] {
            new(17f,10f,-27f,0f,-4f,0f,43.7f),
            new(9f,2f,-11f,0f,-0.1f,1f,57.2f),
            new(19f,-12f,47f,0f,-18f,0f,46.3f)
        },
        ["Shallow"] = new SiteShot[] {
            new(18f,16f,23f,0f,-2.2f,0f,42.8f),
            new(0.5f,1.5f,-9f,-3f,0.14f,2f,59.1f),
            new(-21f,-7.12f,-22f,0f,-12f,0.17f,50.8f)
        },
        ["Fan"] = new SiteShot[] {
            new(14f,4f,-13f,0f,-2.4f,0f,45.4f),
            new(14f,-7f,22f,0f,-9f,0f,49.9f),
            new(-12.6f,6.11f,11.37f,-0.8f,-2f,0.5f,44.6f)
        },
        ["Bud"] = new SiteShot[] {
            new(4f,2.8f,-7f,0f,-1f,0f,48.1f),
            new(9f,-5f,12f,0f,-5f,0f,44.6f),
            new(-0.3f,1.1f,-4.47f,0.58f,-0.512f,-1.1f,50.8f)
        },
        ["Hideout"] = new SiteShot[] {
            new(1f,2f,-17f,0.2f,1.2f,3f,44f),
            new(-10f,0.5f,-17f,0.2f,1.5f,3f,44f),
            new(0.05f,1.26f,0.23f,-0.5f,1f,4.3f,69f),
            new(0.48f,1.18f,3.57f,-2.9f,1.1f,3.55f,69f),
            new(-0.44f,1.15f,3.5f,3f,0.98f,3.55f,69f),
            new(8.8f,1.45f,13.8f,1.5f,1.11f,6.4f,69f),
            new(0.082f,1.32f,4.71f,0.057f,1.31f,0.51f,61f),
            new(-0.4f,0.958f,1.704f,0.946f,0.721f,2.078f,62f),
            new(0.31f,1.067f,1.539f,-1.17f,1.073f,1.664f,66f),
            new(0.248f,-1.658f,-6.13f,-0.18f,-0.86f,-1.005f,58f),
            new(3.7f,1.625f,3.644f,2.655f,1.233f,4.709f,67f),
            new(-1.631f,0.916f,3.706f,-3.18f,0.62f,3.69f,75f)
        },
        ["Crooked"] = new SiteShot[] {
            new(16f,10f,-29f,0f,10.5f,0f,48.1f),
            new(-12f,1f,9f,0f,5f,0f,48.1f),
            new(-6f,2.3f,-16f,0f,8f,0f,58.1f)
        },
        ["Chute"] = new SiteShot[] {
            new(11f,6f,-24f,0f,7.6f,0f,46.3f),
            new(0.3f,1.7f,-7.5f,0f,4f,0f,49.9f),
            new(-17f,8f,12f,0.13f,5.8f,0.16f,57.2f)
        },
        ["Spiral"] = new SiteShot[] {
            new(10f,7f,-29f,0f,9.7f,0f,43.7f),
            new(5.7f,1f,-3.4f,0f,4f,0f,50.8f),
            new(-11f,14f,16f,0f,10.619f,0f,57.2f)
        },
        ["Crystal"] = new SiteShot[] {
            new(4.5f,4.2f,-8.5f,0f,2.52f,0f,47.2f),
            new(-0.7f,1.37f,-3.66f,0.17f,1.55f,-0.5f,59.1f),
            new(5.13f,1.26f,2.7f,0.286f,1.6f,0.344f,60f)
        },
        ["Tide"] = new SiteShot[] {
            new(9f,3.7f,-17f,0f,4.2f,0f,45.4f),
            new(-5f,1.25f,-6f,0f,3.5f,0f,48.1f),
            new(-11.37f,7.19f,9.33f,0.32f,2.84f,0.419f,58.1f)
        },
        ["Fortitude"] = new SiteShot[] {
            new(0.75f,0.5f,-1.34f,0f,0.23f,0f,46.3f),
            new(0.07f,0.535f,-0.46f,0.07f,0.32f,-0.08f,50.8f),
            new(-0.976f,0.89f,0.76f,0f,0.172f,0f,47.2f)
        },
        ["Marker"] = new SiteShot[] {
            new(0.622f,0.616f,-1.78f,0f,0.548f,0f,44.6f),
            new(-0.28f,1.418f,-0.524f,0f,0.88f,0.01f,49.9f),
            new(-0.81f,0.561f,0.7f,-0.113f,0.349f,0.01f,52.7f)
        },
        ["Resting"] = new SiteShot[] {
            new(0.88f,1.238f,-4.04f,0f,1.08f,0f,45.4f),
            new(2.97f,1.515f,-2.72f,0f,0.817f,0.01f,50.8f),
            new(-0.12f,2.58f,-0.613f,0f,0.573f,0.079f,61.9f)
        },
        ["Fern"] = new SiteShot[] {
            new(1.75f,1.32f,-2.27f,0f,0.62f,0f,46.3f),
            new(0.06f,1.2f,-1f,-0.09f,0.79f,-0.08f,50.8f),
            new(-0.782f,0.451f,0.7f,0.093f,0.599f,0.092f,68.4f)
        },
        ["Dewbell"]=Flower(.84f),["Emberpod"]=Flower(1.21f),["Saltstar"]=Flower(.49f),
        ["Nightspray"]=Flower(1.04f),["Mistwing"]=Wings(.42f),["Cinderwing"]=Wings(.34f),
        ["Glow"] = new SiteShot[] {
            new(0.99f,0.66f,-1.22f,0f,0.35f,0f,46.3f),
            new(-0.39f,0.28f,-0.68f,0f,0.29f,0f,49.9f),
            new(-0.531f,0.839f,0.154f,0.01f,0.31f,0.072f,61.9f)
        }
    };

    // MOSS_GOBLET accepts e.g. Cups,Meadow or Hideout. MOSS_GOBLET_LOD
    // accepts 0, 1 or -1 (let Unity decide using the real group thresholds).
    public static void Look()
    {
        if (!Application.isBatchMode) throw new InvalidOperationException("Batch rendering only");
        Studio.Begin();
        var groups=GroupPlan();
        var cameraPlan=CameraPlan();
        var tags = Studio.flag("GOBLET","all").Split(new[]{',',' ',';'},StringSplitOptions.RemoveEmptyEntries);
        var selection = new HashSet<string>(tags,StringComparer.OrdinalIgnoreCase);
        if (!int.TryParse(Studio.flag("GOBLET_LOD","0"),out int level) || level < -1 || level > 1)
            throw new ArgumentException("MOSS_GOBLET_LOD accepts -1, 0 or 1");
        foreach (string tag in selection)
            if (!groups.ContainsKey(tag) && !tag.Equals("all",StringComparison.OrdinalIgnoreCase))
                throw new ArgumentException("Unknown MOSS_GOBLET group " + tag);
        if (selection.Count == 0) selection.Add("all");
        if (cameraPlan.Count!=Names.Length) throw new InvalidDataException("Landmark views incomplete");
        if(Studio.flag("READY","0")!="1")Build();
        Validate();
        var camera = Opening.Check(true).GetComponent<Camera>();
        var focus = camera.GetComponent<Focus>();
        var subject = focus.subject.gameObject;
        bool visible=subject.activeSelf;
        subject.SetActive(false);
        var fog=Shader.GetGlobalVector("_ReachFog");
        var tint=Shader.GetGlobalVector("_ReachTint");
        var bg=camera.backgroundColor;
        float near=camera.nearClipPlane,far=camera.farClipPlane;
        var old=camera.transform;
        Vector3 eye=old.position;
        Quaternion facing=old.rotation;
        float fov=camera.fieldOfView;
        GameObject instance=null;
        string active="";
        string suffix=level<0?"-Auto":level==1?"-Low":"";
        void Show(string id,int pose)
        {
            if (id!=active)
            {
                if (instance) Object.DestroyImmediate(instance);
                var source=Read<GameObject>(Folder+id+".prefab");
                instance=Object.Instantiate(source);
                instance.GetComponent<LODGroup>().ForceLOD(level);
                active=id;
            }
            cameraPlan[id][pose].Frame(camera);
            focus.Apply();
        }
        try
        {
            Shader.SetGlobalVector("_ReachFog",Vector4.zero);
            Shader.SetGlobalVector("_ReachTint",Vector4.zero);
            camera.nearClipPlane=.023f;
            camera.farClipPlane=240f;
            foreach (var (batch,members) in groups)
            {
                if (!selection.Contains("all") && !selection.Contains(batch)) continue;
                bool home=batch=="Hideout";
                camera.backgroundColor=home?new Color(.21f,.29f,.25f):new Color(.422f,.492f,.523f);
                if (home)
                {
                    Plate.Print(camera,"Home"+suffix,760,477,2,3,i=>Show("Hideout",i));
                    Plate.Print(camera,"HomeDetail"+suffix,760,477,2,3,i=>Show("Hideout",6+i));
                    continue;
                }
                Plate.Print(camera,"Goblet-"+batch+suffix,574,482,3,3,
                    i=>Show(members[i/3],i%3));
            }
            Debug.Log("GOBLET views " + Studio.proof);
        }
        finally
        {
            if (instance) Object.DestroyImmediate(instance);
            camera.backgroundColor=bg;
            camera.nearClipPlane=near; camera.farClipPlane=far; camera.fieldOfView=fov;
            camera.transform.SetPositionAndRotation(eye,facing);
            Shader.SetGlobalVector("_ReachFog",fog);
            Shader.SetGlobalVector("_ReachTint",tint);
            subject.SetActive(visible);
            focus.Apply();
        }
    }
}