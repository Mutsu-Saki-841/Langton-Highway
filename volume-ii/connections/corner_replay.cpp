// Mixed-vertex second visit. Reuse the square-lattice-in-diagonal-coordinates
// turn and incoming-ray routines of the adjacent-turn test.
#define SHEETS_CORE_ONLY
#include "sheets.cpp"
#include <array>

constexpr int B = 220;
int area[2*B+1][2*B+1];
int incoming, outgoing;
Pose tail,first_change;
int old_top;
const string overlap=W+W+W;
uint64_t closed[23];
int clearance[10]{};
ofstream witness;
struct Range {
    int lo=1000, hi=-1000, low=1000, high=-1000;
    void add(Pose u) {
        lo=min(lo,u.d);hi=max(hi,u.d);low=min(low,u.f);high=max(high,u.f);
    }
    int count() const {
        int d1=lo-base_d+B-1,d2=hi-base_d+B,f1=low-base_f+B-1,f2=high-base_f+B;
        require(d1>=0&&d2<=2*B&&f1>=0&&f2<=2*B,"prefix window");
        return area[d2][f2]+area[d1][f1]-area[d2][f1]-area[d1][f2];
    }
};
Range probes[10][104];
Stats by_cost[23];
Range *capture=nullptr;
bool accelerated=false;
struct Node {
    Range marked;
    int edge[2]={0,0};
};
vector<Node> trie(1);
int root[10][104];
uint64_t pruned[23],credits[23],walked[23];
int record(Entry& e,Pose u,int code,int rem,int depth) {
    capture->add(u);
    current->nodes++;
    current->deep=max(current->deep,depth);
    current->far=max(current->far,max(abs(u.d),abs(u.f)));
    require(depth<480&&abs(u.d)<=52&&abs(u.f)<=48,"unresolved plain extension");
    int here=int(trie.size());
    require(here<12000000,"unusually large plain tree");
    trie.push_back(Node{});
    auto& slot=e.seen[90+u.d][90+u.f];
    int save=slot;
    if(!save&&good[2*code+1])trie[here].marked.add(u);
    for(int b=0;b<2;++b) {
        if((save&&save!=1+b)||!good[2*code+b])continue;
        int debt=(!save&&b);
        if(rem<debt)continue;
        slot=2-b;
        int child=record(e,u.step(b),(2*code+b)&127,rem-debt,depth+1);
        trie[here].edge[b]=child;
        auto& r=trie[here].marked;
        auto& t=trie[child].marked;
        r.lo=min(r.lo,t.lo);r.hi=max(r.hi,t.hi);
        r.low=min(r.low,t.low);r.high=max(r.high,t.high);
        slot=save;
    }
    return here;
}
void replay(Entry& e,Pose u,int code,int rem,int depth) {
    if(capture)capture->add(u);
    current->nodes++;
    current->deep=max(current->deep,depth);
    current->far=max(current->far,max(abs(u.d),abs(u.f)));
    if(!capture&&rem<=3&&u.h==0&&depth>=312&&u.f>max(10,old_top+base_f)
       &&attempt.compare(depth-312,312,overlap)==0) {
        int top=10;
        Pose prev=first_change;
        for(int t=0;t<depth-312;++t) {
            top=max(top,prev.f);
            prev=prev.step(attempt[t]-'0');
        }
        require(prev.h==0&&prev.d==u.d&&prev.f==u.f-12,"last three periods");
        if(top<u.f) {
            closed[q]++;
            if(witness.is_open())
                witness<<q<<" "<<incoming<<" "<<h<<" "<<base_d<<" "<<base_f<<" "
                       <<which<<" "<<rem<<" "<<body<<" "<<attempt<<'\n';
            return;
        }
    }
    require(depth<480&&abs(u.d)<=52&&abs(u.f)<=48,"unresolved extension");
    auto& slot=e.seen[90+u.d][90+u.f];
    int save=slot;
    int known=slot?slot:old_colour(u.d,u.f);
    for(int b=0;b<2;++b) {
        if((known&&known!=1+b)||!good[2*code+b])continue;
        int debt=(!known&&b);
        if(rem<debt)continue;
        slot=2-b;attempt.push_back('0'+b);
        replay(e,u.step(b),(2*code+b)&127,rem-debt,depth+1);
        attempt.pop_back();
    }
    slot=save;
}
// Until an old black site is used for free, every possible path is contained
// in the no-background tree. If its suffix has no possible first subsidy,
// the baseline verification already proves that all continuations die.
void scan(Entry& e,Pose u,int code,int rem,int depth,int id) {
    walked[q]++;
    auto& n=trie[id];
    auto& r=n.marked;
    if(r.lo>r.hi||!r.count()){pruned[q]++;return;}
    auto& slot=e.seen[90+u.d][90+u.f];
    int save=slot;
    int old=save?0:old_colour(u.d,u.f);
    if(old==2) {
        if(good[2*code+1]) {
            credits[q]++;slot=1;attempt.push_back('1');
            replay(e,u.step(1),(2*code+1)&127,rem,depth+1);
            attempt.pop_back();slot=save;
        }
        return;
    }
    for(int b=0;b<2;++b) {
        if(!n.edge[b]||(old&&old!=1+b))continue;
        slot=2-b;attempt.push_back('0'+b);
        scan(e,u.step(b),(2*code+b)&127,rem-(!save&&b),depth+1,n.edge[b]);
        attempt.pop_back();slot=save;
    }
}
void trial(Entry& e) {
    which=e.phase;
    const Pose& u=e.hit;
    first_change=u;
    int colour=old_colour(u.d,u.f);
    if(colour==1||(!colour&&!allowance))return;
    if(!capture && allowance && !probes[allowance][e.phase].count())return;
    for(auto r:e.first) {
        int b=old_colour(r.d,r.f);
        if(b&&b!=r.b+1)return;
    }
    current->tested++;
    auto& slot=e.seen[90+u.d][90+u.f];
    require(!slot,"first hit");
    slot=1;
    attempt="1";
    if(!accelerated)replay(e,u.step(1),(2*e.code+1)&127,allowance-(!colour),1);
    else if(capture)root[allowance][which]=record(e,u.step(1),(2*e.code+1)&127,allowance-1,1);
    else if(colour==2) {
        credits[q]++;
        replay(e,u.step(1),(2*e.code+1)&127,allowance,1);
    }
    else scan(e,u.step(1),(2*e.code+1)&127,allowance-1,1,root[allowance][which]);
    slot=0;
}
void older() {
    Pose u={0,0,incoming},shift=u;
    old_top=0;
    for(char c:W)shift=shift.step(c-'0');
    require(abs(shift.d)+abs(shift.f)==4&&shift.h==incoming,"older displacement");
    u.d=-K*shift.d;u.f=-K*shift.f;
    for(int i=0;i<K;++i)for(char c:W) {
        old_top=max(old_top,u.f);
        put(u,c-'0');u=u.step(c-'0');
    }
    require(!u.d&&!u.f&&u.h==incoming,"older runup");
    for(char c:body) {
        current->wide=max(current->wide,max(abs(u.d),abs(u.f)));
        require(abs(u.d)<=48&&abs(u.f)<=48,"older radius");
        old_top=max(old_top,u.f);
        put(u,c-'0');u=u.step(c-'0');
    }
    tail=u;
    require(u.h==outgoing&&abs(u.d)<=48&&abs(u.f)<=48,"older exit");
    for(int i=0;i<K;++i)for(char c:W) {
        old_top=max(old_top,u.f);
        put(u,c-'0');u=u.step(c-'0');
    }
    if(!allowance)return;
    for(int i=1;i<=2*B;++i) {
        int total=0;
        for(int j=1;j<=2*B;++j) {
            total+=earlier[A+i-B][A+j-B]>4*tick+int(accelerated);
            area[i][j]=area[i-1][j]+total;
        }
    }
}
int main(int argc,char** argv) {
    require(argc==3||((argc==4||argc==5)&&string(argv[3])=="fast"),
            "usage: corner_replay file cap [fast [witnesses]]");
    accelerated=(argc==4);
    if(argc==5) {
        accelerated=true;
        witness.open(argv[4]);
        require(witness.is_open(),"cannot create witness output");
    }
    int cap=stoi(argv[2]);
    require(13<=cap&&cap<=22,"cap");
    prepare();
    current=counts;
    for(allowance=1;allowance<=cap-13;++allowance)for(auto& e:entries) {
        capture=&probes[allowance][e.phase];
        capture->add(e.hit);
        trial(e);
        clearance[allowance]=min(clearance[allowance],capture->low);
    }
    capture=nullptr;
    cout<<"baseline nodes "<<current->nodes<<" depth "<<current->deep<<" radius "<<current->far<<endl;
    if(accelerated)require(trie.size()==1+current->nodes,"plain tree count");
    for(int i=0;i<=min(3,cap-13);++i)require(clearance[i]==0,"straight extension bound");
    cout<<"min-f incl zero";
    for(int i=0;i<=cap-13;++i)cout<<" "<<clearance[i];
    cout<<endl;
    ifstream f(argv[1]);
    while(f>>q&&q) {
        require(q>=13&&q<=cap&&bool(f>>incoming>>h>>body),"row");
        role=to_string(incoming);
        outgoing=(incoming+h)%4;
        require((h==2&&incoming!=2)||(h%2&&(incoming==0||outgoing==2)),"orientation");
        tick++;
        require(tick<2000000,"counter");
        if(tick%25000==0)cerr<<"checked "<<tick-1<<" frames of orientation data"<<endl;
        current=by_cost+q;
        current->rows++;
        allowance=cap-q;
        older();
        int g=G-(incoming&1);
        for(base_d=-g;base_d<=g;base_d+=2) {
            delta=base_d;
            if(incoming==0&&abs(base_d)<12)continue;
            if(outgoing==2&&abs(base_d+tail.d+4)<12)continue;
            for(base_f=-g;base_f<=g;base_f+=2) {
                current->frames++;
                for(auto& e:entries)trial(e);
            }
        }
    }
    int expected;
    require(!q&&bool(f>>expected)&&expected==tick,"end");
    cout<<"cap "<<cap<<" rows "<<expected<<endl;
    cout<<"cost rows frames tested nodes depth radius body"<<endl;
    uint64_t total=0;
    for(int v=13;v<=cap;++v) {
        auto& t=by_cost[v];total+=t.nodes;
        cout<<v<<" "<<t.rows<<" "<<t.frames<<" "<<t.tested<<" "<<t.nodes
            <<" "<<t.deep<<" "<<t.far<<" "<<t.wide<<endl;
    }
    uint64_t fixed=0;
    for(int i=13;i<=cap;++i)fixed+=closed[i];
    if(fixed)cout<<"forced straight "<<fixed<<", all other paths dead, total nodes "<<total<<endl;
    else cout<<"all dead, total nodes "<<total<<endl;
    if(accelerated) {
        cout<<"cost plain_steps skipped_suffixes free_entries"<<endl;
        for(int i=13;i<=cap;++i)
            cout<<i<<" "<<walked[i]<<" "<<pruned[i]<<" "<<credits[i]<<endl;
    }
}
