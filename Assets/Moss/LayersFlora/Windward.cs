using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// No per-animal GameObjects, light setups or shadow maps. Flight is evaluated
// once per camera and clock. A dense view needs at most four instanced draws.
internal sealed class Windward {
    readonly Matrix4x4[][] pose={new Matrix4x4[48],new Matrix4x4[96],new Matrix4x4[32],new Matrix4x4[64]};
    readonly int[] count=new int[4];
    readonly FourthPlants flora;
    public int Birds => count[0]+count[1];
    public int Lanterns => count[2]+count[3];
    public Windward(FourthPlants plants){
        flora=plants;
    }
    bool Submit(Plane[] frustum,Vector3 eye,FourthFlight.Flyer f,bool bird){
        float d=Vector3.Distance(f.at,eye);
        float range=bird?FourthFlight.BirdRange:FourthFlight.BugRange;
        if(d>=range||d<.27f)return false;
        float radius=f.scale*(bird?1.08f:.133f);
        for(int i=0;i<6;i++)if(frustum[i].GetDistanceToPoint(f.at)<-radius)return false;
        int band=(bird?0:2)+(d>(bird?29f:5.73f)?1:0);
        if(count[band]>=pose[band].Length)return false;
        float size=f.scale*FourthFlight.Fade(d,.794f*range,range);
        if(!bird)size*=1-FourthFlight.Fade(d,.26f,1.31f);
        if(size<.041f)return false;
        Quaternion bearing=Quaternion.LookRotation(f.heading,Vector3.up);
        var spin=Quaternion.AngleAxis(f.bank,Vector3.forward);
        // Distance fade is applied to the posed mesh. The transform
        // retains its physical scale, which seeds a stable wing rhythm.
        pose[band][count[band]++]=Matrix4x4.TRS(f.at,bearing*spin,Vector3.one*f.scale);
        return true;
    }
    public int Draw(ref RenderParams rp,FourthBeds soil,float t,Vector3 eye,Plane[] planes){
        count[0]=count[1]=count[2]=count[3]=0;
        if(!flora.creeper||flora.fliers==null||flora.fliers.Length!=4)return 0;
        int baseY=RoundToInt(eye.y/FourthFlight.Tier);
        for(int band=baseY-3;band<=baseY+3;band++){
            for(int sector=0;sector<FourthFlight.Sectors;sector++){
                if(!FourthFlight.TryLoft(band,sector,out var loft))continue;
                if((eye-loft.center).sqrMagnitude>166f*166f)continue;
                for(int n=0;n<loft.count;n++){
                    var f=FourthFlight.Bird(in loft,n,t);
                    Submit(planes,eye,f,true);
                }
            }
        }
        for(int j=0;j<soil.PlotCount;j++){
            ref var tile=ref soil.tiles[soil.around[j]];
            if(tile.flight==0||tile.box.SqrDistance(eye)>16f*16f)continue;
            for(int n=0;n<tile.flight;n++){
                var f=FourthFlight.Hover(tile.x,tile.z,n,tile.perch,t);
                Submit(planes,eye,f,false);
            }
        }
        int draws=0;
        rp.material=flora.creeper;
        rp.matProps=null;
        rp.worldBounds=new Bounds(eye,Vector3.one*278f);
        for(int lod=0;lod<4;lod++)if(count[lod]!=0){
            Graphics.RenderMeshInstanced(in rp,flora.fliers[lod],0,pose[lod],count[lod]);
            draws++;
        }
        return draws;
    }
}