// Exhaust both finite diagonal rims by radius, budget event and window.
// Input files come from rim.py and are local to its temporary directory.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;

using Intervals=vector<pair<int,int>>;
using Six=array<int,6>;
constexpr int zmin=-890,zstop=5512;
struct Profile{
    int kind,fee,rho,a,cost,delay,k,p;
    Six u{};
};
struct Row{
    int type,f,v,p;
    Six d{};
    int score(int z)const{
        int r=v;
        for(int i=0;i<p;++i)r-=max(0,z-d[i]);
        return r;
    }
    int mass(int z)const{
        return type==1?1+max(0,(z-d[0])/104):1;
    }
};

int guide[2][2][zstop-zmin];
Intervals low[2][2][zstop-zmin];
void require(bool yes,string why){if(!yes)throw runtime_error(why);}

void run(int u,ofstream& out){
    ifstream in("profiles"+to_string(u)+".txt");
    vector<Profile> src;
    Profile t{};
    while(in>>t.kind){
        in>>t.fee>>t.rho>>t.a>>t.cost>>t.delay>>t.k>>t.p;
        require(in&&t.p>=0&&t.p<=6&&t.kind>=1&&t.kind<=3,"bad profile");
        require((t.kind!=1||t.p)&&(t.kind!=2||t.k>0),"bad index");
        for(int i=0;i<t.p;++i)in>>t.u[i];
        require(bool(in),"missing shift");
        src.push_back(t);
    }
    require(in.eof(),"bad input");
    long long checked=0,extra=0;
    for(int R=146;R<978;++R){
        vector<Row> rows;
        for(const auto& a:src){
            if(a.rho>R)continue;
            int last=a.kind==2?(R-a.rho)/(2*a.k):0;
            for(int n=0;n<=last;++n){
                Row w{a.kind,a.fee+a.cost*n,a.a+a.delay*n,a.p};
                if(a.kind==1){
                    w.v+=52*a.p*R;
                    int cap=52*(a.rho+(R-a.rho)%2);
                    for(int i=0;i<a.p;++i)w.v-=(w.d[i]=cap-a.u[i]);
                }else{
                    for(int i=0;i<a.p;++i)w.d[i]=52*R-104*a.k*n-a.u[i];
                }
                for(int i=0;i<a.p;++i)require(w.d[i]>=zmin,"early shift");
                rows.push_back(w);
            }
        }
        sort(rows.begin(),rows.end(),[](auto& x,auto& y){return x.f<y.f;});
        int end=min(zstop-1,52*R-6966);
        for(int z0=zmin;z0<=end;z0+=104){
            int z1=min(z0+103,end);
            int floor=-1;
            vector<Row> temp;
            for(const Row& w:rows){
                if(w.score(z0)<floor)continue;
                floor=max(floor,w.score(z1));
                temp.push_back(w);
            }
            require(!temp.empty()&&temp[0].f==0,"no free offer");
            for(int z=z0;z<=z1;++z){
                int target=guide[u][R%2][z-zmin];
                require(target>0,"no target");
                Intervals actual;
                int best=-1,cur=0,n=0;
                auto close=[&](int last){
                    require(n<=target,"target exceeded");
                    if(n!=target)return;
                    if(!actual.empty()&&actual.back().second+1==cur)actual.back().second=last;
                    else actual.push_back({cur,last});
                };
                for(const Row& w:temp){
                    if(w.f!=cur){close(w.f-1);cur=w.f;}
                    int v=w.score(z);
                    if(v<best)continue;
                    if(v>best){best=v;n=0;}
                    n+=w.mass(z);
                }
                require(n<target,"unbounded interval");
                const Intervals& ref=low[u][R%2][z-zmin];
                require(!ref.empty()&&ref.size()<=actual.size()&&equal(ref.begin(),ref.end(),actual.begin()),"low budget mismatch");
                for(size_t i=ref.size();i<actual.size();++i){
                    auto [a,b]=actual[i];
                    require(a>1398,"unexpected low budget");
                    out<<u<<','<<R<<','<<z<<','<<a<<','<<b<<'\n';
                    ++extra;
                }
                ++checked;
            }
        }
    }
    cout<<"Domain "<<u<<", "<<src.size()<<" profiles, "<<checked<<" cases, "<<extra<<" additional intervals"<<endl;
}
int main(){
    try{
        int u,e,z,v,n,a,b;
        ifstream in("guide.txt");
        while(in>>u){
            in>>e>>z>>v>>n;
            require(in&&u>=0&&u<=1&&e>=0&&e<=1&&z>=zmin&&z<zstop&&v>0&&n>0,"bad guide");
            guide[u][e][z-zmin]=v;
            for(int j=0;j<n;++j){
                in>>a>>b;
                require(in&&a>=0&&a<=b&&b<=1398,"bad interval");
                low[u][e][z-zmin].push_back({a,b});
            }
        }
        require(in.eof(),"truncated guide");
        ofstream out("extra.csv",ios::binary);
        for(int unit=0;unit<2;++unit)run(unit,out);
        out.close();
        require(!out.fail(),"output error");
    }catch(const exception& error){
        cerr<<error.what()<<endl;
        return 1;
    }
}
