// Exact finite points outside a prescribed radius. The first-contact
// partition and the terminal replay are shared with the public audit.
#define main archived_main
#include "../../../audit/check.cpp"
#undef main

namespace rim {
using Key=array<int,5>;
int rho(Point p){return max(abs(p.first),abs(p.second));}

void collect(const fs::path& input,const fs::path& gates,const fs::path& dst){
    ifstream plan(gates);
    map<int,int> floor[2];
    int radius[2]={10000,10000};
    int mode,fee,at,score;
    while(plan>>mode>>fee>>at>>score){
        require(mode==0||mode==1,"bad mode");
        radius[mode]=min(radius[mode],at);
        require(floor[mode].emplace(fee,score).second,"duplicate fee");
    }
    require(plan.eof()&&radius[0]==145&&radius[1]==143,"bad gates");
    Empty blank;
    array<int,32> absent;
    absent.fill(1);
    for(int t=0;t<Period;++t){
        int w=0;
        for(int i=0;i<5;++i)w=2*w+blank.word[(t+i)%Period];
        absent[w]=0;
    }
    Replay sim(blank);
    vector<Key> kept;
    i64 direct=0,prefix=0;
    for(int g=0;g<7;++g){
        const auto& box=boxes[g];
        Domain domain(blank,box);
        auto& edge=floor[g!=0];
        int first=radius[g!=0];
        auto check_one=[&](int m,Point p){
            auto a=sim.run(box.shape(m),p);
            int reg=0,f=0;
            for(int t=0;t<a.E+4;++t){
                reg=(2*reg+sim.read(t))&31;
                if(t>=4)f+=absent[reg];
            }
            auto i=edge.find(f);
            if(i!=edge.end()&&a.E>=i->second)
                kept.push_back({f,a.E,m+65536*g,p.first,p.second});
        };
        for(auto row:domain.anchors){
            if(rho(row.p)<first)continue;
            for(auto [m,n]:domain.counts)if((row.hit&m)&&(row.near&m)){
                check_one(m,row.p);
                ++direct;
            }
        }
        int count=0;
        csv(input/(box.name+".rays"),"mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",
            [&](const string& line){
            auto [m,x,y,E,S,D,dx,dy,c,delay,z,cross,all,k]=small<14>(line);
            require((k==1||k==10)&&x<0&&y<0,"bad root");
            int far=0;
            for(auto w:box.shape(m))far=max(far,-height(w));
            Point p{x,y};
            for(int h=height(p)-far-Height;h>=4*k;h-=4*k){
                p=p+Point{2*k,2*k};
                ++count;
                if(rho(p)<first)continue;
                check_one(m,p);
                ++prefix;
            }
        });
        require(count==box.prefix,"wrong finite prefix length");
    }
    require(!fs::exists(dst),"output exists");
    ofstream out(dst,ios::binary);
    sort(kept.begin(),kept.end());
    for(auto [b,e,m,x,y]:kept)out<<b<<','<<e<<','<<m<<','<<x<<','<<y<<'\n';
    out.close();
    require(!out.fail(),"write error");
    cout<<"PASS. Direct "<<direct<<", prefix "<<prefix<<", retained "<<kept.size()<<endl;
}
}

int main(int argc,char** argv){
    try{
        require(argc==4,"Usage: rim_tail RAY_DIR GATES NEW_CSV");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        rim::collect(argv[1],argv[2],argv[3]);
    }catch(const exception& e){
        cerr<<e.what()<<endl;
        return 1;
    }
}
