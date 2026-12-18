// Build-only. Contract manifold edges to *existing* endpoints using an
// accumulated sum of squared distances to incident planes. An endpoint keeps
// all 40 original bytes, including its authored normal, paint and occlusion.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <queue>
#include <unordered_map>
#include <vector>

namespace {
struct Raw {
    float pos[3], normal[3];
    unsigned char color[4];
    uint16_t attributes[6];
};
static_assert(sizeof(Raw)==40);
struct Vec {
    double x,y,z;
    Vec() : x(0),y(0),z(0) {}
    Vec(double a,double b,double c) : x(a),y(b),z(c) {}
    explicit Vec(const float* p): x(p[0]),y(p[1]),z(p[2]) {}
    Vec operator-(Vec b) const {return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(double s) const {return {x*s,y*s,z*s};}
    double dot(Vec b) const {return x*b.x+y*b.y+z*b.z;}
    Vec cross(Vec b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double norm() const {return dot(*this);}
};
struct Planes {
    double a[10]={}; int count=0;
    void add(Vec n,Vec v){
        const double row[4]={n.x,n.y,n.z,-n.dot(v)};
        int k=0;
        for(int i=0;i<4;i++)for(int j=0;j<=i;j++)
            a[k++]+=row[i]*row[j]*(j==i?1.:2.);
        count++;
    }
    void merge(const Planes& q){
        for(int i=0;i<10;i++)a[i]+=q.a[i];
        count+=q.count;
    }
    double at(Vec v) const {
        return a[0]*v.x*v.x+(a[1]*v.x+a[2]*v.y)*v.y+
            (a[3]*v.x+a[4]*v.y+a[5]*v.z)*v.z+a[6]*v.x+a[7]*v.y+a[8]*v.z+a[9];
    }
};
struct Vertex {
    Vec p,n;
    Planes q;
    std::vector<int> faces;
    int rev=0;
    bool locked=false, removed=false;
};
struct Face {
    int p[3];
    Vec unit,original;
    double area=0;
    bool removed=false;
    bool has(int id) const {return p[0]==id||p[1]==id||p[2]==id;}
};
struct Offer {
    int from,to,g1,g2;
    double score;
    bool operator<(const Offer& b) const {
        if(score!=b.score)return score>b.score;
        if(from!=b.from)return from>b.from;
        return to>b.to;
    }
};
using List=std::vector<int>;
using Key=uint64_t;
Key pairKey(int a,int b){return (Key(std::min(a,b))<<32)|Key(std::max(a,b));}

class Builder {
    const Raw* raw;
    const double budget;
    std::vector<Vertex> v;
    std::vector<Face> f;
    std::priority_queue<Offer> heap;
    std::unordered_map<Key,int> uses;
    List uRing,vRing;
    int remain;

    void ring(int id,List& into){
        into.clear();
        for(int face:v[id].faces){
            const Face& t=f[face];
            if(t.removed)continue;
            for(int x:t.p)if(x!=id && std::find(into.begin(),into.end(),x)==into.end())into.push_back(x);
        }
    }
    void offer(int a,int b){
        Vertex& x=v[a]; Vertex& y=v[b];
        if(x.locked||x.removed||y.removed||raw[a].attributes[2]!=raw[b].attributes[2])return;
        double shift=(x.p-y.p).norm();
        double normal=(x.n-y.n).norm();
        double chroma=0;
        for(int j=0;j<3;j++){
            double d=(int(raw[a].color[j])-int(raw[b].color[j]))/255.;
            chroma+=d*d;
        }
        double plane=std::max(0.,(x.q.at(y.p)+y.q.at(y.p))/double(x.q.count+y.q.count));
        double score=plane+.0016*shift+.0018*normal+.0012*chroma;
        if(score<=budget)heap.push({a,b,x.rev,y.rev,score});
    }
    bool admissible(int a,int b){
        // For a manifold interior edge, the links must meet in exactly the
        // two opposite vertices. Do not remove a valence-three closed shell.
        ring(a,uRing);ring(b,vRing);
        if(uRing.size()<4||vRing.size()<4)return false;
        int shared=0;
        for(int k:uRing)if(std::find(vRing.begin(),vRing.end(),k)!=vRing.end())shared++;
        if(shared!=2)return false;
        int incident=0;
        for(int face:v[a].faces){
            const Face& old=f[face];
            if(old.removed)continue;
            if(old.has(b)){incident++;continue;}
            Vec p[3];
            for(int j=0;j<3;j++)p[j]=v[old.p[j]==a?b:old.p[j]].p;
            Vec edge=p[1]-p[0],side=p[2]-p[0],n=edge.cross(side);
            double area=std::sqrt(n.norm());
            if(area<1e-13||area<old.area*.055||n.dot(old.unit)<area*.80||
               n.dot(old.original)<area*.68)return false;
            if(area<.006*(edge.norm()+side.norm()+(edge-side).norm()))return false;
        }
        return incident==2;
    }
    void merge(int a,int b){
        Vertex& x=v[a]; Vertex& y=v[b];
        for(int face:x.faces){
            Face& t=f[face];
            if(t.removed)continue;
            if(t.has(b)){t.removed=true;remain--;continue;}
            for(int& k:t.p)if(k==a)k=b;
            Vec n=(v[t.p[1]].p-v[t.p[0]].p).cross(v[t.p[2]].p-v[t.p[0]].p);
            t.area=std::sqrt(n.norm());t.unit=n*(1./t.area);
            y.faces.push_back(face);
        }
        y.q.merge(x.q);
        x.removed=true; x.rev++; y.rev++;
        ring(b,vRing);
        for(int c:vRing){offer(b,c);offer(c,b);}
    }
public:
    Builder(const Raw* src,int nv,const int* indices,int nt,double limit,const unsigned char* pinned):
        raw(src),budget(limit*limit),v(nv),f(nt),remain(nt) {
        uses.reserve(2*nt);
        for(int i=0;i<nv;i++){
            v[i].p=Vec(src[i].pos);v[i].n=Vec(src[i].normal);
            v[i].locked=pinned[i]!=0;
        }
        for(int i=0;i<nt;i++){
            Face& t=f[i];
            for(int j=0;j<3;j++){t.p[j]=indices[3*i+j];v[t.p[j]].faces.push_back(i);}
            Vec n=(v[t.p[1]].p-v[t.p[0]].p).cross(v[t.p[2]].p-v[t.p[0]].p);
            t.area=std::sqrt(n.norm());
            t.original=t.unit=t.area>1e-13?n*(1./t.area):Vec();
            for(int j=0;j<3;j++){
                int a=t.p[j],b=t.p[(j+1)%3];
                ++uses[pairKey(a,b)];
                if(t.area<=1e-13)v[a].locked=true;
                else v[a].q.add(t.unit,v[t.p[0]].p);
            }
        }
        for(const auto& entry:uses){
            if(entry.second!=2){
                v[int(entry.first>>32)].locked=true;
                v[int(uint32_t(entry.first))].locked=true;
            }
        }
    }
    int bake(int* dst,double ratio){
        for(const auto& entry:uses){
            int a=int(entry.first>>32),b=int(uint32_t(entry.first));
            offer(a,b);offer(b,a);
        }
        int target=int(ratio*f.size());
        while(remain>target&&!heap.empty()){
            Offer e=heap.top();heap.pop();
            if(v[e.from].rev!=e.g1||v[e.to].rev!=e.g2)continue;
            if(admissible(e.from,e.to))merge(e.from,e.to);
        }
        int written=0;
        for(const auto& face:f)if(!face.removed)
            for(int k:face.p)dst[written++]=k;
        return written/3;
    }
};
}
extern "C" __declspec(dllexport) int reduce_tile(const Raw* vertices,int nv,const int* triangles,int nt,
                                                double limit,double ratio,const unsigned char* pins,int* result){
    try {return Builder(vertices,nv,triangles,nt,limit,pins).bake(result,ratio);}
    catch(...){return -1;}
}
