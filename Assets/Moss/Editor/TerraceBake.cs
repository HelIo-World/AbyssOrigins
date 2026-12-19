using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using static Descent;

public static partial class TerraceBake {
    const string Ink="Assets/Moss/Reach/Partings.asset";
    const string Bank="Assets/Resources/Reach/Bank.mat";
    const string Stamp="Field book • shale 01";
    const int Size=768;
    static float Jitter(int i,int seed)=>Descent.Random01(i,seed);
    // Packed texture in linear space. R and G hold the broken slate seams
    // and a tone per flake. B holds clusters of pebbles, A holds the tiny
    // shadows, amber tips and central ribs of the fallen leaves.
    static int Pixel(int x,int y)=>((y+Size)%Size)*Size+(x+Size)%Size;
    static void Settle(Color32[] tile){
        const int n=9;
        Vector2[] centres=new Vector2[n*n];
        float[] tint=new float[n*n];
        for(int i=0;i<centres.Length;i++){
            centres[i]=new Vector2(.096f+.803f*Jitter(i,322),.13f+.74f*Jitter(i,284));
            tint[i]=.136f+.727f*Jitter(i,2162);
        }
        for(int y=0;y<Size;y++)for(int x=0;x<Size;x++){
            float s=(x+.5f)*n/Size,t=(y+.5f)*n/Size;
            float first=4,second=4,dye=0;
            int ia=(int)s,ib=(int)t;
            for(int j=ib-1;j<=ib+1;j++)for(int i=ia-1;i<=ia+1;i++){
                int k=(j+n)%n*n+(i+n)%n;
                var c=centres[k];
                float dx=s-i-c.x,dy=t-j-c.y;
                float d=dx*dx+dy*dy;
                if(d<first){second=first;first=d;dye=tint[k];}
                else if(d<second)second=d;
            }
            float d0=Sqrt(second)-Sqrt(first);
            float border=Descent.Fade(.008f,.145f,d0);
            tile[y*Size+x]=new Color32((byte)(255*border),(byte)(255*dye),128,128);
        }
    }
    static void Brush(Color32[] pixels,float cx,float cy,float h,float w,float angle,int kind,int id){
        int pad=CeilToInt(h+w)+4;
        float a=Cos(angle),b=Sin(angle),grain=Jitter(id,447);
        int mx=FloorToInt(cx),my=FloorToInt(cy);
        for(int y=my-pad;y<=my+pad;y++)for(int x=mx-pad;x<=mx+pad;x++){
            float dx=x-cx,dy=y-cy;
            float u=(dx*a+dy*b)/h,v=(dy*a-dx*b)/w;
            if(Abs(u)>1.41f||Abs(v)>1.94f)continue;
            int slot=Pixel(x,y);
            Color32 old=pixels[slot];
            float alpha,swatch;
            if(kind==0){
                // A chip breaks the earthen plane. One edge is lost in the
                // soil while a slanted, lighter facet catches the sun.
                float edge=Max(Abs(v)-.084f*u,Abs(u)+.183f*v);
                edge=Max(edge,.663f*Abs(u)+.788f*Abs(v)+.177f*u);
                float d=Max(edge,.797f*Sqrt(u*u+v*v));
                float lip=Descent.Fade(.52f,.926f,d);
                float bias=Clamp01(.52f-.35f*v-.331f*u);
                float baseTone=.539f+.233f*grain+.142f*bias;
                float highlight=.18f*Descent.Fade(.61f,.67f,bias)*lip;
                swatch=Lerp(baseTone+highlight,.14f+.12f*grain,Descent.Fade(.798f,.933f,d));
                alpha=Descent.Fade(1.346f,.964f,d);
                old.b=(byte)Lerp(old.b,255*Clamp01(swatch),alpha);
            }else{
                float bow=v-.267f*(.1f-u*u);
                float d=Abs(bow)+.75f*u*u+.21f*Abs(u);
                float vein=1-Descent.Fade(.008f,.21f,Abs(bow));
                swatch=Lerp(.52f+.27f*grain+.171f*vein,.19f,Descent.Fade(.64f,.941f,d));
                alpha=Descent.Fade(1.31f,.79f,d);
                old.a=(byte)Lerp(old.a,255*Clamp01(swatch),alpha);
            }
            pixels[slot]=old;
        }
    }
    static Color32[] Impressions(){
        var tile=new Color32[Size*Size];
        Settle(tile);
        for(int j=0;j<113;j++){
            float x=Size*Jitter(j,249),y=Size*Jitter(j,245);
            float a=Jitter(j,162)*6.2832f;
            float h=2.5f+8.15f*Jitter(j,142);
            int count=2+(int)(4*Jitter(j,34));
            for(int i=0;i<count;i++){
                int id=j*7+i;
                float reach=i*(4.5f+11.3f*Jitter(id,28));
                float turn=a+.83f*Jitter(id,10);
                float r=h*(1-.132f*i);
                Brush(tile,x+reach*Cos(turn),y+reach*Sin(turn),r,r*(.43f+.388f*Jitter(id,323)),
                      turn-.29f+.68f*Jitter(id,41),0,id);
            }
        }
        for(int j=0;j<81;j++){
            float x=Size*Jitter(j,471),y=Size*Jitter(j,945);
            float a=Jitter(j,732)*6.2832f;
            float h=4.51f+8.37f*Jitter(j,543);
            int count=1+(int)(3*Jitter(j,479));
            for(int i=0;i<count;i++){
                int id=j*3+i;
                float turn=a+.278f*Jitter(id,25);
                float b=turn+(i%2==0?.74f:-.84f);
                float r=h*(1-.083f*i);
                float dx=x+Cos(turn)*i*h*.76f+r*Cos(b),dy=y+Sin(turn)*i*h*.76f+r*Sin(b);
                Brush(tile,dx,dy,r,r*(.19f+.17f*Jitter(id,685)),b,1,id);
            }
        }
        return tile;
    }
    static T Required<T>(string path) where T:UnityEngine.Object{
        var value=AssetDatabase.LoadAssetAtPath<T>(path);
        if(!value)throw new FileNotFoundException(path);
        return value;
    }
    public static void Build(){
        string destination="Assets/Resources/Reach";
        if(!AssetDatabase.IsValidFolder(destination))AssetDatabase.CreateFolder("Assets/Resources","Reach");
        var shader=Required<Shader>("Assets/Moss/Reach/Bank.shader");
        if(ShaderUtil.ShaderHasError(shader)){
            foreach(var msg in ShaderUtil.GetShaderMessages(shader))Debug.LogError($"TERRACE {msg.file}:{msg.line} {msg.message}");
            throw new InvalidDataException("Bank shader failed import");
        }
        Texture2D pigment=Required<Texture2D>("Assets/Moss/Pigment.asset");
        Texture2D seep=Required<Texture2D>("Assets/Resources/LayerSky/Silk.asset");
        Texture2D rock=AssetDatabase.LoadAssetAtPath<Texture2D>(Ink);
        if(!rock||rock.name!=Stamp){
            if(!rock){
                rock=new Texture2D(Size,Size,TextureFormat.RGBA32,true,true){
                    wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=4
                };
                AssetDatabase.CreateAsset(rock,Ink);
            }
            rock.name=Stamp;
            rock.SetPixels32(Impressions());rock.Apply(true,false);
            EditorUtility.SetDirty(rock);
            AssetDatabase.SaveAssetIfDirty(rock);
        }
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Bank);
        if(!mat){
            mat=new Material(shader){name="Bank"};
            AssetDatabase.CreateAsset(mat,Bank);
        }
        mat.shader=shader;
        mat.SetTexture("_Bristles",pigment);
        mat.SetTexture("_Partings",rock);
        mat.SetTexture("_Topsoil",Topsoil());
        mat.SetTexture("_SilkField",seep);
        EditorUtility.SetDirty(mat);
        AssetDatabase.SaveAssetIfDirty(mat);
        Debug.Log("TERRACE material "+Bank+" ("+Size+" × "+Size+")");
    }
}