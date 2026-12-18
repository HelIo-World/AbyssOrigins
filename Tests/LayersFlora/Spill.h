    // Six matches to the Unity camera studies, with only the contributing
    // emitter and the receiving cup drawn. Check one instance in slot 3,
    // so a shader which always reads the first element is easy to spot.
    void spills(){
        struct Cell { V stop,foam,second; };
        struct FrameOffset {V shift,scale;};
        B maps=buffer(128*sizeof(Cell),D3D11_BIND_CONSTANT_BUFFER);
        B pose=buffer(sizeof(FrameOffset),D3D11_BIND_CONSTANT_BUFFER);
        gpu->VSSetConstantBuffers(3,1,maps.GetAddressOf());
        gpu->VSSetConstantBuffers(4,1,pose.GetAddressOf());
        ifstream set("Pour.txt");
        struct Crown{string id;FrameOffset xform;Cell fill;};
        for(int field=0;field<6;field++){
            int n;V at;
            set>>n>>at.x>>at.y>>at.z;
            at.w=1;
            Crown cups[2];
            for(auto& part:cups){
                float angle;
                auto& a=part.xform.shift;auto& b=part.xform.scale;
                set>>part.id>>a.x>>a.y>>a.z>>angle>>b.x>>b.y>>b.z;
                a.w=cosf(angle*pi/180.f);b.w=sinf(angle*pi/180.f);
                for(auto v:{&part.fill.stop,&part.fill.foam,&part.fill.second})
                    set>>v->x>>v->y>>v->z>>v->w;
                require(set.good(),"bad waterfall record");
            }
            auto p=cups[0].xform.shift;
            float x=at.x-p.x,z=at.z-p.z,d=hypotf(x,z);
            float a=field%2==0?5.7f:8.86f,b=field%3==0?5.1f:-4.67f;
            V eye(at.x+(a*x+b*z)/d,at.y+.22f+(field%2==0?4.68f:3.92f),at.z+(a*z-b*x)/d,1.f);
            at.y+=.22f;
            Seeds kernel{};
            auto f=setup(2,eye,at,48.f,kernel,true);
            f.fog=V(.145f,.329f,.321f,.0101f);f.time=8.12f+.6f*field;
            gpu->UpdateSubresource(view.Get(),0,nullptr,&f,0,0);
            brush("pineVertex-batch.cso","rainwoodFragment-batch.cso");
            for(auto& cup:cups){
                Cell data[128]{};
                data[3]=cup.fill;
                gpu->UpdateSubresource(maps.Get(),0,nullptr,&data,0,0);
                gpu->UpdateSubresource(pose.Get(),0,nullptr,&cup.xform,0,0);
                auto blobdata=blob("../../Assets/Moss/Goblet/Mesh/"+cup.id+".meshbin");
                auto head=reinterpret_cast<uint32_t*>(blobdata.data());
                Shape m{};
                m.p=buffer(head[1]*40,D3D11_BIND_VERTEX_BUFFER,blobdata.data()+16);
                m.indices=buffer(head[2]*12,D3D11_BIND_INDEX_BUFFER,blobdata.data()+16+head[1]*40);
                geometry(m);
                gpu->DrawIndexed(head[2]*3,0,0);
            }
            shot(L"Pour-"+to_wstring(n));
            cout<<"Waterfall "<<n<<" to "<<cups[1].id<<" at height "<<at.y-.22f<<endl;
        }
    }
