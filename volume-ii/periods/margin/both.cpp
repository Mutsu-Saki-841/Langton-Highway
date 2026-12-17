// Independent join check. Read *unfiltered* direct tables in ascending ranges.
// Starting from the intervening U, try the first word backwards and the
// second forwards. Neither 102-bit extension nor prefix.cpp is used here.
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
using Count=uint64_t;
constexpr int N=316, M=380, L=M*2+1;
void ck(bool ok){if(!ok)throw runtime_error("direct gap table");}
struct Gap{int a,b,j;string w;};
string heads[N];
struct State{
    int D=0, u=0, h=0;   // x+y, x-y; 0,1,2,3 for N,E,S,W
    int index(){return (D+M)*L+u+M;}
    void go(int d){
        D+=h<=1?d:-d;
        u+=h==1||h==2?d:-d;
    }
};
Count stamp=0,tag[L*L],used[L*L];
char ref[L*L], after[L*L];
map<int,Count> inp,total,compatible;
vector<Gap> startAt[N],endAt[N];
ofstream pairs;
void test(const Gap& l,const Gap& r){
    auto n=l.w.size()+r.w.size();
    if(n>=308)return;
    ++stamp;++total[int(n)];
    State p;
    // A first record starts at level -2. Before this record, those
    // positions on levels -2 and above that remain unvisited are white.
    for(auto it=l.w.rbegin();it!=l.w.rend();++it){
        p.go(-1);
        int z=p.index();
        if(tag[z]!=stamp){
            tag[z]=stamp;ref[z]='0'+'1'-*it;
        }
        p.h=(p.h+(*it=='1'?1:3))%4;
    }
    ck(p.D==-2 && p.u==-2*l.j && p.h==0);
    p={};
    for(const string* w:array<const string*,2>{&r.w,&heads[r.b]})for(char b:*w){
        int z=p.index();
        if(used[z]==stamp){if(after[z]!=b)return;}
        else if(tag[z]==stamp){if(ref[z]!=b)return;}
        else if(p.D>=-2 && b=='1')return;
        used[z]=stamp;after[z]='0'+'1'-b;
        p.h=(p.h+(b=='1'?3:1))%4;p.go(1);
    }
    ++compatible[(int)n];
    pairs<<l.a<<' '<<l.b<<' '<<r.b<<' '<<l.w<<' '<<r.w<<'\n';
}
int main(int argc,char**argv){
    if(argc!=6)return 1;
    ifstream hs("heads-certified.txt");
    for(auto& s:heads)ck(bool(hs>>s)&&s.size()==62);
    pairs.open(argv[1],ios::binary);ck(bool(pairs));
    int lo[]={118,158,168,176},hi[]={156,166,174,182};
    Count expect[]={36066,273814,1178309,5148640};
    for(int k=0;k<4;k++){
        ifstream src(argv[k+2]);ck(bool(src));Gap q;Count rows=0;
        while(src>>q.a>>q.b>>q.j>>q.w){
            ++rows;int n=int(q.w.size());
            ck(q.a>=0&&q.a<N&&q.b>=0&&q.b<N&&n>=lo[k]&&n<=hi[k]&&n%2==0);
            ck(q.w.compare(0,62,heads[q.a])==0);
            ++inp[n];
            if(n<124)continue; // single gap lower bound checked separately
            if(!k&&n<154){
                startAt[q.a].push_back(q);endAt[q.b].push_back(q);
            }
            if(k){
                for(auto& l:endAt[q.a])test(l,q);
                for(auto& r:startAt[q.b])test(q,r);
            }
        }
        ck(rows==expect[k]&&src.eof());
        cout<<lo[k]<<".."<<hi[k]<<" rows "<<rows<<"\n"<<flush;
        if(!k){ // all lengths in the first block must meet the entire short list
            ifstream again(argv[2]);Count count=0;
            while(again>>q.a>>q.b>>q.j>>q.w){
                ++count;if(q.w.size()<124)continue;
                for(auto& l:endAt[q.a])if(l.w.size()<=q.w.size())test(l,q);
                for(auto& r:startAt[q.b])if(r.w.size()<q.w.size())test(q,r);
            }
            ck(count==rows);
        }
    }
    pairs.close();ck(bool(pairs));
    Count all=0,survivors=0;
    for(auto [n,v]:total){cout<<n<<" "<<v<<" "<<compatible[n]<<"\n";all+=v;survivors+=compatible[n];}
    cout<<"pairs "<<all<<" compatible "<<survivors<<"\n";
    ck(all==3964649 && !survivors);
}
