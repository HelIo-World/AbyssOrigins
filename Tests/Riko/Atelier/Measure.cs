using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using static UnityEngine.Mathf;

// Runs the actual assembly sources against the measured bind, without an
// Editor or a display. Poses are consumed by Tests/Riko/Inspect.py.
public static class Measure
{
    const string Folder="Proof/Riko/Atelier/";
    const int Bones=RikoMotion.Count;
    static readonly Vector3[] pins=new Vector3[Bones];
    static readonly int[] links=new int[Bones];
    sealed class Surface : IPartyGround {
        public float grade,bank,bump;
        public float Height(Vector3 p) => p.x*bank-p.z*grade+bump*Sin(7.74f*p.x-6.9f*p.z);
    }
    static Quaternion Heading(float a) => new Quaternion(0,Sin(a*Deg2Rad*.5f),0,Cos(a*Deg2Rad*.5f));
    sealed class Limits {
        public float slide,ik,sep=1,miss,sole=1,high=-1,low=2,vMax,zSwing;
        public int count,slides;
    }
    static void Stamp(string scene, int rate, bool write,float scale)
    {
        var m=new RikoMotion(pins,links);
        var ground=new Surface();
        if(scene=="slope"){ground.grade=.292f;ground.bank=-.214f;ground.bump=.014f;}
        if(scene=="bank"){ground.grade=-.323f;ground.bank=.189f;ground.bump=.014f;}
        if(scene=="turn"){ground.grade=.088f;ground.bank=-.04f;ground.bump=.008f;}
        float step=1f/rate;
        int frames=(int)((scene=="idle"?6.6f:scene=="greet"?4.3f:scene=="turn"?7.8f:3.81f)*rate)+1;
        Vector3 root=Vector3.zero,priorHead=Vector3.zero;
        float yaw=0,speed=0;
        var last=new Vector3[2];var planted=new bool[2];
        using var save=write?new BinaryWriter(File.Create(Folder+scene+(scale==1?"":"_078")+".pose")):null;
        var q=new Limits();
        for(int i=0;i<frames;i++){
            float t=i*step;
            float dt=i>0?step:0;
            float go=(scene=="idle"||scene=="greet"||t<.162f)?0:scene=="walk"?.82f:1.55f;
            if(scene=="turn"&&t>4.37f)go=t>6.486f?0:t>6.08f?.81f:0;
            if(t>3.06f&&scene!="turn")go=0;
            float turn=0;
            if(scene=="turn"){
                if(t>1.22f&&t<1.58f||t>4.65f&&t<5.52f)turn=420;
                if(t>1.91f&&t<3.756f)turn=-111;
                if(t>2.63f&&t<2.835f||t>6.126f&&t<6.389f)turn=-420;
                if(Abs(turn)>150)go*=.15f;
            }
            yaw=Repeat(yaw+turn*dt,360);
            var world=Heading(yaw);
            float prev=speed;
            speed=Max(0,speed+Clamp(go-speed,-10*dt,6*dt));
            var velocity=world*new Vector3(0,0,-(speed+prev)*.5f*scale);
            root+=velocity*dt;
            root.y=ground.Height(root);
            float gest=scene=="greet"?t:-1;
            float weight=scene=="greet"?1:0;
            if(scene=="turn"&&t>5.15f&&t<6.36f){gest=t-5.15f;weight=Clamp01((6.36f-t)/.217f);}
            m.Sample(dt,root,yaw,velocity,turn,ground,gest,weight,scale);
            q.ik=Max(m.Error,q.ik);
            var head=root+world*(m.Pivots[4]*scale);
            if(i>0)q.vMax=Max(q.vMax,(head-priorHead).magnitude/dt);
            priorHead=head;
            q.high=Max(q.high,m.Pivots[4].y);q.low=Min(q.low,m.Pivots[4].y);
            q.sep=Min(q.sep,m.Right.x-m.Left.x);
            q.zSwing=Max(q.zSwing,Abs(m.Right.z-m.Left.z));
            for(int foot=0;foot<2;foot++){
                int ankle=(foot==0?RikoMotion.Negative:RikoMotion.Positive)+8;
                bool on=foot==0?m.PlantedLeft:m.PlantedRight;
                Vector3 desk=foot==0?m.Left:m.Right;
                Vector3 now=root+world*(desk*scale);
                Vector3 piv=root+world*(m.Pivots[ankle]*scale);
                var rot=world*m.Orient[ankle];
                float min=100;
                foreach(int s in new[]{-1,1}){
                    void Check(float x,float z,float rise=0){
                        var pt=piv+rot*new Vector3(s*x,-.101f+rise,z)*scale;
                        min=Min(min,pt.y-ground.Height(pt));
                    }
                    Check(.052f,.053f);Check(.06f,-.026f);Check(.062f,-.067f);
                    Check(.054f,-.101f);Check(0,-.116f,.0018f);Check(0,-.012f);
                }
                q.sole=Min(q.sole,min);
                if(on){
                    q.miss=Max(q.miss,Abs(min));q.count++;
                    if(planted[foot]){
                        float d=(last[foot]-now).magnitude;
                        q.slide=Max(q.slide,d);
                        if(d>.0005f)q.slides++;
                    }
                }
                planted[foot]=on;
                last[foot]=now;
            }
            if(!write)continue;
            save.Write(t);save.Write(root.x);save.Write(root.y);save.Write(root.z);
            save.Write(yaw);save.Write(speed);
            save.Write(m.PlantedLeft?1f:0);save.Write(m.PlantedRight?1f:0);
            for(int k=0;k<4;k++)save.Write(m.Features[k]);
            for(int j=0;j<Bones;j++){
                Matrix4x4 mat=m.Palette[j];
                for(int a=0;a<3;a++)for(int b=0;b<4;b++){
                    float value=mat[a,b];
                    if(float.IsNaN(value)||float.IsInfinity(value))throw new InvalidDataException("Bad pose");
                    save.Write(value);
                }
            }
        }
        Console.WriteLine($"{scene,7} scale={scale:F2} {rate,3} Hz contact={q.count} slide={q.slide:F6} shifted={q.slides} sep={q.sep:F4} lead={q.zSwing:F3} ik={q.ik:F7} ground={q.miss:F6} min={q.sole:F6} neck={q.low:F3}..{q.high:F3} vmax={q.vMax:F2}");
        if(q.ik>.00025f||q.miss>.0015f||q.sole<-.0005f||q.sep<.139f||q.slide>(scene=="turn"?.001f:.0005f))
            throw new Exception("Sole failed on "+scene);
    }
    public static void Main()
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var file=new BinaryReader(File.OpenRead(Folder+"bind.bin"));
        for(int i=0;i<Bones;i++){
            links[i]=file.ReadInt32();
            pins[i]=new Vector3(file.ReadSingle(),file.ReadSingle(),file.ReadSingle());
        }
        foreach(int rate in new[]{60,24,120}){
            foreach(string key in new[]{"idle","greet","walk","run","slope","bank","turn"})
                foreach(float scale in new[]{1f,.78f})Stamp(key,rate,rate==60,scale);
        }
    }
}