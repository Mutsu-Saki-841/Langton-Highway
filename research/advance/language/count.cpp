// Physical extension counts, minimal obstructions and first returns. C++17. No graph file needed.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
using U=uint64_t;
static const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int PART=104;
int K,N,H,pad,stride;
vector<int> nexts,roots;
atomic<int> job{0};
const int sx[]={1,1,-1,-1};
const int sy[]={-1,1,1,-1};

struct Worker {
    vector<int8_t> board;
    vector<U> counts,obstructions,returns;
    Worker(): board((2*pad+1)*stride+2,-1), counts(N+1,0),obstructions(N+1,0),returns(N+1,0) {}
    void dfs(int p,int h,int state,int n,bool clean) {
        int8_t &z=board[p];
        int old=z;
        if(clean && p==pad*(stride+1)){
            if(old<0)throw runtime_error("origin absent");
            if(nexts[state]&(1<<old))returns[n+1]++;
            if(nexts[state]&(2>>old))obstructions[n+1]++;
            clean=false;
        }
        int allowed=nexts[state]&(old<0?3:(1<<old));
        for(int bit=0;bit<2;bit++)if(allowed&(1<<bit)){
            z=int8_t(1-bit);
            int g=(h+1+2*bit)&3;
            counts[n+1]++;
            if(n+1<N)
                dfs(p+sx[g]+stride*sy[g],g,((state<<1)|bit)&H,n+1,clean);
        }
        z=int8_t(old);
    }
    void run() {
        while(true){
            int j=job++;
            if(j>=int(roots.size()))break;
            int init=roots[j], pos=pad*(stride+1);
            int h=0;
            vector<int> seen;
            for(int t=K-1;t>=0;t--){
                int v=(init>>t)&1;
                if(board[pos]>=0 && board[pos]!=v)throw runtime_error("starting conflict");
                board[pos]=int8_t(1-v);seen.push_back(pos);
                h=(h+1+2*v)&3;
                pos+=sx[h]+stride*sy[h];
            }
            counts[K]++;
            if(seen.back()==pad*(stride+1)&&count(seen.begin(),seen.end()-1,pad*(stride+1))==1)returns[K]++;
            dfs(pos,h,init&H,K,count(seen.begin(),seen.end(),pad*(stride+1))==1);
            for(int x:seen)board[x]=-1;
        }
    }
};

int main(int argc,char**argv){
    if(argc<4)return 1;
    K=stoi(argv[1]); N=stoi(argv[2]); int threads=stoi(argv[3]);
    if(K<10||K>20||N<=K||N>16000||threads<1||threads>24)return 1;
    H=(1<<(K-1))-1;nexts.assign(H+1,0);
    for(int i=0;i<PART;i++){
        int z=0;
        for(int j=0;j<K;j++)z=(z<<1)+(W[(i+j)%PART]-'0');
        nexts[z>>1]|=1<<(z&1);
        if(find(roots.begin(),roots.end(),z)==roots.end())roots.push_back(z);
    }
    pad=N+2; stride=2*pad+1;
    vector<Worker> workers(threads);
    vector<thread> pool;
    for(auto& w:workers)pool.emplace_back(&Worker::run,&w);
    for(auto& t:pool)t.join();
    cout<<"length,count,obstructions,returns\n";
    for(int i=K;i<=N;i++){
        U sum=0,obs=0,ret=0;
        for(auto& w:workers){sum+=w.counts[i];obs+=w.obstructions[i];ret+=w.returns[i];}
        cout<<i<<','<<sum<<','<<obs<<','<<ret<<"\n";
    }
}



