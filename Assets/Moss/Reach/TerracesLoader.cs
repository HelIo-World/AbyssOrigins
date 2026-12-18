using System;
using System.Collections.Generic;
using System.Threading;
using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
using static TerracesShape;

// Exact floor first, then the surrounding contour and the remaining turns.
// No renderer, asset, physics or scene queries are made by the worker.
// Each scratch buffer belongs to one of free / running / ready / uploading.
internal sealed class TerracesLoader : IDisposable {
    readonly struct Envelope {
        readonly Vector3 dir;
        readonly float inner,top,baseY;
        public Envelope(int index){
            float centre=(index+.5f)*Span;
            dir=Out(centre);
            float r=Buried;
            for(int i=0;i<=8;i++){
                var f=Cross(index*Span+2*i);
                r=Min(r,f.r-f.l);
            }
            inner=r-5;
            top=Cross(index*Span).y+51;
            baseY=Cross(index*Span+Span).y-108;
        }
        public float Distance(Vector3 p){
            float x=p.x*dir.x+p.z*dir.z,z=p.x*dir.z-p.z*dir.x;
            float a=Max(0,Max(inner-x,x-Buried));
            float b=Max(0,Abs(z)-22);
            float h=Max(0,Max(baseY-p.y,p.y-top));
            return Sqrt(a*a+b*b+h*h);
        }
    }
    readonly struct Need:IComparable<Need> {
        public readonly int id,lod;
        readonly float rank;
        public Need(int id,int lod,float d){this.id=id;this.lod=lod;rank=d;}
        public int CompareTo(Need b)=>rank.CompareTo(b.rank);
    }
    public int Waiting {get;private set;}
    public bool Settled=>Waiting==0&&planned;
    public int Teleports {get;private set;}
    public int Uploads {get;private set;}
    public int Active {get;private set;}
    public int Immediate {get;private set;}
    public int Rejected {get;private set;}
    readonly Envelope[] boxes=new Envelope[Count];
    readonly int[] have=new int[Count],want=new int[Count];
    readonly float[] score=new float[Count];
    readonly bool[] pending=new bool[Count];
    readonly List<Need> plan=new List<Need>(400);
    readonly Queue<TerracesShape> done=new Queue<TerracesShape>(6);
    readonly Stack<TerracesShape> free=new Stack<TerracesShape>(6);
    readonly TerracesShape startup=new TerracesShape();
    readonly Thread thread;
    readonly object gate=new object();
    readonly Action<TerracesShape> issue;
    readonly Action<int> withdraw;
    volatile bool stopped;
    bool planned,refresh;
    int head;
    float last,radius;
    Vector3 eye;
    volatile Exception failure;
    public TerracesLoader(Action<TerracesShape> upload,Action<int> release){
        issue=upload;withdraw=release;
        for(int i=0;i<Count;i++){
            boxes[i]=new Envelope(i);
            have[i]=want[i]=-1;
        }
        for(int i=0;i<5;i++)free.Push(new TerracesShape());
        thread=new Thread(Excavate){Name="Abyss.Contour",IsBackground=true};
        thread.Start();
    }
    public int Current(int id)=>have[id];
    public int Desired(int id)=>want[id];
    void Excavate(){
        try {
            while(true){
                TerracesShape job;
                Need order;
                lock(gate){
                    while(!stopped&&(head==plan.Count||free.Count==0))Monitor.Wait(gate);
                    if(stopped)return;
                    order=plan[head++];
                    pending[order.id]=true;
                    job=free.Pop();
                }
                job.Cook(order.id,order.lod);
                lock(gate)done.Enqueue(job);
            }
        }catch(Exception fatal){
            if(!stopped)failure=fatal;
        }
    }
    void Install(TerracesShape portion){
        int i=portion.Cell;
        issue(portion);
        if(have[i]<0)Active++;
        have[i]=portion.Level;
        Uploads++;
    }
    int Select(float d,int lod){
        if(d<15.7f+(lod==0?5:0))return 0;
        if(d<55+(lod==1?9:0))return 1;
        if(d<110+(lod==2?12:0))return 2;
        if(d<187+(lod==3?19:0))return 3;
        return 4;
    }
    void Schedule(Vector3 p,float station,float horizon){
        bool jump=!planned||Abs(station-last)>44;
        if(jump)Teleports++;
        planned=true;eye=p;last=station;radius=horizon;
        Waiting=0;refresh=false;
        for(int i=0;i<Count;i++){
            float arc=Max(0,Abs((i+.5f)*Span-station)-.5f*Span);
            float d=boxes[i].Distance(p);
            float scale=arc<270?arc:Max(d,77);
            int old=have[i];
            if(d>horizon+(old<0?0:23)&&arc>81){
                want[i]=-1;
                if(old>=0){withdraw(i);Active--;have[i]=-1;}
                continue;
            }
            // On a cold jump get both near edges of the current tile and
            // the next four bends before the first frame can be presented.
            // The large lateral field is filled by the same uncropped mesh.
            int lod=Select(scale,old);
            want[i]=lod;
            if(arc<=4||jump&&arc<=81){
                int needed=arc<=4?1:arc<=24?2:4;
                if(old<0||old>needed){
                    startup.Cook(i,needed);
                    Install(startup);Immediate++;
                }
            }
            if(have[i]!=lod){
                Waiting++;
                // Avoid starving a bare gap when the player is already
                // standing on a valid lower-resolution shelf.
                score[i]=(have[i]<0?d:scale+(have[i]>lod?24:411));
            }
        }
        // A previous plan can finish during the survey. One in-flight cell
        // is never assigned twice. It is requeued after a stale completion.
        lock(gate){
            plan.Clear();head=0;
            for(int i=0;i<Count;i++)
                if(want[i]>=0&&want[i]!=have[i]&&!pending[i])
                    plan.Add(new Need(i,want[i],score[i]));
            plan.Sort();
            Monitor.Pulse(gate);
        }
    }
    void Receive(){
        int vertices=0;
        for(int k=0;k<6&&vertices<28500;k++){
            TerracesShape portion;
            lock(gate){
                if(done.Count==0)return;
                portion=done.Dequeue();
            }
            int i=portion.Cell;
            if(want[i]==portion.Level&&have[i]!=want[i]){
                Install(portion);Waiting--;
                vertices+=portion.Nv;
            } else {
                Rejected++;
                if(want[i]!=have[i])refresh=true;
            }
            lock(gate){
                pending[i]=false;
                free.Push(portion);
                Monitor.Pulse(gate);
            }
        }
    }
    public void Update(Vector3 feet,float s,float far){
        if(stopped)return;
        if(failure!=null)throw new InvalidOperationException("Terrace worker",failure);
        float horizon=Clamp(far+14,119,362);
        if(!planned||refresh||Abs(s-last)>3.23f||(feet-eye).sqrMagnitude>22||
                Abs(horizon-radius)>4)Schedule(feet,s,horizon);
        Receive();
    }
    public void Dispose(){
        if(stopped)return;
        stopped=true;
        lock(gate)Monitor.PulseAll(gate);
        thread.Join();
        done.Clear();free.Clear();plan.Clear();
    }
}
