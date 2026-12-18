using UnityEngine;
using static UnityEngine.Mathf;

// X wraps from 0 to 2π. Y is project altitude in metres. Store radius,
// a minimum allowed radius for sculptural details and tangent-space slopes.
// Build-time only. The route samples are the very same ones used in play.
public static class FaultRelief {
    const int X=FaultWall.MapX,Y=FaultWall.MapY;
    const float Tau=2*PI;
    static float Ease(float a,float b,float y)=>Descent.Fade(a,b,y);
    static float Noise(float u,float v,int bands,int hue){
        float s=u*bands;
        int x=FloorToInt(s),y=FloorToInt(v);
        float a=Descent.Ease(s-x),b=Descent.Ease(v-y);
        x=(x+bands*5)%bands;
        int xx=(x+1)%bands;
        float p=Descent.Random01(x+hue,y),q=Descent.Random01(x+hue,y+1);
        float r=Descent.Random01(xx+hue,y),w=Descent.Random01(xx+hue,y+1);
        return 2*((1-b)*(p+(r-p)*a)+b*(q+(w-q)*a))-1;
    }
    public static float FloorAt(int y)=>FaultWall.Bottom+y*(.5f*FaultWall.Height/FaultWall.Steps);
    static float Trace(float u,float y){
        // Erosion follows one set of joints at every scale. Horizontal
        // faulting near the sky gives way to slanted ribs and vertical ice.
        float neck=Ease(1918,2077,y),shaft=Ease(2103,2494,y);
        float wet=Ease(-310,570,y)*(1-neck);
        float slate=Ease(-1940,-870,y)*Ease(505,-50,y);
        float frost=Ease(-1150,-2050,y),tide=Ease(-2812,-3022,y);
        float ledge=.77f*Noise(u,.0043f*y,6,373)+.39f*Noise(u,.0102f*y,11,174);
        float wrinkle=Noise(u,.031f*y,28,914);
        float v=y+17*ledge+6.56f*wrinkle;
        float longFault=Noise(u,.0026f*v,9,251);
        float grain=Noise(u,.0223f*v,74,663);
        float cross=u+.0048f*longFault+.00145f*wrinkle;
        float wind=Noise(cross,.0095f*v,19,221);
        float rib=Noise(cross+.0068f*wind,.00262f*v,53,332);
        float knife=Ease(.52f,-.21f,rib);
        float score=Ease(.46f,.84f,Noise(cross,.0058f*v,28,477));
        float skew=u+.000369f*v+.006f*wind;
        float robe=Noise(skew,.0025f*v,37,639);
        float twist=Noise(skew,.0056f*v,24,494);
        float plane=Noise(cross,.0415f*v,13,734);
        float side=Noise(u,.0202f*v,58,571);
        float cut=Sin(.0673f*v+Tau*3*u)+.287f*Sin(.233f*v+Tau*7*u);
        float shelf=Ease(-.37f,.34f,cut);
        float ribbing=Ease(.41f,-.19f,robe)*twist;
        float r=263+17*longFault+9*ledge+7.5f*wind+5.1f*plane+4.7f*grain+2.46f*side;
        r+=wet*(15*(shelf-.39f)+7.7f*plane-8*score+9*wrinkle+6*twist);
        r+=slate*(21*twist+11*ribbing+4*side-12*knife-10*score);
        r+=frost*(17*rib-7*knife+5*side-9*score+7*wind);
        r+=tide*(15+9*ledge+9*Ease(.22f,.83f,wind));
        // Shelf at the fourth-layer entrance. The natural throat is smaller
        // above the route, leaving a distinct curved rim visible from below.
        float bands=2.72f*Sin(.212f*v)+3.69f*Ease(-.436f,.162f,Sin(.273f*v));
        float ochre=235+10*longFault+4*wind+7*ledge+5*plane+3*grain;
        ochre-=82*shaft+20*Ease(2088,2141,y);
        ochre+=bands+9*Noise(u,.0201f*v,4,245);
        r=Lerp(r,ochre,neck);
        float talus=Ease(2035,2086,y)*Ease(2180,2110,y);
        r-=.5f*talus*(4+11*wrinkle);
        float az=Min(Abs(u-.00191f),Abs(u-.00191f-1))*1454;
        float well=az*az/179+Pow((y-2086f)*.1f,2);
        r+=37.7f*(1-Ease(.193f,1.99f,well));
        return Clamp(r,98,332);
    }
    static void Limit(float[] radius) {
        for(int j=0;j<Y;j++){
            float y=FloorAt(j);
            float lo=202+5*Ease(-210,172,y)+7*Ease(-1980,-3105,y)-17*Ease(1941,2090,y);
            lo=Lerp(lo,86,Ease(2093,2450,y));
            for(int i=0;i<X;i++)radius[j*X+i]=lo;
        }
        for(int k=0;k<=Descent.Length*2;k++){
            float s=k*.5f;
            Descent.Strip strip=Descent.Cross(s);
            float wide=Max(Descent.Near(s,Descent.Field,85,137),Descent.Near(s,Descent.Hut,69,123));
            float acid=Descent.Near(s,Descent.Acid,38,66);
            float jet=Descent.Near(s,Descent.Jets,33,72);
            float tuff=Max(Descent.Near(s,Descent.Waves,40,77),Descent.Near(s,Descent.Ore,36,77));
            float gap=8+14*wide+18*Max(acid,jet)+6*tuff;
            float keep=strip.r+strip.h+gap;
            float mid=((s%1024)/1024)*X;
            int x=RoundToInt(mid),y=RoundToInt((strip.y-FaultWall.Bottom)*.25f);
            for(int a=-8;a<=8;a++) {
                int u=(x+a+X)%X;
                float roll=Ease(3,8,Abs(mid-x-a));
                for(int b=-11;b<=15;b++){
                    int v=y+b;
                    if(v<0||v>=Y)continue;
                    float above=FloorAt(v)-strip.y;
                    float fall=Ease(13+8*wide,44,Abs(above));
                    if(above>0)fall=Ease(18+6*wide+16*Max(acid,jet),60,above);
                    float raw=keep-68*Max(roll,fall);
                    int idx=v*X+u;
                    if(raw>radius[idx])radius[idx]=raw;
                }
            }
        }
    }
    public static Color[] Map(){
        var grid=new Color[X*Y];
        var edge=new float[X*Y];Limit(edge);
        for(int j=0;j<Y;j++){
            float y=FloorAt(j);
            for(int i=0;i<X;i++){
                int k=j*X+i;
                float ground=edge[k],free=Trace(i/(float)X,y);
                float t=free-ground-9;
                float r=ground+9+.5f*(t+Sqrt(81+t*t));
                grid[k]=new Color(r,ground,0,0);
            }
        }
        for(int j=0;j<Y;j++){
            for(int i=0;i<X;i++){
                int k=i+j*X;
                float r=grid[k].r;
                float east=grid[(i+1)%X+j*X].r-grid[(i-1+X)%X+j*X].r;
                float up=grid[i+Min(Y-1,j+1)*X].r-grid[i+Max(0,j-1)*X].r;
                grid[k].b=east*X/(2*Tau*r);
                grid[k].a=up*.125f;
            }
        }
        return grid;
    }
}
