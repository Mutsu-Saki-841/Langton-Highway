// Independent check of the all-coordinate at-most-two-site bounds.
// Consumes only the integer partition hints and the asserted entry counts.
// Does not consume the generator's maxima, match lengths or envelope choices.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <exception>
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
namespace audit {
using namespace std;
using Wide=int64_t;
using Freq=map<tuple<int,int,int,int>,Wide>;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
void require(bool p,const string& msg){if(!p)throw logic_error(msg);}
constexpr int side=4096,z0=(side+1)*(side/2);
constexpr int moves[]={side+1,side-1,-side-1,-side+1}; // E,N,W,S
// Store (u=x+y,v=x-y). Heading 0 east, 1 north.
int u(int z){return z/side-side/2;}
int v(int z){return z%side-side/2;}
int get(int x,int y){
 if(abs(x+y)>=side/2-1||abs(x-y)>=side/2-1)throw logic_error("position");
 return z0+side*(x+y)+x-y;
}
string xy(int z){return to_string((u(z)+v(z))/2)+" "+to_string((u(z)-v(z))/2);}
int height(int z,int f){
 switch(f){
 case 1:return u(z);
 case -1:return -u(z);
 case 2:return v(z);
 case -2:return -v(z);
 default:throw logic_error("axis");
 }
}
int stride(int f){return (f<0?-4:4)*(abs(f)==1?side:1);}
int axis(int direction){
 // W at phase zero moves forward and to the left.
 const int modes[]={1,-2,-1,2};return modes[direction];
}
struct Pair{int x,y;};
struct Move {
 int f=0,which=0;
 Pair apply(Pair z,int n)const{
   auto shift=[&](int w){
     int a=height(w,f)+4*n;
     if(!w||abs(a)>=side/2-1)throw logic_error("gap moves outside guard");
     return w+n*stride(f);
   };
   return {(which&1)?shift(z.x):z.x,(which&2)?shift(z.y):z.y};
 }
};
struct Plane {
 Move a{};int c=0;
 void initial(Pair k)const{
   if(!c){require(!a.which,"missing cut");return;}
   require(c>=11&&a.which,"origin on wrong side");
   for(int i:{1,2}){
     int z=i==1?k.x:k.y;
     if(!z){require(!(a.which&i),"absent site");continue;}
     int t=height(z,a.f);
     if(a.which&i)require(t>=c+4,"initial right");
     else require(t<=c-11,"initial left");
   }
 }
 int sideOf(int pos)const{
   if(!c)return 0;
   int d=height(pos,a.f)-c;
   if(d<=-11)return 0;
   if(d>=14)return 1;
   throw logic_error("contaminated cut");
 }
 string desc()const{return to_string(a.f)+" "+to_string(a.which)+" "+to_string(c);}
};
struct Hint{
 int moment,p,e,t,c;array<int,5> types;uint64_t hash;
 string instructions;
};
struct Trie {int go[2]{},len[2]{};} trie[2400];
// len=-1 means extend the actual length, even beyond the remembered 20 letters.
int zeroEnd;
void makeTrie(){
 map<string,int> v;
 for(int i=0;i<=20;i++)for(int j=0;j<104;j++){
    string w=(W+W).substr(j,i);
    if(!v.count(w)){int p=int(v.size());v.emplace(w,p);}
 }
 require(v.size()<2400&&v[""]==0&&W.size()==104,"language");
 int count=0;
 for(auto &[s,j]:v){
   if(s.size()==20)++count;
   for(int c=0;c<=1;c++){
     string t=s+char(48+c);
     bool ok=(W+W).find(t)!=string::npos;
     while(!v.count(t))t.erase(t.begin());
     trie[j].go[c]=v.at(t);
     trie[j].len[c]=ok?-1:int(t.size());
   }
 }
 require(count==104,"ambiguous");
 zeroEnd=v.at(W.substr(84));
}

struct State {
 vector<int8_t> grid;
 vector<int> pos,unseen,finite;
 int E=0,fore=0;
 int slopes[2]{},power=0;
 Wide intercept=0,steps=0;
 int shortfall[21]{};
 explicit State():grid(side*side){pos.reserve(150000);finite.reserve(5000);}
 bool lock(Pair seed,int t,int z,int h,int copies,int margin){
   int f=axis(h),floor=height(z,f)-margin;
   if((seed.x&&height(seed.x,f)>=floor)||(seed.y&&height(seed.y,f)>=floor))return false;
   for(int i=0;i<t-104*copies;i++)
      if(height(pos[i],f)>=floor)return false;
   fore=f;
   return true;
 }
 // For a parent, target ends exactly one period after the start of the
 // supplied late tail. For a child use four entire verified clean periods.
 template<bool parent>void walk(Pair seed,Plane A,Plane B,int target=0){
    A.initial(seed);B.initial(seed);
    if(A.c&&B.c&&abs(A.a.f)==abs(B.a.f)){
       if(A.a.f==B.a.f)
           require(A.a.which!=B.a.which,"duplicated direction");
       else require((A.a.which&B.a.which)==0,"conflicting directions");
    }
    int p=seed.x,q=seed.y;
    if(q&&(!p||p==q))throw logic_error("invalid seed");
    if(p)grid[p]=1;
    if(q)grid[q]=1;
    int counts[21]{};
    int z=z0,h=1,state=0,l=0,left=0,right=0;
    int first=-1,second=-1;
    finite.clear();pos.clear();unseen.clear();
    power=slopes[0]=slopes[1]=0;intercept=0;
    int t=0,previous=0,n21=0;
    for(;;){
       if(z<side||z>=side*side-side||z%side==0||z%side==side-1||t>=2000000)
         throw runtime_error("checker guard");
       int old=grid[z];
       if(parent&&old<2)unseen.push_back(t);
       if(old==1){
         if(z==p)first=t;
         if(z==q)second=t;
       }
       int read=old==1||old==2;
       grid[z]=read?3:2;
       pos.push_back(z);
       h=(h+3+2*read)&3;
       z+=moves[h];
       auto next=trie[state];
       state=next.go[read];
       int len=next.len[read];
       if(len==-1&&l>=20)++l;
       else{
           bool change=false;
           if(t>=20){
              ++n21;
              previous=t-19;
              if(A.c||B.c){
                 int a=A.sideOf(pos[t-18]),b=B.sideOf(pos[t-18]);
                 if(a!=left){++slopes[0];change=true;}
                 if(b!=right){++slopes[1];change=true;}
                 left=a;right=b;
              }
           }
           if(change){
              if(l<125)throw logic_error("cut in short word");
              ++power;intercept-=l+1;
           }else if(l>=20)finite.push_back(l);
           l=len==-1?l+1:len;
       }
       ++counts[min(20,l)];
       ++t;
       if(parent){
          if(t==target){
             require(l>=832&&state==zeroEnd&&lock(seed,t,z,h,8,24),"bad parent tail");
             break;
          }
       }else if(l>=416&&state==zeroEnd&&lock(seed,t,z,h,4,0))break;
    }
    if(p&&first<0)throw logic_error("missed first cell");
    if(q&&second<=first)throw logic_error("wrong visit order");
    if((A.c&&!slopes[0])||(B.c&&!slopes[1]))throw logic_error("empty parameter");
    for(int k:pos)grid[k]=0;
    E=t-l;
    if(previous!=E)throw logic_error("last fault");
    steps+=t;
    intercept+=E;
    int tot=0;
    for(int j=1;j<=20;j++){tot+=counts[j-1];shortfall[j]=tot-j+1;}
    if(shortfall[4]||shortfall[20]>n21)throw logic_error("histogram");
 }
 Wide at(int r)const{
    Wide y=intercept+Wide(power)*r;
    for(int k:finite)y-=max(0,k+1-r);
    return y;
 }
};

constexpr int edge[]={0,18624,5739};
array<vector<int>,3> standard;
void set_bound(int m,Pair z,int entry){
 State a;a.walk<false>(z,{},{});
 require(a.E==entry,"benchmark");
 auto &H=standard[m];
 H.resize(edge[m]+1);
 for(int r=5;r<20;r++)H[r]=a.shortfall[r];
 // Sum the number of surviving matches at each length in linear time.
 vector<int> count(H.size()+1);
 for(int l:a.finite)++count[min(l,edge[m])];
 int q=0;H[20]=a.shortfall[20];
 for(int j=edge[m];j>=20;j--){q+=count[j];count[j]=q;}
 for(int j=20;j<edge[m];j++)H[j+1]=H[j]+count[j];
 require(H.back()==entry&&a.at(20)==H[20],"benchmark count");
}
Wide bound(int m,int r){
 if(r<=edge[m])return standard[m][r];
 if(m==1)return 69010+2LL*r;
 if(r<=94046)return 250574+3LL*r;
 return 62481+5LL*r;
}
// At every knot of a candidate its value must not exceed the proposed
// maximum. The right side is concave between the additional fixed breaks.
struct Test{
 int m;
 bool tied=false;
 void check(int r,Wide y){
    if(y>bound(m,r))throw runtime_error("bound violated, m="+to_string(m)+" r="+to_string(r));
    if(y==bound(m,r))tied=true;
 }
 bool run(State &s){
   for(int j=5;j<20;j++)check(j,s.shortfall[j]);
   int last=m==1?2:5;
   if(s.power>last)throw runtime_error("slope");
   vector<int> corners{20,edge[m],edge[m]+1};
   if(m==2){corners.push_back(94046);corners.push_back(94047);}
   bool safe=true;
   for(int x:corners)if(s.intercept+Wide(s.power)*x>=bound(m,x))safe=false;
   if(safe)return tied;
   sort(s.finite.begin(),s.finite.end());
   for(int x:corners)check(x,s.at(x));
   Wide y=s.at(20),d=s.power+Wide(s.finite.size());
   int q=20;
   if(y!=s.shortfall[20])throw logic_error("count at 20");
   for(int r:s.finite){
     y+=d*(r+1-q);q=r+1;check(q,y);--d;
   }
   if(d!=s.power||y!=s.intercept+d*q)throw logic_error("intercept");
   return tied;
 }
};

constexpr int start=9977+30*104,nparents=2058;
vector<Hint> plans;
Freq asserted,observed;
atomic<int> indexp{0};atomic<bool> bad{false};
Wide work=0;
mutex guard;
vector<string> ties;
using Index=map<tuple<int,int,int>,string>; // mass, step in 104-periods, residue or exact time
Index catalogue;
void remember(Index &db,tuple<int,int,int> k,string s){
  auto it=db.find(k);if(it==db.end()||s<it->second)db[k]=s;
}
string line(ifstream &src){string s;if(!getline(src,s))throw runtime_error("unexpected EOF");if(s.size()&&s.back()=='\r')s.pop_back();return s;}
void parse(string path){
  ifstream src(path);
  require(line(src)=="PART 0 2058 2058","incomplete partition");
  State a;a.walk<true>({},{},{},start+104);
  require(a.E==9977&&a.fore==-1&&a.unseen.size()==nparents&&a.shortfall[10]==4542,"blank");
  require(a.unseen[nparents-22]>=start&&a.unseen[nparents-23]<start,"first split");
  for(int j=0;j<nparents;j++){
    istringstream data(line(src));
    Hint k{};char op;int tag,x,y;
    require(bool(data>>op>>tag>>k.moment>>x>>y>>k.e>>k.t>>k.c)&&op=='P'&&tag==j,"bad parent");
    for(int &n:k.types)require(bool(data>>n)&&n>=0,"types");
    require(bool(data>>k.hash),"hash");
    k.p=get(x,y);
    require(a.unseen.at(j)==k.moment&&a.pos.at(k.moment)==k.p,"first site");
    require(k.t>k.moment&&k.t<1990000,"late marker");
    if(k.moment<start)require(!k.c,"fixed");
    else require(k.c==(k.moment==start+72?36:32)&&height(k.p,-1)>=k.c+13,"moving");
    string stats=line(src);require(stats.rfind("R "+to_string(j)+" ",0)==0,"parent stats");
    string s=line(src),key="Q "+to_string(j);
    require(s.rfind(key+" ",0)==0||s==key,"partition hints");
    k.instructions=s.substr(key.size());plans.push_back(k);
  }
  Wide rows=0;
  for(;;){
    string s=line(src);
    if(s.rfind("OK ",0)==0)break;
    if(s.rfind("S ",0)==0||s.rfind("C ",0)==0)continue;
    istringstream data(s);
    char op;int m,e,x,y;Wide count;
    require(bool(data>>op>>m>>e>>x>>y>>count)&&op=='G'&&count>0,"table");
    require(asserted.emplace(make_tuple(m,e,x,y),count).second,"table keys");
    rows+=count;
  }
  require(rows==nparents+2274567+82675+506,"row count");
  for(int m=1;m<=2;m++)require(!Test{m}.run(a),"blank tied");
}
// Optional joint statistics of the genuinely constant (zero-parameter) cases.
// L=0 means there was no complete finite match of length at least twenty.
int radius(int z){return z?(abs(u(z))+abs(v(z)))/2:0;}
struct Group{
  Wide n=0,sum=0,cost[20]{},eq[20]{},freq[192]{};
  map<int,Wide> many,mx;
  int maxL=-1;
  string first;
  void offer(int len,const string &key){
     if(len>maxL||(len==maxL&&key<first)){maxL=len;first=key;}
  }
  void add(int m,Pair k,const State &s){
    ++n;sum+=s.E;
    for(int j=5;j<20;j++){cost[j]+=s.shortfall[j];eq[j]+=int(s.shortfall[j]==s.E);}
    int l=0;
    for(int r:s.finite){l=max(l,r);if(r<192)++freq[r];else ++many[r];}
    ++mx[l];
    if(l>=maxL)offer(l,xy(k.x)+" "+(m==1?"0 0":xy(k.y)));
  }
  void merge(const Group& b){
    n+=b.n;sum+=b.sum;
    for(int j=5;j<20;j++){cost[j]+=b.cost[j];eq[j]+=b.eq[j];}
    for(int j=20;j<192;j++)freq[j]+=b.freq[j];
    for(auto &[x,y]:b.many)many[x]+=y;
    for(auto &[x,y]:b.mx)mx[x]+=y;
    offer(b.maxL,b.first);
  }
  void print(ostream &out,int m,int r){
    out<<"R "<<m<<" "<<r<<" "<<n<<" "<<sum;
    for(int j=5;j<20;j++)out<<" "<<cost[j];
    for(int j=5;j<20;j++)out<<" "<<eq[j];
    out<<" "<<maxL<<" "<<first<<"\n";
    for(int j=20;j<192;j++)if(freq[j])many[j]+=freq[j];
    if(mx.count(0))many[0]=0;
    for(auto &[l,x]:many)out<<"L "<<m<<" "<<r<<" "<<l<<" "<<x<<" "<<mx[l]<<"\n";
  }
};
using ByRadius=map<pair<int,int>,Group>;
ByRadius saved;
bool fixed_stats=false;
struct Branch {
  State s;
  Freq freq;
  vector<string> equal;
  Index examples;
  ByRadius agg;
  istringstream spec;
  void verify(int m,Pair z,Plane A={},Plane B={}){
    if(m==2)s.walk<false>(z,A,B);
    ++freq[make_tuple(m,s.E,max(s.slopes[0],s.slopes[1]),min(s.slopes[0],s.slopes[1]))];
    if(fixed_stats&&!A.c)agg[{m,max(radius(z.x),radius(z.y))}].add(m,z,s);
    if(m==1||(!B.c&&s.E<=2852&&s.slopes[0]<=1)){
        int d=s.slopes[0];
        auto key=make_tuple(m,d,d?s.E%(104*d):s.E);
        string value=to_string(s.E+1000000).substr(1)+" "+xy(z.x)+" "+(z.y?xy(z.y):"0 0")+" "+A.desc();
        remember(examples,key,value);
    }
    if(Test{m}.run(s)){
        string name=xy(z.x)+" "+(z.y?xy(z.y):"0 0");
        equal.push_back("T "+to_string(m)+" "+name+" "+A.desc()+" "+B.desc()+" "+to_string(s.E)+" "+to_string(s.power)+" "+to_string(s.intercept));
    }
  }
  void ray(Pair z,Move a){
    int j,c;
    require(bool(spec>>j>>c)&&0<=j&&j<=600&&c>0&&c<2048,"bad ray");
    for(int t=0;t<j;t++)verify(2,a.apply(z,t));
    verify(2,a.apply(z,j),{a,c});
  }
  void quadrant(Pair z,Move a,Move b){
    int k,c,d;
    require(bool(spec>>k>>c>>d)&&0<=k&&k<=512&&c>0&&d>0&&max(c,d)<2048,"bad quadrant");
    auto w=a.apply(z,k);
    verify(2,b.apply(w,k),{a,c},{b,d});
    for(int i=0;i<k;i++)ray(a.apply(z,i),b);
    for(int j=0;j<k;j++)ray(b.apply(w,j),a);
  }
  void visit(const Hint& k){
    spec.clear();spec.str(k.instructions);
    Pair parent{k.p,0};
    Plane A=k.c?Plane{{-1,1},k.c}:Plane{};
    s.walk<true>(parent,A,{},k.t+104);
    require(s.E==k.e&&s.pos.at(k.moment)==k.p,"one site entry");
    verify(1,parent,A);
    int axis2=s.fore;
    vector<pair<int,int>> pending;
    for(int t:s.unseen)if(t>k.moment)pending.emplace_back(t,s.pos.at(t));
    uint64_t fnv=14695981039346656037ULL;
    array<int,5> totals{};
    for(auto [t,y]:pending){
       for(unsigned char x:to_string(t)+" "+xy(y)+"\n"){
          fnv^=x;fnv*=1099511628211ULL;
       }
       int h=height(y,-1);
       Pair z{k.p,y};
       if(!k.c){
          if(t<k.t){++totals[0];verify(2,z);}
          else{++totals[3];ray(z,{axis2,2});}
       }else if(k.c<=h&&h<k.c+4){
          require(t<k.t,"middle in stationary tail");
          ++totals[2];quadrant(z,{-1,1},{-1,3});
       }else{
          Move a{-1,(h<k.c?1:3)};
          if(t<k.t){++totals[h<k.c?0:1];ray(z,a);}
          else{
             require(height(y,axis2)>=max(0,height(k.p,axis2))+21,"tail outside");
             ++totals[4];quadrant(z,a,{axis2,2});
          }
       }
    }
    require(totals[3]+totals[4]==22&&fnv==k.hash&&totals==k.types,"parent mismatch");
    spec>>ws;require(spec.eof(),"unused integers");
  }
};
void worker(){
  int j=-1;
  try{
    auto b=make_unique<Branch>();
    for(;;){
       if(bad)return;
       j=indexp++;
       if(j>=nparents)break;
       b->visit(plans[j]);
    }
    lock_guard<mutex> hold(guard);
    for(auto &[k,v]:b->freq)observed[k]+=v;
    work+=b->s.steps;
    for(auto &[k,v]:b->agg)saved[k].merge(v);
    for(auto &[k,v]:b->examples)remember(catalogue,k,v);
    ties.insert(ties.end(),b->equal.begin(),b->equal.end());
  }catch(exception& e){
    bad=true;
    lock_guard<mutex> hold(guard);cerr<<"FAIL i="<<j<<" "<<e.what()<<endl;
  }
}
int driver(int argc,char **argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 fixed_stats=argc==5;
 if(argc<3||argc>5){cerr<<"usage: check census.txt JOBS [ENTRY-WITNESSES [FIXED-STATS]]"<<endl;return 1;}
 int n=stoi(argv[2]);require(0<n&&n<=48,"threads");
 makeTrie();
 set_bound(1,{get(7,7),0},106258);
 set_bound(2,{get(-36,-11),get(-2,-58)},267793);
 for(int j=5;j<=edge[1];j++)require(bound(1,j)<bound(2,j),"mass order");
 require(bound(1,94046)<bound(2,94046)&&bound(1,94047)<bound(2,94047),"high mass order");
 parse(argv[1]);
 vector<thread> pool;
 for(int i=0;i<n;i++)pool.emplace_back(worker);
 for(auto &t:pool)t.join();
 if(bad)return 2;
 require(observed==asserted,"distribution");
 if(fixed_stats){
    ofstream file(argv[4],ios::binary);
    for(auto &[k,v]:saved)v.print(file,k.first,k.second);
    file.close();require(bool(file),"statistics output");
 }
 if(argc>=4){
    ofstream file(argv[3],ios::binary);
    for(auto &[k,v]:catalogue){
      auto [m,d,r]=k;
      file<<m<<" "<<d<<" "<<r<<" "<<stoi(v.substr(0,6))<<v.substr(6)<<"\n";
    }
    file.close();require(bool(file),"index output");
 }
 sort(ties.begin(),ties.end());
 cout<<"# T m x1 y1 x2 y2 axisA maskA cA axisB maskB cB E slope intercept\n";
 for(string s:ties)cout<<s<<"\n";
 for(int j:{1,2})cout<<"H "<<j<<" "<<bound(j,5)<<" "<<bound(j,9)<<" "<<bound(j,10)<<'\n';
 cout<<"PASS parents="<<nparents<<" groups="<<observed.size()<<" ties="<<ties.size()<<" steps="<<work<<endl;
 return 0;
}
}
int main(int argc,char**argv){try{return audit::driver(argc,argv);}catch(std::exception& e){std::cerr<<e.what()<<std::endl;return 3;}}
