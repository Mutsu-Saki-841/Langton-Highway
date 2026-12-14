// All-coordinate two-site search. C++17, no input tables.
// See PAIR.md for the mathematical certificate. A triggered guard is an error.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <exception>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <tuple>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
namespace pairmax {
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int P=104,L=20,MASK=(1<<L)-1, W0=9977, T0=W0+30*P;
constexpr int D=4096, O=D/2*(D+1), guard=2000000;
constexpr int turn[]={D,1,-D,-1};
using U=uint64_t;
void need(bool a,const string& s){if(!a)throw runtime_error(s);}
int X(int z){return (z&(D-1))-D/2;}
int Y(int z){return (z>>12)-D/2;}
int point(int a,int b){
 if(a<=-D/2||a>=D/2-1||b<=-D/2||b>=D/2-1)throw runtime_error("coordinate guard");
 return O+a+b*D;
}
string fmt(int z){return to_string(X(z))+" "+to_string(Y(z));}
struct Seed{
 int p=0,q=0; // 0 denotes absent, O denotes the origin
 string str()const{return (p?fmt(p):"0 0")+" "+(q?fmt(q):"0 0");}
};
struct Shift{
 int x=0,y=0,sites=0; // increment 2(x,y), bit 1 moves p and bit 2 moves q
 int f(int z)const{return X(z)*x+Y(z)*y;}
 int move(int z,int n)const{return point(X(z)+2*n*x,Y(z)+2*n*y);}
 Seed act(Seed s,int n)const{
   if(sites&1)s.p=move(s.p,n);
   if(sites&2)s.q=move(s.q,n);
   return s;
 }
 string str()const{return to_string(x)+" "+to_string(y)+" "+to_string(sites);}
};
struct Cut{
 Shift a; int c=0;
 int live()const{return c!=0;}
 string str()const{return a.str()+" "+to_string(c);}
};
struct Key{
 Seed s;Cut i,j;
 auto values()const{return make_tuple(s.p,s.q,i.c,i.a.x,i.a.y,i.a.sites,j.c,j.a.x,j.a.y,j.a.sites);}
 bool operator<(const Key& k)const{return values()<k.values();}
 string str()const{return s.str()+" "+i.str()+" "+j.str();}
};
struct Match{int a,b;}; // [a,b) maximal finite match of length >=20
uint8_t table[1<<L];
void language(){
 need(sizeof(W)==105,"wrong word");
 for(int k=1;k<=L;k++)for(int p=0;p<P;p++){
   int u=0;
   for(int j=0;j<k;j++)u=2*u+W[(p+j)%P]-48;
   for(int a=u;a<=MASK;a+=1<<k){
      if(k==L)need(table[a]<L,"nonunique phase");
      table[a]=uint8_t(k==L?L+p:k);
   }
 }
}
struct Sim{
 vector<uint8_t> field;
 vector<int> pos,marks,fresh; // positions, positions of marks, times first read
 vector<Match> matches;
 array<int,L> cost{};
 vector<uint8_t> used;
 int E=0,end=0,U0=0;
 Shift tail;
 explicit Sim():field(D*D),used(2*D+100) {
    pos.reserve(100000);marks.reserve(100000);matches.reserve(10000);
 }
 bool safe(int n,int z,int d,int periods,int margin,Seed s){
   const int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
   Shift f{dx[d]+dx[(d+3)%4],dy[d]+dy[(d+3)%4],2};
   int lim=f.f(z)-margin;
   if((s.p&&f.f(s.p)>=lim)||(s.q&&f.f(s.q)>=lim))return false;
   for(int t=0;t<n-P*periods;t++)if(f.f(pos[t])>=lim)return false;
   tail=f;
   return true;
 }
 // parent=0: stop after three clean periods. parent=1: use seven and
 // continue through one more period for the partition. parent=2: blank.
 template<int parent,bool mark>void run(Seed s){
   if(s.p)field[s.p]=1;
   if(s.q){if(!s.p||s.q==s.p)throw runtime_error("repeated site");field[s.q]=1;}
   constexpr int laps=parent?7:3;
   int z=O,h=0,d=0,prev=-1;
   unsigned code=0;
   pos.clear();marks.clear();fresh.clear();matches.clear();
   if(mark)marks.push_back(O);
   int buckets[L]={};
   U0=0;
   int stop=guard;
   for(int i=0;;i++){
     if(i>=guard||z<D||z>=D*D-D||(z&(D-1))==0||(z&(D-1))==D-1)
        throw runtime_error("unclosed walk "+s.str()+" t="+to_string(i));
     pos.push_back(z);
     int old=field[z],b=old&1;
     if(parent&&old<2)fresh.push_back(i);
     field[z]=uint8_t(3-b);
     h=(h+1+2*b)&3;z+=turn[h];
     code=(2*code+unsigned(b))&MASK;
     int a=table[code];
     if(i<L-1)a=min(i+1,a);
     bool follows=d>=L && a==(prev==L+P-1?L:prev+1);
     if(follows)++d;
     else{
       if(mark&&i>=L)marks.push_back(pos[i-L+2]);
       if(d>=L)matches.push_back({i-d,i});
       if(a<L){++buckets[a];d=0;}else d=L;
     }
     prev=a;
     if(i+1==stop)break;
     if(a==P && d>=laps*P && !U0 && (parent!=2||i+1==T0)
          &&safe(i+1,z,h,laps,parent?20:0,s)){
       U0=i+1;
       if(!parent)break;
       stop=U0+P;
     }
     if(parent==2&&i+1>T0+P)throw runtime_error("blank");
   }
   end=int(pos.size());E=end-d;
   if(E<0 || d<laps*P || !U0 || (parent&&end!=U0+P))throw runtime_error("tail");
   if(mark&&E&&marks.back()!=pos[E+1])throw runtime_error("last mark");
   if(parent==2&&E!=W0)throw runtime_error("entry");
   int pref=0;
   for(int j=1;j<L;j++){pref+=buckets[j-1];cost[j]=pref-j+1;}
   if((s.p&&field[s.p]<2)||(s.q&&field[s.q]<2))throw runtime_error("missed site");
   for(int p:pos)field[p]=0;
   if(s.p)field[s.p]=0;
   if(s.q)field[s.q]=0;
 }
 Cut cut(Seed s,Shift a){
   if(!a.sites)return {};
   int left=0,right=D;
   auto add=[&](int z,int bit){
     if(z){
       if(a.sites&bit)right=min(right,a.f(z));else left=max(left,a.f(z));
     }
   };
   add(s.p,1);add(s.q,2);
   if(right==D||left>=right)throw runtime_error("invalid outward gap "+s.str()+" / "+a.str());
   if(right-left<15)return {};
   int l=left+1,r=right+9;
   fill(used.begin()+l,used.begin()+r+1,uint8_t(0));
   for(int p:marks){
     int z=a.f(p);
     if(l<=z&&z<=r)used[z]=1;
   }
   int run=0;
   for(int z=l;z<=r;z++){
      run=used[z]?0:run+1;
      if(run>=24)return {a,z-13};
   }
   return {};
 }
 bool grows(Match w,Cut t)const{
   if(!t.live()||w.b-w.a<L+1)return false;
   int a=pos[w.a==0?0:w.a+1],b=pos[w.b-18];
   bool cross=(t.a.f(a)<t.c)!=(t.a.f(b)<t.c);
   if(cross&&w.b-w.a<125)throw runtime_error("short crossing");
   return cross;
 }
};
struct Row{int r,y,p;};
struct Curve{
 Key key{};
 int h=0,a=0;
 vector<Row> w;
 void make(Key k,int slope,int intercept,vector<int>& lengths){
   h=slope;a=intercept;key=k;w.clear();
   int y=a+L*h;
   for(int l:lengths)y-=l+1-L;
   if(y<0)throw runtime_error("negative defect");
   w.push_back({L,y,h+int(lengths.size())});
   sort(lengths.begin(),lengths.end());
   for(int l:lengths){
      Row u=w.back();
      if(l+1==u.r)--w.back().p;
      else w.push_back({l+1,u.y+(l+1-u.r)*u.p,u.p-1});
   }
   if(w.back().p!=h||w.back().y!=a+w.back().r*h)throw runtime_error("curve mismatch");
 }
 bool covers(const Curve& other)const{
   if(h<other.h||w.front().y<other.w.front().y||(h==other.h&&a<other.a))return false;
   size_t j=0;
   for(Row p:other.w){
      while(j+1<w.size()&&w[j+1].r<=p.r)++j;
      Row q=w[j];if(int64_t(q.y)+int64_t(p.r-q.r)*q.p<p.y)return false;
   }
   return true;
 }
};
struct Peak{
 int y=-1;Key key{};
 void offer(int v,Key k){
   if(v>y||(v==y&&k<key)){y=v;key=k;}
 }
};
struct Envelope{
 array<Peak,L> small{};
 vector<Curve> curves;
 int floor=-1;
 vector<int> lengths;
 Curve z;
 void store(const Curve& c){
   for(auto& f:curves)if(f.covers(c)){
      if(c.key<f.key&&c.covers(f))f=c;
      return;
   }
   curves.erase(remove_if(curves.begin(),curves.end(),[&](const Curve& f){return c.covers(f);}),curves.end());
   floor=max(floor,c.w.front().y);curves.push_back(c);
 }
 void push(const Sim& sim,Key k){
   if(sim.E>=small[5].y)
     for(int r=5;r<L;r++)small[r].offer(sim.cost[r],k);
   int h=0,a=sim.E;
   if(!k.i.live()&&sim.E<floor)return;
   lengths.clear();
   for(Match w:sim.matches){
     int l=w.b-w.a;
     if(sim.grows(w,k.i)||sim.grows(w,k.j)){++h;a-=l+1;}
     else lengths.push_back(l);
   }
   if(a+L*h<floor){
     for(auto &c:curves)if(c.h>=h&&c.w.front().y>=a+L*h)return;
   }
   z.make(k,h,a,lengths);store(z);
 }
 void merge(const Envelope& b){
   for(int r=5;r<L;r++)if(b.small[r].y>=0)small[r].offer(b.small[r].y,b.small[r].key);
   for(auto& c:b.curves)store(c);
 }
 void output(ostream& out,int m)const{
   for(int k=5;k<L;k++)if(small[k].y>=0)
     out<<"S "<<m<<" "<<k<<" "<<small[k].y<<" "<<small[k].key.str()<<'\n';
   for(auto& c:curves){
      out<<"C "<<m<<" "<<c.key.str()<<" "<<c.h<<" "<<c.a<<" "<<c.w.size();
      for(Row r:c.w)out<<" "<<r.r<<" "<<r.y<<" "<<r.p;
      out<<'\n';
   }
 }
};

struct Parent{int z,t;bool remote;};
struct Stat{
 U templates[3]{},steps=0,parents=0,ignored=0;
 int max_entry=0,raydepth=0,corner=0;
 U types[5]{}; // fixed, co-moving, slab, late ray, late double
 void plus(const Stat& b){
   for(int j=0;j<=2;j++)templates[j]+=b.templates[j];
   for(int j=0;j<5;j++)types[j]+=b.types[j];
   parents+=b.parents;steps+=b.steps;ignored+=b.ignored;
   max_entry=max(max_entry,b.max_entry);corner=max(corner,b.corner);raydepth=max(raydepth,b.raydepth);
 }
 string str()const{
   ostringstream out;
   out<<"parents "<<parents<<" types";
   for(auto u:types)out<<" "<<u;
   out<<" templates";
   for(auto u:templates)out<<" "<<u;
   out<<" steps "<<steps<<" maxBaseE "<<max_entry<<" ray "<<raydepth<<" corner "<<corner;
   return out.str();
 }
};
Shift blank{-1,-1,1};
struct Item{int type;Seed s;Shift i,j;};
struct Partition{
 vector<Item> tasks;

 string summary;
 Key root;
 void make(Sim& sim,Parent p){
   tasks.clear();
   Seed base{p.z,0};
   sim.run<1,true>(base);
   need(sim.pos.at(p.t)==p.z,"parent first read");
   int U0=sim.U0;
   Cut g=p.remote?sim.cut(base,blank):Cut{};
   need(bool(g.live())==p.remote,"missing parent cut");
   root={base,g,{}};
   int count[5]{};
   U hash=14695981039346656037ULL;
   for(int t:sim.fresh){
     if(t<=p.t)continue;
     int y=sim.pos[t];Seed s{p.z,y};
     need(y!=p.z,"first was not fresh");
     for(unsigned char c:to_string(t)+" "+fmt(y)+"\n"){
       hash^=c;hash*=1099511628211ULL;
     }
     int h=blank.f(y),type=0;
     Shift a{},b{};
     if(!p.remote){
       if(t>=U0){a=sim.tail;type=3;}
     }else if(h>=g.c&&h<g.c+4){
       need(t<U0,"terminal crossing in middle");
       type=2;
       a=blank;b=blank;b.sites=3;
     }else{
       a=blank;
       if(h>=g.c+4){a.sites=3;type=1;}
       if(t>=U0){b=sim.tail;type=4;}
     }
     ++count[type];tasks.push_back({type,s,a,b});
   }
   need(count[3]+count[4]==22,"tail census");
   ostringstream o;
   o<<p.t<<" "<<fmt(p.z)<<" "<<sim.E<<" "<<U0<<" "<<g.c;
   for(int a:count)o<<" "<<a;
   o<<" "<<hash;
   summary=o.str();
 }
};
using Distribution=map<tuple<int,int,int,int>,U>;
Distribution totalDist;
struct Search{
 Sim sim;Partition part;
 Distribution dist;
 ostringstream plan;
 void record(int mass,Cut a,Cut b){
   int x=0,y=0;
   if(a.c)for(auto w:sim.matches){
      if(sim.grows(w,a))++x;
      if(b.c&&sim.grows(w,b))++y;
   }
   if((a.c&&!x)||(b.c&&!y))throw runtime_error("essential but unobserved gap");
   if(y>x)swap(x,y);
   ++dist[make_tuple(mass,sim.E,x,y)];
 }
 Stat stats;
 Envelope one,two;
 void pointcase(Seed s){
    sim.run<0,false>(s);
    stats.steps+=sim.end;
    take(s,{},{});
 }
 void take(Seed s,Cut a,Cut b){
    ++stats.templates[a.live()+b.live()];
    record(2,a,b);
    stats.max_entry=max(stats.max_entry,sim.E);
    two.push(sim,{s,a,b});
 }
 void ray(Seed s,Shift a){
   for(int j=0;j<=600;j++){
     Seed y=a.act(s,j);sim.run<0,true>(y);stats.steps+=sim.end;
     auto cut=sim.cut(y,a);
     take(y,cut,{});
     if(cut.live()){plan<<" "<<j<<" "<<cut.c;stats.raydepth=max(stats.raydepth,j);return;}
   }
   throw runtime_error("open ray "+s.str()+" / "+a.str());
 }
 void quadrant(Seed s,Shift a,Shift b){
   for(int k:{0,8,16,32,64,128,256,512}){
     Seed v=b.act(a.act(s,k),k);
     sim.run<0,true>(v);stats.steps+=sim.end;
     auto x=sim.cut(v,a),y=sim.cut(v,b);
     if(!x.live()||!y.live()){++stats.ignored;continue;}
     stats.corner=max(stats.corner,k);
     plan<<" "<<k<<" "<<x.c<<" "<<y.c;
     take(v,x,y);
     for(int i=0;i<k;i++)ray(a.act(s,i),b);
     Seed q=a.act(s,k);
     for(int j=0;j<k;j++)ray(b.act(q,j),a);
     return;
   }
   throw runtime_error("open corner "+s.str()+" / "+a.str()+" / "+b.str());
 }
 void dojob(Parent p){
   stats=Stat{};stats.parents=1;
   plan.str("");plan.clear();
   part.make(sim,p);one.push(sim,part.root);record(1,part.root.i,{});
   for(auto& task:part.tasks){
     ++stats.types[task.type];
     try{
       if(!task.i.sites)pointcase(task.s);
       else if(!task.j.sites)ray(task.s,task.i);
       else quadrant(task.s,task.i,task.j);
     }catch(exception& e){throw runtime_error("first t="+to_string(p.t)+" type="+to_string(task.type)+" "+e.what());}
   }
 }
};
vector<Parent> parents;
vector<string> rows;
Envelope best1,best2;
mutex barrier;
Stat total;
atomic<int> upcoming{0},done{0};
atomic<bool> failure{false};
int upto;
chrono::steady_clock::time_point began;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-began).count();}
void worker(){
 auto w=make_unique<Search>();
 try{
   while(!failure){
     int i=upcoming++;
     if(i>=upto)break;
     w->dojob(parents[i]);
     ostringstream line;
     line<<"P "<<i<<" "<<w->part.summary<<"\nR "<<i<<" "<<w->stats.str()<<"\n";
     line<<"Q "<<i<<w->plan.str()<<"\n";
     rows[i]=line.str();
     lock_guard<mutex> gate(barrier);
     total.plus(w->stats);
     int n=++done;
     if(n%50==0||parents[i].remote)
       cerr<<"done="<<n<<" last="<<i<<" elapsed="<<elapsed()<<" "<<total.str()<<endl;
   }
   lock_guard<mutex> gate(barrier);
   best1.merge(w->one);best2.merge(w->two);
   for(auto &[k,n]:w->dist)totalDist[k]+=n;
 }catch(exception& e){
   failure=true;
   lock_guard<mutex> gate(barrier);
   cerr<<"FAIL "<<e.what()<<endl;
 }
}
void prepare(){
 language();
 Sim root;
 root.run<2,true>({});
 need(root.tail.x==-1&&root.tail.y==-1,"blank heading");
 int rays=0;
 for(int i:root.fresh){
   int z=root.pos[i];parents.push_back({z,i,i>=T0});
   if(i>=T0)++rays;
 }
 need(rays==22,"blank partition");
 best1.push(root,{{},{},{}});
 best2.push(root,{{},{},{}});
 rows.resize(parents.size());
 cerr<<"parents="<<parents.size()<<" fixed="<<parents.size()-rays<<" rays="<<rays<<endl;
}
int driver(int argc,char**argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 prepare();
 if(argc==2&&string(argv[1])=="map"){
   Search s;
   for(auto p:parents){s.part.make(s.sim,p);cout<<s.part.summary<<'\n';}
   return 0;
 }
 if(argc<3){cerr<<"usage: pair OUTPUT JOBS [first limit]  or pair map"<<endl;return 1;}
 int threads=stoi(argv[2]);int lo=argc>3?stoi(argv[3]):0;
 upto=argc>4?stoi(argv[4]):int(parents.size());
 need(threads>0&&threads<=32&&lo>=0&&lo<upto&&upto<=int(parents.size()),"bounds");
 began=chrono::steady_clock::now();
 upcoming=lo;
 vector<thread> pool;
 for(int i=0;i<threads;i++)pool.emplace_back(worker);
 for(auto& t:pool)t.join();
 if(failure||done!=upto-lo)return 2;
 ofstream file(argv[1],ios::binary);need(bool(file),"output");
 file<<"PART "<<lo<<" "<<upto<<" "<<parents.size()<<"\n";
 for(int j=lo;j<upto;j++)file<<rows[j];
 best1.output(file,1);best2.output(file,2);
 for(auto &[k,n]:totalDist){
    auto [m,e,x,y]=k;
    file<<"G "<<m<<" "<<e<<" "<<x<<" "<<y<<" "<<n<<"\n";
 }
 file<<"OK "<<total.str()<<"\n";file.close();need(bool(file),"flush");
 cerr<<"OK "<<total.str()<<" elapsed="<<elapsed()<<endl;
 return 0;
}
}
int main(int argc,char**argv){try{return pairmax::driver(argc,argv);}catch(exception& e){cerr<<e.what()<<endl;return 3;}}
