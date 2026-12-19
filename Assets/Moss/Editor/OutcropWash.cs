using System;
using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;

// A material study shared by the woods, the arch and the outcrops.
// R dry-brush marks, G long furrows, B encrusting lichen, A fractures.
// All four are drawn at bake time in a linear mipmapped atlas. No added pass.
public static partial class TerraceBake {
    const string RockArt="Assets/Moss/Goblet/Outcrop.asset";
    const string RockTitle="Outcrop";

    // A split opens between two curling edges; it dies away before the wood
    // grain ends. Twigs and scars use the same pressure at very different scales.
    static void Furrow(Color32[] ink,int id,float x,float y,float span,float width,float rate){
        float a=Jitter(id,312)*6.28318f;
        float b=Jitter(id,199)*6.28318f;
        float shade=.43f+.51f*Jitter(id,21);
        float slip=(Jitter(id,33)-.5f)*span*.37f;
        for(int j=FloorToInt(y-span);j<=CeilToInt(y+span);j++){
            float t=(j-y)/span;
            if(Abs(t)>=1)continue;
            float press=Max(0,1-t*t);
            float bend=.56f*Sin(4.19f*t+a)+.18f*Sin(11*t+b)+.076f*Cos(21*t+a);
            float u=x+t*slip+bend*width*2.17f;
            float w=Max(.47f,width*press*(.963f+.18f*Sin(t*14.7f+a)));
            for(int i=FloorToInt(u-w*2);i<=CeilToInt(u+w*2);i++){
                float v=(i-u)/w;
                if(Abs(v)>2)continue;
                float hollow=Clamp01(1-Abs(v)*1.71f);
                float rim=Clamp01(1.03f-Abs(v-.714f)*1.54f);
                float echo=Clamp01(1-Abs(v+1.09f)*2.13f);
                float chip=.286f*Sin(31*t+v*.317f+b)+.742f;
                float value=128+shade*(84*rim+43*echo-137*hollow)*chip;
                Dapple(ref ink[Wrap(i,j)].g,value,rate*Min(1,press*3.11f)*(1-Clamp01(Abs(v)-1)));
            }
        }
    }

    static void ScaleLeaf(Color32[] ink,int seed,float x,float y,float r,float key){
        int k=CeilToInt(1.38f*r+1);
        float phase=6.28318f*Jitter(seed,262);
        float cos=Cos(phase),sin=Sin(phase);
        float flat=1+.69f*Jitter(seed,28);
        for(int j=FloorToInt(y)-k;j<=FloorToInt(y)+k;j++)
        for(int i=FloorToInt(x)-k;i<=FloorToInt(x)+k;i++){
            float a=(i-x)*cos+(j-y)*sin,b=(-(i-x)*sin+(j-y)*cos)*flat;
            float d=Sqrt(a*a+b*b)/r;
            if(d>1.37f)continue;
            float angle=Atan2(b,a);
            d+=.146f*Sin(3*angle+phase)+.089f*Cos(5*angle-.482f)+.056f*Sin(8*angle-phase);
            float edge=Clamp01(.56f+r*(1-d)*.81f);
            float pale=Clamp01(1-Abs(d-.813f)*4.69f);
            float tone=68+94*key+92*pale+17*Cos(angle*2+.937f*d);
            Dapple(ref ink[Wrap(i,j)].b,tone,.96f*edge);
        }
    }

    static Color32[] RimBook(){
        var ink=new Color32[Pad*Pad];
        Array.Fill(ink,new Color32(128,128,0,128));
        for(int i=0;i<6038;i++){
            float size=i<621?64:i<2094?23:8;
            float x=Jitter(i,14)*Pad,y=Jitter(i,96)*Pad;
            float angle=.427f*Sin(.032f*x+.022f*y)+.14f+.74f*(Jitter(i,11)-.5f);
            float h=size*(.312f+.971f*Jitter(i,53));
            Swab(ink,i,angle,x,y,h,.63f+h*(.071f+.284f*Jitter(i,52)),8+240*Jitter(i,55),.78f);
        }
        for(int i=0;i<1124;i++){
            float r=i<223?1:.341f;
            float x=Pad*Jitter(i,332),y=Pad*Jitter(i,247);
            float length=r*(58+128*Jitter(i,77));
            float w=r*(2.89f+7.164f*Jitter(i,543));
            Furrow(ink,i,x,y,length,w,.91f);
            if(i%3==1)Furrow(ink,i+761,x+w*1.75f,y-length*.427f,length*.62f,w*.381f,.829f);
        }
        for(int k=0;k<154;k++){
            float x=Pad*Jitter(k,271),y=Pad*Jitter(k,394),angle=6.28318f*Jitter(k,83);
            float radius=5+17*Jitter(k,58);
            for(int j=0;j<26;j++){
                int seed=k*36+j;
                float offset=radius*(.041f+j*.194f)*Jitter(seed,91);
                float a=angle+2.399f*j;
                float size=radius*(.516f+.39f*Jitter(seed,33))*(1-.942f*j/26);
                ScaleLeaf(ink,seed,x+Cos(a)*offset,y+.682f*Sin(a)*offset,size,Jitter(seed,658));
            }
        }
        for(int k=0;k<114;k++){
            float a=(k%3==0?1.273f:-.173f)+(Jitter(k,291)-.5f)*.697f;
            Suture(ink,k+531,Pad*Jitter(k,431),Pad*Jitter(k,492),a,.716f+2.119f*Jitter(k,171),
                5+(int)(17*Jitter(k,46)),true);
        }
        return ink;
    }

    public static Texture2D Outcrop(){
        var image=AssetDatabase.LoadAssetAtPath<Texture2D>(RockArt);
        if(image&&image.name==RockTitle)return image;
        if(!image){
            image=new Texture2D(Pad,Pad,TextureFormat.RGBA32,true,true){
                filterMode=FilterMode.Trilinear,anisoLevel=4,wrapMode=TextureWrapMode.Repeat
            };
            AssetDatabase.CreateAsset(image,RockArt);
        }
        image.name=RockTitle;
        image.SetPixels32(RimBook());
        image.Apply(true,false);
        EditorUtility.SetDirty(image);
        AssetDatabase.SaveAssetIfDirty(image);
        AssetDatabase.ImportAsset(RockArt,ImportAssetOptions.ForceSynchronousImport);
        return AssetDatabase.LoadAssetAtPath<Texture2D>(RockArt);
    }
}
