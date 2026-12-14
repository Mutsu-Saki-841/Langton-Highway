// Combine the extra groups with the square's exact-cost unit files.
// Mask encoding = 65536 * group_index + (usual group-dependent bitmask).
#define main replay_main
#include "../../audit/check.cpp"
#undef main
#include <numeric>
namespace slim {
#include <reused.inc>
#include <merge.inc>
void ingest(Summary& s,int group,const fs::path& path){
    ifstream file(path);
    require(bool(file),"open "+path.string());
    bool done=false;
    i64 want=0,seen=0;
    Curve c;
    vector<int> u,v,a;
    string line;
    while(getline(file,line)){
        require(!done&&!line.empty(),"extra input");
        char type=line[0];
        if(type=='T'){
            done=true;replace(line.begin(),line.end(),',',' ');
            istringstream in(line.substr(1));
            i64 masks,n,p,r,pos=0;
            in>>masks>>n>>p>>r;if(!group)in>>pos;
            require(in.good(),"missing digest");
            want=n+p+r+pos;break;
        }
        if(type!='C'&&type!='S'&&type!='H')continue;
        const char* end=line.data()+line.size();
        const char* h=line.data()+2;
        a.clear();
        while(h<end){
            int x;auto t=from_chars(h,end,x);
            require(t.ec==errc()&&(t.ptr==end||*t.ptr==','),"int");
            a.push_back(x);
            if(t.ptr==end)break;
            h=t.ptr+1;
        }
        int b=a.at(0);
        auto& row=s.rows.at(b);
        if(type=='H'){
            require(a.size()==size_t(group?3:4),"bin");
            for(size_t k=1;k<a.size();++k){
                s.counts[b][k-1]+=a[k];seen+=a[k];
            }
        }else if(type=='S'){
            require(a.size()==6,"small");
            add(row.small.at(a[1]-5),{a[2],{65536*group+a[3],a[4],a[5]}});
        }else{
            int p=a.at(5);
            require(p>=0&&p<=6&&a.size()>=size_t(6+p)&&(a.size()-6-p)%2==0,"profile");
            u.assign(a.begin()+6,a.begin()+6+p);
            v.clear();
            for(size_t i=6+p;i<a.size();i+=2){
                require(a[i]>=20&&a[i+1]>=1&&a[i+1]<=600000,"fixed length");
                v.insert(v.end(),a[i+1],a[i]);
            }
            c.prepare({65536*group+a[1],a[2],a[3]},accumulate(u.begin(),u.end(),a[4]),v,u);
            add(row.longwin,c);
        }
    }
    require(done&&seen==want&&!getline(file,line),"input completeness");
    cout<<"PASS "<<path.filename().string()<<" "<<seen<<endl;
}
void inactive(Summary& s){
    Empty e;
    Suffix dict(e);Replay sim(e);sim.hit=Onset+19;
    Answer a{Onset,Onset,4542,{-2,-2}};
    vector<int> lengths,temp;
    auto v=dict.observe(sim,a,lengths,temp);
    Name id{1,-8,-7};
    Counts obs{};
    copy(v.begin()+5,v.end(),obs.begin());
    require(obs[0]==199,"blank cost");
    Curve c;c.prepare(id,Onset,lengths,{});
    s.rows[199].set_short(id,obs);add(s.rows[199].longwin,c);
}
void report(Summary& s,fs::path dir,string suffix,bool ceiling){
    auto path=dir/(suffix+(ceiling?"_ceiling.raw":"_exact.raw"));
    require(!fs::exists(path),"already exists: "+path.string());
    i64 n=0,m=0;
    for(auto& row:s.rows){
       for(auto& list:row.small)n+=list.size();
       m+=row.longwin.size();
    }
    s.save(path,ceiling);
    cout<<"PASS "<<suffix<<" exact: "<<n<<" short and "<<m<<" curves, saved "<<path.filename().string()<<endl;
}
void go(const fs::path& src,const fs::path& dir,const string& action){
    Summary full,extra;
    if(action!="extra"){
        for(int i=-1;i<16;++i)ingest(full,0,src/(i<0?"rays.csv":to_string(i)+".csv"));
        inactive(full);
        if(action=="square"||action=="all")report(full,dir,"square",false);
        if(action=="square")return;
    }
    for(int t=1;t<7;++t)for(auto a:{"n","r"})ingest(extra,t,dir/(a+boxes[t].name+".csv"));
    if(action=="extra"||action=="all"){
        report(extra,dir,"extra",false);
        report(extra,dir,"extra",true);
    }
    if(action=="extra")return;
    full.join(extra);report(full,dir,"union",false);report(full,dir,"union",true);
}
}
int main(int argc,char** argv){
    try{
        require(argc==4,"usage: merge SQUARE_DIR EXTRA_DIR {square|extra|union|all}");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        slim::go(argv[1],argv[2],argv[3]);return 0;
    }catch(const exception& e){cerr<<"ERROR "<<e.what()<<endl;return 1;}
}
