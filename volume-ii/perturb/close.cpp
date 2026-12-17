/* Full finite remainder of the all-phases, two-perturbation theorem.
   All terminal tests compare colours on an infinite set. Limits fail closed.
   C++17. No external dependencies. See TWO.md for the reduction. */
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <utility>

namespace {
using Count=unsigned long long;
constexpr int R=8192, P=2*R+1, T=131094, CUT=800000;
constexpr int step[4]={P+1,P-1,-P-1,1-P};
constexpr int ray[4]={4,4*P,-4,-4*P};
constexpr int O=(P+1)*R;
constexpr unsigned char INK=1, SEEN=2, VARIES=4, GUARD=8;
unsigned char cells[P*P]; // (d=x+y, f=y-x), address O+d*P+f
int trail[CUT+1], masked[T], cleanup[T+256];
int curGroup=-1,curBoard=-1,curTime=-1;
Count target;
void need(bool b,const char* msg){
    if(!b){
        std::fprintf(stderr,"UNRESOLVED group=%d board=%d time=%d %s\n",curGroup,curBoard,curTime,msg);
        std::exit(3);
    }
}
int slot(int x,int y){
    int d=x+y,f=y-x;
    need(std::abs(d)<R-64 && std::abs(f)<R-64,"seed out of range");
    return O+d*P+f;
}
struct Bound {
    int lowX=R,hiX=R,lowY=R,hiY=R;
    inline void add(int p){
        int i=p/P,j=p%P;
        lowX=std::min(i,lowX); hiX=std::max(i,hiX);
        lowY=std::min(j,lowY); hiY=std::max(j,hiY);
    }
    int top(int h) const {
        return (h==0?hiY:h==1?hiX:h==2?-lowY:-lowX);
    }
};
int projection(int p,int h){
    return (h==0?p%P:h==1?p/P:h==2?-(p%P):-(p/P));
}
struct Test {
    int offset,bit;
};
std::array<std::vector<Test>,4> profile;
std::array<std::vector<int>,4> heads;
void prepare(const char *word){
    for(int k=0;k<P;++k){
        cells[k]=cells[(P-1)*P+k]=cells[k*P]=cells[k*P+P-1]=GUARD;
    }
    std::string s=word;
    need(s.size()==104,"word length");
    for(int i=40;i<104;++i) target=2*target+(s[i]-'0');
    for(int start=0;start<4;++start){
        int z=0,h=start;
        std::map<int,int> first,next;
        for(char b:s){
            if(first.count(z))need(next[z]==b-'0',"word inconsistent");
            else first[z]=b-'0';
            next[z]=1-(b-'0');
            h=(h+(b=='0'?1:3))&3;
            z+=step[h];
        }
        need(h==start && z==ray[h] && first.size()==40,"period displacement");
        for(int bit:{1,0})for(auto [q,c]:first)if(c==bit){
            profile[h].push_back({q,c});
            if(!first.count(q+z))heads[h].push_back(q+z);
        }
        need(heads[h].size()==22,"ray count");
    }
}
bool terminal(int p,int h,const Bound& box,unsigned &touch){
    int i=p/P,j=p%P;
    if(std::min({i,j,P-1-i,P-1-j})<32)return false;
    unsigned seen=0;
    for(auto test:profile[h]){
        unsigned a=cells[p+test.offset];
        if((a&INK)!=(unsigned)test.bit)return false;
        seen|=a;
    }
    // A sample is taken every 32 moves. No unsampled point differs by
    // more than 32 in either diagonal coordinate. End at the board edge.
    const int hi=std::min(box.top(h)+32,h<2?P-1:0);
    for(int off:heads[h]){
        int u=p+off;
        int steps=(hi-projection(u,h));
        for(int d=0;d<=steps;d+=4,u+=ray[h]){
            unsigned a=cells[u];
            if(a&INK)return false;
            seen|=a;
        }
    }
    touch|=seen;
    return true;
}
struct Statistics {
    Count pilots=0, options=0, reused=0, direct=0, work=0;
    int worst=0,id=-1,board=-1,time=-1,x=0,y=0;
    void update(int n,int p){
        ++direct;
        work+=n;
        if(n+curTime>worst){
            worst=n+curTime;
            id=curGroup;board=curBoard;time=curTime;
            int d=p/P-R,f=p%P-R;
            x=(d-f)/2;y=(d+f)/2;
        }
    }
    void print(const char* key,int id0)const{
        std::printf("%s %d pilots=%llu options=%llu reused=%llu direct=%llu work=%llu max=%d witness=%d,%d,%d,%d,%d\n",
            key,id0,pilots,options,reused,direct,work,worst,id,board,time,x,y);
    }
    void add(const Statistics& a){
        if(a.worst>worst){
            worst=a.worst;id=a.id;board=a.board;time=a.time;x=a.x;y=a.y;
        }
        pilots+=a.pilots;options+=a.options;reused+=a.reused;direct+=a.direct;work+=a.work;
    }
};
bool close(int origin,int h,Bound box,Statistics& stats){
    int p=origin;Count filter=0;
    unsigned touch=0;
    cells[p]^=INK; // second extra black, first read is now a left turn
    for(int t=0;t<CUT;++t){
        if((t&31)==0)box.add(p);
        auto a=cells[p];
        if(a&GUARD)need(false,"grid guard in second orbit");
        touch|=a;
        int bit=a&INK;
        trail[t]=p;
        cells[p]=a^INK;
        filter=2*filter+(unsigned)bit;
        h=(h+1+bit*2)&3;
        p+=step[h];
        if(filter==target && terminal(p,h,box,touch)){
            stats.update(t+1,origin);
            for(int j=t;j>=0;--j)cells[trail[j]]^=INK;
            cells[origin]^=INK;
            return !(touch&VARIES);
        }
    }
    need(false,"no infinite certificate within child limit");
    return false;
}
std::vector<int> points(FILE* f){
    int k;
    need(std::fscanf(f,"%d",&k)==1 && k>0 && k<=32,"count");
    std::vector<int> v;
    for(int t=0;t<k;++t){
        int x,y;
        need(std::fscanf(f,"%d%d",&x,&y)==2,"coordinates");
        v.push_back(slot(x,y));
    }
    return v;
}
void solve(const std::vector<int>& base,const std::vector<int>& extra,int a,
           bool use,Statistics &stat){
    int n=0;
    Bound old;
    auto put=[&](int p){
        need(!(cells[p]&(INK|SEEN|GUARD)),"duplicate placement");
        cells[p]|=INK;
        old.add(p);
        cleanup[n++]=p;
    };
    for(int p:base)put(p);
    for(int p:extra)put(p);
    put(a);
    old.add(slot(10,10));old.add(slot(-10,-10));
    old.add(slot(10,-10));old.add(slot(-10,10));
    int h=0,p=O;
    bool met=false;
    unsigned touched=0;
    for(curTime=0;curTime<T;++curTime){
        if((curTime&31)==0)old.add(p);
        auto c=cells[p];
        if(c&GUARD)need(false,"grid guard in pilot");
        if(met && !(c&(INK|SEEN))){
            ++stat.options;
            if(use && curBoard && masked[curTime]==curGroup){
                // The first board avoided the union of variable cells
                // throughout the prefix, the extension and the infinite tail.
                need(!(touched&VARIES) && !(c&VARIES),"inconsistent shared prefix");
                ++stat.reused;
            }else{
                bool common=close(p,h,old,stat);
                if(!curBoard && common && !(touched&VARIES))masked[curTime]=curGroup;
                need(cells[p]==c,"rollback");
            }
        }
        if(p==a)met=true;
        touched|=c;
        if(!(c&(INK|SEEN)))cleanup[n++]=p;
        cells[p]=(c^INK)|SEEN;
        h=(h+1+2*(c&INK))&3;
        p+=step[h];
    }
    need(met,"first point was not met");
    ++stat.pilots;
    while(n)cells[cleanup[--n]]&=VARIES;
}
} // namespace
int main(int argc,char**argv){
    if(argc!=4 && argc!=5)return 2;
    FILE* f=std::fopen(argv[1],"rb");need(f!=nullptr,"pilot file");
    int part=std::atoi(argv[2]),parts=std::atoi(argv[3]);
    bool use=argc==4;
    need(parts>0 && 0<=part && part<parts,"shard");
    char w[106];int nb,ng,limit;
    need(std::fscanf(f,"%105s%d%d%d",w,&nb,&ng,&limit)==4 && nb==12 && ng==8609 && limit==T,"header");
    prepare(w);
    std::vector<std::vector<int>> variants;
    for(int j=0;j<nb;++j){
        variants.push_back(points(f));
        for(int p:variants.back()){
            need(std::abs(p/P-R)<=20 && std::abs(p%P-R)<=20,"union box");
            cells[p]|=VARIES;
        }
    }
    std::fill_n(masked,T,-1);
    Statistics sum;
    int jobs=0;
    for(int j=0;j<ng;++j){
        int key,kind,x,y;
        need(std::fscanf(f,"%d%d%d%d",&key,&kind,&x,&y)==4 && key==j && kind==(j>=1564),"job");
        std::vector<int> base=points(f);
        if(j%parts!=part)continue;
        curGroup=j;
        Statistics one;
        for(curBoard=0;curBoard<(kind?nb:1);++curBoard){
            if(kind)solve(base,variants[curBoard],slot(x,y),use,one);
            else solve(base,{},slot(x,y),use,one);
        }
        need(one.direct+one.reused==one.options,"totals");
        one.print("group",j);
        sum.add(one);
        ++jobs;
        if(jobs%4==0)std::fflush(stdout);
    }
    std::fclose(f);
    sum.print("part",part);
    std::printf("shard %d/%d groups=%d reuse=%d unresolved=0\n",part,parts,jobs,int(use));
}
