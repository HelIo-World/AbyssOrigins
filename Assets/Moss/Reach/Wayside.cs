using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Descent;

// The surveyors' low cairns face along the tangent of the next few metres.
// Only seven local plots are retained. All wind response is in the shared
// colour, shadow and depth passes. Never instantiate one object per leaf.
public sealed class Wayside : IDisposable {
    readonly Camera eye;
    readonly FourthGround soil;
    readonly Material pigment;
    readonly Mesh[] models=new Mesh[5];
    readonly Plane[] planes=new Plane[6];
    const int BatchSize=112;
    readonly Matrix4x4[] draws=new Matrix4x4[BatchSize];
    readonly float[] weights=new float[BatchSize];
    readonly MaterialPropertyBlock coverage=new MaterialPropertyBlock();
    struct Item {
        public Matrix4x4 at;
        public Bounds box;
        public int species;
    }
    readonly Item[] bed=new Item[640];
    int plot=-31,used;
    static readonly string[] labels={"Pilgrim","Cairn","Hanging","Rime","Amber"};
    static readonly float[] radius={48,25,48,44,19};
    public Wayside(Camera lens,FourthGround ground){
        eye=lens;soil=ground;
        pigment=Resources.Load<Material>("Reach/Waymarks");
        if(!pigment||!pigment.enableInstancing)throw new InvalidOperationException("Missing waymark material");
        for(int j=0;j<labels.Length;j++){
            models[j]=Resources.Load<Mesh>("Reach/"+labels[j]);
            if(!models[j])throw new InvalidOperationException("Missing "+labels[j]);
        }
        RenderPipelineManager.beginCameraRendering+=Draw;
    }
    void Add(int id,Matrix4x4 m){
        var a=models[id].bounds;
        var e=a.extents;
        Vector3 d=new(Abs(m.m00)*e.x+Abs(m.m01)*e.y+Abs(m.m02)*e.z,
                      Abs(m.m10)*e.x+Abs(m.m11)*e.y+Abs(m.m12)*e.z,
                      Abs(m.m20)*e.x+Abs(m.m21)*e.y+Abs(m.m22)*e.z);
        var box=new Bounds(m.MultiplyPoint3x4(a.center),2*d);
        box.Expand(.212f);
        bed[used++]=new Item{at=m,box=box,species=id};
    }
    void Bloom(int kind,float s,float u,float scale,float phase){
        var a=Cross(s);
        if(u>a.h-.31f||u<.31f-a.l||Abs(s-Ford)<13)return;
        if(Abs(u)<.55f)scale=Min(.36f,scale);
        var p=Surface(s,u);
        p.y-=(kind==3?.199f:.041f)*scale;
        Add(kind,Matrix4x4.TRS(p,Quaternion.Euler(0,phase*360,0),Vector3.one*scale));
    }
    void UnderArch(int page,in Boughs.Plant prop){
        if(prop.name!="Vault")return;
        var frame=Boughs.Grounded(prop,page,prop.Pose);
        int seed=RoundToInt(prop.p.x*19+prop.p.z*43);
        bool shelter=Abs(page*Step-Hut)<38;
        // Locate attachment points on the twisting underside, not on the
        // bounds. Leave the view through the central gap to the stairs.
        for(int side=-1;side<=1;side+=2){
            var pos=new Vector3(side*1.97f,5.98f,-.47f);
            var k=(shelter?1.12f:1.35f)+.106f*Random01(seed+side,38);
            var stretch=new Vector3(.876f,k,.9f);
            Add(2,frame*Matrix4x4.TRS(pos,Quaternion.Euler(0,side*26,0),stretch));
        }
        if(!shelter){
            var pos=new Vector3(.1f,6.31f,-.22f);
            Add(2,frame*Matrix4x4.TRS(pos,Quaternion.Euler(0,152,0),new Vector3(1.74f,1.11f,.857f)));
        }
    }
    public void Track(float s){
        int center=Clamp((int)(s/Step),0,Cells-1);
        if(center==plot)return;
        plot=center;used=0;
        for(int n=Max(0,center-3);n<=Min(Cells-1,center+3);n++){
            var bank=soil.Lot(n);
            int pattern=ArtCell(n);
            if(bank.post.size>0){
                var post=bank.post;
                Add(post.name=="Pilgrim"?0:1,post.Pose);
                float at=At(post.p.x,post.p.z,n*Step+16);
                var field=Cross(at);
                float u=Sqrt(post.p.x*post.p.x+post.p.z*post.p.z)-field.r;
                if(n*Step>358&&n*Step<Bones+214&&Zone(at)!=5&&Zone(at)!=6&&Abs(at-Ford)>16)
                    Bloom(4,at-.27f,u+.21f*Sign(u),.62f,Random01(pattern,53));
            }
            foreach(var plant in bank.plants)UnderArch(n,plant);
            // Wind deposits rime in broken tongues that cross a shelf.
            // In warm, sheltered pockets the same relief catches amber fruit.
            int amount=1+(int)(Random01(pattern,489)*4);
            for(int j=0;j<amount;j++){
                int seed=pattern*151+j*23;
                float at=n*Step+Random01(seed,2)*Step;
                var a=Cross(at);
                int zone=Zone(at);
                bool ice=zone==6||at>Jets+106;
                if(!ice&&(zone!=2&&zone!=3&&zone!=8||Abs(at-Hut)<34||Abs(at-Bath)<17||Abs(at-Ford)<20))continue;
                float side=Random01(seed,31)<.41f?-1:1;
                float shore=side<0?a.l:a.h;
                float reach=Min(ice?8.7f:6.4f,shore);
                float edge=Random01(seed,32)<.35f?shore-.61f:Random01(seed,33)*reach;
                float orientation=Random01(seed,87);
                float sweep=2.9f*(Random01(seed,93)-.42f);
                int count=2+(int)(Random01(seed,51)*(ice?8.9f:3.91f));
                for(int k=0;k<count;k++){
                    int salt=seed+k*313;
                    float q=Random01(salt,45);
                    float t=at+(q-.33f)*5.74f+Random01(salt,78)-.61f;
                    if(t>=Length-1)continue;
                    float u=side*(edge+q*sweep+Random01(salt,36)*1.31f-.77f);
                    float size=(.41f+Random01(salt,92)*.85f)*(1.21f-.68f*q);
                    if(Abs(u)<1.46f)size*=.49f;
                    Bloom(ice?3:4,t,u,size,orientation+Random01(salt,86)*.28f);
                }
            }
        }
    }
    void Draw(ScriptableRenderContext _,Camera cam){
        if(cam!=eye||used<=0)return;
        var look=eye.transform.position;
        GeometryUtility.CalculateFrustumPlanes(cam.projectionMatrix*cam.worldToCameraMatrix,planes);
        for(int j=0;j<models.Length;j++){
            float limit=radius[j]*radius[j];
            int count=0;Bounds box=default;
            bool mixed=false;
            for(int i=0;i<used&&count<draws.Length;i++){
                ref var mark=ref bed[i];
                if(mark.species!=j)continue;
                float distance=mark.box.SqrDistance(look);
                if(distance>=limit||!GeometryUtility.TestPlanesAABB(planes,mark.box))continue;
                weights[count]=DetailBlend.Fringe(distance,radius[j]);
                mixed|=weights[count]!=0;
                if(count==0)box=mark.box;else box.Encapsulate(mark.box);
                draws[count++]=mark.at;
            }
            if(count==0)continue;
            var parameters=new RenderParams(pigment){
                camera=eye,worldBounds=box,shadowCastingMode=ShadowCastingMode.On,receiveShadows=true,
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.Camera
            };
            if(count>1&&SystemInfo.supportsInstancing){
                if(mixed){
                    coverage.Clear();
                    coverage.SetFloatArray(DetailBlend.Property,weights);
                    parameters.matProps=coverage;
                }
                Graphics.RenderMeshInstanced(in parameters,models[j],0,draws,count);
            }else for(int i=0;i<count;i++){
                if(weights[i]!=0){
                    coverage.Clear();
                    coverage.SetFloat(DetailBlend.Property,weights[i]);
                    parameters.matProps=coverage;
                }else parameters.matProps=null;
                Graphics.RenderMesh(in parameters,models[j],0,draws[i]);
            }
        }
    }
    public void Dispose()=>RenderPipelineManager.beginCameraRendering-=Draw;
}
