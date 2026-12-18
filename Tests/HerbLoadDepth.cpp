// Offline diagnostic. Rasterise static Vale at one sample per pixel, then
// estimate which seed spheres lie entirely behind a screen-space tile grid.
// Skipping near-crossing faces and mirror-edge triangles is conservative.
// Pixel centers do not reproduce 4x MSAA, so this must never drive culling.
#include <algorithm>
#include <cmath>
#include <vector>

struct Point { double x,y,z; };
struct Face { int i[3]; };
struct Seed { double x,y,z,r; };
static inline double edge(Point a, Point b,double x,double y) {
    return (b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x);
}
extern "C" __declspec(dllexport)
int estimate(const Point* points,int nv,const Face* faces,int nf,const Seed* tests,int nt,
             int w,int h,double focal,int tile,unsigned char* blocked){
    try{
        std::vector<Point> clip(nv);
        for(int i=0;i<nv;i++){
            Point p=points[i];
            if(p.z>.04)clip[i]={w*.5+p.x*focal/p.z,h*.5+p.y*focal/p.z,1./p.z};
        }
        std::vector<float> surface(w*h,0);
        for(int i=0;i<nf;i++){
            auto id=faces[i].i;
            auto a=clip[id[0]],b=clip[id[1]],c=clip[id[2]];
            if(a.z==0||b.z==0||c.z==0)continue;
            int xl=std::max(0,(int)std::floor(std::min({a.x,b.x,c.x})));
            int xh=std::min(w-1,(int)std::floor(std::max({a.x,b.x,c.x})));
            int yl=std::max(0,(int)std::floor(std::min({a.y,b.y,c.y})));
            int yh=std::min(h-1,(int)std::floor(std::max({a.y,b.y,c.y})));
            if(xl>xh||yl>yh)continue;
            double area=edge(a,b,c.x,c.y);
            if(std::abs(area)<1e-9)continue;
            double scale=1./area;
            for(int y=yl;y<=yh;y++)for(int x=xl;x<=xh;x++){
                double u=edge(b,c,x+.5,y+.5)*scale;
                double v=edge(c,a,x+.5,y+.5)*scale;
                double z=1.-u-v;
                if(u<0||v<0||z<0)continue;
                float t=float(u*a.z+v*b.z+z*c.z);
                surface[y*w+x]=std::max(surface[y*w+x],t);
            }
        }
        int nx=(w+tile-1)/tile,ny=(h+tile-1)/tile;
        std::vector<float> top(nx*ny,1e6f);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int k=(y/tile)*nx+x/tile;
            top[k]=std::min(top[k],surface[y*w+x]);
        }
        for(int i=0;i<nt;i++){
            Seed t=tests[i];
            double n=t.z-t.r,f=t.z+t.r;
            blocked[i]=0;
            if(n<.16)continue;
            auto low=[&](double v,double mid){return std::max(0,(int)std::floor(mid+(v-t.r)*focal/(v<t.r?n:f)-1)/tile);};
            auto high=[&](double v,double mid,int cap){return std::min(cap-1,(int)std::ceil(mid+(v+t.r)*focal/(v>-t.r?n:f)+1)/tile);};
            int ax=low(t.x,w*.5),bx=high(t.x,w*.5,nx),ay=low(t.y,h*.5),by=high(t.y,h*.5,ny);
            if(ax>bx||ay>by)continue;
            double limit=1./(n-.08);
            bool covered=true;
            for(int y=ay;covered&&y<=by;y++)for(int x=ax;x<=bx;x++){
                if(top[y*nx+x]<=limit){covered=false;break;}
            }
            blocked[i]=covered?1:0;
        }
        return 1;
    }catch(...){return 0;}
}
