// Count physical words A_n and bridges B_n, for the north-facing ant.
// Distinct observations, not distinct boards. All counts fit uint64_t
// for n <= 60. Local mask 3 means either color on a first read.
// C++17. Usage: words n workers  [bridges]
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int M=60, K=2*M+5;
constexpr int dx[]={K,1,-K,-1};
using Table=array<U,M+1>;
struct Task{
    unsigned bits;
};
struct Run{
    int n;
    bool bridges;
    Table A{},B{};
    array<unsigned char,K*K> board;
    void extend(int t,int pos,int h,int f,int peak,bool ok,int prefix,unsigned bits) {
        // At depth t the next reading is at pos, F=f. peak ranges over
        // positions already read. ok includes the position at time t.
        if(t>=prefix){
            ++A[t];
            if(ok && f>peak)++B[t];
        }
        if(t==n)return;
        if(bridges && (!ok || f+n-t<=peak))return;
        unsigned avail=board[pos],use=t<prefix?(avail&(1u<<((bits>>t)&1))):avail;
        int next=max(peak,f);
        if(use&1){
            int u=(h+1)&3,x=f+(u<2?1:-1);
            board[pos]=2;
            extend(t+1,pos+dx[u],u,x,next,ok && x>=0,prefix,bits);
        }
        if(use&2){
            int u=(h+3)&3,x=f+(u<2?1:-1);
            board[pos]=1;
            extend(t+1,pos+dx[u],u,x,next,ok && x>=0,prefix,bits);
        }
        board[pos]=avail;
    }
    void run(int p,unsigned b) {
        board.fill(3);
        extend(0,K*K/2,0,0,-1,true,p,b);
    }
};
int main(int argc,char**argv) {
    if(argc!=3 && argc!=4)return 1;
    int n=stoi(argv[1]),w=stoi(argv[2]);
    bool bridges=argc==4;
    if(n<1||n>M||w<1||w>128||(bridges&&string(argv[3])!="bridges"))return 1;
    int p=min(n,13);
    Run root{p,bridges};root.run(0,0);
    atomic<unsigned> job{0};
    vector<Run> result(w);
    vector<thread> pool;
    for(int i=0;i<w;++i)pool.emplace_back([&,i]{
        Run &r=result[i];r.n=n;r.bridges=bridges;
        for(;;) {
            auto m=job.fetch_add(1);
            if(m>=(1u<<p))break;
            r.run(p,m);
        }
    });
    for(auto &t:pool)t.join();
    cout<<(bridges?"n B":"n A B")<<'\n';
    for(int i=0;i<=n;i++) {
        U a=i<p?root.A[i]:0,b=i<p?root.B[i]:0;
        for(auto &r:result){a+=r.A[i];b+=r.B[i];}
        cout<<i<<' ';if(!bridges)cout<<a<<' ';cout<<b<<'\n';
    }
}
