// Finite certificates for translated patches in Langton's ant.
// Standard C++17. No geometrical wraparound and no random or hash predicates.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <tuple>
#include <vector>
using namespace std;
namespace ant {
static void check(bool ok, const char* what) {if (!ok) throw runtime_error(what);}
constexpr int P=104;
constexpr char pattern[]=
"10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static_assert(sizeof(pattern)==P+1);
struct Point {
 int x=0,y=0;
 int h() const {return -x-y;}
 int r() const {return max(abs(x),abs(y));}
 Point operator+(Point q) const {return {x+q.x,y+q.y};}
 Point operator-(Point q) const {return {x-q.x,y-q.y};}
 Point operator*(int k) const {return {k*x,k*y};}
 bool operator==(Point q) const {return x==q.x && y==q.y;}
 bool operator<(Point q) const {return tie(x,y)<tie(q.x,q.y);}
};
constexpr Point step[]={{0,1},{1,0},{0,-1},{-1,0}}, v={-2,-2};
inline int turn(int d,int b){return (d+5-2*b)&3;}
struct Ray {Point root; unsigned odd;};
struct Tile {
 Point delta;
 vector<Ray> rays;
 // The word's 104 reads split into forward rays. The bit mask records
 // the cells toggled an odd number of times along each such ray.
 explicit Tile(int facing) {
   int d=facing; Point p{};
   map<Point,int> freq;
   for(char c:string(pattern)) {freq[p]++; d=turn(d,c-'0'); p=p+step[d];}
   delta=p;
   check(facing==d && abs(p.x)==2 && abs(p.y)==2,"word does not translate");
   int visited=0;
   for(auto e:freq){
     Point q=e.first;
     bool first=true;
     for(int i=1;i<=P;i++)if(freq.count(q-p*i)){first=false;break;}
     if(!first)continue;
     unsigned mask=0;
     for(int i=0;i<=P;i++){
       auto it=freq.find(q+p*i);
       if(it!=freq.end()){
         check(i<31,"ray too wide");
         mask|=unsigned(it->second&1)<<i; visited+=it->second;
       }
     }
     rays.push_back({q,mask});
   }
   check(visited==P,"missing period reads");
 }
};
struct Standard {
 // Two triples of independent 20-bit counters. The replay guard is
 // below 2^20, so no addition can carry between lanes. A leading one
 // in the table index distinguishes all initial histories shorter than ten.
 struct Charge {uint64_t lo=0,hi=0;};
 Charge charge[2048]{};
 array<Tile,4> tile{Tile(0),Tile(1),Tile(2),Tile(3)};
 uint8_t word[P]{},bad[1024]{};
 uint32_t suffix=0;
 Standard(){
   string w(pattern);
   check((w+w).find(w,1)==P,"imprimitive word");
   fill(bad,bad+1024,1);
   for(int i=0;i<P;i++){
     word[i]=uint8_t(w[i]-'0');
     suffix=(suffix<<1)|word[i];
     bad[stoi((w+w).substr(i,10),nullptr,2)]=0;
   }
   check(count(bad,bad+1024,0)==84,"cyclic dictionary");
   for(int len=5;len<=10;++len){
     const int size=1<<len;
     vector<bool> legal(size,false);
     for(int i=0;i<P;i++)legal[stoi((w+w).substr(i,len),nullptr,2)]=true;
     for(int key=size;key<2048;key++)if(!legal[key&(size-1)]){
       auto& cost=len<8?charge[key].lo:charge[key].hi;
       cost|=uint64_t(1)<<(20*((len-5)%3));
     }
   }
   for(int z=0;z<1024;++z)check((charge[1024+z].hi>>40)==bad[z],"window table");
 }
};
const Standard st;
struct Result {
 int E=0;       // least permanent onset, allowing all cyclic phases
 int S=0;       // beginning of a certified full copy of the word
 int defects=0; // length-ten nonfactors, with overlaps
 Point delta{};
 array<int,6> costs{};
};
struct Patch {
 unsigned mask=0;
 vector<Point> sites;
 int height=0,maxX=0,maxY=0;
 explicit Patch(unsigned m=0,int columns=4):mask(m){
   for(int k=0;k<16;k++)if(m&(1u<<k)){
     Point z{k%columns,k/columns};
     sites.push_back(z); height=max(height,-z.h());
     maxX=max(maxX,z.x);maxY=max(maxY,z.y);
   }
 }
};
struct Cut {
 int c=0,delay=0,extra=0,cross=0,all=0,strideV=0;
};
struct Crossing {
 int prev,transverse,dir,phase,last;
 bool matches(const Crossing& z)const{
   return transverse==z.transverse && dir==z.dir && phase==z.phase && last==z.last;
 }
};
struct Visits {
 int last=-1,pre=0,bad=0,all=0;
};
constexpr int R=1024, stride=2*R+5, cap=600000;
static_assert(cap<(1<<20),"window counter overflow");
static inline bool inside(Point p){
 return (unsigned(p.x+R)|unsigned(p.y+R))<2*R;
}
struct Engine {
 vector<uint16_t> board;
 vector<uint8_t> bits;
 vector<Visits> cuts;
 vector<Crossing> log;
 uint16_t stamp=0;
 Engine():board(stride*2*R),bits(cap) {}
 static int index(Point p){return (p.y+R)*stride+p.x+R;}
 bool black(Point p)const{ return inside(p) && board[index(p)]==stamp; }
 // Let A and B be the boards before and after one executed W.
 // The union U of all forward rays starts at this block's reads.
 // Test A(z) == B(z+delta) for EVERY z in U, using A = B xor parity.
 // For y outside [lo,hi] in the direction of travel both boards are white.
 bool permanent(Point end,int d,int lo,int hi) const{
   const auto& tile=st.tile[d];
   Point u=tile.delta, start=end-u;
   for(auto ray:tile.rays){
     unsigned m=ray.odd;
     Point z=start+ray.root;
     for(;(u.y>0?z.y<=hi:z.y>=lo);z=z+u,m>>=1)
       if((black(z)^int(m&1u))!=black(z+u))return false;
     check(m==0,"parity escaped support");
   }
   return true;
 }
 Result run(const Patch& shape,Point anchor){
   if(++stamp==0){fill(board.begin(),board.end(),0);stamp=1;}
   int lo=0,hi=0;
   for(Point s:shape.sites){
     Point z=anchor+s;
     check(inside(z),"seed outside scratch space");
     board[index(z)]=stamp;
     lo=min(lo,z.y);hi=max(hi,z.y);
   }
   Point p{}; int d=0; uint32_t reg=0;
   uint64_t shortCounts=0,longCounts=0;
   for(int i=0;i<cap;i++){
     if(!inside(p))throw runtime_error("trajectory outside scratch space");
     lo=min(lo,p.y);hi=max(hi,p.y);
     uint16_t& cell=board[index(p)];
     int b=(cell==stamp);
     cell=b?0:stamp;
     d=turn(d,b); p=p+step[d];
     bits[i]=uint8_t(b); reg=(reg<<1)|uint32_t(b);
     int key=i>=9?1024+int(reg&1023):int(reg)+(1<<(i+1));
     shortCounts+=st.charge[key].lo;longCounts+=st.charge[key].hi;
     if(reg!=st.suffix || i<P-1)continue;
     int s=i+1-P;
     if(memcmp(bits.data()+s,st.word,P)!=0 || !permanent(p,d,lo,hi))continue;
     int e=s;
     while(e>0 && bits[e-1]==bits[e-1+P])--e;
     check(s-e<P,"earlier aligned copy missed");
     Result out{e,s,int(longCounts>>40),st.tile[d].delta};
     for(int j=0;j<6;++j)
       out.costs[j]=int(((j<3?shortCounts:longCounts)>>(20*(j%3)))&0xfffff);
     return out;
   }
   throw runtime_error("step guard exceeded");
 }
 // Match two oriented cuts at heights c and c+4k, for h=-x-y.
 // Record on arrival: transverse coordinate, facing, periodic phase
 // (or a pre-onset state), and up to nine most recent colours.
 Cut pump(const Result& r,int H,int k) {
   const int width=4*k;
   check(r.E>0 && H>width,"no room for a cut");
   cuts.assign(H+1,Visits{});log.clear();
   Point p{}; int d=0,mu=0;
   int low=0,high=0,t=0;
   uint32_t reg=0;
   // Walk to the end of the last block that might still cross the cuts.
   // The next block, plus every later one, must lie in an outer region.
   do {
     int end=(t==0?r.S+P:t+P);
     low=100000000;high=-low;
     for(;t<end;t++){
       if(t>=r.S){low=min(low,p.h());high=max(high,p.h());}
       if(t==r.E-1)mu=p.h();
       int b=(t<r.S)?bits[t]:st.word[(t-r.S)%P];
       reg=(reg<<1)|unsigned(b);
       d=turn(d,b); Point q=p+step[d];
       int u=p.h(), a=max(u,q.h());
       if(u>=0 && u<H){
         cuts[u].all++;
         if(t<r.E)cuts[u].pre++;
         if(t>=9)cuts[u].bad+=st.bad[reg&1023];
       }
       if(a>=1 && a<=H){
         int phase=t+1<r.E?-1:(t+1-r.S+P)%P;
         int last=int(reg&511)+int(min(t+1,9))*512;
         log.push_back({cuts[a].last,q.x-q.y,d,phase,last});
         cuts[a].last=int(log.size())-1;
       }
       p=q;
     }
     low+=r.delta.h(); high+=r.delta.h();
     check(t<=cap+4*(H+2*R+P)*P,"tail clearance failed");
   }while((r.delta.h()>0 && low<H)||(r.delta.h()<0 && high>=1));
   for(int c=1;c+width<=H;c++){
     if(mu>=c && mu<c+width)continue;
     if(!(high<c||low>=c+width))continue;
     int i=cuts[c].last,j=cuts[c+width].last,n=0;
     while(i>=0 && j>=0 && log[i].matches(log[j])){
       ++n;i=log[i].prev;j=log[j].prev;
     }
     if(!n||i>=0||j>=0)continue;
     Cut result{c,0,0,n,0,k};
     for(int j=c;j<c+width;j++){
        result.delay+=cuts[j].pre;result.extra+=cuts[j].bad;result.all+=cuts[j].all;
     }
     return result;
   }
   return {};
 }
};

// A ray is represented by its first placement with min h in [H,H+4).
struct Catalogue {
 int H;
 vector<Point> transient,block;
 explicit Catalogue(int height):H(height){
   Engine e;
   Result r=e.run(Patch(),{});
   check(r.S==9977&&r.E==9977&&r.delta==v&&r.defects==4542&&r.costs[0]==199,"blank regression");
   Point p{};int d=0;
   for(int i=0;i<r.S+P;i++){
     check(p.h()<H,"cut before blank transient ended");
     (i<r.S?transient:block).push_back(p);
     d=turn(d,e.bits[i]);p=p+step[d];
   }
   sort(transient.begin(),transient.end());
   transient.erase(unique(transient.begin(),transient.end()),transient.end());
 }
 vector<Point> frontier(const Patch& a)const{
   vector<Point> out;
   for(Point z:block)for(Point s:a.sites){
     Point b=z-s;
     int k=(H+a.height-b.h()+3)/4;
     check(k>=1,"frontier normalization");
     b=b+v*k;
     check(H<=b.h()-a.height&&b.h()-a.height<H+4,"bad anchor");
     check(b.x<0&&b.y<0,"radius not affine");
     out.push_back(b);
   }
   sort(out.begin(),out.end());out.erase(unique(out.begin(),out.end()),out.end());
   return out;
 }
 vector<Point> direct(const Patch& a)const{
   vector<Point> out;
   for(Point z:transient)for(Point s:a.sites)out.push_back(z-s);
   for(Point z:block)for(Point s:a.sites)
     for(Point b=z-s;b.h()-a.height<H;b=b+v)out.push_back(b);
   sort(out.begin(),out.end());out.erase(unique(out.begin(),out.end()),out.end());
   return out;
 }
};
struct Witness {
 int value=-1;
 unsigned m=0;
 Point b{};
 void add(int n,unsigned mask,Point q){
   if(n>value || (n==value&&tie(mask,q)<tie(m,b))){value=n;m=mask;b=q;}
 }
 void merge(const Witness& w){if(w.value>=0)add(w.value,w.m,w.b);}
 string str()const{ostringstream out;out<<value<<','<<m<<','<<b.x<<','<<b.y;return out.str();}
};
struct Stats {
 long long near=0,rays=0,extra=0,steps=0,miss=0;
 map<int,long long> slopes,allSlopes;
 map<tuple<int,int,int>,Witness> radii;
 Witness onset,defects,enclosed;
 array<Witness,6> factors{};
 void add(const Patch& a,Point b,Result r,Cut cut={},bool extraSeed=false){
   steps+=r.S+P;
   if(cut.c){rays++;slopes[cut.delay]++;allSlopes[cut.all]++;}
   else{near++;if(extraSeed)extra++;}
   onset.add(r.E,a.mask,b);defects.add(r.defects,a.mask,b);
   for(int j=0;j<6;++j)factors[j].add(r.costs[j],a.mask,b);
   if(a.maxX<=3&&a.maxY<=3&&b.x+a.maxX<=3&&b.y+a.maxY<=3&&b.x>=-3&&b.y>=-3){
     enclosed.add(r.E,a.mask,b);
   }
   radii[{cut.strideV,cut.delay,b.r()}].add(r.E,a.mask,b);
 }
 void merge(const Stats& w){
   near+=w.near;rays+=w.rays;extra+=w.extra;steps+=w.steps;miss+=w.miss;
   for(auto s:w.slopes)slopes[s.first]+=s.second;
   for(auto s:w.allSlopes)allSlopes[s.first]+=s.second;
   for(auto s:w.radii)radii[s.first].merge(s.second);
   onset.merge(w.onset);defects.merge(w.defects);enclosed.merge(w.enclosed);
   for(int j=0;j<6;++j)factors[j].merge(w.factors[j]);
 }
 string report()const{
   ostringstream z;
   z<<"direct="<<near<<" extra="<<extra<<" rays="<<rays<<" steps="<<steps<<" missing="<<miss;
   z<<"\nslopes:";for(auto s:slopes)z<<" "<<s.first<<":"<<s.second;
   z<<"\nfull strip visits:";for(auto s:allSlopes)z<<" "<<s.first<<":"<<s.second;
   z<<"\nmax E (base) "<<onset.str()<<" max N10 "<<defects.str()<<" same box "<<enclosed.str();
   return z.str();
 }
};
string detail(unsigned mask,Point b,Result r,Cut cut) {
 ostringstream z;
 z<<mask<<','<<b.x<<','<<b.y<<','<<r.E<<','<<r.S<<','<<r.defects<<','<<r.delta.x<<','<<r.delta.y<<','<<cut.c<<','<<cut.delay<<','<<cut.extra<<','<<cut.cross<<','<<cut.all<<','<<cut.strideV;
 return z.str();
}
const char* heading="mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k";
struct Settings {
 int H=256,lastH=1024,workers=4,begin=1,end=65535;
 string mode="rays",folder,group="4x4";
 bool save=false;
};
int cols(const string& g){
 if(g=="3x5")return 3;
 if(g=="5x3")return 5;
 if(g=="1x12")return 1;
 if(g=="2x6")return 2;
 if(g=="6x2")return 6;
 if(g=="12x1")return 12;
 return 4;
}
bool accept(unsigned m,const string& g){
 const int w=cols(g);
 if(w==3||w==5){
   if(m>=32768||!(m&((1u<<w)-1)))return false;
   Patch a(m,w);
   if(a.sites.size()!=7||a.maxX!=w-1||a.maxY!=15/w-1)return false;
   bool x0=false;
   for(Point z:a.sites)if(z.x==0)x0=true;
   if(!x0)return false;
   set<Point> connected{a.sites.front()};
   for(int i=0;i<6;i++)for(Point z:a.sites)
     for(Point d:step)if(connected.count(z+d))connected.insert(z);
   return connected.size()==7;
 }
 if(w!=4){
   if(m>=4096 || !(m&((1u<<w)-1)))return false;
   Patch a(m,w);
   bool x0=false;
   for(Point z:a.sites)if(z.x==0)x0=true;
   if(!x0)return false;
   // Exact short dimension, and long dimension strictly beyond 4.
   return w<=2?(a.maxX==w-1 && a.maxY>=4):(a.maxY==12/w-1 && a.maxX>=4);
 }
 if(!(m&15)||!(m&0x1111))return false;
 if(g=="4x4")return true;
 if(g=="3x3")return (m&0xf888)==0;
 if(g=="tri")return m==7||m==273||m==19||m==35||m==49||m==50;
 throw runtime_error("unknown group");
}
void one(const Settings& opt,const Catalogue& cat,Engine& e,unsigned mask,Stats& s,ostream& rare,ostream* rows) {
 Patch a(mask,cols(opt.group));
 if(opt.mode!="direct")for(Point base:cat.frontier(a)){
   // The 0x4238 exception is selected by its v-orbit, not by its answer.
   // Any positive subdivision works if every resulting check succeeds.
   const int k=(cols(opt.group)==4 && mask==0x4238 && base.x-base.y==-29 && base.x%2==0)?10:1;
   for(int j=0;j<k;j++)for(Point b=base+v*j;;b=b+v*k){
     int h=b.h()-a.height;
     auto r=e.run(a,b);auto c=e.pump(r,h,k);
     if(c.c){
       s.add(a,b,r,c);
       if(rows)*rows<<detail(mask,b,r,c)<<'\n';
       break;
     }
     if(h>=opt.lastH){
       s.miss++;rare<<detail(mask,b,r,c)<<'\n';break;
     }
     s.add(a,b,r,{},true);
   }
 }
 if(opt.mode!="rays")for(Point b:cat.direct(a))s.add(a,b,e.run(a,b));
}
void files(const Settings& opt, const Stats& s){
 ofstream f(opt.folder+"/radii.csv");check(bool(f),"radii open");
 f<<"k,delay,radius,E,mask,bx,by\n";
 for(auto w:s.radii)f<<get<0>(w.first)<<','<<get<1>(w.first)<<','<<get<2>(w.first)<<','<<w.second.str()<<'\n';
 f.close();check(bool(f),"radii write");
 ofstream summary(opt.folder+"/summary.txt");summary<<s.report()<<'\n';
 summary.close();check(bool(summary),"summary write");
}
int compute(const Settings& opt){
 Catalogue cat(opt.H);
 vector<unsigned> masks;
 for(int m=opt.begin;m<=opt.end;m++)if(accept(m,opt.group))masks.push_back(m);
 check(!masks.empty(),"no masks");
 cout<<"mode="<<opt.mode<<" H="<<opt.H<<" masks="<<masks.size()<<" workers="<<opt.workers<<endl;
 atomic<size_t> completed{0};
 atomic<bool> fault{false};
 const auto start=chrono::steady_clock::now();
 vector<thread> team;
 vector<Stats> results(opt.workers);
 for(int k=0;k<opt.workers;k++)team.emplace_back([&,k](){
   unsigned mask=0;
   try{
     Engine e;
     string suffix=to_string(k)+".csv";
     ofstream rare(opt.folder+"/unresolved-"+suffix);
     ofstream data(opt.folder+"/stats-"+suffix);
     ofstream factors(opt.folder+"/factors-"+suffix);
     factors<<"mask";
     for(int r=5;r<=10;++r)factors<<",n"<<r<<",x"<<r<<",y"<<r;
     factors<<'\n';
     ofstream ray;
     if(opt.save){ray.open(opt.folder+"/rays-"+suffix);check(bool(ray),"ray output");ray<<heading<<'\n';}
     check(bool(rare)&&bool(data)&&bool(factors),"output folder must exist");
     rare<<heading<<'\n';
     data<<"mask,direct,extra,rays,steps,missing,maxE,mE,xE,yE,maxD,mD,xD,yD,slopes\n";
     for(size_t j=k;j<masks.size()&&!fault;j+=opt.workers){
       mask=masks[j];Stats s;
       one(opt,cat,e,mask,s,rare,opt.save?&ray:nullptr);
       data<<mask<<','<<s.near<<','<<s.extra<<','<<s.rays<<','<<s.steps<<','<<s.miss<<','<<s.onset.str()<<','<<s.defects.str()<<',';
       for(auto v:s.slopes)data<<v.first<<':'<<v.second<<' ';
       data<<'\n';
       factors<<mask;
       for(auto z:s.factors)factors<<','<<z.value<<','<<z.b.x<<','<<z.b.y;
       factors<<'\n';
       results[k].merge(s);
       size_t n=++completed;
       if(n%1000==0||n==masks.size()){
         double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
         cout<<n<<"/"<<masks.size()<<"  "<<sec<<" s"<<endl;
       }
       if((j/opt.workers)%64==0){rare.flush();data.flush();if(opt.save)ray.flush();}
     }
     data.close();rare.close();factors.close();if(opt.save)ray.close();
     check(bool(data)&&bool(rare)&&bool(factors)&&(!opt.save||bool(ray)),"result write error");
   }catch(const exception& ex){
     fault=true;cerr<<"mask "<<mask<<": "<<ex.what()<<endl;
   }
 });
 for(auto& w:team)w.join();
 check(!fault&&completed==masks.size(),"incomplete census");
 Stats all;for(auto& r:results)all.merge(r);
 files(opt,all);
 cout<<all.report()<<endl;return all.miss?2:0;
}
} // namespace ant
#ifndef ANT_NO_MAIN
int main(int argc,char**argv){
 using namespace ant;
 try{
   Settings opt;
   for(int i=1;i<argc;i++){
     string key=argv[i];
     if(key=="--save"){opt.save=true;continue;}
     check(i+1<argc,"missing argument");
     string val=argv[++i];
     if(key=="--out")opt.folder=val;
     else if(key=="--mode")opt.mode=val;
     else if(key=="--group")opt.group=val;
     else if(key=="--H")opt.H=stoi(val);
     else if(key=="--limit")opt.lastH=stoi(val);
     else if(key=="--threads")opt.workers=stoi(val);
     else if(key=="--begin")opt.begin=stoi(val);
     else if(key=="--end")opt.end=stoi(val);
     else throw runtime_error("unknown option "+key);
   }
   check(opt.H>0&&opt.lastH>=opt.H&&opt.lastH<=1600,"height range");
   check(opt.workers>0&&opt.workers<=64&&opt.begin>0&&opt.end>=opt.begin&&opt.end<=65535,"range");
   check(!opt.folder.empty()&&(opt.mode=="rays"||opt.mode=="direct"||opt.mode=="both"),"need --out and valid mode");
   return compute(opt);
 }catch(const exception& ex){cerr<<"fatal: "<<ex.what()<<endl;return 1;}
}
#endif

