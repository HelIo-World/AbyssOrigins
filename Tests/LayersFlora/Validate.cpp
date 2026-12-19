// Diagnostic renderer. D3D11 resources only; no HWND or swap chain is created.
// The compiled compute program, exported vertex streams, draw buffers and
// plant shading are the game inputs. URP lighting is replaced by Harness.hlsl.
#define NOMINMAX
#include <windows.h>
#include <d3d11.h>
#include <wrl/client.h>
#include <wincodec.h>
#include <DirectXMath.h>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <algorithm>
using namespace DirectX;
using namespace std;
using Microsoft::WRL::ComPtr;
using V=XMFLOAT4;
using B=ComPtr<ID3D11Buffer>;
using View=ComPtr<ID3D11ShaderResourceView>;
using Target=ComPtr<ID3D11UnorderedAccessView>;
using VS=ComPtr<ID3D11VertexShader>;
using PS=ComPtr<ID3D11PixelShader>;
using CS=ComPtr<ID3D11ComputeShader>;
constexpr unsigned width=1088,height=640;
constexpr float pi=3.141592654f;
constexpr int grass=0,ivory=1;
void require(bool ok,const string& message){
    if(!ok)throw runtime_error(message);
}
void check(HRESULT result){
    if(FAILED(result))throw runtime_error("HRESULT "+to_string(result));
}
template<typename T> unsigned bytes(const vector<T>& list){return unsigned(sizeof(T)*list.size());}
vector<uint8_t> blob(string path){
    ifstream f(path,ios::binary|ios::ate);
    require(bool(f),path);
    vector<uint8_t> data(static_cast<size_t>(f.tellg()));
    f.seekg(0);
    f.read(reinterpret_cast<char*>(data.data()),data.size());
    require(bool(f),path);
    return data;
}
void savePNG(wstring path,vector<uint8_t>& pixels){
    ComPtr<IWICImagingFactory> w;
    check(CoCreateInstance(CLSID_WICImagingFactory,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(&w)));
    ComPtr<IWICStream> stream;
    check(w->CreateStream(&stream));
    check(stream->InitializeFromFilename(path.c_str(),GENERIC_WRITE));
    ComPtr<IWICBitmapEncoder> png;
    check(w->CreateEncoder(GUID_ContainerFormatPng,nullptr,&png));
    check(png->Initialize(stream.Get(),WICBitmapEncoderNoCache));
    ComPtr<IWICBitmapFrameEncode> frame;
    check(png->CreateNewFrame(&frame,nullptr));
    check(frame->Initialize(nullptr));
    check(frame->SetSize(width,height));
    WICPixelFormatGUID format=GUID_WICPixelFormat24bppBGR;
    check(frame->SetPixelFormat(&format));
    check(frame->WritePixels(height,width*3,bytes(pixels),pixels.data()));
    check(frame->Commit());check(png->Commit());
}
struct Vertex {
    XMFLOAT3 p,n;
    uint32_t rgb,uv,attr,contact;
};
static_assert(sizeof(Vertex)==40);
struct Shape {B p,indices;UINT count=0;};
struct Batch {B buf;View view;Target writable;};
struct Plan {unsigned count;float close,mid,end;const char* name;};
const Plan plans[]={
    {4,2.67f,7.23f,21.6f,"Windgrass"},{4,2.09f,6.73f,75.4f,"Ivory"},
    {2,3.14f,6.73f,15.8f,"Groundleaf"},{1,5.2f,9.5f,22.5f,"Plume"},
    {1,3.2f,7.61f,14.f,"Husk"},{1,3.6f,7.77f,19.2f,"Ouba"},
    {1,5.65f,13.f,27.7f,"Fern"},{1,5.01f,11.f,26.f,"Glow"},
    {1,4.4f,8.5f,21.5f,"Calm"},{2,2.55f,4.9f,10.9f,"Sorrel"},
    {1,3.7f,7.4f,17.5f,"GoldenAwn"}};
struct Seeds {
    V planes[6],eye,feet,stops;
    int start,family;float hour;int changes;
};
struct Sprout {V root,pose;};
struct Frame {
    XMFLOAT4X4 projection;
    V eye,sun,fog,tint,foot,right,left,rightFoot;
    float family,time,wind,site;
};
constexpr uint32_t grid=16;
float floorY(float x,float z){
    return .28f*sinf(.308f*x)+.59f*sinf(.182f*z-.07f*x)-.034f*z;
}
float land(float x,float z,bool full){
    return full?0:floorY(x,z);
}
unsigned disk(float radius,float density){
    float r=radius+1.52f/sqrtf(density);
    return unsigned(ceilf(pi*r*r*density));
}
unsigned capacity(int id,int lod){
    Plan band=plans[id];
    if(lod==2&&id==ivory)return disk(13,64)+disk(23,16)+disk(42,4)+disk(band.end,1);
    if(lod==2&&id==grass)return disk(12,64)+disk(band.end,16);
    return disk(lod==2?band.end:1.12f*(lod==0?band.close:band.mid),4.f*band.count*band.count);
}
class Lens {
    ComPtr<ID3D11Device> device;
    ComPtr<ID3D11DeviceContext> gpu;
    ComPtr<ID3D11Texture2D> colour,copy,cpu,depth;
    ComPtr<ID3D11DepthStencilView> zview;
    ComPtr<ID3D11RenderTargetView> rtv;
    ComPtr<ID3D11InputLayout> input;
    ComPtr<ID3D11RasterizerState> raster;
    VS vertex,flat;
    PS paint,earth;
    CS sparse,dense,scatter;
    B view,seed,command,stats,records;
    Shape ground,plants[11][3];
    Batch output[3];
    static constexpr unsigned limit=117000;
    B buffer(UINT size,UINT bind,const void* data=nullptr,UINT stride=0,UINT opt=0){
        D3D11_BUFFER_DESC desc{};
        desc.BindFlags=bind;
        desc.Usage=bind||opt?D3D11_USAGE_DEFAULT:D3D11_USAGE_STAGING;
        desc.CPUAccessFlags=bind||opt?0:D3D11_CPU_ACCESS_READ;
        desc.StructureByteStride=stride;
        desc.MiscFlags=(stride?D3D11_RESOURCE_MISC_BUFFER_STRUCTURED:0)|opt;
        desc.ByteWidth=size;
        D3D11_SUBRESOURCE_DATA src{data};
        B obj;
        check(device->CreateBuffer(&desc,data?&src:nullptr,&obj));
        return obj;
    }
    Batch table(unsigned count,const V* contents=nullptr){
        Batch b;
        bool out=!contents;
        UINT stride=out?32:16;
        b.buf=buffer(count*stride,D3D11_BIND_SHADER_RESOURCE|(out?D3D11_BIND_UNORDERED_ACCESS:0),contents,stride);
        D3D11_SHADER_RESOURCE_VIEW_DESC rd{};
        rd.ViewDimension=D3D11_SRV_DIMENSION_BUFFER;
        rd.Buffer.NumElements=count;
        check(device->CreateShaderResourceView(b.buf.Get(),&rd,&b.view));
        if(out){
            D3D11_UNORDERED_ACCESS_VIEW_DESC wp{};
            wp.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;
            wp.Buffer.NumElements=count;
            wp.Buffer.Flags=D3D11_BUFFER_UAV_FLAG_APPEND;
            check(device->CreateUnorderedAccessView(b.buf.Get(),&wp,&b.writable));
        }
        return b;
    }
    void open(){
        D3D_FEATURE_LEVEL level{};
        check(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,0,0,nullptr,0,D3D11_SDK_VERSION,
            &device,&level,&gpu));
        require(level>=D3D_FEATURE_LEVEL_11_0,"D3D11 required");
        D3D11_TEXTURE2D_DESC t{};
        t.Width=width;t.Height=height;
        t.MipLevels=t.ArraySize=1;
        t.SampleDesc.Count=4;
        t.Format=DXGI_FORMAT_D24_UNORM_S8_UINT;
        t.BindFlags=D3D11_BIND_DEPTH_STENCIL;
        check(device->CreateTexture2D(&t,nullptr,&depth));
        check(device->CreateDepthStencilView(depth.Get(),nullptr,&zview));
        t.Format=DXGI_FORMAT_R8G8B8A8_UNORM_SRGB;
        t.BindFlags=D3D11_BIND_RENDER_TARGET;
        check(device->CreateTexture2D(&t,nullptr,&colour));
        check(device->CreateRenderTargetView(colour.Get(),nullptr,&rtv));
        t.BindFlags=0;t.SampleDesc.Count=1;
        check(device->CreateTexture2D(&t,nullptr,&copy));
        t.CPUAccessFlags=D3D11_CPU_ACCESS_READ;t.Usage=D3D11_USAGE_STAGING;
        check(device->CreateTexture2D(&t,nullptr,&cpu));
        D3D11_VIEWPORT vp{0,0,float(width),float(height),0,1};
        D3D11_RASTERIZER_DESC rs{};
        rs.FillMode=D3D11_FILL_SOLID;
        rs.CullMode=D3D11_CULL_NONE;
        rs.DepthClipEnable=rs.MultisampleEnable=1;
        check(device->CreateRasterizerState(&rs,&raster));
        gpu->RSSetState(raster.Get());
        gpu->RSSetViewports(1,&vp);
        gpu->OMSetRenderTargets(1,rtv.GetAddressOf(),zview.Get());
        gpu->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    }
    void shaders(){
        auto code=blob("rootVertex.cso");
        check(device->CreateVertexShader(code.data(),code.size(),nullptr,&vertex));
        D3D11_INPUT_ELEMENT_DESC attrs[]={
            {"POSITION",0,DXGI_FORMAT_R32G32B32_FLOAT,0,0,D3D11_INPUT_PER_VERTEX_DATA,0},
            {"NORMAL",0,DXGI_FORMAT_R32G32B32_FLOAT,0,12,D3D11_INPUT_PER_VERTEX_DATA,0},
            {"COLOR",0,DXGI_FORMAT_R8G8B8A8_UNORM,0,24,D3D11_INPUT_PER_VERTEX_DATA,0},
            {"TEXCOORD",0,DXGI_FORMAT_R16G16B16A16_FLOAT,0,28,D3D11_INPUT_PER_VERTEX_DATA,0},
            {"TEXCOORD",1,DXGI_FORMAT_R16G16_FLOAT,0,36,D3D11_INPUT_PER_VERTEX_DATA,0}};
        check(device->CreateInputLayout(attrs,5,code.data(),code.size(),&input));
        gpu->IASetInputLayout(input.Get());
        code=blob("undergrowth.cso");check(device->CreatePixelShader(code.data(),code.size(),nullptr,&paint));
        code=blob("flatVertex.cso");check(device->CreateVertexShader(code.data(),code.size(),nullptr,&flat));
        code=blob("earth.cso");check(device->CreatePixelShader(code.data(),code.size(),nullptr,&earth));
        code=blob("Scatter.cso");check(device->CreateComputeShader(code.data(),code.size(),nullptr,&scatter));
        code=blob("Sow.cso");check(device->CreateComputeShader(code.data(),code.size(),nullptr,&dense));
        code=blob("Thickets.cso");check(device->CreateComputeShader(code.data(),code.size(),nullptr,&sparse));
        view=buffer(sizeof(Frame),D3D11_BIND_CONSTANT_BUFFER);
        seed=buffer(sizeof(Seeds),D3D11_BIND_CONSTANT_BUFFER);
        for(auto& group:output)group=table(limit);
        gpu->VSSetConstantBuffers(0,1,view.GetAddressOf());
        gpu->PSSetConstantBuffers(0,1,view.GetAddressOf());
        gpu->CSSetConstantBuffers(0,1,seed.GetAddressOf());
        command=buffer(60,0,nullptr,0,D3D11_RESOURCE_MISC_DRAWINDIRECT_ARGS);
        stats=buffer(60,0);
        records=buffer(32*limit,0);
    }
    Batch dirtySoil(const vector<V>& points){
        // Submit in reverse order, then a small non-multiple of 64. The
        // shader has to preserve every existing unrelated destination.
        unsigned count=unsigned(points.size());
        Batch target{};
        target.buf=buffer(bytes(points),D3D11_BIND_SHADER_RESOURCE|D3D11_BIND_UNORDERED_ACCESS,nullptr,16);
        D3D11_SHADER_RESOURCE_VIEW_DESC rd{};
        rd.ViewDimension=D3D11_SRV_DIMENSION_BUFFER;
        rd.Buffer.NumElements=count;
        check(device->CreateShaderResourceView(target.buf.Get(),&rd,&target.view));
        D3D11_UNORDERED_ACCESS_VIEW_DESC wp{};
        wp.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;
        wp.Buffer.NumElements=count;
        check(device->CreateUnorderedAccessView(target.buf.Get(),&wp,&target.writable));
        vector<V> pack;
        for(unsigned i=count;i-->0;){auto q=points[i];q.w=float(i)+q.w*.5f;pack.push_back(q);}
        auto patches=table(count,pack.data());
        gpu->CSSetShaderResources(0,1,patches.view.GetAddressOf());
        gpu->CSSetUnorderedAccessViews(0,1,target.writable.GetAddressOf(),nullptr);
        gpu->CSSetShader(scatter.Get(),nullptr,0);
        for(unsigned n:{count,349u}){
            Seeds data{};
            data.changes=n;
            gpu->UpdateSubresource(seed.Get(),0,nullptr,&data,0,0);
            gpu->Dispatch((n+63)/64,1,1);
        }
        ID3D11UnorderedAccessView* clear[]={nullptr};
        gpu->CSSetUnorderedAccessViews(0,1,clear,nullptr);
        B proof=buffer(bytes(points),0);
        gpu->CopyResource(proof.Get(),target.buf.Get());
        D3D11_MAPPED_SUBRESOURCE map{};
        check(gpu->Map(proof.Get(),0,D3D11_MAP_READ,0,&map));
        require(memcmp(map.pData,points.data(),bytes(points))==0,"GPU scatter disagrees with source.");
        gpu->Unmap(proof.Get(),0);
        return target;
    }
    void shapes(){
        for(int id=0;id<11;id++)for(int tier=0;tier<3;tier++){
            string source=id==8?"Models/":id==6||id==7?"Goblet/Mesh/":"LayersFlora/Mesh/";
            string n=(id==6||id==7)?(tier==0?"":"Far"):to_string(tier);
            auto data=blob("../../Assets/Moss/"+source+plans[id].name+n+".meshbin");
            auto header=reinterpret_cast<uint32_t*>(data.data());
            unsigned vc=header[1],tc=header[2];
            Shape& m=plants[id][tier];
            require(memcmp(data.data(),"MSH1",4)==0&&vc>0&&tc>0,"Bad mesh");
            m.p=buffer(vc*40,D3D11_BIND_VERTEX_BUFFER,data.data()+16);
            m.indices=buffer(tc*12,D3D11_BIND_INDEX_BUFFER,data.data()+16+vc*40);
            m.count=tc*3;
        }
        vector<Vertex> v;vector<unsigned> cells;
        const int rows=480;
        for(int row=0;row<=rows;row++)for(int k=0;k<=rows;k++){
            float x=(k-rows/2)*.36f,z=(row-rows/2)*.36f;
            Vertex a{};
            a.p={x,land(x,z,false),z};
            XMVECTOR n=XMVectorSet((floorY(x-.02f,z)-floorY(x+.02f,z))/.04f,1,
                (floorY(x,z-.02f)-floorY(x,z+.02f))/.04f,0);
            XMStoreFloat3(&a.n,XMVector3Normalize(n));
            unsigned j=unsigned(v.size());
            v.push_back(a);
            if(row<rows&&k<rows){
                cells.insert(cells.end(),{j,j+rows+1,j+1,j+1,j+rows+1,j+rows+2});
            }
        }
        ground.p=buffer(bytes(v),D3D11_BIND_VERTEX_BUFFER,v.data());
        ground.indices=buffer(bytes(cells),D3D11_BIND_INDEX_BUFFER,cells.data());
        ground.count=unsigned(cells.size());
    }
    void geometry(Shape& m){
        UINT b=40,z=0;
        gpu->IASetVertexBuffers(0,1,m.p.GetAddressOf(),&b,&z);
        gpu->IASetIndexBuffer(m.indices.Get(),DXGI_FORMAT_R32_UINT,0);
    }
    void shot(const wstring& name){
        gpu->ResolveSubresource(copy.Get(),0,colour.Get(),0,DXGI_FORMAT_R8G8B8A8_UNORM_SRGB);
        gpu->CopyResource(cpu.Get(),copy.Get());
        D3D11_MAPPED_SUBRESOURCE mr{};
        check(gpu->Map(cpu.Get(),0,D3D11_MAP_READ,0,&mr));
        vector<uint8_t> pixels(width*height*3);
        for(unsigned row=0;row<height;row++){
            auto src=static_cast<uint8_t*>(mr.pData)+row*mr.RowPitch;
            auto dst=pixels.data()+row*width*3;
            for(unsigned i=0;i<width;i++){
                dst[0]=src[2];dst[1]=src[1];dst[2]=src[0];
                dst+=3;src+=4;
            }
        }
        gpu->Unmap(cpu.Get(),0);
        savePNG(name+L".png",pixels);
    }
    Frame setup(int site,V eye,V target,float fov,Seeds& kernel,bool full){
        Frame f{};
        const float aspect=float(width)/float(height);
        auto vp=XMMatrixLookAtLH(XMLoadFloat4(&eye),XMLoadFloat4(&target),XMVectorSet(0,1,0,0))
            *XMMatrixPerspectiveFovLH(fov*pi/180.f,aspect,.08f,137);
        XMStoreFloat4x4(&f.projection,vp);
        if(!full){
            auto matrix=XMMatrixTranspose(vp);
            for(int j=0;j<6;j++){
                auto p=(j&1)?XMVectorSubtract(matrix.r[3],matrix.r[j/2]):XMVectorAdd(matrix.r[3],matrix.r[j/2]);
                XMStoreFloat4(&kernel.planes[j],XMPlaneNormalize(p));
            }
        }
        f.eye=kernel.eye=eye;
        f.sun={.523f,.751f,.4f,0};
        f.fog={.111f,.223f,.228f,.045f};
        f.tint={.847f,.947f,.978f,.373f};
        f.foot={0,.0f,0,0};
        f.left={-.09f,0,0,0};f.rightFoot={.09f,0,0,0};
        f.right={1,0,0,0};
        kernel.feet=f.foot;
        f.time=kernel.hour=18.7f;
        f.wind=1.f;
        f.site=float(site);
        const float clear[]={.114f,.232f,.231f,1.f};
        gpu->ClearRenderTargetView(rtv.Get(),clear);
        gpu->ClearDepthStencilView(zview.Get(),D3D11_CLEAR_DEPTH,1,0);
        gpu->UpdateSubresource(view.Get(),0,nullptr,&f,0,0);
        gpu->VSSetShader(flat.Get(),nullptr,0);
        gpu->PSSetShader(earth.Get(),nullptr,0);
        geometry(ground);
        if(!full)gpu->DrawIndexed(ground.count,0,0);
        gpu->VSSetShader(vertex.Get(),nullptr,0);
        gpu->PSSetShader(paint.Get(),nullptr,0);
        return f;
    }
    void checkRecords(unsigned id,unsigned level,unsigned count,int site,bool full){
        if(!count)return;
        require(count<=capacity(id,level),"population bound");
        D3D11_BOX box{0,0,0,count*32,1,1};
        gpu->CopySubresourceRegion(records.Get(),0,0,0,0,output[level].buf.Get(),0,&box);
        D3D11_MAPPED_SUBRESOURCE map{};
        check(gpu->Map(records.Get(),0,D3D11_MAP_READ,0,&map));
        auto sprouts=reinterpret_cast<const Sprout*>(map.pData);
        for(unsigned n=0;n<count;n++){
            auto a=sprouts[n];
            require(isfinite(a.root.w)&&a.root.w>0&&a.root.w<2,"bad size");
            // Match Bract.hlsl: turn in the fractional lane, width in the
            // integer lane, and two signed LOD coverage tags above site.
            float width=floorf(a.pose.z),spin=a.pose.z-width;
            // Four overlapping removal bands in canopyWidth compensate
            // different fractions of the remaining distant flower field.
            float spread=id==1?sqrtf(3.12f*3.14f*1.66f*1.62f):id==0?sqrtf(1.79f):1.f;
            require(isfinite(spin)&&spin>=0&&spin<1&&width>=8&&width<=ceilf(spread*512.f)+1,
                    "bad width or spin");
            int pair=int(a.pose.w)/16;
            require(isfinite(a.pose.w)&&pair>=0&&pair<=255&&pair!=128&&
                (level>0||pair<128)&&(level<2||!pair||pair>128),"incorrect pair");
            require(int(a.pose.w)-pair*16==site,"incorrect site");
            require(isfinite(a.pose.x)&&isfinite(a.pose.y)&&a.pose.x*a.pose.x+a.pose.y*a.pose.y<1,"normal");
            if(id!=8)require(abs(a.root.y+.006f-land(a.root.x,a.root.z,full))<.046f,"root floating");
        }
        gpu->Unmap(records.Get(),0);
    }
public:
    Lens(){open();shaders();shapes();}
    void brush(const string& vsName,const string& psName){
        auto code=blob(vsName);
        VS canopy;PS patina;
        check(device->CreateVertexShader(code.data(),code.size(),nullptr,&canopy));
        code=blob(psName);
        check(device->CreatePixelShader(code.data(),code.size(),nullptr,&patina));
        auto strokes=blob("../../Assets/Moss/Models/Gouache.bytes");
        require(strokes.size()==768*768*4,"Missing paint strokes");
        ComPtr<ID3D11Texture2D> img;
        ComPtr<ID3D11ShaderResourceView> srv;
        ComPtr<ID3D11SamplerState> sampler;
        D3D11_SAMPLER_DESC s{};
        s.Filter=D3D11_FILTER_MIN_MAG_MIP_LINEAR;s.MaxAnisotropy=1;
        s.AddressU=s.AddressV=s.AddressW=D3D11_TEXTURE_ADDRESS_WRAP;
        s.ComparisonFunc=D3D11_COMPARISON_ALWAYS;
        s.MaxLOD=D3D11_FLOAT32_MAX;
        check(device->CreateSamplerState(&s,&sampler));
        D3D11_TEXTURE2D_DESC td{};
        td.Width=td.Height=768;
        td.MipLevels=0;td.ArraySize=1;
        td.Format=DXGI_FORMAT_R8G8B8A8_UNORM;
        td.SampleDesc.Count=1;
        td.BindFlags=D3D11_BIND_SHADER_RESOURCE|D3D11_BIND_RENDER_TARGET;
        td.MiscFlags=D3D11_RESOURCE_MISC_GENERATE_MIPS;
        check(device->CreateTexture2D(&td,nullptr,&img));
        gpu->UpdateSubresource(img.Get(),0,nullptr,strokes.data(),768*4,0);
        check(device->CreateShaderResourceView(img.Get(),nullptr,&srv));
        gpu->GenerateMips(srv.Get());
        gpu->VSSetShader(canopy.Get(),nullptr,0);
        gpu->PSSetShader(patina.Get(),nullptr,0);
        gpu->PSSetShaderResources(0,1,srv.GetAddressOf());
        gpu->PSSetSamplers(0,1,sampler.GetAddressOf());
    }
#include "Spill.h"
#include "Frost.h"
    void museum(string name,wstring file,V eye,V target,float fov,float time=18.7f,int level=0){
        Seeds kernel{};
        auto f=setup(2,eye,target,fov,kernel,true);
        f.time=time;f.fog.w=.0234f;
        gpu->UpdateSubresource(view.Get(),0,nullptr,&f,0,0);
        brush("vineVertex.cso","vinePaint.cso");
        auto data=blob("../../Assets/Moss/LayersFlora/Mesh/"+name+to_string(level)+".meshbin");
        auto head=reinterpret_cast<uint32_t*>(data.data());
        Shape landmark{};
        landmark.p=buffer(head[1]*40,D3D11_BIND_VERTEX_BUFFER,data.data()+16);
        landmark.indices=buffer(head[2]*12,D3D11_BIND_INDEX_BUFFER,data.data()+16+head[1]*40);
        geometry(landmark);
        gpu->DrawIndexed(head[2]*3,0,0);
        shot(file);
        cout<<name<<" "<<level<<"  time "<<time<<"  "<<head[2]<<" triangles."<<endl;
    }
    void gallery(){
        museum("Windbird",L"Bank",{1.092f,1.431f,2.994f,1.f},{.03f,.167f,.012f,1.f},32.,.129f);
        museum("Windbird",L"Tail",{-.193f,.819f,-2.476f,1.f},{.0f,.053f,-.031f,1.f},28.,.302f);
        museum("Windbird",L"Pitch",{1.762f,-.331f,1.366f,1.f},{.0f,.053f,-.031f,1.f},43.,.459f);
        museum("Windbird",L"Glide",{.347f,-.423f,3.372f,1.f},{.0f,.034f,-.046f,1.f},27.,2.735f,1);
        museum("Leafwing",L"Glass",{-.171f,.648f,1.491f,1.f},{.0f,.012f,.0f,1.f},8.1f,.097f);
        museum("Leafwing",L"Leaf",{.472f,1.285f,1.092f,1.f},{.0f,.013f,.0f,1.f},7.9f,.063f);
        museum("Cluster",L"Cluster",{0.f,1.42f,0.f,1.f},{0.f,1.412f,15.f,1.f},71.);
        museum("Cluster",L"Vault",{1.91f,-3.7f,3.16f,1.f},{1.4f,10.4f,21.f,1.f},68.);
        museum("Cluster",L"Above",{7.f,23.f,-11.83f,1.f},{1.01f,3.4f,21.f,1.f},61.);
        museum("Cluster",L"Yellow",{1.119f,8.4f,8.72f,1.f},{1.54f,12.82f,15.f,1.f},63.);
        museum("Cluster",L"Horizon",{17.f,5.f,-48.f,1.f},{-.73f,-7.43f,21.f,1.f},54.,18.7f,1);
        museum("Thorns",L"Thorns",{.481f,1.513f,.014f,1.f},{0.f,.23f,9.5f,1.f},59.);
        museum("Thorns",L"UnderThorns",{-9.314f,1.73f,.031f,1.f},{0.f,.02f,8.24f,1.f},62.);
        museum("Cradle",L"Cradle",{0.f,1.52f,0.f,1.f},{0.f,-.083f,9.f,1.f},48.);
        museum("Cradle",L"Reef",{-2.354f,4.72f,.1f,1.f},{.22f,-.49f,8.124f,1.f},54.);
        museum("Cradle",L"Eggs",{.786f,.53f,7.51f,1.f},{1.3f,.71f,12.53f,1.f},44.);
        museum("Cradle",L"Silver",{.44f,.082f,4.102f,1.f},{.221f,-.418f,5.49f,1.f},29.,13.15f);
    }
    void scene(int site,const wstring& filename,V eye,V target,float fov,bool full=false){
        vector<V> cells,points;
        for(int y=-20;y<=20;y++)for(int x=-20;x<=20;x++){
            int rr=y*y+x*x;
            if(rr>400)continue;
            int n=rr<=4?16:rr<=20?8:rr<=53?4:2;
            cells.emplace_back(4.f*x,4.f*y,float(points.size()),float(n));
            for(int v=0;v<=n;v++)for(int u=0;u<=n;u++){
                float px=x*4.f+u*4.f/n,pz=y*4.f+v*4.f/n;
                float fert=full?1.f:clamp((abs(px-1.03f*sinf(.347f*pz))-.113f)*2.73f,.032f,1.f);
                points.emplace_back(land(px,pz,full),fert,float(site),(site==2 || site==8)?1.f:0.f);
            }
        }
        auto plots=table(unsigned(cells.size()),cells.data());
        auto dirt=dirtySoil(points);
        ID3D11ShaderResourceView* inputs[]={dirt.view.Get(),plots.view.Get()};
        gpu->CSSetShaderResources(0,2,inputs);
        Seeds kernel{};
        auto f=setup(site,eye,target,fov,kernel,full);
        unsigned total=0,triangles=0,flowers=0;
        for(int id=0;id<11;id++){
            auto band=plans[id];
            kernel.stops={band.close,band.mid,band.end,band.count*8.f};
            kernel.family=id;
            f.family=float(id);
            gpu->UpdateSubresource(view.Get(),0,nullptr,&f,0,0);
            gpu->UpdateSubresource(seed.Get(),0,nullptr,&kernel,0,0);
            gpu->CSSetShader(band.count==1?sparse.Get():dense.Get(),nullptr,0);
            ID3D11UnorderedAccessView* sinks[3]={};
            UINT reset[3]={};
            D3D11_DRAW_INDEXED_INSTANCED_INDIRECT_ARGS args[3]={};
            for(int i=0;i<3;i++){
                sinks[i]=output[i].writable.Get();
                args[i].IndexCountPerInstance=plants[id][i].count;
            }
            gpu->UpdateSubresource(command.Get(),0,nullptr,args,0,0);
            gpu->CSSetUnorderedAccessViews(0,3,sinks,reset);
            gpu->Dispatch(unsigned(cells.size()),band.count,band.count);
            for(auto& u:sinks)u=nullptr;
            gpu->CSSetUnorderedAccessViews(0,3,sinks,nullptr);
            for(int i=0;i<3;i++){
                gpu->CopyStructureCount(command.Get(),i*20+4,output[i].writable.Get());
                if(!full){
                    gpu->VSSetShaderResources(0,1,output[i].view.GetAddressOf());
                    geometry(plants[id][i]);
                    gpu->DrawIndexedInstancedIndirect(command.Get(),i*20);
                }
            }
            ID3D11ShaderResourceView* clear[]={nullptr};
            gpu->VSSetShaderResources(0,1,clear);
            gpu->CopyResource(stats.Get(),command.Get());
            D3D11_MAPPED_SUBRESOURCE map{};
            check(gpu->Map(stats.Get(),0,D3D11_MAP_READ,0,&map));
            memcpy(args,map.pData,sizeof(args));
            gpu->Unmap(stats.Get(),0);
            unsigned count=0;
            for(int i=0;i<3;i++){
                auto live=args[i].InstanceCount;
                checkRecords(id,i,live,site,full);
                count+=live;
                triangles+=live*plants[id][i].count/3;
            }
            if(id==ivory)flowers=count;
            total+=count;
            if(site==7)cout<<band.name<<" "<<args[0].InstanceCount<<"/"<<args[1].InstanceCount<<"/"<<args[2].InstanceCount<<"    ";
        }
        if(site==7)cout<<endl;
        if(site==5||site==10)require(total==0,"seed in sealed gallery or salt shore");
        else require(total>5,"no seeds");
        if(site==7)require(flowers>1000,"missing flowers");
        if(site==1||site==5||site==6||site>=8)require(!flowers,"wrong biome");
        cout<<"Site "<<site<<" ("<<(full?"full disk":"frustum")<<")  stems "<<total<<"  stars "<<flowers<<"  triangles "<<triangles<<endl;
        if(!full)shot(filename);
    }
};
int main(int argc,char** argv){
    try{
        check(CoInitializeEx(nullptr,COINIT_MULTITHREADED));
        Lens lens;
        if(argc>1&&string(argv[1])=="frost"){lens.frost();return 0;}
        if(argc>1&&string(argv[1])=="cascade"){
            lens.spills();
            return 0;
        }
        lens.gallery();
        if(argc>1&&string(argv[1])=="gallery")return 0;
        V target={0,.28f,-1.35f,1};
        V eye={.43f,1.26f,1.94f,1};
        for(int zone=1;zone<=10;zone++)lens.scene(zone,L"",{.2f,.1f,-.58f,1},target,51,true);
        lens.scene(7,L"Meadow",eye,target,51);
        lens.scene(7,L"Low",{-1.6f,.403f,.17f,1},{-1.247f,.208f,-.65f,1},43);
        lens.scene(7,L"Alto",{-3.4f,8.7f,6.91f,1},{0,.12f,-7.2f,1},48);
        lens.scene(3,L"Fern",eye,target,48);
        lens.scene(8,L"Stone",eye,target,48);
        lens.scene(6,L"Snow",eye,target,48);
        cout<<"All checks passed. Offscreen D3D11, 4x MSAA. No editor or swap chain."<<endl;
        return 0;
    }catch(exception& e){
        cerr<<"LayersFlora probe failed: "<<e.what()<<endl;
        return 1;
    }
}