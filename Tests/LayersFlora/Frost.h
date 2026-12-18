    void coldStudy(string name,wstring file,V eye,V target,float fov,float time=18.7f,int level=0){
        Seeds kernel{};
        auto f=setup(2,eye,target,fov,kernel,true);
        f.time=time;f.fog.w=.0034f;
        gpu->UpdateSubresource(view.Get(),0,nullptr,&f,0,0);
        brush("coldVertex.cso","coldFragment.cso");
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
    void frost(){
        for(string name:{"Pearl","Tiers","Hoar","Teeth","Ledge","Spines","Scales","Hearth","Fleece"}){
            wstring title(name.begin(),name.end());
            bool onEdge=name=="Teeth"||name=="Spines"||name=="Ledge";
            bool inTurf=name=="Scales"||name=="Fleece"||name=="Hearth";
            V eye=onEdge?V{.67f,.45f,2.213f,1.f}:inTurf?V{-.184f,.642f,.689f,1.f}:V{.431f,.314f,1.344f,1.f};
            V target=onEdge?V{0.f,-.217f,.093f,1.f}:inTurf?V{0.f,.013f,.068f,1.f}:V{0.f,0.f,.093f,1.f};
            coldStudy(name,L"Cold-"+title,eye,target,onEdge?43.f:inTurf?34.f:44.f);
        }
    }