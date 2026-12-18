// A single-threaded offline sweep of the actual MSH1 / BND1 streams.
// Fixed-topology hierarchies are built once and refitted for each pose.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <vector>
#include <string>
#include <stdexcept>
#include <limits>
using namespace std;
struct V{
    float x,y,z;
    float axis(int d)const{return d==0?x:(d==1?y:z);}
    V operator-(V o)const{return {x-o.x,y-o.y,z-o.z};}
    V operator+(V o)const{return {x+o.x,y+o.y,z+o.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    float dot(V o)const{return x*o.x+y*o.y+z*o.z;}
    V cross(V o)const{return {y*o.z-z*o.y,z*o.x-x*o.z,x*o.y-y*o.x};}
};
struct Box{
    V lo={1e6f,1e6f,1e6f},hi={-1e6f,-1e6f,-1e6f};
    void add(V q){
        lo={min(lo.x,q.x),min(lo.y,q.y),min(lo.z,q.z)};
        hi={max(hi.x,q.x),max(hi.y,q.y),max(hi.z,q.z)};
    }
    void merge(const Box& b){add(b.lo);add(b.hi);}
    bool overlaps(const Box& q)const{
        return lo.x<=q.hi.x&&lo.y<=q.hi.y&&lo.z<=q.hi.z&&hi.x>=q.lo.x&&hi.y>=q.lo.y&&hi.z>=q.lo.z;
    }
};
struct Vertex{V position;char rest[28];};
struct Weight{uint8_t j[4],w[4];uint16_t target[4];};
struct Triangle{int a,b,c;};
struct Pose{
    float t,x,y,z,yaw,speed,planted[2],expressions[4];
    float rows[41][12];
};
struct Entry{string region,name,category;};
struct Node{int first,n,left=-1,right=-1;Box box;};
struct PairResult{int count=0,first=-1,other=-1;V sum={};};
static_assert(sizeof(Pose)==(41*12+12)*4&&sizeof(Vertex)==40&&sizeof(Weight)==16);
vector<Vertex> source;
vector<Weight> weights;
vector<V> points,centers;
vector<Triangle> faces;
vector<int> slot;
vector<Entry> pieces;
struct SleeveLoop {
    int first,last;
    float spacing=100;
    void measure(){
        constexpr int spokes=24;
        int size=last-first+1;
        if(size%spokes!=0||size<spokes*16)throw runtime_error("Invalid arm topology");
        // Look for a reversed strip along the inside of a deeply flexed arm.
        // The uppermost and lowest samples end inside the two folded cuffs.
        for(int i=first+spokes*7;i<=last-spokes*7+1;i+=spokes){
            V axis={};
            for(int s=0;s<spokes;s++)axis=axis+points[i+s+spokes]-points[i+s];
            float len=sqrtf(axis.dot(axis));
            if(!(len>1e-5f))throw runtime_error("Collapsed arm ring");
            for(int s=0;s<spokes;s++){
                auto gap=points[i+s+spokes]-points[i+s];
                spacing=min(spacing,gap.dot(axis)/len);
            }
        }
    }
};
vector<SleeveLoop> elbow;
vector<Box> bounds;
struct BVH {
    vector<int> order;
    vector<Node> table;
    void build(){if(order.empty())throw runtime_error("Empty test cluster");extend(0,(int)order.size());}
    int extend(int i,int n){
        int id=(int)table.size();
        table.push_back({i,n});
        if(n>6){
            Box box;
            for(int j=i;j<i+n;j++)box.add(centers[order[j]]);
            V d=box.hi-box.lo;
            int axis=d.x>d.y?(d.x>d.z?0:2):(d.y>d.z?1:2);
            int h=n>>1;
            nth_element(order.begin()+i,order.begin()+i+h,order.begin()+i+n,[axis](int a,int b){return centers[a].axis(axis)<centers[b].axis(axis);});
            int left=extend(i,h),right=extend(i+h,n-h);
            table[id].left=left;table[id].right=right;
        }
        return id;
    }
    void update(){
        for(int n=(int)table.size()-1;n>=0;n--){
            auto& b=table[n];Box q;
            if(b.left<0)for(int k=0;k<b.n;k++)q.merge(bounds[order[b.first+k]]);
            else{q=table[b.left].box;q.merge(table[b.right].box);}
            b.box=q;
        }
    }
};
map<string,BVH> groups;
struct Pair{string a,b;bool anchor=false;};
vector<Pair> conditions;
bool hitEdge(V p,V q,V a,V b,V c){
    V u=b-a,v=c-a,d=q-p,r=p-a;
    V cf=d.cross(v);float det=u.dot(cf);
    if(abs(det)<1e-16f)return false;
    float inv=1/det;
    float x=r.dot(cf)*inv;
    if(x<0||x>1)return false;
    V cut=r.cross(u);
    float y=d.dot(cut)*inv;
    if(y<0||y+x>1)return false;
    float t=v.dot(cut)*inv;
    return t>0&&t<1;
}
bool touching(int i,int j){
    auto X=faces[i],Y=faces[j];
    V a=points[X.a],b=points[X.b],c=points[X.c],u=points[Y.a],v=points[Y.b],w=points[Y.c];
    V n=(b-a).cross(c-a);
    float d1=(u-a).dot(n),d2=(v-a).dot(n),d3=(w-a).dot(n);
    if(d1*d2>0&&d1*d3>0)return false;
    return hitEdge(u,v,a,b,c)||hitEdge(v,w,a,b,c)||hitEdge(w,u,a,b,c)||
           hitEdge(a,b,u,v,w)||hitEdge(b,c,u,v,w)||hitEdge(c,a,u,v,w);
}
void overlap(const BVH& A,const BVH& B,int i,int j,PairResult& hit,bool sparse){
    if(sparse&&hit.count>0)return;
    auto& x=A.table[i];auto& y=B.table[j];
    if(!x.box.overlaps(y.box))return;
    if(x.left>=0&&(x.n>=y.n||y.left<0)){
        overlap(A,B,x.left,j,hit,sparse);overlap(A,B,x.right,j,hit,sparse);
    }else if(y.left>=0){
        overlap(A,B,i,y.left,hit,sparse);overlap(A,B,i,y.right,hit,sparse);
    }else for(int ka=0;ka<x.n;ka++){
        int a=A.order[ka+x.first];
        for(int kb=0;kb<y.n;kb++){
            int b=B.order[kb+y.first];
            if(bounds[a].overlaps(bounds[b])&&touching(a,b)){
                auto t=faces[a];
                hit.count++;hit.sum=hit.sum+(points[t.a]+points[t.b]+points[t.c]);
                if(hit.first<0){hit.first=slot[a];hit.other=slot[b];}
                if(sparse)return;
            }
        }
    }
}
void load(const string& stem){
    string root="Assets/Moss/Riko/";
    ifstream mesh(root+stem+".meshbin",ios::binary),bind(root+stem+"Binding.bytes",ios::binary);
    ifstream sections("Proof/Riko/"+stem+".slices");
    if(!mesh||!bind||!sections)throw runtime_error("Missing exported geometry or section table.");
    int header[4]={};
    mesh.read((char*)header,16);
    int n=header[1],f=header[2];
    if(n<=0||f<=0||header[3]!=40)throw runtime_error("MSH1 header");
    source.resize(n);weights.resize(n);points.resize(n);
    faces.resize(f);centers.resize(f);slot.resize(f);bounds.resize(f);
    mesh.read((char*)source.data(),40LL*n);mesh.read((char*)faces.data(),12LL*f);
    bind.seekg(44);bind.read((char*)weights.data(),16LL*n);
    if(!mesh||!bind)throw runtime_error("Input truncated");
    // Original stream is immutable. Replace test data in memory only, at
    // each matched original vertex. Keep every original triangle and ID.
    ifstream fit("Proof/Riko/Atelier/"+stem+".posefit",ios::binary);
    int records=0;fit.read((char*)&records,4);
    if(records<=0||records>n)throw runtime_error("Missing or invalid vertex-pose map");
    for(int k=0;k<records;k++){
        int id=-1;fit.read((char*)&id,4);
        if(id<0||id>=n)throw runtime_error("Bad vertex index");
        V delta;fit.read((char*)&delta,12);
        source[id].position=source[id].position+delta;
        fit.read((char*)&weights[id],8);
    }
    if(!fit)throw runtime_error("Truncated vertex-pose map");
    string line;int index=0;
    while(getline(sections,line)){
        size_t x=line.find('|'),y=line.find('|',x+1),z=line.find('|',y+1);
        Entry info{line.substr(x+1,y-x-1),line.substr(y+1,z-y-1),line.substr(z+1)};
        int end=stoi(line.substr(0,x));
        string region=info.region;
        size_t dot=region.find('.');
        string type=region.substr(0,dot),s=dot==string::npos?"":region.substr(dot+1);
        int id=int(pieces.size());
        pieces.push_back(info);
        if(info.name=="Elbow skin"){
            int low=int(source.size()),high=-1;
            for(int j=index;j<end;j++){
                auto tri=faces[j];
                low=min(low,min(tri.a,min(tri.b,tri.c)));
                high=max(high,max(tri.a,max(tri.b,tri.c)));
            }
            elbow.push_back({low,high});
        }
        for(;index<end;index++){
            slot[index]=id;
            auto t=faces[index];
            V c=(source[t.a].position+source[t.b].position+source[t.c].position)*(1.f/3);
            centers[index]=c;
            auto add=[&](const string& g){groups[g].order.push_back(index);};
            if(type=="Arm") {if(c.y>.882f)add("shoulder"+s);}
            if(type=="Sleeve")add("sleeve"+s);
            if(type=="Tail"&&c.y<.995f)add("hair"+s);
            if(type=="Tail"&&c.y>1.018f&&info.name=="Sheaf")add("root"+s);
            if(type=="Throat")add("throat");
            if(type=="Short")add("short"+s);
            if(type=="Head"&&info.name.find("Cheek ")==0)add("face");
            if(type=="Palm")add("palm"+s);
            if(type=="Thumb")add("thumb"+s);
            if(type=="Fingers")add("fingers"+s);
            if(type=="Head"&&c.y<1.269f)add("skull");
            if(type=="Palm"||type=="Thumb"||type=="Fingers"||type=="Forearm")add("gauntlet"+s);
            if(type=="Boot"||type=="Shin"||type=="Stocking"||type=="Thigh")add("leg"+s);
            if(type=="Pouch"||type=="Keeper")add(type);
            if(type=="Jacket")add("jacket");
            if(type=="Whistle")add("whistle");
            if(type=="Belt")add("belt");
            if(type=="Torso")add("torso");
        }
    }
    if(index!=f)throw runtime_error("Stale slice table");
    for(auto& part:groups)part.second.build();
    conditions={{"legL","legR"},{"Pouch","belt",true},{"Keeper","belt",true},
        {"throat","face",true},{"throat","torso",true},{"gauntletL","gauntletR"},{"hairL","hairR"}};
    for(auto s:{string("L"),string("R")}){
        for(auto const& k:{"jacket","Pouch","Keeper","whistle","torso","skull"})
            conditions.push_back({"gauntlet"+s,k});
        for(auto const& k:{"Pouch","Keeper","jacket"})
            conditions.push_back({"leg"+s,k});
        conditions.push_back({"gauntlet"+s,"sleeve"+s});
        conditions.push_back({"gauntlet"+s,"leg"+s});
        conditions.push_back({"gauntlet"+s,"short"+s});
        conditions.push_back({"gauntlet"+s,"belt"});
        conditions.push_back({"hair"+s,"short"+s});
        conditions.push_back({"hair"+s,"Pouch"});
        conditions.push_back({"hair"+s,"Keeper"});
        conditions.push_back({"root"+s,"skull",true});
        conditions.push_back({"thumb"+s,"palm"+s,true});
        conditions.push_back({"fingers"+s,"palm"+s,true});
        conditions.push_back({"shoulder"+s,"sleeve"+s});
        conditions.push_back({"sleeve"+s,"whistle"});
        conditions.push_back({"sleeve"+s,"jacket",true});
        conditions.push_back({"hair"+s,"jacket"});
        conditions.push_back({"hair"+s,"leg"+s});
        conditions.push_back({"hair"+s,"gauntlet"+s});
        conditions.push_back({"hair"+s,"sleeve"+s});
    }
}
void pose(const Pose& m){
    for(size_t i=0;i<source.size();i++){
        V v=source[i].position;
        auto& w=weights[i];
        V p={};
        for(int k=0;k<4&&w.w[k];k++){
            auto r=m.rows[w.j[k]];
            V q={r[0]*v.x+r[1]*v.y+r[2]*v.z+r[3],r[4]*v.x+r[5]*v.y+r[6]*v.z+r[7],r[8]*v.x+r[9]*v.y+r[10]*v.z+r[11]};
            p=p+q*(float(w.w[k])/255.f);
        }
        points[i]=p;
    }
    for(int i=0;i<int(faces.size());i++){
        auto t=faces[i];Box b;
        b.add(points[t.a]);b.add(points[t.b]);b.add(points[t.c]);
        bounds[i]=b;
    }
    for(auto& g:groups)g.second.update();
}
float terrain(const string& scene,float x,float z){
    float wave=sinf(7.74f*x-6.9f*z);
    if(scene=="slope")return -.214f*x-.292f*z+.014f*wave;
    if(scene=="bank")return .189f*x+.323f*z+.014f*wave;
    if(scene=="turn")return -.04f*x-.088f*z+.008f*wave;
    return 0;
}
int main(int argc,char** argv)try{
    int stride=argc>=2?max(1,atoi(argv[1])):1;
    string level=argc>=3?argv[2]:"";
    if(level=="Close")level.clear();
    bool scaled=argc>=5&&string(argv[4])=="078";
    float scale=scaled?.78f:1.f;
    string suffix=scaled?"_078":"";
    load("TravelerRiko"+level);
    bool breaks=argc>=4&&string(argv[3])=="exits";
    ofstream out(string("Proof/Riko/Atelier/")+(breaks?"interrupt":"misses")+level+suffix+".tsv");
    out<<"tape\tsec\ta\tb\tcount\tx_mm\ty_mm\tz_mm\tfirst\tother\n";
    const string all="idle greet walk run slope bank turn";
    string subset=argc>=4?argv[3]:all;
    map<string,int> hist;
    int frames=0; float minContact=1,maxContact=-1;
    for(string key:{"idle","greet","walk","run","slope","bank","turn","exits"}){
        if(subset.find(key)==string::npos)continue;
        ifstream tape("Proof/Riko/Atelier/"+key+suffix+".pose",ios::binary);
        if(!tape)throw runtime_error("Missing palette "+key);
        int index=0;Pose p;
        float below=1,above=-1;
        while(tape.read((char*)&p,sizeof p)){
            if(index++%stride)continue;
            frames++;pose(p);
            for(auto& arm:elbow)arm.measure();
            for(auto& pair:conditions){
                PairResult h;
                overlap(groups.at(pair.a),groups.at(pair.b),0,0,h,pair.anchor);
                if((h.count==0)==pair.anchor){
                    V at=h.count?h.sum*(1000.f/(3*h.count)):V{};
                    out<<key<<'\t'<<p.t<<'\t'<<pair.a<<'\t'<<pair.b<<'\t'<<h.count<<'\t'<<at.x<<'\t'<<1350-at.y<<'\t'<<-at.z<<'\t'
                        <<(h.count?pieces[h.first].name:"Detached")<<'\t'<<(h.count?pieces[h.other].name:"Detached")<<'\n';
                    hist[pair.a+"/"+pair.b]++;
                }
            }
            float floor[2]={1,1};
            float ca=cosf(p.yaw*.01745329252f),sa=sinf(p.yaw*.01745329252f);
            for(int j=0;j<int(source.size());j++){
                V original=source[j].position;
                if(original.y>.042f)continue;
                int side=int(original.x>0);
                if(p.planted[side]<.5f)continue;
                V v=points[j]*scale;
                float miss=p.y+v.y-terrain(key,p.x+ca*v.x+sa*v.z,p.z+ca*v.z-sa*v.x);
                floor[side]=min(floor[side],miss);
            }
            for(float v:floor)if(v<.8f){below=min(below,v);above=max(above,v);}
        }
        if(index==0)throw runtime_error("Empty pose sequence "+key);
        minContact=min(below,minContact);maxContact=max(above,maxContact);
        cout<<key<<" underside "<<roundf(below*1e6f)*.001f<<".."<<roundf(above*1e6f)*.001f<<" mm"<<endl;
    }
    cout<<"scanned "<<frames<<" frames on "<<(level.empty()?"Close":level)<<" scale "<<scale<<" with "<<conditions.size()<<" pairs"<<endl;
    for(auto& row:hist)cout<<row.first<<" "<<row.second<<endl;
    if(elbow.size()!=2)throw runtime_error("Missing elbow");
    for(auto& arm:elbow) {
        cout<<"inside elbow minimum gap "<<arm.spacing*1000.f<<" mm"<<endl;
        if(!(arm.spacing>0))return 2;
    }
    return hist.empty()&&frames>0&&minContact>-.0005f&&maxContact<.002f?0:2;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}