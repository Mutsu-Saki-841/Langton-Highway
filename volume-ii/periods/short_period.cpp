// Langton ant. Census at 104,108,...,128, positive horizontal displacement two.
// c++ -std=c++17 -O3 short_period.cpp -o short_period
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <ctime>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int K=19, M=512, S=4096, Z=S/2;
using u64=unsigned long long; static_assert(sizeof(u64)==8);
using U=uint32_t;
using Paint=vector<U>;
int target;
struct Tag { U shape; int y; };
struct Class {
    vector<Paint> shape;
    vector<Tag> at[M/2][2];
    vector<U> slots;
    u64 marks=0;
    static u64 hash(const Paint& v){
        u64 h=123;
        for(U j:v) h=(h^j)*0x9e3779b185ebca87ULL;
        return h^(h>>33);
    }
    void add(const Paint& v,int k);
    void grow(){
        slots.resize(max<size_t>(16,2*slots.size()));
        fill(slots.begin(),slots.end(),0);
        for(U i=0;i<shape.size();++i) {
            size_t s=hash(shape[i])&(slots.size()-1);
            while(slots[s]) s=(s+1)&(slots.size()-1);
            slots[s]=i+1;
        }
    }
} group[K+1];
void Class::add(const Paint& v,int k){
    if(2*shape.size()>=slots.size()) grow();
    const u64 h=hash(v);
    for(int l=k;l>0;--l){
        auto &a=group[l];
        if(a.shape.empty()) continue;
        const size_t mask=a.slots.size()-1;
        size_t s=h&mask;
        while(a.slots[s]) {
            if(v==a.shape[a.slots[s]-1]) return;
            s=(s+1)&mask;
        }
    }
    size_t s=h&(slots.size()-1);
    while(slots[s]) s=(s+1)&(slots.size()-1);
    slots[s]=(U)shape.size()+1;
    for(U j:v) at[j/S][j&1].push_back({(U)shape.size(),int(j%S)});
    marks+=v.size();
    shape.push_back(v);
}
constexpr int F=6000, N=128;
int keep=12,goal=16;
struct Item{int r,s;};
u64 nread,nins,nret,nend,ntest,npass,emitted[K+1];
int width[K+1];
set<string> survivors;
struct Step{int x,y,h,c;};
bool legal(const Step* v,int p,int dy){
    int head[N/2+1],nxt[N];
    fill(head,head+N/2+1,-1);
    for(int i=p-1;i>=0;i--){
        int u=v[i].x;
        nxt[i]=head[u];head[u]=i;
    }
    unsigned char colour[2][2*N+1]={};
    for(int u=N/2;u>=0;--u){
        for(int i=head[u];i>=0;i=nxt[i]){
            auto &c=colour[u%2][N+v[i].y-u/2*dy];
            if(c!=v[i].c)return false;
            c^=1;
        }
    }
    return true;
}
void finalist(const Step* v,int p){
    ++nend;
    if(v[p].x!=2||v[p].h!=1||abs(v[p].y)>2)return;
    ++ntest;
    if(!legal(v,p,v[p].y))return;
    ++npass;
    string w;for(int z=0;z<p;z++)w+=char('0'+v[z].c);
    if(survivors.insert(w).second){
        printf("pass k=%d p=%d v=(2,%d) word=%s\n",target,p,v[p].y,w.c_str());fflush(stdout);
    }
}
[[noreturn]] void bad(const char* name,int t,int i,int j){
    fprintf(stderr,"range %s t=%d x=%d y=%d\n",name,t,i,j);exit(2);
}
struct Stage{
    unsigned char board[S*(N/2+1)];
    Step v0[N+1];
    Item trail[F];
    int touched[F], nt, oldmark[F], no;
    Paint outgoing;
    void emit(int cost);
    void run(int t,int i,int j,int h,int cost,int peak,const Paint *reserved);
    void place(int t,int i,int j,int h,int cost,int peak,const Paint *reserved,const Paint& v,int y){
        const int delta=Z+j-y;
        if(delta<0||delta+int(v.back()%S)>=S)bad("offset",t,i,j);
        for(U e:v){
            if(int(e%S)+delta>=S)bad("merge",t,i,j);
            if(board[e+delta])return;
        }
        if(no+v.size()>=F)bad("old",t,i,j);
        ++nins;
        int n0=no;
        for(U e:v){board[e+delta]=1;oldmark[no++]=e+delta;}
        run(t,i,j,h,cost,max(peak,int(v.back()/S)),reserved);
        while(no>n0)board[oldmark[--no]]=0;
    }
} stage[K+1];


void Stage::emit(int cost){
    if(cost==target)++nret;
    if(target<=keep ? cost!=target : (cost<=keep||cost==target))return;
    auto& v=outgoing;
    v.clear();
    int off=S;
    for(int z=0;z<nt;z++){
        int j=touched[z]; if(board[j]&1) {v.push_back(j);off=min(off,j%S);}
    }
    for(int z=0;z<no;z++){
        int j=oldmark[z]; if(board[j]==1) {v.push_back(j);off=min(off,j%S);}
    }
    off&=~1;
    if(v.empty())return;
    for(auto& j:v) j-=off;
    sort(v.begin(),v.end());
    if(cost<=keep) {
        width[cost]=max(width[cost],int(v.back()/S));
        group[cost].add(v,cost);
    }else{
        ++emitted[cost];
        (this+1)->run(0,0,0,1,1+cost,-1,&v);
    }
}
void Stage::run(int t,int i,int j,int h,int cost,int peak,const Paint *reserved){
    const int start=t, limit=min(keep,target-cost);
    const int guard=max(width[limit],reserved?int(reserved->back()/S):-1);
    while(true){
        ++nread;
        if(i>2+(N-t+1)/2)break;
        v0[t]={i,j,h,0};
        if(t>=104&&t%4==0&&!reserved)finalist(v0,t);
        if(t==N)break;
        const int r=S*i+Z+j;
        if(board[r]==0&&i<=guard){
            for(int k=1;k<=limit;k++){
                for(auto ref:group[k].at[i][j&1]){
                    const auto& v=group[k].shape[ref.shape];
                    place(t,i,j,h,cost+k,peak,reserved,v,ref.y);
                }
            }
            if(reserved){
                for(U e:*reserved){
                    if(int(e/S)>i)break;
                    if(int(e/S)==i&&int(e&1)==(j&1))place(t,i,j,h,cost,peak,nullptr,*reserved,e%S);
                }
            }
        }
        peak=max(peak,i);int s=board[r];
        if(s<2)touched[nt++]=r;
        trail[t]={r,s};v0[t].c=s&1;
        board[r]=2+((s&1)^1);
        if(t&1)i+=(h*=1-2*(s&1));
        else j+=(h*=2*(s&1)-1);
        ++t;
        if(i==-1){ if(!reserved&&t<N)emit(cost); break; }
    }
    while(t>start){
        const auto a=trail[--t];
        board[a.r]=a.s;
        if(a.s<2)nt--;
    }
}
int main(int argc,char** argv){
    if(argc==2)goal=atoi(argv[1]);
    if(goal<=keep||goal>K||argc>2)return 1;
    width[0]=-1;
    for(target=1;target<=goal;++target){
        if(target>keep)target=goal;
        nread=nret=nend=nins=ntest=npass=0;
        width[target]=width[target-1];
        stage[0].run(0,0,0,1,1,-1,nullptr);
        for(auto &a:stage)assert(!a.no&&!a.nt);
        if(target==goal)for(int k=keep+1;k<goal;k++)printf("  Stream k=%d count=%llu\n",k,emitted[k]);
        printf("k=%d steps=%llu ins=%llu ret=%llu end=%llu test=%llu pass=%llu distinct=%zu shapes=%zu sec=%.3f\n",
           target,nread,nins,nret,nend,ntest,npass,survivors.size(),group[target].shape.size(),clock()*1./CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
