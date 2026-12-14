// Independent ant simulation from plain Cartesian coordinates, all steps.
// No imports from the word or strip construction. C++17, 64-bit target.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#include <set>
#include <algorithm>
#include <map>
using namespace std;
using I=long long;
using Point=pair<int,int>;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
struct Counts{
  vector<array<int,2>> step;
  vector<int> depth;
  array<I,46> freq{};
  map<I,I> finite;
  int state=0;
  I run=0;
  Counts(){
    map<string,int> all;
    const string X=W+W;
    for(int n=0;n<=45;n++)for(int j=0;j<104;j++){
       string w=X.substr(j,n);
       if(!all.count(w)){
          all.emplace(w,int(depth.size()));
          depth.push_back(n);
       }
    }
    step.resize(depth.size());
    for(auto [w,id]:all)for(int i=0;i<2;i++){
       string z=w+char('0'+i);
       while(!all.count(z))z.erase(z.begin());
       step[id][i]=all.at(z);
    }
  }
  void add(int b){
    state=step[state][b];
    int n=depth[state];
    freq[n]++;
    if(n==45)run++;
    else if(run){finite[run+44]++;run=0;}
  }
  I get(int n)const{
     I v=1-n;
     for(int i=0;i<n;i++)v+=freq[i];
     return v;
  }
  void report(I E)const{
    if(run!=60)throw runtime_error("incorrect start of last run");
    I sum=E;
    cout<<"defects r=1..45";
    for(int i=1;i<=45;i++)cout<<' '<<get(i);
    cout<<"\nlengths >=45";
    for(auto [r,c]:finite){cout<<' '<<r<<'x'<<c;sum-=(r-44)*c;}
    if(sum!=get(45))throw runtime_error("long-window mismatch");
    cout<<"\nN10-47*N5 "<<get(10)-47*get(5)<<"\n";
  }
};

void need(bool b,const char* message){if(!b)throw runtime_error(message);}
struct Field{
 int a=0,b=0,c=0,d=0;
 size_t width;
 vector<uint64_t> cells;
 Field(const vector<Point>& v){
    for(auto [x,y]:v){a=min(a,x+y);b=max(b,x+y);c=min(c,x-y);d=max(d,x-y);}
    a-=100;b+=100;c-=100;d+=100;
    width=(b-a+2)/2;
    cells.resize((width*(d-c+1)+63)/64);
    for(auto [x,y]:v)need(!flip(x+y,x-y),"duplicate input cell");
 }
 bool inside(int f,int u)const{return f>=a&&f<=b&&u>=c&&u<=d;}
 size_t pos(int f,int u)const{return size_t(u-c)*width+(f-a)/2;}
 int flip(int f,int u){
    need(inside(f,u),"simulation exceeded padded board");
    size_t p=pos(f,u);
    auto &z=cells[p>>6];
    uint64_t m=uint64_t(1)<<(p%64);
    int old=(z&m)!=0;
    z^=m;
    return old;
 }
 int read(int f,int u)const{
    if(!inside(f,u))return 0;
    auto p=pos(f,u);
    return int(cells[p>>6]>>(p%64))&1;
 }
};
int main(int argc,char**argv)try{
 if(argc!=3&&argc!=5){cerr<<"usage: replay cells.txt candidate_E [expected_N5 expected_N6]\n";return 1;}
 ifstream f(argv[1]);need(bool(f),"input open");
 vector<Point> seed;I x,y;
 while(f>>x){need(bool(f>>y),"missing y");need(x>=-50000000 && x<=50000000 && y>=-50000000 && y<=50000000,"example coordinate limit");seed.emplace_back(int(x),int(y));}
 need(f.eof() && !seed.empty(),"invalid or empty board");
 Field board(seed);
 I E=stoll(argv[2]);need(E>0&&E<1000000000000000LL,"candidate time limit");
 bool good5[32]={},good6[64]={};
 for(int i=0;i<104;i++){
   int m=0;
   for(int j=0;j<6;j++){m=2*m+(W[(i+j)%104]-48);if(j==4)good5[m]=true;}
   good6[m]=true;
 }

 // h = 0,1,2,3 means north, east, south, west. F=x+y, u=x-y.
 int F=0,u=0,h=0,word=0;
 I n5=0,n6=0;
 Counts stat;
 auto step=[&](I t){
   int black=board.flip(F,u);
   word=(2*word+black)&63;
   stat.add(black);
   if(t>=4&&t-4<E)n5+=!good5[word&31];
   if(t>=5&&t-5<E)n6+=!good6[word];
   h=(h+1+2*black)&3;
   F+=h<2?1:-1;u+=(h==1||h==2)?1:-1;
   return black;
 };
 for(I t=0;t<E;t++)step(t);
 need((word&1)!=W[101]-48,"earlier phase still possible");
 int f0=F,u0=u,h0=h;
 vector<Point> seen;
 set<Point> odd;
 for(int t=0;t<104;t++){
   seen.emplace_back(F,u);
   Point j{F,u};if(!odd.erase(j))odd.insert(j);
   need(step(E+t)==W[(102+t)%104]-48,"wrong word at candidate");
 }
 int df=F-f0,du=u-u0;
 need(h==h0&&abs(df)+abs(du)==4 && df*du==0,"wrong period displacement");
 // Compare the initial tape at each read site of every nonnegative
 // translate with the final tape one drift vector farther on. No other
 // cell can affect a subsequent period. Outside the allocated rectangle
 // both attached rays stay white because the drift is along one axis.
 I checks=0;
 for(auto [r,s]:seen){
   for(;board.inside(r,s);r+=df,s+=du){
      int old=board.read(r,s)^int(odd.count({r,s}));
      need(old==board.read(r+df,s+du),"future footprint mismatch");
      checks++;
   }
 }
 set<string> phases;
 for(int j=0;j<104;j++)phases.insert((W+W).substr(j,20));
 need(phases.size()==104,"phase ambiguity");
 cout<<"cells "<<seed.size()<<" E "<<E<<" N5 "<<n5<<" N6 "<<n6<<" N6-7*N5 "<<n6-7*n5<<"\n";
 cout<<"steps "<<E+104<<" displacement "<<(df+du)/2<<' '<<(df-du)/2
     <<" phase 102 full future checks "<<checks<<" storage bytes "<<8*board.cells.size()<<"\n";
 need(stat.get(5)==n5 && stat.get(6)==n6,"wrong automaton");
 stat.report(E);
 if(argc==5)need(n5==stoll(argv[3])&&n6==stoll(argv[4]),"count mismatch");
 cout<<"PASS\n";
 return 0;
}catch(const exception&e){cerr<<"FAIL "<<e.what()<<'\n';return 2;}
