// Independent full-board re-entry check for H=12,13, L=24.
// The table compares all 192 bits. Coordinates and directions remain
// in the original square lattice throughout each excursion.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using Board=array<U,3>;
struct Table{
    vector<Board> tab;
    size_t n=0;
    bool zero=false;
    Table():tab(256){}
    bool enter(const Board& x){
        Board empty{};
        if(x==empty){
            if(zero)return false;
            zero=true;++n;return true;
        }
        U z=x[0]+x[1]*0x9e3779b97f4a7c15ULL+x[2]*0xd6e8feb86659fd93ULL;
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        size_t m=tab.size()-1,i=(z^(z>>31))&m;
        while(tab[i]!=empty){
            if(tab[i]==x)return false;
            i=(i+1)&m;
        }
        tab[i]=x;
        if(4*(++n)>3*tab.size()){
            if(n>4000000)throw runtime_error("full board limit");
            vector<Board> old;
            old.swap(tab);tab.resize(old.size()*2);
            n=zero;
            for(const auto& y:old)if(y!=empty)enter(y);
        }
        return true;
    }
};
struct Pose{int x,y,u,v;};
U bit(int f,int d){return U(1)<<(8*(f%8)+d/2);}

int main(){
    string c;int b,t,L,split,filter;
    while(cin>>c>>b>>t>>L>>split>>filter){
        int H=int(c.size())-1;
        if((H!=12&&H!=13)||L!=24||b<0||b>1||t<0||t>3||filter<0||filter>1)
            throw runtime_error("unsupported case");
        vector<Pose> ports;
        Board seed{};
        // Visit all points in an enclosing square and keep the true
        // integer lattice only. A lower arrival is north or east.
        for(int x=-20;x<=32;++x)for(int y=-20;y<=32;++y){
            int f=x+y-t,d=x-y-b;
            if(d<0||d>H||f<min(d,H-d)||f>=L)continue;
            if((c[d]-'0')>>((y+64)%2)&1)seed[f/8]|=bit(f,d);
            int u=(x+y)%2,v=1-u;
            int prev=d-u+v;
            if(0<=prev&&prev<=H&&f-1<min(prev,H-prev))
                ports.push_back({x,y,u,v});
        }
        Table seen;
        seen.enter(seed);
        vector<Board> pending{seed};
        U steps=0,hits=0;
        set<pair<int,string>> records;
        while(!pending.empty()){
            Board old=pending.back();pending.pop_back();
            for(auto p:ports){
                Board now=old;
                auto [x,y,u,v]=p;
                int length=0;
                string recent;
                for(;;){
                    if(++length>=1000000)throw runtime_error("unfinished walk");
                    int d=x-y-b,f=x+y-t;
                    if(d<0||d>H)break;
                    if(f<min(d,H-d)){
                        if(seen.enter(now))pending.push_back(now);
                        break;
                    }
                    if(f==L){
                        ++hits;
                        string text;
                        for(int i=L-16;i<L;++i)
                            for(int j=(i+t+b)%2;j<=H;j+=2)
                                text+=((now[i/8]&bit(i,j))?'1':'0');
                        records.emplace(d,text);break;
                    }
                    ++steps;
                    U z=bit(f,d);
                    int s=(now[f/8]&z)?-1:1;
                    if(filter){
                        recent.push_back(s==1?'0':'1');
                        if(recent.size()>=5&&recent.compare(recent.size()-5,5,"01010")==0)
                            break;
                    }
                    now[f/8]^=z;
                    int a=s*v,b2=-s*u;
                    u=a;v=b2;x+=u;y+=v;
                }
            }
        }
        for(const auto& item:records)cout<<"A "<<item.first<<' '<<item.second<<'\n';
        cout<<"D "<<c<<' '<<b<<' '<<t<<' '<<L<<' '<<split<<' '<<filter<<' '
            <<seen.n<<' '<<steps<<' '<<hits<<' '<<records.size()<<endl;
    }
}
