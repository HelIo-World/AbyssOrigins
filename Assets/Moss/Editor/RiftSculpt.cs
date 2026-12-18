using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using static Descent;

// Site specific sections of the cavern, cut from the same surveyed rock
// as the walkable banks. Store only the finished stones in the player.
public static partial class LayerReview {
    sealed class Cornice {
        readonly List<Vector3> v=new();
        readonly List<Vector4> bed=new();
        readonly List<int> ix=new();
        int Add(Vector3 p,float s,float u,float type,float occlusion){
            bed.Add(new(s,u,type,Clamp(occlusion,.0625f,1f)));
            v.Add(p);return v.Count-1;
        }
        void Tri(int a,int b,int c,Vector3 outside){
            if(Vector3.Dot(Vector3.Cross(v[b]-v[a],v[c]-v[a]),outside)<0)(b,c)=(c,b);
            ix.Add(a);ix.Add(b);ix.Add(c);
        }
        void Quad(int a,int b,int c,int d,Vector3 outside){
            if((v[b]-v[d]).sqrMagnitude>(v[a]-v[c]).sqrMagnitude){
                Tri(a,b,c,outside);Tri(a,c,d,outside);
            }else{
                Tri(a,b,d,outside);Tri(b,c,d,outside);
            }
        }
        void Strip(int a,int b,int c,int d,bool inward){
            // Hold the same winding along the ring. Switching the diagonal
            // normal at an undercut can punch a tiny hole through a fold.
            if(inward){ix.Add(a);ix.Add(c);ix.Add(b);ix.Add(a);ix.Add(d);ix.Add(c);}
            else{ix.Add(a);ix.Add(b);ix.Add(c);ix.Add(a);ix.Add(c);ix.Add(d);}
        }
        public void Store(string name){
            string path="Assets/Resources/Reach/"+name+".asset";
            var m=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh=!m;
            if(fresh)m=new Mesh{name=name};else m.Clear(false);
            m.indexFormat=v.Count>65534?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16;
            m.SetVertices(v);m.SetUVs(0,bed);m.SetTriangles(ix,0);
            m.RecalculateNormals();m.RecalculateBounds();
            if(fresh)AssetDatabase.CreateAsset(m,path);
            else EditorUtility.SetDirty(m);
            Debug.Log($"TRAVERSE cut {name} / {v.Count} points {ix.Count/3} triangles");
            v.Clear();bed.Clear();ix.Clear();
        }
        // Rings run from the rubble at the foot to the crown. Wide plates
        // take a shallow cap, spines break into long inclined facets.
        void Tooth(int key,Vector3 root,float s,float r,float w,float h,float turn,
                Vector3 drift,float type=1,float tip=.23f,int sides=8,float light=1f){
            Vector3 frame=Out(s),forward=Along(s);
            var spin=Quaternion.AngleAxis(turn,Vector3.up);
            var facing=spin*frame;var length=spin*forward;
            float J(int i)=>Random01(key*199+11*i,4173)-.5f;
            int start=v.Count;
            float cut=J(10)*.31f;
            for(int k=0;k<6;k++){
                float rise=k switch{0=>-.2f,1=>.12f,2=>.57f,3=>.82f,4=>.968f,_=>1f};
                float span=k switch{0=>.77f,1=>1.00f,2=>Lerp(.93f,tip,.39f),3=>Lerp(.92f,tip,.72f),4=>tip,_=>tip*.67f};
                if(tip>.6f)span=k switch{0=>.62f,1=>.81f,2=>.989f,3=>.953f,4=>tip,_=>tip*.83f};
                for(int a=0;a<sides;a++){
                    float b=(a+.32f*J(a+15))*PI*2/sides;
                    var q=facing*(r*Cos(b))+length*(w*Sin(b));
                    float scale=span*(1+.237f*J(a)+.128f*J(100*k+a+30));
                    float up=rise+.086f*J(a+40)+(cut*Sin(b)+.097f*J(51+a))*(k==5?.48f:k==4?.58f:1f);
                    var p=root+q*scale+drift*rise+Vector3.up*(h*up);
                    int j=Add(p,s,Vector3.Dot(p,frame)-Cross(s).r,type,
                        light*(.54f+.45f*Max(0,rise)+.17f*J(311+a)));
                    if(k==0)continue;
                    int prev=a==0?j+sides-1:j-1;
                    // Last vertex in this ring has not been added for a==0.
                    if(a>0)Strip(prev-sides,j-sides,j,prev,h>0);
                }
                int last=v.Count-1,first=last-sides+1;
                if(k>0)Strip(last-sides,first-sides,first,last,h>0);
            }
            for(int a=2;a<sides;a++){
                Tri(start,start+a-1,start+a,-Vector3.up*Sign(h));
                int cap=start+5*sides;
                Tri(cap,cap+a-1,cap+a,Vector3.up*Sign(h));
            }
        }
        public void Tunnel(){
            // Section of the old burrow. The apex and both abutments move
            // separately, leaving a fingered and asymmetrical exit.
            const int n=36,width=n+1,length=44;
            for(int z=0;z<length;z++){
                float t=(float)z/(length-1);
                float swell=.26f*Cos(t*9.31f)+.16f*Sin(t*29f);
                for(int j=0;j<=n;j++){
                    float a=PI*Clamp01((j-4f)/(n-8));
                    int foot=Min(j,n-j);
                    float grain=Noise(j*.683f,z*.691f);
                    float broad=Noise(j*.283f+3.7f,z*.139f);
                    float front=2.22f*Sin(a*3.17f+.8f)+.64f*Sin(a*9.61f)+.37f*grain;
                    float s=Lerp(-8,15.34f,t)+SmoothStep(0,1,t)*front+.14f*grain;
                    float height=foot<4?-3.7f+foot*1.42f:1.98f+Sin(a)*(4.44f+swell+.52f*broad);
                    float u=Cos(a)*(4.79f+.29f*broad+.146f*grain+swell+.44f*Sin(a));
                    float rise=height+.19f*grain+.13f*broad;
                    float shade=Lerp(.193f,.58f,Fade(-2,16,s))*(.86f+.29f*broad+.16f*grain);
                    var p=Square(s,u,rise);
                    int id=Add(p,s,u,1,shade);
                    if(z>0&&j>0)Strip(id-width-1,id-width,id,id-1,true);
                }
            }
            int rim=(length-1)*width;
            for(int z=1;z<=6;z++){
                float t=z/6f;
                for(int j=0;j<=n;j++){
                    var prev=bed[rim+j];
                    float s=prev.x,u=prev.y,h=v[rim+j].y-Cross(s).y;
                    float a=PI*Clamp01((j-4f)/(n-8));
                    float c=Cos(a),r=Sin(a);
                    float x=t*4.18f;
                    float grain=Noise(j*.624f,3.3f*z);
                    float edge=Sin(t*PI)*.76f+.56f*grain-.91f*t;
                    int id=Add(Square(s+edge,u+x*c,h+x*r+grain*.23f),s+edge,u+x*c,1,.42f+t*.54f);
                    if(j>0)Strip(id-width-1,id-width,id,id-1,true);
                }
            }
            int collar=v.Count-width;
            for(int j=0;j<=n;j++){
                var back=v[j];var edge=v[collar+j];
                Vector3 direction=edge-v[rim+j];
                int id=Add(back+direction,-8,bed[j].y*1.94f,1,.64f);
                if(j>0)Strip(id-1,id,collar+j,collar+j-1,false);
            }
            // A dark turn closes the rear of this short section.
            int center=Add(Square(-7.6f,0,1.66f),-7.6f,0,1,.15f);
            for(int j=0;j<n;j++)Tri(j,j+1,center,Along(0));
            for(int z=0;z<2;z++)for(int j=0;j<=12;j++){
                float s=z==0?-8.35f:.32f,u=(j-6)*.99f;
                int id=Add(Square(s,u,-.044f),s,u,1,.26f);
                if(j>0&&z>0)Quad(id-14,id-13,id,id-1,Vector3.up);
            }
            for(int j=0;j<117;j++){
                float d=Random01(j,589),w=Random01(j,771);
                float k=Random01(j,998);
                float s=-5.8f+d*23f;
                int dir=j%2==0?-1:1;
                float u=dir*(4.76f+w*.46f);
                float scale=.32f+.93f*k;
                Tooth(130+j,Square(s,u,-.78f),s,scale,scale*1.29f,1.13f+1.61f*w,k*87,Out(s)*dir*.34f,1,.53f,7,.36f+.42f*d);
            }
            for(int j=0;j<45;j++){
                int at=6+FloorToInt(25*Random01(j,921));
                if(at>13&&at<18&&j%3!=0)continue;
                Vector3 p=v[rim+at];var a=bed[rim+at];
                float k=Random01(j,353);
                var tilt=Along(a.x)*(.06f+.37f*k)-Out(a.x)*(.069f+Random01(j,552)*.18f);
                p+=Along(a.x)*(.58f*Random01(j,423)-.4f)+Out(a.x)*(.32f*Random01(j,531));
                float size=.27f+.88f*Random01(j,152);
                Tooth(330+j,p+Vector3.up*.46f+Along(a.x)*(.14f*j/45),a.x,.13f+.45f*k,.32f+.29f*k,-.53f-1.12f*size*k,13+k*17,tilt,1,.19f+.32f*size,7,.72f);
            }
            for(int j=0;j<28;j++){
                float s=15f+7*Random01(j,512),sign=j%2==0?1:-1;
                float u=sign*(7.5f+Random01(j,441)*5.72f);
                float h=4.44f+9.34f*Random01(j,914);
                Tooth(j,Square(s,u,-4.88f),s,1.48f+Random01(j,910),2.92f,h,25*j,sign*Out(s)*.71f,1,.367f);
            }
            Store("Burrow");
        }
        // A shallow hanging fan of long basalt prisms, followed much lower
        // by the folded ice ridge. Both groups grow outside the walkable rim.
        public void Flutes(float at,bool ice){
            int off=ice?987:721;
            float J(int n,int key)=>Random01(n+off,key);
            for(int q=0;q<2;q++){
                int side=2*q-1;
                for(int j=0;j<34;j++){
                    float ds=2.64f*(j-15)+J(j,771);
                    float s=at+ds;
                    float crest=.51f+.36f*Cos(.191f*ds+.414f+q)+.16f*J(j,104);
                    float opening=Abs(ds-(ice?7f:9f));
                    if(side<0&&opening<(ice?3.6f:9f))continue;
                    float fold=.34f+.66f*Fade(2,21,opening);
                    float deep=ice?9+2.44f*J(j,162):26+8.6f*J(j,225);
                    float width=.64f+J(j,783)*1.62f;
                    var a=Cross(s);
                    float offset=ice?4.38f:6.75f;
                    float u=side*((side==1?a.h:a.l)+offset+3.92f*J(j,92));
                    var basePoint=Square(s,u,-deep);
                    float height=deep+(ice?14.5f:26f)*(crest*fold+.19f*J(j,422));
                    if(side<0)height-=ice?4.25f:10.6f;
                    var drift=Out(s)*side*(ice?5.24f:8.86f)+Along(s)*(ice?-2.23f:5.7f)*(J(j,772)-.28f);
                    float turn=40f*(J(j,983)-.5f);
                    Tooth(j+off,basePoint,s,width*1.34f,width*1.05f,height,turn,drift,ice?2.12f:1.17f,ice?.098f:.76f,ice?6:7,.94f);
                    for(int n=0;n<3;n++){
                        Vector3 p=basePoint+Along(s)*(n-1)*1.14f-Out(s)*1.93f*side;
                        Tooth(2421+j*3+n,p,s,.633f+width*.35f,.753f,height*(.735f+.201f*J(j,336+n)),turn-6,drift*.812f,
                            ice?2.25f:1.17f,ice?.12f:.83f,6);
                    }
                }
            }
            Store(ice?"Glacier":"Pipes");
        }
        public void Shore(){
            // Each volume has a pale shelf and a steep lip. Small floes at
            // the waterline pick up spray without hiding the central basin.
            for(int j=0;j<95;j++){
                float s=Length-1.8f-2.51f*j;
                float size=.38f+.91f*Random01(j,77);
                var a=Cross(s);
                float u=-a.l-2.06f*size;
                float h=Max(.1f,Rise(s,-a.l,a)+3024);
                float lip=.41f+.86f*Random01(j,595);
                float trough=Max(Near(s,18248,7,12),Near(s,Length-16,6,13));
                float level=h-Lerp(1.37f,3.8f,Random01(j,421))-.9f*trough;
                float top=Max(.39f,level-1.45f*trough);
                Tooth(2067+j,Radial(s,u,-3027),s,3.29f*size,3.57f*size,3+top,-15+28*lip,Out(s)*.27f,2.62f,.88f,9);
                if(j%4==2){
                    float r=2.1f+5.3f*Random01(j,522);
                    Tooth(j+7219,Radial(s,u-3.86f-r,-3026.9f),s,r,1.47f*r,2.86f+.62f*lip,53*lip,Along(s)*.42f,2.68f,.81f,10);
                }
                if(trough<.35f&&j%4!=1){
                    float t=1.16f+Random01(j,492);
                    Tooth(5432+j,Radial(s,u-.17f,-3025.8f),s,t*.62f,t*1.14f,h+t,38,Out(s)*(-2.54f),2.28f,.32f,6);
                }
            }
            // Erode the terminal bluff beyond the last walking position.
            for(int i=0;i<22;i++){
                float u=-4+i*1.23f;
                float s=Length+1.92f+2.81f*Random01(i,802);
                float d=3+4.14f*Random01(i,373);
                Tooth(8157+i,Radial(s,u,-3026.21f),s,2.1f,3.57f,d,3*i,Out(s)*.53f,2.66f,.86f,8);
            }
            Store("Brash");
        }
    }
    public static void Carve(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var work=new Cornice();
        work.Tunnel();
        work.Flutes(13824,false);
        work.Flutes(16896,true);
        work.Shore();
        AssetDatabase.SaveAssets();
        var mat=Resources.Load<Material>("Reach/Bank");
        Need(!ShaderUtil.ShaderHasError(mat.shader),"Rim shader");
        Check();
    }
}
