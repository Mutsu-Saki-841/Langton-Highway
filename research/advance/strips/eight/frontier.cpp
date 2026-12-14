// Forward half-plane search for a nonstandard 8-legal translating orbit
// in a superposition of disjoint W wakes. One worker. C++17.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
using U=uint64_t;
constexpr int MaxWidth=24, MaxLag=16, MaxSteps=2048;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int rows[2][11]={{3,2,2,1,1,1,2,0,1,2,3},{3,2,1,0,2,1,1,1,2,2,3}};
using Field=array<int8_t,MaxWidth+1>;
struct Save {
    int layer,offset,tail,when,bad;
    array<U,4> board;
    bool same(const Save& w)const{
        return offset==w.offset && ((layer-w.layer)&3)==0 && tail==w.tail && board==w.board;
    }
};
struct Probe {
    int width,lag,maxsteps,lo,hi;
    Field bg{};
    int8_t cells[MaxSteps+MaxLag+1][MaxWidth+1];
    int k8[9][256]{},k9[512]{};
    Save history[MaxSteps/2+1];
    int depth=0,letter[MaxSteps]{};
    set<Field> patterns;
    U tested=0,nodes=0,repeat=0,limit=0,found=0;
    int longest=0,furthest=0;
    Probe(int w,int g,int m):width(w),lag(g),maxsteps(m) {
        if(width<1||width>MaxWidth||lag<0||lag>MaxLag||maxsteps<128||maxsteps>MaxSteps)
            throw runtime_error("bounds");
        for(int j=0;j<104;++j){
            int z=0;
            for(int r=1;r<=9;++r){
                z=2*z+(W[(j+r-1)%104]-'0');
                if(r<=8)k8[r][z]=1;
                else k9[z]=1;
            }
        }
        for(auto& q:cells)fill(begin(q),end(q),int8_t(-1));
    }
    void fields(int d,Field f) {
        patterns.insert(f);
        for(int a=d;a<=hi;a+=2){
            for(auto& row:rows)for(int phase=0;phase<2;++phase){
                Field g=f;
                for(int j=0;j<=10;++j)if(a+j>=lo&&a+j<=hi) {
                    int z=row[j];if(phase&&(z==1||z==2))z=3-z;
                    g[a+j-lo]=int8_t(z);
                }
                fields(a+12,g);
            }
        }
    }
    int base(int s,int h)const {
        return (bg[h-lo]>>(((s-h)/2)&1))&1;
    }
    string word(int a,int b)const{
        string t;for(int i=a;i<b;++i)t+='0'+letter[i];return t;
    }
    string background()const{
        string t;for(int j=0;j<=width;++j)t+='0'+bg[j];return t;
    }
    void go(int s,int h,int d,int n,int tail,int mx,int bad) {
        if(h<lo||h>hi||s<mx-lag)return;
        ++nodes;
        longest=max(longest,n);
        bool pushed=false;
        if(s>mx){
            mx=s;
            furthest=max(furthest,s);
            if(!(s&1)){
                if(d!=0)throw runtime_error("record direction");
                if(h<0)return;
                if(s>=lag && n>=9){
                    Save r{s,h,tail,n,bad,{}};
                    int k=0;
                    for(int a=s-lag;a<s;++a)
                        for(int b=lo+((a-lo)&1);b<=hi;b+=2){
                            int z=cells[a+MaxLag][b-lo];
                            if(z<0)z=base(a,b);
                            r.board[k/64]|=U(z)<<(k%64);++k;
                        }
                    for(int i=depth-1;i>=0;--i)if(history[i].same(r)){
                        ++repeat;
                        if(history[i].bad!=bad) {
                            if(found++<4)cout<<"COUNTEREXAMPLE lo="<<lo<<" field="<<background()
                                <<" start="<<history[i].layer<<","<<h<<" gain="<<s-history[i].layer
                                <<" word="<<word(history[i].when,n)<<endl;
                        }
                        return;
                    }
                    history[depth++]=r;pushed=true;
                }
            }
        }
        if(n==maxsteps) {
            if(limit++<2)cout<<"unresolved lo="<<lo<<" field="<<background()<<" s="<<s<<" h="<<h
                             <<" word="<<word(0,min(160,n))<<endl;
        }else{
            int8_t& q=cells[s+MaxLag][h-lo];
            int old=q;
            int value=old<0&&s>=0?base(s,h):old;
            for(int b=0;b<=1;++b){
                if(value>=0&&value!=b)continue;
                int t=(tail*2+b)&255;
                if(!k8[min(8,n+2)][t])continue;
                int nd=(d+1+2*b)&3;
                letter[n]=b;
                q=int8_t(1-b);
                int incr=(n>=8&&!k9[tail*2+b]);
                go(s+(nd<2?1:-1),h+(nd==1||nd==2?1:-1),nd,n+1,t,mx,bad+incr);
            }
            q=int8_t(old);
        }
        if(pushed)--depth;
    }
    void run(){
        auto start=chrono::steady_clock::now();
        for(lo=-width;lo<=0;++lo){
            hi=lo+width;
            patterns.clear();
            fields(lo-10+(lo&1),Field{});
            for(auto& q:patterns){
                bg=q;
                ++tested;
                go(0,0,0,0,1,-1,0);
            }
            cout<<"lo="<<lo<<" patterns="<<patterns.size()<<" nodes="<<nodes
                <<" repeats="<<repeat<<" fresh="<<furthest<<" length="<<longest
                <<" unknown="<<limit<<" found="<<found
                <<" elapsed="<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
        }
        cout<<"TOTAL width="<<width<<" lag="<<lag<<" steps="<<maxsteps<<" fields="<<tested
            <<" nodes="<<nodes<<" repeat="<<repeat<<" unresolved="<<limit<<" bad="<<found<<endl;
    }
};
int main(int argc,char**argv){
#ifdef _WIN32
    SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
    static Probe q(argc>1?stoi(argv[1]):10,argc>2?stoi(argv[2]):9,argc>3?stoi(argv[3]):1024);
    q.run();
    return q.limit||q.found;
}

