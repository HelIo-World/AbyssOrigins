using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Reuse the game's light, camera and HDR readback. The matte plane tests
// placement and colour on a neutral substrate, not the finished terrain.
public static partial class LayersFloraBuild {
    sealed class Flat : IFourthSoil {
        readonly int site;
        readonly float floor;
        public Flat(int site,float floor){this.site=site;this.floor=floor;}
        public int Soil(float x,float z,out float y,out float fertility){
            y=floor;fertility=site==0?0:1;return site;
        }
        public Vector3 Up(float x,float z)=>Vector3.up;
    }
    public static void Look(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Use the hidden batch editor.");
        Studio.Begin();
        var book=Resources.Load<FourthPlants>("LayersFlora/Meadow");
        if(!book||!book.creeper||book.fliers==null||book.fliers.Length!=4)
            throw new InvalidDataException("Call LayersFloraBuild.Build before Look.");
        var nav=Opening.Check(false);
        Camera camera=nav.GetComponent<Camera>();
        var focus=camera.GetComponent<Focus>();
        var brook=GameObject.Find("Green well");
        var root=new GameObject("Temporary canopy study");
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
        Material mat=null;
        try{
            focus.subject.gameObject.SetActive(false);
            if(brook)brook.SetActive(false);
            if(sky)sky.enabled=false;
            if(sun)sun.enabled=false;
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.backgroundColor=new Color(.304f,.409f,.444f);
            // One flat support; all plants and flight come from Tick, not
            // from temporary per-instance objects or editor-only materials.
            var slab=GameObject.CreatePrimitive(PrimitiveType.Cube);
            slab.transform.SetParent(root.transform,false);
            slab.transform.localScale=new Vector3(172,.08f,172);
            mat=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
            mat.SetColor("_BaseColor",new Color(.183f,.337f,.157f));
            var renderer=slab.GetComponent<MeshRenderer>();
            renderer.sharedMaterial=mat;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            using var plants=new LayersFlora(root.transform,camera);
            Vector3 anchor=Vector3.zero;
            int tx=0,tz=0;
            for(int i=0;i<80;i++){
                tx=i-40;tz=28;
                if(FourthFlight.Drift(tx,tz,7)>1)break;
            }
            if(FourthFlight.Drift(tx,tz,7)<2)throw new InvalidDataException("No pollinators.");
            anchor=new Vector3(tx*4+2,0,tz*4+2);
            slab.transform.position=anchor-Vector3.up*.04f;
            var flower=new Flat(7,0);
            void Lens(Vector3 eye,Vector3 aim,float fov,float time){
                ForestStudy.AimAt(camera,eye,aim,fov);
                camera.farClipPlane=325;
                focus.time=time;
                focus.Apply();
                Shader.SetGlobalVector("_ReachFog",new Vector4(.139f,.292f,.311f,.0113f));
                Shader.SetGlobalVector("_ReachTint",new Vector4(.854f,.945f,.985f,.427f));
            }
            Plate.Print(camera,"vegetation",662,430,2,3,i=>{
                var soil=i<3?flower:new Flat(i==3?3:i==4?8:6,0);
                float time=5.25f+i*.43f;
                Vector3 eye=i==1?new Vector3(.07f,.492f,-.27f):
                    i==2?new Vector3(2.37f,8.7f,-5.41f):
                    new Vector3(.65f,1.227f,-1.291f);
                Vector3 aim=i==1?new Vector3(.197f,.253f,.32f):
                    i==2?new Vector3(0,.1f,11.36f):new Vector3(0,.243f,1.79f);
                Lens(anchor+eye,anchor+aim,i==1?38:i==2?56:54,time);
                plants.Tick(anchor,time,soil);
            },true);
            if(plants.Renders<6||plants.SurfaceDraws<3||plants.ActiveTiles<1)
                throw new InvalidDataException("No indirect vegetation submitted. "+plants.Renders);
            Debug.Log("FLORA surface draws "+plants.SurfaceDraws+" / "+plants.ActiveTiles+" plots");
            var dry=new Flat(0,0);
            slab.SetActive(false);
            plants.Tick(anchor,0,dry);
            var marks=new GameObject[3];
            for(int i=0;i<3;i++)marks[i]=Kazura.Install(root.transform,i,anchor,Vector3.forward);
            Plate.Print(camera,"creepers",662,430,2,3,i=>{
                for(int k=0;k<3;k++)marks[k].SetActive(k==i/2);
                void Place(Vector3 eye,Vector3 aim,float fov)=>Lens(anchor+eye,anchor+aim,fov,4.931f+.267f*i);
                switch(i){
                    case 0: Place(new Vector3(.09f,1.8f,0),new Vector3(0,-.09f,9f),46);break;
                    case 1: Place(new Vector3(.27f,.41f,4.58f),new Vector3(.04f,-.4f,6.37f),44);break;
                    case 2: Place(new Vector3(0,1.41f,0),new Vector3(0,1.42f,17f),74);break;
                    case 3: Place(new Vector3(1.92f,-3.62f,3f),new Vector3(.34f,11f,19.2f),72);break;
                    case 4: Place(new Vector3(.34f,1.5f,0),new Vector3(0,.48f,9f),59);break;
                    default: Place(new Vector3(-8.6f,1.37f,.43f),new Vector3(0,0,8.3f),65);break;
                }
            },true);
            foreach(var m in marks)m.SetActive(false);
            int sector=0;
            FourthFlight.Loft loft;
            while(!FourthFlight.TryLoft(1,sector,out loft)){
                if(++sector>=FourthFlight.Sectors)throw new InvalidDataException("No loft.");
            }
            int birds=0;
            Plate.Print(camera,"wingbeats",522,380,2,2,i=>{
                float t=i<2?1.14f+.21f*i:4.19f+.07f*i;
                if(i<2){
                    var glider=FourthFlight.Bird(in loft,0,t);
                    Vector3 f=glider.heading.normalized,l=Vector3.Cross(f,Vector3.up);
                    Lens(glider.at+f*2.37f+l*1.73f+Vector3.up*.81f,glider.at,34f,t);
                    plants.Tick(glider.at,t,dry);
                }else{
                    if(i==2)birds=plants.FlyingBirds;
                    var moth=FourthFlight.Hover(tx,tz,0,0,t);
                    slab.SetActive(true);
                    Lens(moth.at+new Vector3(.45f,.79f,1.162f),moth.at,9f,t);
                    plants.Tick(anchor,t,flower);
                }
            },true);
            Debug.Log("FLORA birds "+birds+" insects "+plants.GardenInsects);
            if(birds<1||plants.GardenInsects<1)throw new InvalidDataException("No instanced wildlife.");
        } finally {
            Object.DestroyImmediate(root);
            if(mat)Object.DestroyImmediate(mat);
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