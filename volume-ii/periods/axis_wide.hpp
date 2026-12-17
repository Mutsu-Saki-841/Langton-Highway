// Forward distances for a small patch. Used in the independent record check.
#include <algorithm>
#include <array>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
namespace Window {
using std::array;
using std::vector;
using std::pair;
using std::min;
constexpr int M=1<<21, INF=50, L=201, mid=100*(L+1), E=16;
constexpr int diff[]={L,1,-L,-1};
int bit[L*L],sum[L*L],edge[L*L][4],gate[L*L][4];
using Costs=array<uint8_t,E>;
vector<pair<int,int>> pixels,inputs,outputs;
vector<Costs> cost;
vector<unsigned> buckets[INF];
void lower(int m,int gate_id,int c){
    if(cost[m][gate_id]>c){
        cost[m][gate_id]=uint8_t(c);
        buckets[c].push_back(unsigned(m)*E+unsigned(gate_id));
    }
}
Costs travel(int p,int h,int extra){
    // Outside colours forgotten, heading alternates axes. No earlier entry.
    Costs ans;ans.fill(INF);
    static int seen[L*L][4],run=0;
    ++run;
    vector<pair<int,int>> q{{p,h}};
    seen[p][h]=run;
    size_t n=0;
    for(int t=extra+1;t<INF;t++){
        size_t limit=q.size();
        while(n<limit){
            auto [a,b]=q[n++];
            for(int g:{(b+1)&3,(b+3)&3}){
                int z=a+diff[g];
                if(sum[z]>=1)continue;
                if(bit[z]){
                    int id=gate[z][g];
                    if(id<0)abort();
                    ans[id]=min(ans[id],uint8_t(t));
                }else if(seen[z][g]!=run){
                    seen[z][g]=run;
                    q.push_back({z,g});
                }
            }
        }
    }
    return ans;
}
void build(){
    for(int z=0;z<L*L;z++){sum[z]=z%L-100;for(int& v:gate[z])v=-1;}
    for(int x=-2;x<=0;x++)for(int y=-3;y<=3;y++){
        bit[mid+x+L*y]=1<<pixels.size();
        pixels.push_back({x,y});
    }
    if(pixels.size()!=21)abort();
    for(auto [x,y]:pixels){
        int z=mid+x+L*y;
        for(int h=0;h<4;h++){
            if((x+y+h)%2==0){
                int w=z-diff[h];
                if(!bit[w]&&sum[w]<1){
                    gate[z][h]=int(inputs.size());
                    inputs.emplace_back(z,h);
                }
            }else{
                int w=z+diff[h];
                if(!bit[w]&&sum[w]<1){
                    edge[z][h]=int(outputs.size());
                    outputs.emplace_back(w,h);
                }
            }
        }
    }
    int I=int(inputs.size()),O=int(outputs.size());
    if(I>E||O>E)abort();
    vector<Costs> dist;
    for(auto [p,h]:outputs)dist.push_back(travel(p,h,0));
    Costs empty;empty.fill(INF);
    cost.assign(M+M/128,empty);
    // Each output and final board determine at most one earlier patch visit.
    vector<uint32_t> pred(size_t(M)*O);
    for(int start=0;start<M;start++)for(int i=0;i<I;i++){
        auto [p,h]=inputs[i];
        int m=start;
        for(int t=1;t<INF;t++){
            h=(h+((m&bit[p])?3:1))&3;
            m^=bit[p];
            int q=p+diff[h];
            if(bit[q]){p=q;continue;}
            if(sum[q]==1){
                if(h==1 && q==mid+1)lower(start,i,t);
            }else{
                auto& v=pred[m*O+edge[p][h]];
                if(v)abort();
                v=(uint32_t(start)<<10)|(uint32_t(i)<<6)|uint32_t(t);
            }
            break;
        }
    }
    for(int c=1;c<INF;c++){
        for(unsigned state:buckets[c]){
            int i=state%E,m=state/E;
            if(cost[m][i]!=c)continue;
            for(int e=0;e<O;e++){
                uint32_t v=pred[m*O+e];
                if(v)lower(v>>10,(v>>6)&15,c+int(v&63)+dist[e][i]);
            }
        }
        vector<unsigned>().swap(buckets[c]);
    }
    uint64_t total=0;
    for(int m=0;m<M;m++)for(int i=0;i<I;i++){
        total+=cost[m][i];
        cost[M+(m>>7)][i]=min(cost[M+(m>>7)][i],cost[m][i]);
    }
    printf("patch inputs=%d exits=%d sum=%llu\n",I,O,(unsigned long long)total);
    fflush(stdout);
}
int approach(int m,const Costs& from){
    int best=INF;
    for(int i=0;i<E;i++) best=min(best,int(from[i])+cost[m][i]);
    return best;
}
}

