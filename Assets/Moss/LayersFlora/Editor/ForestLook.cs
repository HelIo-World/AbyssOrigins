using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// The same procedural crowns, plumes, atmosphere and HDR output as gameplay.
// Frame these independently before evaluating the full terrain composition.
public static partial class LayersFloraBuild {
    public static void ForestLook()=>RainViews(false);
    public static void BankLook()=>RainViews(true);
    public static void CascadeLook()=>RainViews(true,true);
    static void RainViews(bool bank,bool cascade=false){
        if(!Application.isBatchMode)throw new InvalidOperationException("Use the hidden batch editor.");
        Studio.Begin();
        var nav=Opening.Check(false);
        Camera camera=nav.GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        var brook=GameObject.Find("Green well");
        var root=new GameObject("Central rainwood review");
        var oldColor=camera.backgroundColor;
        var oldClear=camera.clearFlags;
        var oldEye=camera.transform.position;
        var oldPose=camera.transform.rotation;
        var oldFov=camera.fieldOfView;
        var oldFar=camera.farClipPlane;
        bool subject=focus.subject.gameObject.activeSelf;
        var sky=camera.GetComponent<Skyfield>();
        var sun=camera.GetComponent<Sunwell>();
        bool hadSky=sky&&sky.enabled,hadSun=sun&&sun.enabled;
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        float oldTime=focus.time;

        try{
            focus.subject.gameObject.SetActive(false);
            if(brook)brook.SetActive(false);
            if(sky)sky.enabled=false;
            if(sun)sun.enabled=false;
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.farClipPlane=520;
            using var vault=new LayerSky(root.transform,camera);
            using var grove=new GobletForest(root.transform,camera);
            int[] from={376,1168,Descent.Ford,Descent.Cloud,Descent.Field,Descent.Bones};
            float[] pitch={-154,-33,43,-97,39,111};
            float[] azimuth={9,-15,-26,47,18,26};
            float[] view={54,48,53,67,54,60};
            if(bank){
                from=new[]{1221,1112,2659,3576,4566,5497};
                pitch=new float[]{9,1,-7,-10,-3,7};
                azimuth=new float[]{1,4,-3,-3,1,7};
                view=new float[]{53,59,58,53,58,52};
            }
            int hits=0,close=0;
            var atlas=Resources.Load<FourthPlants>("LayersFlora/Meadow");
            int[] origins={481,487,504,578,618,633},basins={482,488,505,579,619,634};
            if(cascade&&(atlas.rain==null||atlas.rain.Length==0))
                throw new InvalidDataException("Build the rain contacts before reviewing them.");
            void Report(int idx){
                Debug.Log("FLORA sight "+from[idx]+" crowns "+grove.LastCrowns+" near "+grove.LastNear+
                    " full "+grove.LastClose+" middle "+grove.LastMid+" sections "+grove.LastBands+" sprays "+grove.LastSprays+
                    " draws "+grove.LastDraws+" triangles "+grove.LastTriangles);
                if(grove.LastTriangles>0)hits++;
                if(grove.LastClose>0)close++;
            }
            Plate.Print(camera,cascade?"cascades":bank?"banklook":"highlands",798,489,2,3,i=>{
                if(i>0)Report(i-1);
                int s=from[i];
                var feet=Descent.Surface(s,-4);
                Vector3 eye=feet+Vector3.up*1.67f;
                Vector3 target=Descent.Along(s)*azimuth[i]+Vector3.up*(feet.y+pitch[i]);
                if(i==0)target+=Descent.Out(s)*19;
                if(bank){
                    float inwards=Descent.Cross(s).l-1.35f;
                    eye=Descent.Surface(s,-inwards)+Vector3.up*1.75f;
                    target=eye-Descent.Out(s)*34+Descent.Along(s)*azimuth[i]+Vector3.up*pitch[i];
                }
                if(cascade){
                    var drop=Array.Find(atlas.rain,a=>a.source==origins[i]&&a.deck==basins[i]);
                    if(drop.radius<=0)throw new InvalidDataException("Missing landing "+origins[i]);
                    var p=atlas.cups[drop.source];
                    target=new Vector3(drop.x,drop.y,drop.z)+Vector3.up*.22f;
                    var direct=new Vector3(target.x-p.x,0,target.z-p.z).normalized;
                    var side=Vector3.Cross(Vector3.up,direct);
                    eye=target+direct*(i%2==0?5.7f:8.86f)
                              +side*(i%3==0?5.1f:-4.67f)+Vector3.up*(i%2==0?4.68f:3.92f);
                    feet=target;
                    view[i]=48;
                }
                ForestStudy.AimAt(camera,eye,target,view[i]);
                camera.farClipPlane=520;
                float time=8.12f+.6f*i;
                focus.time=time;
                focus.Apply();
                Vector4 air=i==0?new Vector4(.169f,.328f,.357f,.0103f):
                    i==4?new Vector4(.174f,.364f,.345f,.009f):
                    i==5?new Vector4(.139f,.191f,.293f,.013f):
                    new Vector4(.122f,.281f,.286f,.0113f);
                if(bank)air=new Vector4(.145f,.329f,.321f,.0101f);
                camera.backgroundColor=new Color(air.x,air.y,air.z);
                Shader.SetGlobalVector("_ReachFog",air);
                Shader.SetGlobalVector("_ReachTint",new Vector4(.847f,.968f,1.028f,.416f));
                grove.Tick(feet,s,time,vault);
                vault.Tick(feet,time,0);
            },true);
            Report(from.Length-1);
            if(grove.Frames<6||hits!=6||grove.MaximumCost>GobletForest.TriangleLimit)
                throw new InvalidDataException("Grove render cost or visibility: "+hits+" / "+grove.MaximumCost);
            if(bank&&close<2)throw new InvalidDataException("Near visibility regression: "+close);
            Debug.Log("FLORA rainwood frames "+grove.Frames+" maximum "+grove.MaximumCost);
        } finally {
            Object.DestroyImmediate(root);
            if(brook)brook.SetActive(true);
            focus.subject.gameObject.SetActive(subject);
            if(sky)sky.enabled=hadSky;
            if(sun)sun.enabled=hadSun;
            camera.transform.SetPositionAndRotation(oldEye,oldPose);
            camera.farClipPlane=oldFar;camera.fieldOfView=oldFov;
            camera.clearFlags=oldClear;camera.backgroundColor=oldColor;
            focus.time=oldTime;
            focus.Apply();
            Shader.SetGlobalVector("_ReachFog",fog);
            Shader.SetGlobalVector("_ReachTint",tint);
        }
    }
}