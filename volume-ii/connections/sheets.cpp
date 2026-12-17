// Old-template replay for the fourth heading change. C++17, no libraries.
// The cost is measured at an earlier cut. Only sites not previously touched
// can consume a fresh unit. A guard is a hard error, never a search cutoff.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int dd[]={1,1,-1,-1},df[]={1,-1,-1,1};
struct Pose {
    int d,f,h;
    Pose step(int b) const {
        int g=(h+1+2*b)&3;
        return {d+dd[g],f+df[g],g};
    }
};
struct Probe { int d,f,b; };
struct Entry {
    Pose hit;
    int code,phase;
    uint8_t seen[181][181]{};
    vector<Probe> first;
};
vector<Entry> entries;
enum { A=600, G=144, K=100 };
int earlier[2*A+1][2*A+1]{};
bool good[256]{};
struct Stats {
    uint64_t rows=0, shifts=0, frames=0, tested=0, nodes=0;
    int far=0,deep=0,wide=0;
} counts[3];
Stats* current;
string role,body,attempt;
int q,h,s,delta,allowance,base_d,base_f,tick,which;
void require(bool test,const char* msg){
    if(!test){
        cerr<<msg<<" role "<<role<<" q "<<q<<" rotation "<<h<<" shift "<<s
            <<" delta "<<delta<<" g "<<base_f<<" allowance "<<allowance
            <<" hit "<<which<<" row "<<tick<<" template "<<body<<" proposed "<<attempt<<endl;
        exit(2);
    }
}
void prepare(){
    for(int i=0;i<104;i++){
        int code=0;
        for(int j=0;j<8;++j)code=code*2+(W[(i+j)%104]-'0');
        good[code]=true;
    }
    for(int p:{14,27,32,60,61,62,75}){
        Entry e;
        e.phase=p;
        Pose u={0,-64,0};
        int code=0;
        for(int i=0;i<16*104+p;++i){
            if(i==16*104)require(u.d==0&&u.f==0&&u.h==0,"incoming pose");
            int b=W[i%104]-'0';
            auto& old=e.seen[90+u.d][90+u.f];
            require(!old||old==1+b,"last sixteen cycles");
            if(!old)e.first.push_back({u.d,u.f,b});
            old=2-b;
            code=(2*code+b)&127;
            u=u.step(b);
        }
        e.hit=u;
        e.code=code;
        require(!e.seen[90+u.d][90+u.f]&&W[p]=='0'&&good[2*code+1],"new perturbation");
        entries.push_back(e);
    }
}
void put(Pose u,int b){
    require(abs(u.d)<A && abs(u.f)<A,"older strip overflow");
    int& v=earlier[A+u.d][A+u.f];
    int prior=v-4*tick;
    require(prior<=0||prior==1+b,"older strip alternation");
    v=4*tick+2-b;
}
void prepare_old(){
    if(role=="N")return;
    int heading=(2-h+4)&3;
    Pose start={0,0,heading},u=start;
    for(char c:body)u=u.step(c-'0');
    require(u.h==2,"older orientation");
    start.d=-u.d;start.f=-u.f;
    Pose shift={0,0,heading};
    for(char c:W)shift=shift.step(c-'0');
    require(abs(shift.d)+abs(shift.f)==4&&shift.h==heading,"older displacement");
    u={start.d-K*shift.d,start.f-K*shift.f,heading};
    for(int k=0;k<K;++k)for(char c:W){
        put(u,c-'0');u=u.step(c-'0');
    }
    require(u.d==start.d&&u.f==start.f&&u.h==heading,"older incoming");
    for(char c:body){
        current->wide=max(current->wide,max(abs(u.d),abs(u.f)));
        require(abs(u.d)<=48&&abs(u.f)<=48,"older radius");
        put(u,c-'0');u=u.step(c-'0');
    }
    require(u.d==0&&u.f==0&&u.h==2,"older origin");
    for(int k=0;k<K;++k)for(char c:W){
        put(u,c-'0');u=u.step(c-'0');
    }
}
inline int old_colour(int d,int f){
    return max(0,earlier[A+d-base_d][A+f-base_f]-4*tick);
}
void search(Entry& e,Pose u,int code,int rem,int depth){
    current->nodes++;
    current->deep=max(current->deep,depth);
    current->far=max(current->far,max(abs(u.d),abs(u.f)));
    require(depth<480&&abs(u.d)<=52&&abs(u.f)<=48,"unresolved extension");
    auto& slot=e.seen[90+u.d][90+u.f];
    int save=slot;
    int known=slot?slot:old_colour(u.d,u.f);
    for(int b=0;b<2;++b){
        if((known&&known!=1+b)||!good[2*code+b])continue;
        int debt=(!known&&b);
        if(rem<debt)continue;
        slot=2-b;attempt.push_back('0'+b);
        search(e,u.step(b),(2*code+b)&127,rem-debt,depth+1);
        attempt.pop_back();
    }
    slot=save;
}
void test(Entry& e){
    which=e.phase;
    const Pose& u=e.hit;
    int colour=old_colour(u.d,u.f);
    if(colour==1||(!colour&&!allowance))return;
    for(auto r:e.first){
        // The missing 17th period may have reached f=-58. Keep a
        // first-colour constraint only above the entire omitted ray.
#ifndef LEGACY_PREFIX
        if(r.f<=-58)continue;
#endif
        int b=old_colour(r.d,r.f);
        if(b&&b!=r.b+1)return;
    }
    current->tested++;
    auto& slot=e.seen[90+u.d][90+u.f];
    require(!slot,"hit did not reset");
    slot=1;
    attempt="1";
    search(e,u.step(1),(2*e.code+1)&127,allowance-(!colour),1);
    slot=0;
}
#ifndef SHEETS_CORE_ONLY
int main(int argc,char**argv){
    require(argc==2,"usage: sheets manifest");
    prepare();
    ifstream input(argv[1]);
    int num=0,expected=0;
    while(input>>role&&role!="END"){
        ++tick;
        require(tick<100000,"counter");
        int ix=role=="A"?0:role=="B"?1:2;
        require(ix!=2||role=="N","tag");
        current=counts+ix;
        current->rows++;
        require(bool(input>>q>>h>>s>>body>>num),"row");
        prepare_old();
        for(int id=0;id<num;++id){
            require(bool(input>>delta>>allowance),"offsets");
            current->shifts++;
            base_d=-4-delta;
            require(abs(base_d)<=175&&base_d%2==0&&0<=allowance&&allowance<=10,"placement");
            for(base_f=-G;base_f<=G;base_f+=2){
                current->frames++;
                for(auto& e:entries)test(e);
                if(role=="N")break;
            }
        }
    }
    require(role=="END"&&bool(input>>expected)&&tick==expected,"manifest ended early");
    cout<<"role templates offsets frames tested nodes deepest farthest older-radius"<<endl;
    for(int i=0;i<3;i++){
        auto& c=counts[i];
        cout<<"ABN"[i]<<" "<<c.rows<<" "<<c.shifts<<" "<<c.frames<<" "<<c.tested<<" "
            <<c.nodes<<" "<<c.deep<<" "<<c.far<<" "<<c.wide<<endl;
    }
    cout<<"All continuations died."<<endl;
}
#endif
