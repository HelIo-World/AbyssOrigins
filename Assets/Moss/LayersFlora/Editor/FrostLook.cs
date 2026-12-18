using System;
using System.IO;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;

public static partial class LayersFloraBuild {
    // Temporary window cut from the same height field. It includes an inner
    // rock face below the ridge. No test object is saved in either scene.
    static Mesh ColdSlice(float center) {
        const int W=196,H=241;
        var pts=new Vector3[W*H];
        var col=new Color32[pts.Length];
        var uv=new Vector4[pts.Length];
        var ao=new Vector2[pts.Length];
        var faces=new int[6*(W-1)*(H-1)];
        int f=0;
        for(int i=0;i<H;i++){
            float t=(i-H/2)/(float)(H/2);
            float s=center+t*(16+35*t*t);
            var a=Cross(s);
            bool damp=Zone(s)==8;
            for(int j=0;j<W;j++){
                float u=Lerp(-a.l,a.h,Max(0,j-3)/(W-4f));
                float skirt=j<3?j==2?.38f:j==1?2.18f:26.5f:0;
                float wet=Fade(1.21f,4.35f,Abs(u))*(j<3?.034f:.83f);
                var color=damp?new Color(.311f,.316f,.258f):new Color(.323f,.318f,.369f);
                var moss=damp?new Color(.232f,.365f,.182f):new Color(.285f,.371f,.383f);
                int k=i*W+j;
                float fleck=Noise(s*.29f,u*.41f);
                pts[k]=Surface(s,u)-Vector3.up*skirt+Out(s)*(.14f+.12f*fleck)*Min(1,skirt);
                col[k]=Color.Lerp(color,moss,wet)*(.93f+.142f*fleck+.068f*Noise(s*.77f,u*.873f)-.021f*Min(skirt,8));
                uv[k]=new Vector4(u-skirt,s-center,damp?103:108,0);
                ao[k]=Vector2.one;
                if(i==0||j==0)continue;
                faces[f++]=k-W-1;faces[f++]=k-1;faces[f++]=k;
                faces[f++]=k;faces[f++]=k-W;faces[f++]=k-W-1;
            }
        }
        var m=new Mesh{name="Cold terrain contact survey"};
        m.vertices=pts;m.colors32=col;m.SetUVs(0,uv);m.uv2=ao;
        m.triangles=faces;m.RecalculateNormals();return m;
    }
    public static void FrostLook(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch mode only.");
        Studio.Begin();
        Camera c=Opening.Check(true).GetComponent<Camera>();
        var focus=c.GetComponent<Focus>();
        var root=new GameObject("Ice, schist and rime");
        var probe=Read<FourthPlants>(Resource);
        if(!probe.rimePaint||probe.frost==null||probe.frost.Length<4)
            throw new InvalidDataException("Run LayersFloraBuild.Build before FrostLook.");
        var chart=new FrostGlen(probe);
        var oldEye=c.transform.position;var oldPose=c.transform.rotation;
        var oldColor=c.backgroundColor;var oldClear=c.clearFlags;
        var oldFov=c.fieldOfView;var oldFar=c.farClipPlane;var oldNear=c.nearClipPlane;
        bool hadActor=focus.subject.gameObject.activeSelf,ortho=c.orthographic;
        Vector4 fog=Shader.GetGlobalVector("_ReachFog"),tint=Shader.GetGlobalVector("_ReachTint");
        Vector4 foot=Shader.GetGlobalVector("_TravelerFoot");
        float time=focus.time;
        Mesh strip=null;
        try{
            focus.subject.gameObject.SetActive(false);
            c.clearFlags=CameraClearFlags.SolidColor;
            c.farClipPlane=224;c.nearClipPlane=.027f;
            var ground=root.AddComponent<MeshFilter>();
            root.AddComponent<MeshRenderer>().sharedMaterial=Read<Material>("Assets/Moss/Goblet/Watershed.mat");
            var soil=new FourthGround(Blue);
            using var ornaments=new Ornaments(root.transform,c,soil);
            using var cover=new LayersFlora(root.transform,c);
            var centers=new[]{6795.54f,11055.49f,16898.87f,6834.8f,11079.72f,16876.86f,6804.57f,11113.72f,16855.71f};
            var shifts=new[]{-5.9f,8.85f,3.87f,-20.48f,-24.65f,-10.84f,-4.15f,-2.52f,3.25f};
            void Stats(int n){
                if(n<0)return;
                Debug.Log($"FLORA cold frame {n} visible {cover.ColdPieces}, batches {cover.ColdDraws}, triangles {cover.ColdTriangles}");
                if(cover.ColdPieces<1||cover.ColdDraws>6||cover.ColdTriangles>FrostGlen.Budget)
                    throw new InvalidDataException("Cold frame "+n+" out of bounds.");
            }
            Plate.Print(c,"FrostBanks",688,412,3,3,i=>{
                Stats(i-1);
                float s=centers[i],best=float.PositiveInfinity;
                var p=Surface(s,shifts[i]);
                FrostGlen.Mark q=default;
                foreach(var m in chart.marks){
                    if(m.kind!=i)continue;
                    float d=(p-m.p).sqrMagnitude;
                    if(d>=best)continue;
                    best=d;q=m;
                }
                if(best>625)throw new InvalidDataException("Cold shelf missing at "+s);
                s=At(q.p.x,q.p.z,s);
                if(strip)Object.DestroyImmediate(strip);
                ground.sharedMesh=strip=ColdSlice(s);
                Vector3 up=Vector3.up;
                Vector3 outward=q.z.normalized,right=q.x.normalized;
                float width=q.x.magnitude;
                var target=q.p+outward*.064f;
                Vector3 eye;float fov;
                if(i<3){
                    eye=target+outward*(1.93f*width)+right*(width*(i==1?-.79f:.61f))+up*.33f;
                    fov=40;
                }else if(i<6){
                    target-=up*.215f;
                    eye=target+outward*2.48f-right*1.861f+up*.683f;
                    fov=43;
                }else{
                    target+=up*.036f;
                    eye=target+Along(s)*1.149f+up*.774f;
                    fov=44;
                }
                var feet=Surface(s,shifts[i]);
                soil.Follow(feet);
                float t=18.34f+.71f*i;
                ForestStudy.AimAt(c,eye,target,fov);
                focus.time=t;focus.Apply();
                var air=i%3==0?new Vector4(.138f,.261f,.316f,.011f):i%3==1?
                    new Vector4(.158f,.225f,.245f,.014f):new Vector4(.167f,.211f,.314f,.012f);
                c.backgroundColor=new Color(air.x,air.y,air.z);
                Shader.SetGlobalVector("_ReachFog",air);
                Shader.SetGlobalVector("_ReachTint",new Vector4(.861f,.956f,1.08f,.376f));
                Shader.SetGlobalVector("_TravelerFoot",new Vector4(0,-5000,0,0));
                ornaments.Tick(feet,t);
                cover.Tick(feet,t,soil);
            },true);
            Stats(8);
        } finally {
            Object.DestroyImmediate(root);
            if(strip)Object.DestroyImmediate(strip);
            focus.subject.gameObject.SetActive(hadActor);
            c.transform.SetPositionAndRotation(oldEye,oldPose);
            c.fieldOfView=oldFov;c.nearClipPlane=oldNear;c.farClipPlane=oldFar;
            c.clearFlags=oldClear;c.orthographic=ortho;c.backgroundColor=oldColor;
            focus.time=time;focus.Apply();
            Shader.SetGlobalVector("_ReachFog",fog);Shader.SetGlobalVector("_ReachTint",tint);
            Shader.SetGlobalVector("_TravelerFoot",foot);
        }
    }
}