// Offline orthographic mesh inspection. This is a CPU-only proof, not a
// replacement player renderer. Projection, skin and colour are done upstream.
#include <algorithm>
#include <cmath>
#include <vector>
struct V {float x,y,z,r,g,b,u,v,top,kind,ink;};
struct Pixel {float r,g,b;};
const float bgR=207,bgG=211,bgB=201;
float sat(float x){return x<0?0:(x>1?1:x);}
float smooth(float a,float b,float x){float q=sat((x-a)/(b-a));return q*q*(3.f-2*q);}
float dist(float x,float y){return sqrtf(x*x+y*y);}
Pixel blend(Pixel p,Pixel q,float s){return {p.r+s*(q.r-p.r),p.g+s*(q.g-p.g),p.b+s*(q.b-p.b)};}
Pixel eye(float x,float y,float t){
    float r=dist(x*(1.f-.055f*y),y), k=smooth(-.65f,.9f,y);
    Pixel p{254,253,249};
    p=blend({154,147,158},p,smooth(.045f,.255f,t));
    Pixel edge=blend({25,31,28},{61,75,52},k);
    Pixel iris=blend({39,57,47},{175,210,117},k);
    iris=blend(iris,{218,243,152},smooth(.52f,.9f,y));
    iris=blend(edge,iris,smooth(.914f,.91f,r));
    auto pool = blend({28,41,34},{73,114,69},smooth(-.2f,.65f,y));
    iris=blend(iris,pool,.89f*smooth(.682f,.68f,dist(x+.012f,(y+.136f)*1.04f)));
    iris=blend(iris,{31,44,34},smooth(.31f,.296f,dist(x+.01f,y+.065f)));
    if(r<1) p=iris;
    if(dist((x+.56f)*.96f,(y+.53f)*1.15f)< .194f)p={254,255,250};
    if(dist(x-.047f,y+.056f)<.076f)p={204,217,213};
    return p;
}
extern "C" __declspec(dllexport) void render(int w,int h,int ss,int n,int* face,V* pts,unsigned char* output, float stroke){
    int W=w*ss,H=h*ss;
    std::vector<float> depth(W*H,-1.e6f),ink(W*H,0.f);
    std::vector<Pixel> pix(W*H,Pixel{bgR,bgG,bgB});
    for(int j=0;j<n;j++){
        const V &a=pts[face[j*3]],&b=pts[face[j*3+1]],&c=pts[face[j*3+2]];
        float x0=a.x*ss,y0=a.y*ss,dx1=(b.x-a.x)*ss,dx2=(c.x-a.x)*ss,dy1=(b.y-a.y)*ss,dy2=(c.y-a.y)*ss;
        float det=dx1*dy2-dy1*dx2;
        if(std::abs(det)<1e-8f)continue;
        int ax=std::max(0,int(std::min({a.x,b.x,c.x})*ss));
        int ay=std::max(0,int(std::min({a.y,b.y,c.y})*ss));
        int bx=std::min(W-1,int(std::max({a.x,b.x,c.x})*ss));
        int by=std::min(H-1,int(std::max({a.y,b.y,c.y})*ss));
        for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){
            float i=x+.5f-x0, k=y+.5f-y0;
            float s=(i*dy2-k*dx2)/det, t=(k*dx1-i*dy1)/det,r=1.f-s-t;
            if(std::min({s,t,r})<-.00005f)continue;
            int u=x+y*W;
            float z=r*a.z+s*b.z+t*c.z;
            if(z<depth[u])continue;
            int kind=(int)a.kind;
            Pixel col{r*a.r+s*b.r+t*c.r,r*a.g+s*b.g+t*c.g,r*a.b+s*b.b+t*c.b};
            if(kind==21) col=eye((r*a.u+s*b.u+t*c.u)*1.682f,(r*a.v+s*b.v+t*c.v)*1.548f,r*a.top+s*b.top+t*c.top);
            if(kind==31){
                float x=r*a.u+s*b.u+t*c.u,y=r*a.v+s*b.v+t*c.v;
                float opacity=.035f+.18f*smooth(.13f,0.f,std::abs(y+x*.54f+.49f));
                col=blend(pix[u],{215,245,255},opacity);
                pix[u]=col;continue;
            }
            depth[u]=z;pix[u]=col;ink[u]=r*a.ink+s*b.ink+t*c.ink;
        }
    }
    if(stroke>0){
        int radius=std::max(1,int(ceilf(stroke*ss)));
        for(int y=radius;y<H-radius;y++)for(int x=radius;x<W-radius;x++){
            int i=x+y*W;
            float opacity=0;
            for (int d:{-1,1,-W,W}){
                int j=i+d*radius;
                if(depth[j]-depth[i]<6.f||ink[j]<=0.f)continue;
                int r=radius;
                while(r>1 && depth[j-d]-depth[i]>6.f){r--;j-=d;}
                opacity=std::max(opacity,sat(ink[j]*ss*stroke-r+.45f));
            }
            pix[i]=blend(pix[i],{58,45,46},opacity*.82f);
        }
    }
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        Pixel col{};
        for(int j=0;j<ss;j++)for(int i=0;i<ss;i++){
            Pixel p=pix[(y*ss+j)*W+x*ss+i];
            col.r+=p.r;col.g+=p.g;col.b+=p.b;
        }
        int k=(y*w+x)*3;
        auto byte=[ss](float p){return (unsigned char)(std::clamp(p/(ss*ss),.0f,255.f)+.499f);};
        output[k]=byte(col.r);output[k+1]=byte(col.g);output[k+2]=byte(col.b);
    }
}