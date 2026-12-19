using System;
using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;

// Four independent seamless masks in one sample. Author at world scale
// (4.8 m per tile) so a chip and a discarded leaflet have a consistent
// size on both sides of a terrace or at an LOD seam.
public static partial class TerraceBake {
    const string SoilArt="Assets/Moss/Reach/Topsoil.asset";
    const string SoilTitle="Field book • woodland floor 01";
    const int Pad=1024;
    static int Wrap(int x,int y)=>(y&(Pad-1))*Pad+(x&(Pad-1));
    static void Dapple(ref byte b,float goal,float alpha){
        b=(byte)Clamp((int)(b+alpha*(goal-b)+.5f),0,255);
    }
    // A dry brush footprint. The flank has a crease and a few short
    // parallel strokes, with broken bristle tips at the end of the pull.
    static void Swab(Color32[] ink,int id,float a,float x,float y,float h,float w,float value,float opacity){
        float dx=Cos(a),dy=Sin(a);
        int l=CeilToInt(Abs(dx*h)+Abs(dy*w)*1.54f+1);
        int k=CeilToInt(Abs(dy*h)+Abs(dx*w)*1.54f+1);
        float bend=(Jitter(id,323)-.52f)*.85f;
        float chip=(Jitter(id,732)-.5f)*.91f;
        float phase=Jitter(id,912)*5.6f;
        for(int j=(int)y-k;j<=(int)y+k;j++)for(int i=(int)x-l;i<=(int)x+l;i++){
            float t=((i-x)*dx+(j-y)*dy)/h;
            if(Abs(t)>1.1f)continue;
            float s=((j-y)*dx-(i-x)*dy)/w-bend*t*t;
            float edge=Max(Abs(s)+.46f*t*t,Abs(t+chip*.18f*s)+.18f*s*s);
            if(edge>=1.08f)continue;
            float bristle=Sin(s*18.1f+phase+.91f*t);
            float alpha=opacity*Clamp01(1.45f-1.29f*edge+.14f*bristle);
            Dapple(ref ink[Wrap(i,j)].r,value+(s>0?6:-4)+bristle*6,alpha);
        }
    }
    // Folded leaf pairs on broken stems, sparse amber litter and small
    // green rosettes. Shadow, vein and sunward half are one signed mask.
    static void Leaflet(Color32[] ink,int id,float x,float y,float a,float reach,float radius,float paper,bool twig){
        float dx=Cos(a),dy=Sin(a);
        float turn=Jitter(id,19)*1.4f-.7f;
        float notch=.24f+.56f*Jitter(id,33);
        var xx=x+dx*reach*.5f;var yy=y+dy*reach*.5f;
        int d=CeilToInt(.53f*reach+radius*1.12f+2);
        for(int j=(int)yy-d;j<=(int)yy+d;j++)for(int i=(int)xx-d;i<=(int)xx+d;i++){
            float t=(dx*(i-x)+dy*(j-y))/reach;
            if(t<-.08f||t>1.06f)continue;
            float v=dx*(j-y)-dy*(i-x)-4*radius*turn*t*(1-t);
            float r=twig?radius*(1-.735f*t):radius*Clamp01(Min(3.58f*t,Min(.766f+.574f*t,1.74f-1.74f*t)));
            if(!twig&&v<0)r*=1-.35f*Clamp01(1-Abs(t-notch)*19);
            float rim=Abs(v)-r;
            if(rim>2.5f)continue;
            float shade=Clamp01((1.8f-Abs(v-.74f)+r)*.5f);
            int p=Wrap(i,j);
            Dapple(ref ink[p].g,42,shade*.88f);
            float value=paper+16*t+(v<0?-15:14);
            if(!twig){
                float fold=Clamp01(1.22f-Abs(v)*1.61f);
                float rib=Abs(Repeat(t*5.21f-Abs(v)*.16f+.5f,1)-.5f);
                value+=30*fold+17*Clamp01(1-rib*7);
            }
            Dapple(ref ink[p].g,value,Clamp01(.69f-rim));
        }
    }
    // Half-buried, irregular shards: a small light plane on the highest
    // edge and a neutral underside. The ground shader colours the same
    // profile as warm silt, blue-grey gravel or cold quartz.
    static void Grain(Color32[] ink,int id,float x,float y,float a,float radius){
        float dx=Cos(a),dy=Sin(a);
        float skew=Jitter(id,265)*.56f-.28f;
        float w=radius*(.47f+.43f*Jitter(id,451));
        float light=146+66*Jitter(id,646),bevel=.52f+.28f*Jitter(id,135);
        int d=CeilToInt(radius*1.6f+2);
        for(int j=(int)y-d;j<=(int)y+d;j++)for(int i=(int)x-d;i<=(int)x+d;i++){
            float s=(dx*(i-x)+dy*(j-y))/radius;
            float t=(dx*(j-y)-dy*(i-x))/w-skew*s;
            float rim=Max(Max(Abs(.94f*t+.17f*s),Abs(.9f*s-.18f*t)),
                           Max(Abs(.61f*s+.59f*t),Abs(.716f*t-.69f*s)));
            float edge=(rim-1)*radius;
            if(edge>2.6f)continue;
            float high=Clamp01(.62f-.01f*(i-x)-.5f*(j-y)/radius);
            int p=Wrap(i,j);
            Dapple(ref ink[p].b,43,(1-.52f*high)*Clamp01((2.54f-edge)*.7f));
            float value=light+11*s+(rim>bevel?145*high-105:12);
            Dapple(ref ink[p].b,value,Clamp01(.49f-edge));
        }
    }
    // Selected mineral faults split into finer, discontinuous lines.
    // Unlike a height-texture perturbation, size and orientation of the
    // fault are independent of the frequency of the surface paint.
    static void Suture(Color32[] ink,int key,float x,float y,float a,float width,int count,bool branch){
        var cursor=new Vector2(x,y);
        for(int k=0;k<count;k++){
            int id=key*31+k;
            float turn=a+(Jitter(id,431)-.5f)*(k%3==0?1.19f:.51f);
            float len=4+(11+width*7)*Jitter(id,577);
            float scale=width*(1-.63f*k/count);
            Vector2 line=new Vector2(Cos(turn),Sin(turn))*len;
            Vector2 head=cursor;
            cursor+=line;
            if(k>0&&branch&&Jitter(id,163)<.24f)
                Suture(ink,id,head.x,head.y,turn+Sign(Jitter(id,449)-.5f)*1.05f,width*.54f,2+(k%5),false);
            if(!branch&&Jitter(id,314)<.117f)continue;
            int x0=FloorToInt(Min(head.x,cursor.x)-4*scale-1);
            int x1=CeilToInt(Max(head.x,cursor.x)+4*scale+1);
            int y0=FloorToInt(Min(head.y,cursor.y)-4*scale-1);
            int y1=CeilToInt(Max(head.y,cursor.y)+4*scale+1);
            for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
                var d=new Vector2(i,j)-head;
                float t=Clamp01(Vector2.Dot(d,line)/(len*len));
                float dist=(d-t*line).magnitude/scale;
                if(dist>=3.8f)continue;
                float side=Sign(d.x*line.y-d.y*line.x);
                float peak=Max(0,1-Abs(dist-1.43f)*.813f);
                float value=128+peak*(side>0?64:24)-118*Clamp01(1.35f-1.28f*dist);
                int p=Wrap(i,j);
                if(Abs(value-128)>Abs(ink[p].a-128))ink[p].a=(byte)value;
            }
        }
    }
    static Color32[] FloorBook(){
        var ink=new Color32[Pad*Pad];
        Array.Fill(ink,new Color32(128,128,128,128));
        for(int k=0;k<3;k++){
            int limit=k==0?847:k==1?5813:16210;
            for(int id=0;id<limit;id++){
                int key=id+17891*k;
                float x=Pad*Jitter(key,12),y=Pad*Jitter(key,56);
                float a=PI*(.627f+.748f*Descent.Noise(x*.008f,y*.008f)+.21f*Jitter(key,48));
                float h=(k==0?56:k==1?18:7)*(.442f+.774f*Jitter(key,163));
                float w=h*(k==0?.39f:k==1?.295f:.157f)+.48f;
                float value=42+172*Jitter(key,7);
                Swab(ink,key,a,x,y,h,w,value,k==0?.47f:k==1?.515f:.67f);
            }
        }
        for(int k=0;k<124;k++){
            float x=Pad*Jitter(k,411),y=Pad*Jitter(k,487),a=PI*2*Jitter(k,192);
            int n=3+(int)(7*Jitter(k,213));
            bool sprig=k%4==1;
            float height=11+29*Jitter(k,74);
            if(sprig)Leaflet(ink,k,x,y,a,height*1.74f,1.19f,159,true);
            for(int i=0;i<n;i++){
                int m=k*53+i;
                float off=sprig?height*i*1.64f/n:i*9*Jitter(m,841);
                float b=sprig?a+(i%2==0?.91f:-.91f):a+Jitter(m,913)*6.27f;
                float r=height*(.39f+.59f*Jitter(m,529))*(sprig?.76f:1);
                Leaflet(ink,m,x+Cos(a)*off,y+Sin(a)*off,b,r,r*(.103f+.14f*Jitter(m,401)),
                        147+58*Jitter(m,612),false);
            }
        }
        for(int k=0;k<209;k++){
            float x=Pad*Jitter(k,99),y=Pad*Jitter(k,71),a=PI*2*Jitter(k,812);
            int n=4+(int)(10*Jitter(k,581));
            float size=3+10*Jitter(k,618);
            for(int i=0;i<n;i++){
                int id=16*k+i;
                float off=i*7*Jitter(id,771);
                float r=1.62f+size*Jitter(id,75)*(1-.89f*i/n);
                Grain(ink,id,x+off*Cos(a)+14*Jitter(id,222),y+off*Sin(a)+21*Jitter(id,371),
                    a+.86f*Jitter(id,529),r);
            }
        }
        for(int k=0;k<61;k++)
            Suture(ink,k,Pad*Jitter(k,18),Pad*Jitter(k,142),PI*Jitter(k,313),.81f+2.12f*Jitter(k,531),
                4+(int)(14*Jitter(k,90)),true);
        return ink;
    }
    static Texture2D Topsoil(){
        var t=AssetDatabase.LoadAssetAtPath<Texture2D>(SoilArt);
        if(t&&t.name==SoilTitle)return t;
        if(!t){
            t=new Texture2D(Pad,Pad,TextureFormat.RGBA32,true,true){
                filterMode=FilterMode.Trilinear,anisoLevel=8,wrapMode=TextureWrapMode.Repeat
            };
            AssetDatabase.CreateAsset(t,SoilArt);
        }
        t.name=SoilTitle;
        t.SetPixels32(FloorBook());
        t.Apply(true,false);
        EditorUtility.SetDirty(t);
        AssetDatabase.SaveAssetIfDirty(t);
        return t;
    }
}
