using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static Descent;
using static FaunaKind;
using UnityEditor.SceneManagement;

// The same spawn and gait evaluation as Dawn. Walk cell boundaries, force
// large clock jumps and revisit the same patch after looking at another seed.
public static partial class LayerReview {
    static ulong PrintOf(Wildlife w){
        ulong x=(ulong)w.SquidCount+1;
        void MixIn(int k){unchecked{x=(x^(uint)k)*1099511628211UL;}}
        for(int i=0;i<w.Count;i++){
            ref readonly var a=ref w.Animal(i);
            MixIn(a.id);MixIn(a.anchor.GetHashCode());MixIn(a.size.GetHashCode());MixIn(a.initial.GetHashCode());
        }
        return x;
    }
    static void PopCheck(Wildlife w,FourthGround floor){
        if(w.Count>=144)throw new InvalidDataException("Exceeded wildlife budget");
        for(int i=0;i<w.Count;i++){
            ref readonly var a=ref w.Animal(i);
            if(!float.IsFinite(a.at.sqrMagnitude+a.cycle.sqrMagnitude+a.head.sqrMagnitude)||a.head.sqrMagnitude<.93f)
                throw new InvalidDataException("Creature orientation "+a.id);
            if(a.species is Bear or Piercer or Mimic){
                float s=At(a.at.x,a.at.z,floor.Station);
                int where=Zone(s);
                if(a.species==Mimic){
                    if(where!=7)throw new InvalidDataException("Cold flowerbed "+s);
                }else {
                    if(a.species==Bear&&!Mycelium(s))throw new InvalidDataException("Bear outside fungus bed "+s);
                    if(where!=2&&where!=3&&where!=8||floor.InRoom(a.at))throw new InvalidDataException("Wrong habitat "+s);
                    if(floor.Clearance(a.at.x,a.at.z)<-.08f)throw new InvalidDataException("Animal in rock "+a.id+" at "+a.at);
                    if(Mathf.Abs(floor.Height(a.at.x,a.at.z)-a.at.y)>.03f)throw new InvalidDataException("Off floor "+a.id);
                }
            }
            if(a.species==Demon&&(a.at-Square(Ford,0)).magnitude>8.6f){
                // The garden has two existing creek pools in addition to the ford.
                var p=a.at-Vector3.right*BrookField.X;
                bool lower=Mathf.Abs(p.x-2.822f)<.54f&&Mathf.Abs(p.z-1.13f)<1.58f;
                bool upper=Mathf.Abs(p.x+1.91f)<.60f&&Mathf.Abs(p.z-7.778f)<1.14f;
                if((!lower&&!upper)||Mathf.Abs(p.y-.00713f*p.z)>.26f)
                    throw new InvalidDataException($"Dry fish {a.id} at {a.at}");
            }
            if(a.species==Hama&&Mathf.Abs(a.at.y-LayerSky.Narrows.y)>1.18f)throw new InvalidDataException("Tide");
            if(a.species==Ribbon&&a.at.y<2000)throw new InvalidDataException("Great Fault boundary");
        }
    }
    static void Circuits(Wildlife census,FourthGround floor){
        int[] sites={0,1,4,3,10,17,26};
        var kinds=new[]{Ribbon,Hammer,Piercer,Bear,Demon,Mimic,Hama};
        float margin=float.MaxValue;
        int entered=0,settled=0;
        // Follow every phase of the nearest flight lane. Sample the head,
        // centre and tail against the inner edge, not just the starting point.
        for(int i=0;i<sites.Length;i++){
            int site=sites[i];var species=kinds[i];
            var p=Stop(site);floor.Locate(Book[site].s);floor.Follow(p);
            const float tick=1f/18;
            float time=.12f;
            census.Survey(p,floor.Station,time);
            int j=AnimalIndex(census,species,0);
            Vector3 first=census.Animal(j).at;
            float distance=0,room=float.PositiveInfinity,aim=1;
            int samples=species is Hammer or Ribbon or Hama?756:162;
            for(int k=0;k<samples;k++){
                time+=tick;
                ref readonly var a=ref census.Animal(j);
                Vector3 probe=p;
                bool close=species is Piercer or Bear or Mimic;
                if(close&&k<66)probe=a.anchor-a.outward*(1.06f*a.size);
                if(close&&k>=66)probe=p+Vector3.up*16;
                census.Survey(probe,floor.Station,time);
                distance=Mathf.Max(distance,(a.at-first).magnitude);
                if(species==Piercer && k>=44 && k<66){
                    Vector3 offer=Vector3.ProjectOnPlane(probe-a.at,Vector3.up);
                    room=Mathf.Min(room,offer.magnitude-3.02f*a.size);
                    aim=Mathf.Min(aim,Vector3.Dot(offer.normalized,Vector3.ProjectOnPlane(a.head,Vector3.up).normalized));
                }
                if(k==44&&close){
                    Need(a.cycle.w>.9f,"No reaction "+species);entered++;
                }
                if(k==153&&close){
                    Need(a.cycle.w<.01f,"No recovery "+species);settled++;
                }
                if(species is Ribbon or Hammer){
                    float r=species==Ribbon?5.91f:1.24f;
                    for(int tip=-1;tip<=1;tip++){
                        Vector3 at=a.at+a.head*(r*tip*a.size);
                        var strip=Cross(At(at.x,at.z,Book[site].s));
                        float inset=strip.r-strip.l-Mathf.Sqrt(at.x*at.x+at.z*at.z);
                        margin=Mathf.Min(margin,inset);
                    }
                }
                if(species==Hama)
                    Need(a.at.x<127.1f&&a.at.z<-.78f,"Ice drift "+a.at);
            }
            if(species==Piercer){
                Debug.Log($"WILD brace free={room:F3}m facing={aim:F3}");
                Need(aim>.954f&&room>.26f,"Lost visitor or personal space during warning");
                // Walk through the patrol from the open side and along the bank.
                // Check continuity, bank clearance and room for the moving shafts.
                float nearest=float.PositiveInfinity,step=0;
                int tight=0,stops=0;
                for(int leg=0;leg<3;leg++){
                    ref readonly var live=ref census.Animal(j);
                    var line=Quaternion.AngleAxis(leg*90-90,Vector3.up)*live.along;
                    var middle=live.anchor;
                    time+=5;
                    for(int f=0;f<242;f++){
                        Vector3 guest=middle+line*(f/30f-4.1f)*1.38f;
                        if(floor.Clearance(guest.x,guest.z)<.29f)break;
                        guest.y=floor.Height(guest.x,guest.z);
                        var was=live.at;
                        census.Survey(guest,floor.Station,time);
                        var flatD=Vector3.ProjectOnPlane(guest-live.at,Vector3.up).magnitude;
                        if(f>0)step=Mathf.Max(step,Vector3.Distance(was,live.at));
                        nearest=Mathf.Min(nearest,(flatD-.43f)/live.size);
                        if(live.scent.w<2.61f)tight++;
                        stops++;
                        time+=1f/30;
                        Need(floor.Clearance(live.at.x,live.at.z)>.33f,"Lost footing at the bank");
                    }
                }
                Debug.Log($"WILD pass ticks={stops} reach={nearest:F2} limited={tight} step={step:F3}m");
                Need(step<.135f,"Crossing jumped to opposite side of visitor");
            }
            Need(distance>.19f,"No excursion "+species);
        }
        Debug.Log($"WILD circuits clear={margin:F2} alert={entered} recovered={settled}");
        Need(margin>1.61f,"Flight path beyond the shore");
    }
    public static void Populations(){
        if(!Application.isBatchMode)throw new InvalidOperationException();
        Studio.Begin();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var eye=Studio.Camera();
        var floor=new FourthGround(0);
        using var census=new Wildlife(eye,floor);
        int count=int.Parse(Studio.flag("SEEDS","24"));
        int[,] hits=new int[Book.Length,8];
        int[] total=new int[8];
        int peak=0,samples=0,seen=0;
        var rolls=new HashSet<ulong>();
        for(uint k=1;k<=count;k++){
            WildSeed.SetForSurvey(k*1731359);
            ulong print=0;
            for(int s=0;s<Book.Length;s++){
                var p=Stop(s);floor.Locate(Book[s].s);floor.Follow(p);
                for(int n=0;n<7;n++){
                    census.Survey(p,floor.Station,7.651f+n*6.931f);
                    PopCheck(census,floor);
                    samples++;
                }
                for(int j=0;j<8;j++){
                    int size=census.Population((FaunaKind)j);
                    if(size>0)hits[s,j]++;
                    total[j]+=size;
                }
                if(census.Count>0||census.SquidCount>0)seen++;
                peak=Mathf.Max(peak,census.Count);
                if(s==17)print=PrintOf(census);
            }
            floor.Locate(Field);
            census.Survey(Stop(17),Field,7.651f);
            Need(print==PrintOf(census),"Location depends on travel order");
            rolls.Add(print);
        }
        for(int j=0;j<8;j++)Need(total[j]>0,"Never encountered "+(FaunaKind)j);
        Need(rolls.Count==count,"Repeated worlds");
        int[] visits=new int[WildCatalog.Species];
        var enc=new HashSet<int>();
        for(int step=0;step<Length;step+=16){
            floor.Locate(step);var p=Surface(step);census.Survey(p,step,step*.072f);PopCheck(census,floor);samples++;
            for(int i=0;i<census.Count;i++)if(enc.Add(census.Animal(i).id))visits[(int)census.Animal(i).species]++;
        }
        for(uint run=0;run<9;run++){
            WildSeed.SetForSurvey(run==0?713481u:run*81371u);
            Circuits(census,floor);
        }
        using var table=File.CreateText(Path.Combine(Studio.proof,"biomes.csv"));
        table.WriteLine("Station,Site,Samples,Piercer,Bear,Hammer,Ribbon,Mimic,Demon,Hama,Squid");
        for(int i=0;i<Book.Length;i++){
            string line=i+","+Book[i].english+","+count;
            for(int j=0;j<8;j++)line+=","+hits[i,j];
            table.WriteLine(line);
        }
        Debug.Log($"WILD seeds={rolls.Count} surveyed={samples} max={peak} station-lots={seen} last-seed individuals={string.Join(",",visits)} (squid slots counted separately)");
    }
}
