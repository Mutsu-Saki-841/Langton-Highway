// Independent checker.  Cartesian evolution and a direct test of the
// demanded initial colours of an entire future highway.  Window costs are
// obtained by reading the transient BACKWARDS from a certified tail.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <utility>
#include <vector>

using namespace std;
namespace {
const string W =
 "1011000011011000011000011010000101111000010010000111"
 "1010000100001111010000101100111100110000110010110110";
const string WW = W + W;
constexpr int P=104, K=20;
uint64_t end64=0;
void verify(bool v,const char* reason) { if (!v) throw runtime_error(reason); }
struct Point { int x,y; };
struct Pose {
 int x,y,dx,dy;
 void advance(int black) {
    int s=1-2*black;
    int a=dy*s, b=-dx*s;
    x+=a; y+=b; dx=a; dy=b;
 }
};

// In the frame with both signs corrected, each copy moves by (2,2).
// A ray class consists of one diagonal and one parity.  At an abscissa u,
// events arrive in DECREASING order of their template abscissa, with ties
// in time order.  Beyond the maximum template abscissa the list is constant.
constexpr int HALF=128;
struct Ray { int first=10000; vector<int> black; };
struct Future {
 int sx=0,sy=0,required=0;
 array<Ray,4*HALF> ray;
 static int key(int u,int v) {
    int j=v-u+HALF;
    return j<0 || j>=2*HALF ? -1 : 2*j+int(unsigned(u)&1u);
 }
 void init(int dx,int dy) {
    Pose a{0,0,dx,dy};
    vector<Point> pattern;
    for(char c:W) {pattern.push_back({a.x,a.y}); a.advance(c-'0');}
    verify(a.dx==dx && a.dy==dy && abs(a.x)==2 && abs(a.y)==2,"period motion");
    sx=a.x/2; sy=a.y/2;
    map<int,vector<pair<int,int>>> data;
    for(int i=0;i<P;i++) {
       int u=sx*pattern[i].x,v=sy*pattern[i].y,j=key(u,v);
       verify(j>=0,"template line range");
       data[j].emplace_back(-u,i);
    }
    for(auto &item:data) {
       int j=item.first; auto &a=item.second;
       sort(a.begin(),a.end());
       const int last=-a.front().first;
       ray[j].first=-a.back().first;
       for(int u=ray[j].first;u<=last;u+=2) {
          char prev=0;
          for(auto [negative,i]:a) if(-negative<=u) {
             if(!prev) {
                if(W[i]=='1') {
                   verify(u<last,"unbounded nonwhite demand");
                   ray[j].black.push_back(u);
                   ++required;
                }
             } else verify(W[i]!=prev,"nonalternating future reads");
             prev=W[i];
          }
          verify(prev!=0,"empty ray class");
       }
    }
 }
};
array<Future,4> tails;
int orient(int x,int y) {return x==0 ? (y==1?0:2) : (x==1?1:3);}

// The state is a standard prefix truncated to length 20.  Each transition
// prepends one bit and discards the shortest necessary suffix.  Only the
// unique length-20 phase may keep an unbounded matching length.
struct Transition { int state,length; };
vector<array<Transition,2>> automaton;
array<int,P> start;
void prepare() {
 verify(W.size()==P,"reference length");
 for(int j=P-64;j<P;j++) end64=2*end64+uint64_t(W[j]-'0');
 tails[0].init(0,1); tails[1].init(1,0);
 tails[2].init(0,-1); tails[3].init(-1,0);
 map<string,int> ids;
 map<string,int> phases;
 for(int i=0;i<P;i++) {
    for(int j=0;j<=K;j++) ids.emplace(WW.substr(i,j),0);
    verify(phases.emplace(WW.substr(i,K),i).second,"ambiguous 20-bit phase");
 }
 int num=0;
 for(auto &entry:ids) entry.second=num++;
 automaton.resize(num);
 for(int i=0;i<P;i++) start[i]=ids.at(WW.substr(i,K));
 for(auto &entry:ids) for(int c=0;c<2;c++) {
    const string &s=entry.first;
    bool extend=(int(s.size())==K && W[(phases.at(s)+P-1)%P]==char('0'+c));
    string t=char('0'+c)+s;
    while(!ids.count(t)) t.pop_back();
    if(extend) verify(int(t.size())==K,"reverse extension");
    automaton[entry.second][c]={ids.at(t),extend?-1:int(t.size())};
 }
 cout<<"backward states "<<num<<", required black sites at phase zero "
     <<tails[0].required<<"\n";
}

struct Seed {
 int m=0, s=-1,t=-1, save=0;
 array<Point,4> ink{};
};
struct Record {
 // E, phase, largest finite match >=20, largest other match >=20,
 // then the 196 exact costs for lengths 5..200.
 array<uint32_t,200> data{};
 int steps=0;
 string transient;
 vector<int> other;
};
vector<Seed> batch;
vector<Record> output;
atomic<int> nextIndex(0);
atomic<bool> failed(false);
mutex msg;

struct Lab {
 static constexpr int SIDE=2048, BIAS=SIDE/2, LIMIT=200000;
 vector<uint8_t> board;
 vector<Point> used;
 vector<uint8_t> word;
 Lab():board(SIDE*SIDE,0) {used.reserve(30000);word.reserve(LIMIT);}
 static int index(int x,int y) {
    if(unsigned(x+BIAS)>=SIDE || unsigned(y+BIAS)>=SIDE)
       throw runtime_error("outside checked box");
    return (y+BIAS)*SIDE+x+BIAS;
 }
 bool future(const Pose& p,const Seed& spec) const {
    // Include *all* initially black sites, even before their first visits.
    // These positive certificates additionally require every seed touched.
    for(int i=0;i<spec.m;i++) {
       Point a=spec.ink[i];
       if(board[index(a.x,a.y)]<2) return false;
    }
    const Future& f=tails[orient(p.dx,p.dy)];
    int count=0;
    for(auto cell:used) if(board[index(cell.x,cell.y)]&1) {
       const int u=(cell.x-p.x)*f.sx,v=(cell.y-p.y)*f.sy;
       int id=Future::key(u,v);
       if(id<0 || u<f.ray[id].first) continue;
       const auto &hits=f.ray[id].black;
       if(find(hits.begin(),hits.end(),u)==hits.end()) return false;
       ++count;
    }
    return count==f.required;
 }
 void run(const Seed& spec,Record& rec) {
    used.clear();word.clear();
    for(int i=0;i<spec.m;i++) {
       Point p=spec.ink[i];
       auto& c=board[index(p.x,p.y)];
       verify(c==0,"duplicate site"); c=1;
    }
    Pose head{0,0,0,1};
    uint64_t recent=0;
    for(;;) {
       if(word.size()>=LIMIT) throw runtime_error("no certified tail within cap");
       auto &cell=board[index(head.x,head.y)];
       if(cell<2) {used.push_back({head.x,head.y}); cell+=2;}
       int b=cell&1;
       cell^=1;
       word.push_back(uint8_t(b));
       head.advance(b);
       recent=2*recent+uint64_t(b);
       if(recent==end64 && word.size()>=64 && future(head,spec)) break;
    }
    for(auto p:used) board[index(p.x,p.y)]=0;
    int n=int(word.size()),E=n,phase=0;
    while(E>0 && word[E-1]==W[(phase+P-1)%P]-'0') {
       --E; phase=(phase+P-1)%P;
    }
    rec.steps=n;
    auto &d=rec.data;
    d[0]=unsigned(E); d[1]=unsigned(phase);
    if(spec.save) {
       rec.transient.reserve(E);
       for(int i=0;i<E;i++) rec.transient.push_back(char('0'+word[i]));
    }
    bool found=false;
    auto maximal=[&](int i,int len) {
       d[2]=max(d[2],uint32_t(len));
       if(i==spec.s) {
          verify(i+len==spec.t,"incorrect designated endpoint");
          found=true;
       } else {
          d[3]=max(d[3],uint32_t(len));
          if(spec.save) rec.other.push_back(len);
       }
    };
    array<int,201> hist{};
    int state=start[phase],len=K;
    for(int i=E-1;i>=0;--i) {
       Transition a=automaton[state][word[i]];
       if(i==E-1) verify(a.length>=0,"tail not earliest");
       if(i<E-1 && len>=K && a.length>=0) maximal(i+1,len);
       state=a.state;
       len=(a.length<0 ? len+1 : a.length);
       ++hist[min(200,len)];
    }
    if(E && len>=K) maximal(0,len);
    if(spec.m==4) verify(found,"designated W is not maximal");
    int count=0;
    for(int r=1;r<=200;++r) {
       count+=hist[r-1];
       if(r<=4) verify(count==0,"4-bit word absent");
       else d[r-1]=unsigned(count);
    }
 }
};
void worker() {
 Lab a;
 while(!failed.load()) {
    int i=nextIndex.fetch_add(1);
    if(i>=int(batch.size())) return;
    try {a.run(batch[i],output[i]);}
    catch(const exception &e) {
       lock_guard<mutex> l(msg);
       failed.store(true);
       cerr<<"row "<<i<<": "<<e.what()<<"\n";return;
    }
 }
}
}
int main(int argc,char**argv) try {
 if(argc!=5) throw runtime_error("usage: backward jobs input.txt results.bin transient.txt");
 int jobs=stoi(argv[1]);
 verify(1<=jobs && jobs<=8,"expected one to eight workers");
 ifstream f(argv[2]); verify(bool(f),"input");
 string line;
 while(getline(f,line)) {
    istringstream row(line);
    Seed s;
    verify((row>>s.m) && 1<=s.m && s.m<=4,"mass");
    for(int i=0;i<s.m;i++) verify(bool(row>>s.ink[i].x>>s.ink[i].y),"coordinates");
    if(s.m==4) verify((row>>s.s>>s.t>>s.save) && 0<=s.s && s.s<s.t,"long interval");
    row>>ws; verify(row.eof(),"trailing input");
    batch.push_back(s);
 }
 verify(f.eof() && !batch.empty(),"premature input end");
 output.resize(batch.size());
 prepare();
 vector<thread> team;
 for(int j=0;j<jobs;++j) team.emplace_back(worker);
 for(auto &t:team) t.join();
 if(failed) return 2;
 uint32_t one=1;
 verify(*reinterpret_cast<uint8_t*>(&one)==1 && sizeof(uint32_t)==4,"little-endian data");
 ofstream vals(argv[3],ios::binary), words(argv[4],ios::binary);
 verify(bool(vals)&&bool(words),"output files");
 int64_t steps=0,entries=0;
 int saved=0;
 for(const Record &r:output) {
    steps+=r.steps; entries+=r.data[0];
    vals.write(reinterpret_cast<const char*>(r.data.data()),200*4);
    if(!r.transient.empty()) {
       ++saved;
       words<<r.transient<<'\n';
       for(int j:r.other) words<<j<<' ';
       words<<'\n';
    }
 }
 vals.close();words.close();verify(bool(vals)&&bool(words),"output write");
 cout<<"rows "<<output.size()<<" total steps "<<steps<<" total E "<<entries
     <<" saved transients "<<saved<<"\n";
 return 0;
} catch(const exception& e) {cerr<<e.what()<<"\n";return 1;}
