using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;
using static FaunaKind;
using System;

// No UnityEngine.Random calls. The key for a colony belongs to its habitat,
// not the loading order, player, camera direction or animation clock.
public static class WildSeed {
    static uint key;
    public static uint Value{
        get{
            if(key==0)key=Application.isBatchMode?713481u:Fresh();
            return key;
        }
    }
    static uint Fresh(){
        uint salt=BitConverter.ToUInt32(Guid.NewGuid().ToByteArray(),0);
        return salt==0?1337u:salt;
    }
    public static void Renew(){uint old=Value;do key=Fresh();while(old==key);}
#if UNITY_EDITOR
    public static void SetForSurvey(uint value){
        if(!Application.isBatchMode||value==0)throw new InvalidOperationException();
        key=value;
    }
#endif
}

// A cluster is addressed by a stable integer in its own niche. The broad
// band selects a site, then local samples check soil, grade and clearance.
public sealed partial class Wildlife : IDisposable {
    struct DrawLot {
        readonly uint index;
        public DrawLot(int id){index=Mix((uint)id^WildSeed.Value);}
        public float U(int k)=> (Mix(index+unchecked((uint)k*2654435761u))>>8)*(1f/16777216f);
        public float R(int k,float a,float b)=>Lerp(a,b,U(k));
        public int Pick(int k,int n)=>(int)(U(k)*n);
    }
    public struct Resident {
        public FaunaKind species;
        public int id;
        public Vector3 anchor,along,outward;
        public float major,minor,initial,rate,key,size;
        public Vector3 at,head,up;
        public float bank;
        public Vector4 cycle,scent;
        internal Vector3 dodge;
        internal bool inBrook;
        internal float alert,previous,phase,compass,patrol;
    }
    public int Count {get;private set;}
    public int Schools {get;private set;}
    public uint Seed {get;private set;}
    public int SquidCount {get;private set;}
    public int Visible {get;private set;}
    public int DrawCalls {get;private set;}
    public int Triangles {get;private set;}
    public ref readonly Resident Animal(int i)=>ref live[i];
    public int Population(FaunaKind kind){
        if(kind==Squid)return SquidCount;
        int total=0;
        for(int i=0;i<Count;i++)if(live[i].species==kind)total++;
        return total;
    }
    const int Limit=144;
    static readonly int Brood=Shader.PropertyToID("_KazuraBrood");
    readonly Resident[] live=new Resident[Limit];
    readonly FourthGround land;
    readonly Resident[] lastLot=new Resident[Limit];
    int region=int.MinValue;
    Vector3 traveler;
    float clock=float.NaN;
    bool creek=>land==null;
    public void Survey(Vector3 feet,float s,float time){
        if(disposed)return;
        int tile=Mathf.FloorToInt(s/Step);
        bool rebuild=Seed!=WildSeed.Value||tile!=region;
        if(!rebuild&&time==clock&&(feet-traveler).sqrMagnitude<.0000001f)return;
        if(rebuild){
            int carried=Seed==WildSeed.Value?Count:0;
            if(carried>0)Array.Copy(live,lastLot,carried);
            Count=Schools=SquidCount=0;
            Seed=WildSeed.Value;
            region=tile;
            if(creek)Brook();else Colonise(tile);
            // Do not reset a stride when the player's foot crosses a tile.
            for(int k=0;k<Count;k++)for(int j=0;j<carried;j++)if(lastLot[j].id==live[k].id){
                live[k]=lastLot[j];break;
            }
        }
        clock=time;
        traveler=feet;
        for(int i=0;i<Count;i++)StepLife(ref live[i]);
    }
    void Insert(int id,FaunaKind species,Vector3 p,Vector3 forward,float r,float w,float angle,float speed,float scale){
        if(Count>=Limit)throw new InvalidOperationException("Wildlife cell overflow");
        DrawLot lot=new(id);
        live[Count++]=new Resident{
            id=id,species=species,anchor=p,along=forward,outward=Vector3.Cross(Vector3.up,forward),
            size=scale,major=r,minor=w,initial=angle,rate=speed,key=lot.R(826,0,71.17f),
            scent=new Vector4(lot.R(63,-1,1),0,1,-8000),up=Vector3.up,previous=float.NaN,
            phase=lot.R(31,0,6.28f),compass=lot.R(32,-1,1)
        };
    }
    // A clear sector on both sides of the turn is reserved for the
    // bulky bodies. Test in world space to handle a bend in the path.
    bool Footprint(Vector3 p,float span,float h){
        if(land.Clearance(p.x,p.z)<span)return false;
        float x=land.Height(p.x,p.z);
        if(Abs(x-h)>.93f)return false;
        var n=land.Up(p.x,p.z);
        return n.y>.944f;
    }
    bool Pocket(FaunaKind kind,int id,int station,float distance,float u,float roam,bool guaranteed=false){
        bool big=kind==Piercer;
        DrawLot lot=new(id);
        float size=big?lot.R(0,.795f,1.04f):lot.R(0,.855f,1.18f);
        float span=size*(big?1.03f:.574f);
        // Separate visitors never share a patrol or a trail-side clearing.
        for(int trial=0;trial<(guaranteed?55:11);trial++){
            int k=20+trial*4;
            float d=distance+lot.R(k,-1.55f,1.55f);
            float chain=station+d;
            float shift=u+lot.R(k+1,-.97f,.97f);
            if(trial>8){
                chain=station+lot.R(k,1.94f,guaranteed?10.7f:7.4f)*Sign(distance);
                var strip=Cross(chain);
                float sign=trial%3==0?-Sign(u):Sign(u);
                shift=sign*lot.R(k+1,1.92f,Min(7.63f,(sign>0?strip.h:strip.l)-span-.38f));
            }
            if(Abs(shift)<1.62f||Abs(chain-Ford)<18||Abs(chain-Hut)<44||Abs(chain-Bath)<10&&shift>3.5f)continue;
            if(kind==Bear&&!Mycelium(chain,5))continue;
            var where=Zone(chain);
            if(where!=2&&where!=3&&where!=8||big&&where!=2)continue;
            var point=Surface(chain,shift);
            if(land.Soil(point.x,point.z,out _,out float cover)==0||(!guaranteed&&cover<.24f))continue;
            var forward=Quaternion.AngleAxis(lot.R(k+2,-29,29),Vector3.up)*Along(chain);
            float a=roam*lot.R(k+3,.78f,1.35f)*(trial>14?.66f:1);
            float b=a*(big?.56f:.62f);
            if(!Footprint(point,span+b*.34f,point.y))continue;
            bool ok=true;
            for(int j=0;j<12;j++){
                float t=j*PI/6;
                var test=point+forward*(a*Cos(t))+Vector3.Cross(Vector3.up,forward)*(b*Sin(t));
                if(!Footprint(test,span,point.y)||Abs(land.Height(test.x,test.z)-point.y)>.34f){ok=false;break;}
            }
            if(!ok)continue;
            for(int j=0;j<Count;j++){
                ref var other=ref live[j];
                if(other.species!=Bear&&other.species!=Piercer)continue;
                if((point-other.anchor).magnitude<a+other.major+span+other.size*1.18f+.48f){ok=false;break;}
            }
            if(!ok)continue;
            float phase=lot.R(4,-PI,PI);
            if(guaranteed)phase=lot.R(4,.38f,2.73f);
            Insert(id,kind,point,forward,a,b,phase,(big?.357f:.421f)*lot.R(5,.84f,1.18f),size);
            return true;
        }
        return false;
    }
    void Orchard(int cell){
        int at=cell*Step+16;
        int band=Zone(at);
        if(band!=2&&band!=3&&band!=8)return;
        if(at>Bones+244||Abs(at-Ford)<49||Abs(at-Hut)<88||Abs(at-Bath)<48||Abs(at-Acid)<66||
           Abs(at-Glass)<40||Abs(at-Cave)<257||Abs(at-Eggs)<41)return;
        for(int i=0;i<Book.Length;i++)if(Abs(Book[i].s-at)<37)return;
        int id=510000+cell*16;
        DrawLot pick=new(id);
        bool wet=at>682&&at<Ore+14&&band==2;
        float dice=pick.U(1);
        if(wet&&dice<.083f){
            Pocket(Piercer,id,at,pick.R(3,-6,6),pick.U(4)<.48?-3.3f:3.9f,1.31f);
        }else if(Mycelium(at)&&dice<.52f){
            float dir=pick.U(5)<.5f?-1f:1f;
            if(Pocket(Bear,id,at,pick.R(7,-6,6),dir*pick.R(9,2.9f,6.31f),1.24f)&&pick.U(14)<.29f)
                Pocket(Bear,id+1,at,-7,-dir*3.74f,1.15f);
        }
    }
    void Relays(int lo,int hi){
        void Visit(int site,FaunaKind kind,float along,float side,float spread,float chance=1){
            int chain=Book[site].s;
            if(chain<lo||chain>hi)return;
            int id=10800+site*8+(along<0?1:0);
            if(new DrawLot(id).U(11)<chance)Pocket(kind,id,chain,along,side,spread,chance==1);
        }
        Visit(3,Bear,4.89f,-3.34f,1.28f);
        Visit(4,Piercer,6.32f,-3.31f,1.23f);
        Visit(5,Piercer,6.35f,-3.97f,1.51f);
        Visit(12,Piercer,5.95f,-3.93f,1.41f,.663f);
        Visit(19,Bear,6.2f,2.65f,1.37f);
    }
    void Blossom(int id,Vector3 p,int members){
        var colony=new DrawLot(id);
        float orient=colony.R(8,-PI,PI);
        for(int j=0;j<members;j++){
            DrawLot bug=new(id+j);
            float t=orient+2*PI*j/members;
            var roost=p+new Vector3(Cos(t),0,Sin(t))*bug.R(2,.43f,.92f);
            if(!creek){
                if(land.Soil(roost.x,roost.z,out float y,out float fertility)!=7||fertility<.165f||land.Clearance(roost.x,roost.z)<.36f)continue;
                roost.y=y;
            }
            var forward=new Vector3(Cos(t),0,Sin(t));
            Insert(id+j,Mimic,roost,forward,bug.R(3,.24f,.51f),bug.R(4,.173f,.325f),
                bug.R(7,-PI,PI),bug.R(11,.94f,1.59f),bug.R(6,.729f,.954f));
        }
    }
    void MeadowLife(int cell){
        // Colonies follow the margins of white blooms, not the bare trail.
        int s=cell*Step+16;
        if(Zone(s)!=7)return;
        var lay=new DrawLot(890000+cell);
        for(int i=0;i<5;i++){
            int k=8*i;
            int id=860000+cell*64+k;
            // Leave room for the flowers' roost radius, wingbeat and startle drift
            // on the first and last cell, including at the inside of a bend.
            float chain=s+lay.R(k,Max(-15,GardenStart+3-s),Min(15,GardenEnd-3-s));
            float side=i<2?-1:1;
            var strip=Cross(chain);
            float space=side>0?strip.h:strip.l;
            if(space<3.06f||lay.U(k+1)<.393f)continue;
            float u=side*lay.R(k+2,2.3f,Min(11,space-.8f));
            if(Abs(chain-Field)<8||Abs(chain-PetalGate)<7)continue;
            Blossom(id,Surface(chain,u),lay.Pick(k+3,3)+2);
        }
    }

    void Aerie(int id,FaunaKind species,Vector3 center,Vector3 forward,float major,float minor,float start,int n,float size){
        DrawLot group=new(id);
        float speed=(species==Ribbon?7.2f:5.6f)/major*group.R(5,.906f,1.17f);
        float offset=start+group.R(0,-.8f,.8f);
        Schools++;
        for(int j=0;j<n;j++){
            var lot=new DrawLot(id+j);
            int lane=(j+1)/2;
            float sign=j%2==0?1:-1;
            Insert(id+j,species,center+Vector3.up*(j*1.27f),forward,
                major+lane*sign*2.31f,minor+lane*sign*1.98f,
                offset-lane*6.74f/major,speed,size*lot.R(2,.844f,1.064f));
        }
    }
    void SkyLanes(int tile){
        float at=tile*Step+16;
        if(at<300){
            var key=new DrawLot(9220);
            // The serpent lives on the Great Fault side of the 7000 m lip.
            Aerie(9220,Ribbon,Square(67,-52+key.R(11,-2,2),1.7f),Out(67),21.4f,14,-2.19f,1,1.37f);
            if(key.U(1)>.28f)Aerie(9250,Ribbon,Radial(227,-56,Depth(227)*-1+8988),Along(227),32,16,.72f,1,1.61f);
        }
        if(Abs(at-376)<202){
            var key=new DrawLot(9412);
            Aerie(9412,Hammer,Square(376,-42.7f,-5.1f),Along(376),28.1f,10.3f,-2.97f,key.Pick(7,2)+2,1.11f);
        }
        // Warm updrafts by the thermal pool. Birds skirt the void,
        // outside the canopy, instead of another ground patrol by the bath.
        if(Abs(at-Bath)<133){
            var flight=new DrawLot(9536);
            Aerie(9536,Hammer,Square(Bath,-48.5f,5.7f)+Vector3.up*8.7f,
                Along(Bath),16.8f,7.7f,flight.R(3,-PI,PI),2+flight.Pick(7,2),.79f);
        }
        // The paths here pass inside the goblet belt and above the
        // terraces. No bird is generated inside the sealed crystal hall.
        for(int i=Max(0,tile/9-1);i<=Min((Cells-1)/9,tile/9+1);i++){
            int id=70000+i*10;
            var dice=new DrawLot(id);
            int station=i*288+119+dice.Pick(11,52);
            if(station<582||station>FrostRib+109||Abs(station-Cave)<274||Abs(station-Hut)<142||
               Abs(station-at)>205||dice.U(0)<.238f)continue;
            float high=9000-Depth(station)+dice.R(3,-13,13);
            var center=Out(station)*dice.R(5,58,82)+Vector3.up*high;
            Aerie(id,Hammer,center,Along(station),22.4f,13.84f,dice.R(7,-PI,PI),2+dice.Pick(8,2),1.17f);
        }
    }
    void Shoal(int id,FaunaKind k,Vector3 center,Vector3 forward,float r,float w,int number,float scale,float omega){
        DrawLot group=new(id);
        float t=group.R(7,-PI,PI);
        Schools++;
        for(int j=0;j<number;j++){
            var lot=new DrawLot(id+j);
            float offset=(j-(number-1)*.5f);
            float angle=t+offset*(k==Hama?2*PI/number:.54f)+lot.R(4,-.063f,.063f);
            float radial=1+lot.R(0,-.107f,.107f);
            Insert(id+j,k,center,forward,r*radial,w*radial,angle,omega,scale*lot.R(1,.81f,1.16f));
        }
    }
    void Colonise(int tile){
        int lo=Max(0,tile-2),hi=Min(Cells-1,tile+2);
        int from=lo*Step,to=(hi+1)*Step-1;
        var shoal=new DrawLot(1239);
        int outer=3+shoal.Pick(7,3),inner=1+shoal.Pick(11,3);
        Shader.SetGlobalVector(Brood,new Vector4(outer,inner,shoal.R(3,1,34),shoal.R(4,.86f,1.16f)));
        if(Eggs>=from&&Eggs<=to)SquidCount=outer+inner;
        Relays(from,to);
        for(int j=lo;j<=hi;j++){Orchard(j);MeadowLife(j);}
        if(Abs(Field-tile*Step)<60){
            Blossom(42502,Surface(Field+4,-3.78f),3+shoal.Pick(18,2));
            Blossom(42511,Surface(Field+1,-7.46f),2+shoal.Pick(4,2));
            Blossom(42521,Surface(Field+6,4.46f),3);
        }
        if(Abs(PetalGate-tile*Step)<60)Blossom(42601,Surface(PetalGate+3,-3.97f),3+shoal.Pick(6,2));
        if(Field>=from&&Field<=to)Brook(BrookField.X);
        if(Ford>=from&&Ford<=to){
            var lake=Square(Ford,0,-.004f);
            var guide=Quaternion.AngleAxis(shoal.R(41,-18,18),Vector3.up)*Along(Ford);
            Shoal(1400,Demon,lake,guide,3.71f,2.88f,4+shoal.Pick(99,3),.811f,.349f);
            Shoal(1412,Demon,lake,guide,6.59f,5.873f,4+shoal.Pick(16,4),.77f,-.238f);
        }
        if(tile>Cells-5){
            // Two open channels, measured between Brash and the lip of TideMesh.
            // The eastern shallows are slightly raised by the Narrows swell.
            var shoals=LayerSky.Narrows;
            Shoal(1802,Hama,shoals+new Vector3(67,.075f,-6),new Vector3(.415f,0,1).normalized,
                4.71f,1.29f,3+shoal.Pick(15,2),1.13f,.227f);
            Shoal(1842,Hama,shoals+new Vector3(59,.018f,-24),new Vector3(-.317f,0,1).normalized,
                5.27f,2.91f,3+shoal.Pick(23,3),1.27f,-.157f);
        }
        SkyLanes(tile);
    }
    void Brook(float shift=0){
        int first=Count;
        var key=new DrawLot(19002);
        // The spring bends and surface in Art/Basin.py. Stay in the free
        // water between the stepping stones, away from the actor's marks.
        Shoal(19002,Demon,new Vector3(shift+2.822f,.006f,1.13f),Vector3.forward,1.42f,.476f,2+key.Pick(24,2),.571f,.641f);
        Shoal(19022,Demon,new Vector3(shift-1.91f,.054f,7.778f),Vector3.forward,1.02f,.535f,2+key.Pick(44,2),.46f,-.614f);
        for(int i=first;i<Count;i++)live[i].inBrook=true;
    }
}
