// Count all potentially tied ordinary rays. C++17. Only the original
// archived board replayer is shared with the square exclusion code.
#define main archive_main
#include "../../../audit/check.cpp"
#undef main

namespace multiplicity {
constexpr int first=663;
constexpr int groups=7;
struct Readout {
    const Empty& ref;
    Replay sim;
    array<int,32> bad{};
    array<vector<int>,256> starts;
    i64 count=0;
    i64 checks=0;
    vector<int> base,moved,stationary,mobile;
    explicit Readout(const Empty& e):ref(e),sim(e) {
        bad.fill(1);
        for(int i=0;i<Period;++i){
            int a=0;
            for(int j=0;j<8;++j)a=2*a+e.word[(i+j)%Period];
            starts[a].push_back(i);
            bad[a>>3]=0;
        }
        int reg=0,n=0,matches=0;
        for(int t=0;t<Onset+Period;++t){
            reg=(2*reg+e.bits[t])&31;
            if(t>=4)n+=bad[reg];
            if(t>=Period)matches=e.bits[t]==e.bits[t-Period]?matches+1:0;
            require(matches+Period<first,"long prelude");
        }
        require(n==199,"blank fee");
    }
    bool standard(const Byte* p)const{
        int a=0;
        for(int j=0;j<8;++j)a=2*a+p[j];
        for(int i:starts[a]){
            if(!memcmp(p,ref.word.data()+i,Period-i)&&!memcmp(p+Period-i,ref.word.data(),i))
                return true;
        }
        return false;
    }
    // Every sufficiently long maximal W match is a maximal period-104
    // interval whose initial 104 letters form a rotation of W. The final
    // infinite match starts at E, so earlier ones end before E+104.
    int trace(const Answer& a,vector<int>& out){
        int hit=sim.hit;
        require(hit>=Onset+first && a.E>=hit && a.E<=a.S,"alignment");
        require(sim.read(hit)!=ref.bits[hit],"first touch");
        auto p=sim.out.data();
        memcpy(p+hit-Period,ref.bits.data()+hit-Period,Period);
        out.clear();
        out.push_back(hit-Onset);
        int reg=0,fee=199;
        for(int t=hit-4;t<hit;++t)reg=2*reg+p[t];
        int stop=a.E+Period,run=0;
        for(int t=hit;t<stop;++t){
            reg=(2*reg+p[t])&31;
            fee+=bad[reg];
            if(p[t]==p[t-Period]){++run;continue;}
            if(run>=first-Period && standard(p+t-Period-run))out.push_back(run+Period);
            run=0;
        }
        if(run>=first-Period && standard(p+stop-Period-run))out.push_back(run+Period);
        return fee;
    }
    void visit(ostream& out,int g,int m,int x,int y,int E,int S,int D,Point delta,int delay){
        auto patch=boxes[g].shape(m);
        Point pos{x,y};
        Answer a=sim.run(patch,pos);
        require(a.E==E&&a.S==S&&a.D==D&&a.delta==delta,"root does not replay");
        int f=trace(a,base);
        Answer b=sim.run(patch,pos-Point{2,2});
        require(b.E==E+delay && trace(b,moved)==f,"one-step bill");
        require(base.size()==moved.size(),"match alignment");
        stationary.clear();
        mobile.clear();
        int c=E;
        for(size_t i=0;i<base.size();++i){
            int d=moved[i]-base[i];
            if(d==0)stationary.push_back(base[i]+1);
            else{
                require(d==104,"match growth");
                mobile.push_back(base[i]+1);
                c-=base[i]+1;
            }
        }
        require(1<=mobile.size()&&mobile.size()<=6&&delay==int(mobile.size())*104,"slope");
        sort(stationary.begin(),stationary.end());
        sort(mobile.begin(),mobile.end());
        out<<f<<','<<65536*g+m<<','<<x<<','<<y<<','<<c<<','<<mobile.size();
        for(int t:mobile)out<<','<<t;
        for(int t:stationary)out<<','<<t;
        out<<'\n';
        ++count;
        checks+=a.S+b.S+2*Period;
    }
};

void run(const fs::path& square,const fs::path& extra,const fs::path& dst,
         int shard,int jobs,int sample){
    require(0<=shard&&shard<jobs&&jobs>0&&sample>=0,"arguments");
    require(!fs::exists(dst),"output already exists");
    Empty blank;
    Readout engine(blank);
    ofstream out(dst,ios::binary);
    require(bool(out),"new output");
    auto start=Clock::now();
    for(int g=0;g<groups;++g){
        auto path=g==0?square:extra/(boxes[g].name+".rays");
        i64 n=0,positive=0,used=0;
        int last=-1;
        csv(path,"mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",[&](const string& row){
            auto [m,x,y,E,S,D,dx,dy,c,delay,z,cross,all,k]=small<14>(row);
            if(z){
                require(g==0&&((k==1&&z==47)||(k==10&&z==1324)),"charged root");
                ++positive;
                return;
            }
            ++n;
            if(m%jobs!=shard || (sample&&used>=sample))return;
            require(k==1&&x<0&&y<0,"root placement");
            if(m!=last){
                require(boxes[g].accepts(m),"mask");
                last=m;
            }
            try{
                engine.visit(out,g,m,x,y,E,S,D,{dx,dy},delay);
            }catch(...){
                cerr<<"group "<<g<<" m "<<m<<" x "<<x<<" y "<<y
                    <<" E "<<E<<" hit "<<engine.sim.hit<<endl;
                throw;
            }
            if((++used)%50000==0)
                cout<<g<<" "<<used<<" elapsed="<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        });
        require(positive==(g==0?27:0)&&n==(g==0?1832942:boxes[g].ordinary),"file totals");
        cout<<g<<" total "<<n<<" used "<<used<<endl;
    }
    out.close();
    require(!out.fail(),"write error");
    cout<<"PASS "<<engine.count<<" frontier pairs "<<engine.checks<<" readout steps "
        <<engine.sim.updates<<" board updates "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds"<<endl;
}
}
int main(int argc,char** argv){
    try{
        require(argc==6||argc==7,"Usage: remote_rays BRANCHES EXTRA_DIR NEW_FILE SHARD JOBS [SAMPLE]");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"worker priority");
#endif
        multiplicity::run(argv[1],argv[2],argv[3],stoi(argv[4]),stoi(argv[5]),argc==7?stoi(argv[6]):0);
    }catch(const exception& e){
        cerr<<e.what()<<endl;return 1;
    }
    return 0;
}
