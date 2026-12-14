// Direct set-based check. Uses only the compact point and ray exports.
// No symbolic events or local densities. Each bit at a given width is a target.
#include <algorithm>
#include <atomic>
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <map>
#include <tuple>
#include <stdexcept>
#include <thread>
#include <cstdint>
using namespace std;
constexpr int MIN=9849, BEGIN=312000, PERIOD=6240, END=BEGIN+2*PERIOD;
#ifdef SINGLE_WIDTH
constexpr int STRIDE=1140;
#else
constexpr int STRIDE=330;
#endif
using U=uint64_t;
void check(bool b,const char*s){if(!b)throw logic_error(s);}
U mark[6][5];
struct Targets{
  U table[104][STRIDE]{};
  void set(int n){table[n%104][n/104/64]|=U(1)<<(n/104%64);}
  // inclusive arithmetic progression, right cutoff need not be a term
  void series(int a,int b,int k){
     if(a>b)return;
     int z=a%104,i=a/104,j=(b-z)/104;
     U *p=table[z];int v=i/64,w=j/64;
     U left=~U(0)<<(i%64),right=~U(0)>>(63-j%64);
     int h=i%k,adj=(k-64%k)%k;
     auto mask=[&](){return mark[k][h];};
     h=(h+adj*v)%k;
     if(v==w){p[v]|=left&right&mask();return;}
     p[v++]|=left&mask();
     while(v<w){h+=adj;if(h>=k)h-=k;p[v++]|=mask();}
     h+=adj;if(h>=k)h-=k;p[v]|=right&mask();
  }
};
struct Literal{
  int total=0,gap=10000000;array<int,6> bin{};
  void read(int r,const Targets&f,int m){
      int end=m==1?max(106258,2*r+69010):max({267793,3*r+250574,4*r+142944,5*r+62481});
      for(int z=0;z<104;z++){
         auto p=f.table[z];int hi=(end-z)/104;
         int sum=0,block=0,prev=0;
         for(int j=0;j<6;j++){
            int top=min(hi,((j+1)*r-z)/104);
            while(block<=top/64-1)sum+=__builtin_popcountll(p[block++]);
            U cut=~U(0)>>(63-top%64);
            int val=sum+__builtin_popcountll(p[block]&cut);
            bin[j]+=val-prev;prev=val;
         }
         while(block<=hi/64)sum+=__builtin_popcountll(p[block++]);
         total+=sum;
         if(m==2){
            int y=(955-z+103)/104;
            int j=y/64;U v=~p[j]&(~U(0)<<(y%64));
            while(v==0)v=~p[++j];
            gap=min(gap,z+104*(64*j+__builtin_ctzll(v)));
         }
      }
  }
};
struct Axis{
  int k,top;vector<int> ends;
  Axis(vector<int> u,int r):k(int(u.size())),top(0){
     if(!k)return;
     int last=0;top=100000000;
     for(int x:u){top=min(top,(r-x)/104);last=max(last,(r-x+103)/104);}
     for(int i=top+1;i<=last;i++){
        int s=0;for(int x:u)s+=min(r-x,104*i);
        ends.push_back(s);
     }
  }
};
struct Double{
 int e,c;vector<int>a,b;
 template<class Out> void add(int r,Out&f)const{
   Axis x(a,r),y(b,r);
   int low=0,offset=e;
   if(c){
      int t=(r-c)/104;
      check(x.top>=t+1&&(!y.k||y.top>=t+1)&&t>=0,"joint separation");
      // Below the joint cap, group by i+j rather than i.
      int A=x.k+1,B=y.k+1;
      if(A==B)f.series(e,e+104*A*t,A);
      else{
         check(A==B+1&&B<=2,"sums at fixed level");
         f.set(e);
         if(t)f.series(e+104*B,e+104*A*t,1);
      }
      // Strictly above it: at level u=i+j the available free
      // sums are y.k*u+(x.k-y.k)*i, max(0,u-y.top)<=i<=min(u,x.top).
      offset+=r-c;
      if(y.k){check(y.k==1&&x.k<=2,"levels");low=t+1;}
   }
   if(!y.k){
      f.series(offset,offset+104*x.k*x.top,x.k);
      for(int i:x.ends)f.set(offset+i);
      return;
   }
   check(min(x.k,y.k)==1||x.k==y.k,"independent levels");
   int step=x.k==y.k?x.k:1;
   f.series(offset+104*low,offset+104*(x.k*x.top+y.k*y.top),step);
   for(int u:x.ends){
      f.series(offset+u,offset+u+104*y.top*y.k,y.k);
      for(int v:y.ends)f.set(offset+u+v);
   }
   for(int v:y.ends)f.series(offset+v,offset+v+104*x.top*x.k,x.k);
 }
};
struct Ray{int e;vector<int>x;};
struct Stem{int k,lo,intercept;};
vector<Double> coupled;
vector<Ray> pure[3];
vector<Stem> stems[3];
Targets initial[3];
int value(istream&in){
   int x=0;
   for(int j=0;j<4;j++){int d=in.get();check(d>=0,"short input");x+=d<<(8*j);}
   return x;
}
void import_data(const char*points,const char*rays){
    vector<int>entry(1,0);
    initial[1].set(9977);
    ifstream f(points,ios::binary),g(rays,ios::binary);
    while(f.peek()!=EOF){
       value(f);int m=value(f)?2:1;
       int e=value(f)>>7;entry.push_back(e);initial[m].set(e);
    }
    for(int m=1;m<=2;m++){
        map<pair<int,int>,vector<pair<int,int>>> boxes;
        int n=value(g);
        for(int i=0;i<n;i++){
           int e=entry.at(value(g));value(g);int b=value(g);
           Double d{e,0,{},{}};
           for(int j=0;j<8;j++){
             int x=value(g),a=(x&65535)+1;
             if(x>>16==3){check(!d.c,"repeated joint");d.c=a;}
             if(x>>16==2)d.b.push_back(a);
             if(x>>16==1)d.a.push_back(a);
           }
           if(b){check(m==2,"one-site dimension");coupled.push_back(d);continue;}
           int k=(int)d.a.size();
           pure[m].push_back({e,d.a});
           boxes[{k,e%(104*k)}].push_back({e,e-k*(*max_element(d.a.begin(),d.a.end()))});
        }
        for(auto&t:boxes){
           auto &v=t.second;sort(v.begin(),v.end());
           int k=t.first.first;
           int minE=-1,b=-100000000;
           for(auto [e,u]:v){
             // Merge only where there is no gap even at the smallest width.
             if(e>b+MIN*k){
                if(minE>=0)stems[m].push_back({k,minE,b});
                b=u;minE=e;
             }else b=max(b,u);
           }
           stems[m].push_back({k,minE,b});
        }
    }
    check(g.peek()==EOF&&coupled.size()==506&&pure[1].size()==22&&pure[2].size()==82675,"data census");
    for(int i=0;i<104;i++)for(int j=0;j<STRIDE;j++)initial[2].table[i][j]|=initial[1].table[i][j];
    for(int k=1;k<=5;k++)for(int j=0;j<64;j++)mark[k][j%k]|=U(1)<<j;
}

struct Item{int z,block;U w;};
struct Tails{
 vector<Item> terms[6];
 int origin;
 Tails(int m,int s){
    // At the same residue of r the finite clipping part translates rigidly.
    origin=MIN+(s+104-MIN%104)%104;
    vector<Targets>T(6);
    for(auto&ray:pure[m]){
       Axis a(ray.x,origin);
       for(int delta:a.ends)T[a.k].set(ray.e+delta);
    }
    for(int k=1;k<=5;k++){
        for(int i=0;i<104;i++)for(int j=0;j<STRIDE;j++){
           U t=T[k].table[i][j];
           if(t)terms[k].push_back({i,j,t});
        }
    }
 }
 void add(int m,int r,Targets&f)const{
    for(auto [k,a,b]:stems[m])f.series(a,k*r+b,k);
    for(int k=1;k<=5;k++){
       int d=k*((r-origin)/104),o=d/64,j=d%64;
       for(auto [z,q,v]:terms[k]){
          U*p=f.table[z]+q+o; *p|=v<<j;if(j)p[1]|=v>>(64-j);
       }
    }
 }
};
struct Pred{
   int total[2]{},gap;array<int,6> num[2]{},step[2]{};
};
Pred expect[PERIOD];
struct Case{Literal ans[2];};
vector<Case> answers(END);
atomic<int> task{0};
int start;
void run(){
   while(true){
      int s=task++;if(s>=104)return;
      Tails a(1,s),b(2,s);
      vector<Targets> space(1);auto&f=space[0];
      for(int r=start+(s+104-start%104)%104;r<END;r+=104){
         f=initial[1];a.add(1,r,f);auto&v=answers[r].ans;
         v[0].read(r,f,1);
         f=initial[2];a.add(1,r,f);b.add(2,r,f);
         for(auto&d:coupled)d.add(r,f);
         v[1].read(r,f,2);
      }
   }
}
#if defined(VERTICAL_CHECK)
// main in the including translation unit
#elif defined(SINGLE_WIDTH)
int main(int argc,char**argv)try{
   if(argc<4){cerr<<"usage: literal points.bin rays.bin widths...\n";return 1;}
   import_data(argv[1],argv[2]);
   vector<Targets>tmp(1);auto&f=tmp[0];
   for(int i=3;i<argc;i++){
      int r=stoi(argv[i]);check(r>=MIN&&r<=1400000,"width");
      for(int m=1;m<=2;m++){
         f=initial[m];
         for(int j=1;j<=m;j++){
            for(auto &v:pure[j]){
               int t=0;
               bool change;
               do{
                  int n=v.e;change=false;
                  for(int x:v.x){n+=min(t,r-x);if(t<r-x)change=true;}
                  f.set(n);t+=104;
               }while(change);
            }
         }
         if(m==2)for(auto&v:coupled){
            // Sum all one-dimensional values, leaving no joint cap to solve.
            vector<int>x,y;
            auto prices=[&](const vector<int>&a,vector<int>&b){
               for(int t=0;;t+=104){
                  int s=0;bool u=false;
                  for(int i:a){s+=min(r-i,t);if(t<r-i)u=true;}
                  b.push_back(s);
                  if(!u&&(!v.c||t>=r-v.c))break;
               }
            };
            prices(v.a,x);prices(v.b,y);
            for(int k=0;k<int(x.size());k++)for(int l=0;l<int(y.size());l++)
               f.set(v.e+x[k]+y[l]+(v.c?min(r-v.c,104*(k+l)):0));
         }
         Literal u;u.read(r,f,m);
         int sum=0;for(auto&a:f.table)for(U x:a)sum+=__builtin_popcountll(x);
         check(sum==u.total,"end fence");
         cout<<r<<" "<<m<<" "<<sum;if(m==2)cout<<" "<<u.gap;cout<<"\n";
      }
   }
   cout<<"PASS\n";
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}
#else
int main(int argc,char**argv)try{
   if(argc!=6){cerr<<"usage: scale_direct points.bin rays.bin scale.txt lower-width threads\n";return 1;}
   import_data(argv[1],argv[2]);
   ifstream e(argv[3]);for(int j=0;j<PERIOD;j++){
      auto&t=expect[j];int i;e>>i;check(i==j,"row index");
      for(int m=0;m<2;m++)for(int u=0;u<6;u++)e>>t.num[m][u]>>t.step[m][u];
      check(bool(e>>t.gap),"input table");
   }
   start=stoi(argv[4]);check(start>=MIN&&start<=BEGIN,"start");
   int jobs=stoi(argv[5]);check(jobs>0&&jobs<=104,"jobs");
   vector<thread>w;for(int i=0;i<jobs;i++)w.emplace_back(run);for(auto&t:w)t.join();
   map<string,tuple<int,int,int>> last;
   int flips[2]={};
   for(int r=start;r<END;r++){
      Pred t=expect[r%PERIOD];int q=(r-r%PERIOD-BEGIN)/PERIOD;
      auto&v=answers[r].ans;
      auto probe=[&](const string&k,int real,int f){
         if(real!=f){
              if(r>=BEGIN){cerr<<"bad "<<k<<" "<<r<<" "<<real<<" "<<f<<"\n";throw logic_error("comparison");}
              last[k]={r,real,f};
         }
      };
      for(int m=0;m<2;m++){
        string key=to_string(m+1);int n=0;
        for(int j=0;j<6;j++){
           int val=t.num[m][j]+q*t.step[m][j];n+=val;
           probe(key+" block "+to_string(j),v[m].bin[j],val);
        }
        probe(key+" total",v[m].total,n);
        if(r>start&&v[m].total<answers[r-1].ans[m].total)flips[m]++;
      }
      probe("first gap",v[1].gap,2*r+t.gap);
      probe("gap outside global interval",v[1].gap-2*r,max(79244,min(86321,v[1].gap-2*r)));
      if(r==312150||r==312151||r==312097||r==312098)
         cout<<"example "<<r<<" "<<v[0].total<<" "<<v[1].total<<" "<<v[1].gap<<"\n";
   }
   for(auto [k,t]:last){
      auto [r,n,a]=t;
      cout<<"last mismatch "<<k<<" at "<<r<<" literal "<<n<<" predicted "<<a<<"\n";
   }
   cout<<"visited "<<start<<" through "<<END-1<<", decreases "<<flips[0]<<" "<<flips[1]<<"\nPASS\n";
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}
#endif
