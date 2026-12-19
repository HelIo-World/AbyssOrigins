using System;
using UnityEngine;
using static UnityEngine.Mathf;

// 4 m squares, independent of the district stream. The same world corner
// is always sampled exactly, including negative tile indices. Height never
// interpolates across a dry/wet boundary, over a ravine or onto another turn.
public sealed class FourthBeds {
    public const int Side=43,Max=Side*Side,Resolution=16,Row=Resolution+1,Block=Row*Row;
    public const int Horizon=20;
    public struct Tile {
        public int x,z,divisions,sites;
        public float bottom,top,perch,focusY;
        public int flight;
        public Bounds box;
        public int Slot=>Index(x,z);
        public bool Owns(int sx,int sz)=>divisions!=0&&x==sx&&z==sz;
    }
    static int Wrap(int x)=>x<0?(x%Side+Side)%Side:x%Side;
    public static int Index(int x,int z)=>Wrap(x)+Side*Wrap(z);
    struct Visit : IComparable<Visit> {
        public int dx,dz,rank;
        public int CompareTo(Visit v) {
            if(rank!=v.rank)return rank-v.rank;
            return dx!=v.dx?dx-v.dx:dz-v.dz;
        }
    }
    static Visit[] Order() {
        var steps=new Visit[(Horizon*2+1)*(Horizon*2+1)];
        int n=0;
        for(int z=-Horizon;z<=Horizon;z++)for(int x=-Horizon;x<=Horizon;x++){
            int r=x*x+z*z;
            if(r<=Horizon*Horizon)steps[n++]=new Visit{dx=x,dz=z,rank=r};
        }
        Array.Resize(ref steps,n);
        Array.Sort(steps);
        return steps;
    }
    static readonly Visit[] order=Order();
    static int Quality(int rank)=>rank<=4?16:rank<=20?8:rank<=53?4:2;
    static int BatchLimit(){
        int n=0;
        foreach(var cell in order){
            int k=Quality(cell.rank)+1;
            n+=k*k;
        }
        return n;
    }
    // There is exactly one visit per world tile in a streaming pass.
    // Store its destination in the fourth float, exact up to 2^24.
    public sealed class Batch {
        public readonly Vector4[] points=new Vector4[BatchLimit()];
        public int count;
        public void Push(int slot,int n,Vector4[] data){
            int size=(n+1)*(n+1);
            int start=slot*Block;
            for(int i=0;i<size;i++){
                var p=data[i];p.w=start+i+.5f*p.w;
                points[count++]=p;
            }
        }
    }
    public readonly Tile[] tiles=new Tile[Max];
    public readonly int[] around=new int[Max];
    public readonly Vector4[] samples=new Vector4[Block];
    public delegate void Shift(int slot,int subdivisions,Vector4[] points);
    public int Calls {get;private set;}
    public int Changed {get;private set;}
    public int PlotCount {get;private set;}
    public bool Settled=>cursor==order.Length;
    public bool HasGarden {get;private set;}
    int x0=int.MinValue,z0=int.MinValue,cursor;
    float lastY,lowY,highY;
    const float Clearance=80f;
    IFourthSoil prior;
    public void Invalidate(){
        x0=int.MinValue;
        cursor=PlotCount=0;
        Array.Clear(tiles,0,tiles.Length);
    }
    // The world circles over and under the same XZ points. Old mod slots
    // may still survive a long descent made in small steps. Track an
    // admissible height interval, including tiles that contained only water.
    void Include(float elevation){
        lowY=Max(lowY,elevation-Clearance);
        highY=Min(highY,elevation+Clearance);
    }
    void Sample(ref Tile t,int tx,int tz,int n,IFourthSoil soil,Shift upload,float focusY){
        Include(focusY);
        t=new Tile{x=tx,z=tz,focusY=focusY,divisions=n,bottom=float.MaxValue,top=float.MinValue};
        float step=4f/n;
        int j=0;
        for(int v=0;v<=n;v++)for(int u=0;u<=n;u++) {
            float x=tx*4+u*step,z=tz*4+v*step;
            int site=soil.Soil(x,z,out float y,out float fertility);
            Calls++;
            if(site<1||site>10||!(fertility>0)||!(Abs(y-focusY)<Clearance)){
                samples[j++]=Vector4.zero; continue;
            }
            t.bottom=Min(t.bottom,y);t.top=Max(t.top,y);
            t.sites|=1<<site;
            // Reuse the unoccupied lane. Classify the sample itself so
            // a loaded tile cannot leak caps across a biome boundary.
            bool spores=(site==2||site==8)&&soil is FourthGround land&&
                Descent.Mycelium(Descent.At(x,z,land.Station),1.8f);
            samples[j++]=new Vector4(y,Clamp01(fertility),site,spores?1:0);
        }
        if(t.sites==0)return;
        // Keep the same 50 cm spacing as a tile refines. A 2 m patch must
        // fit the orbit without touching water, the road, or any cliff edge.
        if(n>=8){
            var center=samples[(n/2)*(n+2)];
            int visits=FourthFlight.Drift(tx,tz,(int)center.z);
            if(visits>0&&center.y>.316f){
                float shelf=center.x,depth=center.x;
                bool clear=true;
                for(int v=n/4;v<=3*n/4;v+=n/8)for(int u=n/4;u<=3*n/4;u+=n/8){
                    var p=samples[v*(n+1)+u];
                    clear&=p.z==center.z&&p.y>.116f;
                    shelf=Max(shelf,p.x);depth=Min(depth,p.x);
                }
                if(clear&&shelf-depth<.62f){t.perch=shelf;t.flight=visits;}
            }
        }
        t.box=new Bounds(new Vector3(tx*4+2,(t.bottom+t.top)*.5f+.82f,tz*4+2),
            new Vector3(6.2f,t.top-t.bottom+2.97f,6.2f));
        Changed++;
        upload(t.Slot,n,samples);
    }
    // Caller may limit the number of fresh terrain points per frame. Always
    // complete a tile before yielding. Partially populated GPU tiles never draw.
    public void Tick(Vector3 feet,IFourthSoil soil,Shift push,int budget){
        Calls=Changed=0;
        int sx=FloorToInt(feet.x*.25f),sz=FloorToInt(feet.z*.25f);
        if(!ReferenceEquals(soil,prior)||Abs(feet.y-lastY)>Clearance||
            (x0!=int.MinValue&&(Abs(x0-sx)>Horizon||Abs(z0-sz)>Horizon)))Invalidate();
        prior=soil;lastY=feet.y;
        if(x0!=sx||z0!=sz||feet.y<lowY||feet.y>highY){
            lowY=feet.y-Clearance; highY=feet.y+Clearance;
            cursor=0;PlotCount=0;x0=sx;z0=sz;
            HasGarden=false;
            // Newly entered strips stream in without removing resident tiles.
            for(int k=0;k<order.Length;k++){
                var p=order[k];
                int tx=sx+p.dx,tz=sz+p.dz,slot=Index(tx,tz);
                ref var old=ref tiles[slot];
                if(!old.Owns(tx,tz))continue;
                if(Abs(feet.y-old.focusY)>Clearance){
                    old=default;
                    continue;
                }
                Include(old.focusY);
                if(old.sites!=0){
                    around[PlotCount++]=slot;
                    if((old.sites&(1<<7))!=0)HasGarden=true;
                }
            }
        }
        while(cursor<order.Length){
            var v=order[cursor];
            int tx=sx+v.dx,tz=sz+v.dz,slot=Index(tx,tz);
            ref var t=ref tiles[slot];
            // Finish each upgrade several metres before the change of level.
            int n=Quality(v.rank);
            if(!t.Owns(tx,tz)||t.divisions<n){
                if(Calls>=budget&&v.rank>1)break;
                bool existing=t.Owns(tx,tz)&&t.sites!=0;
                Sample(ref t,tx,tz,n,soil,push,feet.y);
                if(t.sites!=0){
                    if(!existing)around[PlotCount++]=slot;
                    if((t.sites&(1<<7))!=0)HasGarden=true;
                }
            }
            cursor++;
        }
    }
}