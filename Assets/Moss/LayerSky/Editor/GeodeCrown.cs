using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

internal sealed partial class Geode {
    // Edge bevels occupy a very short section before the steep terminating
    // rhombohedra. Narrow side facets, warm fracture faces, watery cores.
    void Prism(Vector3 at,Vector3 axis,float size,float hue,float light,bool damage,int facets){
        Vector3 n=Unit(axis);
        Vector3 x=Unit(Vector3.Cross(n,Abs(n.y)>.87f?Vector3.right:up));
        Vector3 y=Unit(Vector3.Cross(n,x));
        float seed=R();
        float slope=.22f*Signed();
        int begin=points.Count;
        int steps=fine?2:3;
        for(int i=0;i<=steps;i++){
            int st=points.Count;
            bool tip=i==steps;
            float t=tip?1:i==0?0:damage?.903f:.717f;
            if(steps==3&&i==2)t=damage?.967f:.779f;
            float radius=tip?(damage?.617f:.127f):i==0?.833f:i==2?.898f:1;
            for(int j=0;j<facets;j++){
                float a=(seed+j/(float)facets)*PI*2;
                Vector3 dir=x*Cos(a)+y*Sin(a);
                float wobble=.118f*Sin(3*a+seed*8.3f);
                float v=t;
                if(tip&&damage)v+=.029f*Signed();
                if(i!=0&&!tip)v+=.031f*Cos(2*a+seed);
                var q=at+axis*v+dir*(size*radius*(1+wobble))+size*t*t*(x*slope+y*.13f);
                Vector3 orient=Unit(dir+n*(tip?1.57f:0));
                V(q,orient,new Vector4(damage?4:3,j/(float)facets,t,.23f+.77f*Fade(.0f,.667f,t)),
                      new Vector4(light,hue,seed,t));
                if(i>0){
                    int a0=st+j,b=st+(j+1)%facets;
                    Quad(a0-facets,b-facets,b,a0);
                }
            }
        }
        int end=points.Count-facets;
        for(int i=2;i<facets;i++){
            Tri(begin,begin+i,begin+i-1);Tri(end,end+i-1,end+i);
        }
    }
    void Prisms(){
        for(int side=-1;side<=1;side+=2){
            float centre=.5f*(lo+hi);
            // Sterile at the lips, pronounced bloom in the inner sanctuary.
            float density=Clamp01(.22f+.67f*Near(centre,0,22,128)+.12f*Sin(centre*.187f+side));
            int patches=1+RoundToInt((fine?8:4)*density);
            for(int i=0;i<patches;i++){
                float t=lo+(i+Rand(.09f,.95f))*Hollow.Chunk/patches;
                bool above=i==0||R()<.216f;
                float z=above?Rand(9.16f,13.83f):Rand(3.13f,7.87f);
                float j=side>0?32-z:z;
                Vector3 rad=Out(Cave+t)*(-side),along=Along(Cave+t);
                Vector3 anchor=Seat(t,j);
                floor=anchor;
                float scale=(fine?Rand(.391f,1.71f):Rand(2.31f,6.86f))*(.72f+.36f*density);
                float hue=R();
                float lit=Max(Opening(t),Glow(t)*.78f);
                float h=anchor.y-DepthAt(t);
                float shear=Signed();
                int count=(fine?9:5);
                float speed=R();
                for(int m=0;m<count;m++){
                    float b=2.393f*m+speed*6.2f;
                    float reach=scale*(m==0?1:Rand(.317f,.873f));
                    float size=reach*Rand(.076f,.157f);
                    float w=Cos(b),v=Sin(b);
                    Vector3 dir=above?
                        Unit(rad*(.38f+v*.511f)+along*(.59f*w+shear*.276f)-up):
                        Unit(rad*(.688f+.227f*v)+along*(.29f*w+.144f*shear)+up*(.89f+.463f*v));
                    if(above)reach=Min(reach,Max(.27f,h-6.36f));
                    var basePoint=anchor-dir*(Min(.72f,.318f*reach)+.057f);
                    var axis=dir*(reach+Min(.72f,.318f*reach));
                    float shade=m==0?hue:m%4==1?.78f:R();
                    if(m>0&&m%4!=1)shade=Lerp(.5f*(shade+hue),hue,.52f);
                    Prism(basePoint,axis,size,shade,lit,R()<.21f,fine?5:6);
                }
                if(!fine){
                    // A bed of fossil shale carries the large crystals into
                    // the wall. Let adjacent splinters separate in silhouette.
                    var wing=above?-up:rad;
                    var skew=Unit(wing+along*(.34f*shear)+(above?rad:up)*.22f);
                    var skirt=Unit(Vector3.Cross(skew,along));
                    float bed=.46f+.54f*Fade(3.1f,5.97f,h);
                    float width=Min(1.872f,.366f*scale)*bed;
                    float length=Min(.281f*scale,above?Max(.43f,h-6.51f):1.87f)*bed;
                    Vector3 Centre(int k)=>anchor+skew*(length*(.46f*k-.631f))+along*(width*shear*.19f);
                    Rib(4,7,Centre,k=>new Vector2(width,width*.798f)*(1.09f-.12f*(k-1)*(k-1)),along,
                        9,speed,lit,.258f,hue);
                    for(int k=-1;k<2;k+=2){
                        var stem=anchor+skew*(.117f*length)+along*(k*.39f*width);
                        var lean=Unit(skew+along*(.936f*k)+skirt*shear*.386f);
                        float reach=width*(k>0?1.77f:1.36f);
                        Rib(3,4,m=>stem+lean*(reach*(m/3f-.126f)),
                            m=>new Vector2(.287f,.461f)*width*(1-.291f*m),skirt,9,speed,lit,.111f,hue);
                    }
                }
            }
        }
    }
    // A branching mineral trace follows actual rendered edges and diagonals.
    // Each fragment lives on a separately surveyed patch of slate.
    void Stitches(){
        for(int side=-1;side<=1;side+=2){
            for(int k=0;k<6;k++){
                int t=lo+1+k*2,beg=side<0?3:20;
                float j=beg+Rand(1,7),yaw=Signed(),seed=R();
                float hue=Abs(yaw);
                float width=Rand(.041f,.123f);
                var vein=new List<Vector3>(30){Seat(t,j)};
                var gauges=new List<Vector2>(30){Vector2.one*(.38f*width)};
                float[] cuts=new float[8];
                for(int l=0;l<8;l++){
                    Vector3 a=Seat(t,j);
                    float j2=Clamp(j+yaw+.49f*Signed(),beg,beg+8);
                    // Follow the exact crossings of the shell's local quad
                    // edges and diagonals, retaining one continuous vein.
                    int n=0;
                    for(int pass=0;pass<2;pass++){
                        float dy=j2-j-pass;
                        if(Abs(dy)<.0001f)continue;
                        for(int edge=FloorToInt(Min(j,j+dy))+1;edge<Max(j,j+dy);edge++){
                            float x=(edge-j)/dy;
                            if(x>.034f&&x<.966f)cuts[n++]=x;
                        }
                    }
                    Array.Sort(cuts,0,n);cuts[n++]=1;
                    float prev=0;
                    for(int m=0;m<n;m++){
                        float v=cuts[m];
                        if(v-prev<.031f)continue;
                        vein.Add(Seat(t+v,Lerp(j,j2,v)));
                        gauges.Add(Vector2.one*(width*(.39f+.56f*Sin((l+v)*.3927f))));
                        prev=v;
                    }
                    if(R()<.38f){
                        floor=a;
                        Vector3 inward=Out(Cave+t)*(-side);
                        Vector3 d=Unit(inward+Vector3.up*Signed()+Along(Cave+t)*Signed())*Rand(.13f,.621f);
                        Prism(a-d*.3f,d,width*1.37f,hue,.37f,false,4);
                    }
                    yaw=Clamp(.83f*yaw+.39f*Signed(),-1.11f,1.11f);j=j2;t++;
                }
                Rib(vein.Count-1,3,m=>vein[m],m=>gauges[m],up,2,seed,Glow(t-4),.113f,hue);
            }
        }
    }
    void Tassels(){
        int n=(Abs(lo)>95?5:2);
        for(int k=0;k<n;k++){
            float t=lo+Rand(.33f,Hollow.Chunk-.166f);
            int side=(k%2==0?-1:1);
            float w=Rand(8.04f,14.14f),j=side<0?w:32-w;
            Vector3 root=Seat(t,j);
            floor=root;
            Vector3 inward=Out(t+Cave)*(-side),along=Along(t+Cave);
            float height=root.y-DepthAt(t);
            float length=Min(Rand(2.18f,8.86f),Max(.52f,height-5.91f));
            float hue=R(),rise=R();
            int nside=Abs(t)>96?6:3;
            for(int i=0;i<nside;i++){
                float q=Rand(0,PI*2),sway=Signed();
                float span=length*(i==0?1:Rand(.41f,.98f));
                float r=i==0?.169f:Rand(.034f,.095f);
                Vector3 P(int m){
                    float f=m/8f;
                    float u=.141f*Sin(m*1.337f+q)+.27f*sway;
                    return root+up*(.24f-f*span)+(inward*(.46f*Sin(q)+u)+along*(.53f*Cos(q)+.17f*Cos(3.1f*f+rise)))*f;
                }
                Rib(8,4,P,m=>new Vector2(r,r)*(1-.119f*m),inward,5,hue,Opening(t),.14f);
                if(i%3!=0)continue;
                for(int z=1;z<=6;z++){
                    Vector3 p=P(z);
                    float angle=2.38f*z+q;
                    Vector3 d=Unit(along*Sin(angle)+inward*Cos(angle)-up*.87f)*Rand(.214f,.453f);
                    Rib(3,4,m=>p+d*(m/3f)+up*(.027f*Sin(.98f*m)),
                        m=>new Vector2(.091f,.033f)*(m==0||m==3?.1f:1),along,6,R(),Opening(t),.14f);
                }
            }
        }
    }
}
