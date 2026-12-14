// A second direct enumeration of indecomposable bridges, using turns
// (not signs), F,D, and the LOWEST level still requiring a down-crossing.
// C++17. Usage: renewal max_length threads
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>
#include <string>
using namespace std;
using U=uint64_t;
constexpr int N=66, W=2*N+3, base=(W*W)/2;
constexpr int offset[]={W-1,W+1,-W+1,-W-1};
struct Stats{
    int limit=0; // requested largest counted length
    U nodes=0;
    array<U,N+1> totals{};
    array<unsigned char,W*W> bits;
    void next(int t,int pos,int heading,int f,int high,int z,unsigned start,int split){
        if(t>=split)++nodes;
        // z=high means no level is pending. Otherwise all levels
        // through z have been re-crossed downwards, level z+1 has not.
        int need=1+high-f+2*max(f-z,0);
        if(need>limit-t)return;
        auto old=bits[pos];
        int a=(heading+1)&3,c=(a>=2); // c is the bit taking a positive step
        if(old!=c && (t>=split||int((start>>t)&1)==c)){
            int u=f+1,r=c?(heading+3)&3:a;
            if(u>high && high==z && t+1>=split)++totals[t+1];
            bits[pos]=static_cast<unsigned char>(c);
            next(t+1,pos+offset[r],r,u,max(high,u),z,start,split);
        }
        if(f>0 && old!=1-c && (t>=split||int((start>>t)&1)!=c)){
            int u=f-1,r=c?a:(heading+3)&3;
            // Reaching z from z+1 closes every still-open level:
            // to arrive here from the maximum, all higher levels
            // have already been crossed downwards.
            bits[pos]=static_cast<unsigned char>(1-c);
            next(t+1,pos+offset[r],r,u,high,u==z?high:z,start,split);
        }
        bits[pos]=old;
    }
    void search(unsigned a,int b){bits.fill(2);next(0,base,0,0,0,0,a,b);}
};
int main(int argc,char**argv){
    if(argc!=3)return 1;
    int n=stoi(argv[1]),k=stoi(argv[2]);
    if(n<1||n>N||k<1||k>96)return 1;
    int b=min(15,n);
    Stats starter;starter.limit=b;starter.search(0,0);
    atomic<unsigned> tasks(0);
    vector<Stats> s(k);
    vector<thread> workers;
    for(int i=0;i<k;i++)workers.emplace_back([&,i]{
        s[i].limit=n;
        while(1){unsigned a=tasks.fetch_add(1);
            if(a>=(1u<<b))return;
            s[i].search(a,b);
        }
    });
    for(auto &w:workers)w.join();
    U nodes=0;
    for(auto &p:s)nodes+=p.nodes;
    cerr<<"nodes after split "<<nodes<<'\n';
    cout<<"n I\n";
    for(int i=1;i<=n;i++){
        U count=i<b?starter.totals[i]:0;
        for(auto &p:s)count+=p.totals[i];
        cout<<i<<' '<<count<<'\n';
    }
}
