// 3 credits per admission and 4 per black read of incoming axis AXIS on column zero. Based on arrival_axis.cpp.
// Langton ant. Untruncated half-plane escape using prior terminal paint only.
// c++ -std=c++17 -O3 -DAXIS=0 arrival34.cpp -o check34
#include <algorithm>
#ifndef AXIS
#define AXIS 0
#endif
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <ctime>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int K=104, M=512, S=4096, Z=S/2;
using u64=unsigned long long; static_assert(sizeof(u64)==8);
using U=uint32_t;
using Paint=vector<U>;
int target,N;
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
int goal;

constexpr int Y=1024, X=256, W=14, F=500000;
u64 nread,nret,nend,nins,nprobe;
int width[K+1], H, T, pathx;
unsigned char board[S*X];
struct Item {int r, s;};


struct Test { int d; int c; };
struct Cert{
    vector<Test> checks;
    void build(string w){
        assert(w.size()==104);
        int h=1,x=0,y=0,z=0;
        for(int k=0;k<=(W/2+1);++k) {
            for(int i=0;i<104;i++){
                int c=w[i]-'0';
                assert(x>=2*k && x<=2*k+W);
                if(x<=W){
                    int j=S*x+y;
                    
                    if(board[j+Z]==0){
                        checks.push_back({j,c});
                        assert(!k||!c);
                        z++;
                        board[j+Z]=2+c;
                    }
                    assert((board[j+Z]&1)==c);
                    board[j+Z]^=1;
                }
                if(i&1) x+=(h*=1-2*c);
                else y+=(h*=2*c-1);
            }
            assert(x==2*k+2&&abs(y)==x&&h==1);
        }
        for(auto a:checks)board[a.d+Z]=0;
        stable_sort(checks.begin(),checks.end(),[](const Test& a,const Test& b){return a.c>b.c;});
        printf("certificate x=%d y=%d checks=%d\n",x,y,z);
    }
    inline bool accept(int r,const unsigned char* board)const{
        for(auto a:checks)if((board[r+a.d]&1)!=a.c)return false;
        return true;
    }
} cert[2];
[[noreturn]] void bad(const char* name,int t,int i,int j){
    fprintf(stderr,"out of range %s target=%d t=%d x=%d y=%d\n",name,target,t,i,j);
    exit(2);
}
struct Stage{
    unsigned char board[S*X];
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
} stage[20];
int keep;
u64 emitted[K+1];
void Stage::emit(int cost){
    if(cost==target)++nret;
    if(target<=keep ? cost!=target : (cost<=keep||cost+3>target))return;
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
        if(this+1>=stage+20)bad("depth",0,0,0);
        (this+1)->run(0,0,0,1,3+cost,-1,&v);
    }
}
void Stage::run(int t,int i,int j,int h,int cost,int peak,const Paint *reserved){
    const int start=t, limit=min(keep,target-cost);
    const int guard=max(width[limit],reserved?int(reserved->back()/S):-1);
    while(true){
        if(i+W>=X||abs(j)>=Y||t>=F) bad("pose",t,i,j);
        ++nread;H=max(H,i);T=max(T,t);
        const int r=S*i+Z+j;
        if(!(t&1)&&h==1&&i>guard&&i+W>=peak){
            ++nprobe;
            if(cert[0].accept(r,board)||cert[1].accept(r,board)){if(target==cost&&!reserved)++nend;break;}
        }
        if(board[r]==0&&i<=guard){
            for(int k=3;k<=min(keep,target-cost);k++){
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
        if(i==0 && (t&1)==AXIS && (s&1)) { if(cost+4>target)break; cost+=4; }
        if(s<2)touched[nt++]=r;
        trail[t]={r,s};
        board[r]=2+((s&1)^1);
        if(t&1)i+=(h*=1-2*(s&1));
        else j+=(h*=2*(s&1)-1);
        ++t;
        if(i==-1){ if(!reserved)emit(cost); break; }
    }
    while(t>start){
        const auto a=trail[--t];
        board[a.r]=a.s;
        if(a.s<2)nt--;
    }
}
int main(int argc,char** argv){
    if(argc!=3)return 1;
    goal=atoi(argv[1]);
    keep=atoi(argv[2]); if(goal<3||goal>K||keep>=goal||2*(keep+1)<goal)return 1;
    cert[0].build("01000010111100001001000011110100001000011110100001011001111001100001100101101101011000011011000011000011");
    cert[1].build("01101011000011011000011000011010000101111000010010000111101000010000111101000010110011110011000011001011");
    width[0]=width[1]=width[2]=-1;
    for(target=3;target<=goal;++target){
        if(target>keep){target=goal;} nread=nret=nend=nins=nprobe=0;
        width[target]=width[target-1];H=T=0;
        stage[0].run(0,0,0,1,3,-1,nullptr);
        for(auto &a:stage){assert(!a.no&&!a.nt);} if(target==goal)for(int k=keep+1;k<goal;k++)printf("  Stream k=%d count=%llu\n",k,emitted[k]);
        printf("k=%d steps=%llu ins=%llu ret=%llu end=%llu probe=%llu maxX=%d T=%d width=%d shapes=%zu marks=%llu sec=%.3f\n",
           target,nread,nins,nret,nend,nprobe,H,T,width[target],group[target].shape.size(),group[target].marks,clock()*1./CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
