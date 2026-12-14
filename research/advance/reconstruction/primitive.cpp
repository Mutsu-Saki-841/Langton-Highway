// Independent irreducible bridge count. Cartesian positions and signs.
// Usage: primitive length threads. C++17 on a 64-bit CPU.
#include <array>
#include <cstdint>
#include <iostream>
#include <atomic>
#include <vector>
#include <string>
#include <thread>
using namespace std;
using U=uint64_t;
constexpr int N=62,K=2*N+3;
struct Count{
    array<int8_t,K*K> last;
    array<U,N+1> answer{};
    int limit=0;
    U nodes=0;
    void run(int t,int p,int prev,int height,int peak,U down,unsigned path,int prefix){
        if(t>=prefix)nodes++;
        // A longer irreducible bridge must still cross every level
        // 1,...,peak downwards, including the first missed level.
        int z=__builtin_ctzll(~down);
        if(t+peak+1-height+2*max(0,height-z)>limit)return;
        int old=last[p],axis=t%2?K:1;
        for(int sign:{-1,1}){
            if(t<prefix && int((path>>t)&1)!=(sign>0))continue;
            int h=height+sign;
            if(h<0)continue;
            int read=(t&1)^(sign!=prev);
            if(read==old)continue;
            U updated=down;
            if(sign==-1)updated|=U(1)<<h;
            if(h>peak && z>=peak && t+1>=prefix)answer[t+1]++;
            last[p]=int8_t(read);
            run(t+1,p+sign*axis,sign,h,max(peak,h),updated,path,prefix);
            last[p]=int8_t(old);
        }
    }
    void start(unsigned path,int prefix){
        last.fill(-1);
        run(0,K*K/2,1,0,0,0,path,prefix);
    }
};
int main(int argc,char**argv){
    if(argc!=3)return 1;
    int n=stoi(argv[1]),w=stoi(argv[2]);
    if(n<1||n>N||w<1||w>128)return 1;
    int p=min(n,16);
    Count small;small.limit=p;small.start(0,0);
    atomic<unsigned> job{0};
    vector<Count> r(w);
    vector<thread> pool;
    for(int j=0;j<w;j++)pool.emplace_back([&,j]{
       r[j].limit=n;
       for(;;){
           unsigned a=job.fetch_add(1);if(a>=1u<<p)return;
           r[j].start(a,p);
       }
    });
    for(auto &u:pool)u.join();
    U visited=0;
    cout<<"n I\n";
    for(auto &a:r)visited+=a.nodes;
    for(int k=1;k<=n;k++){
        U v=k<p?small.answer[k]:0;
        for(auto &a:r)v+=a.answer[k];
        cout<<k<<' '<<v<<'\n';
    }
    cerr<<"nodes after split "<<visited<<'\n';
}
