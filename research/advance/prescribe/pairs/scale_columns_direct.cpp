// Direct projection on 6240 targets at once. Compare each column to scale_columns.cpp.
// Uses horizontal set unions from the compact point and ray index, restricted to the band.
// No transposed interval formulas. No horizontal affine sweep data.
#define VERTICAL_CHECK
#include "scale_direct.cpp"
#include <mutex>
constexpr int H0=1872000,R=312000,LOW=65469;
int N;
constexpr U all=(U(1)<<60)-1;
struct Slice{
   U v[104]{};
   void set(int n){if(N<=n&&n<N+PERIOD)v[n%104]|=U(1)<<((n-N)/104);}
   void series(int a,int b,int k){
      if(b<N||a>=N+PERIOD)return;
      int z=a%104;
      int i=max(0,(a-N-z)/104);
      if(b<N+z)return;
      int j=min(59,(b-N-z)/104);
      if(i>j)return;
      int first=(a-z)/104%k;
      v[z]|=mark[k][first] & ((U(1)<<(j+1))-1) & (all<<i);
   }
};
struct Tip{
   vector<Targets> atlas;
   int origin;
   Tip(int s):atlas(6){
      origin=MIN+(s+104-MIN%104)%104;
      for(int m=1;m<=2;++m)for(const auto&ray:pure[m]){
         Axis a(ray.x,origin);
         for(int v:a.ends)atlas[a.k].set(ray.e+v);
      }
   }
   void two(int r,Slice&v)const{
      for(int k=2;k<=5;k++){
         if(k*r+267793<N||k*r>N+PERIOD)continue;
         int start=(N-k*(r-origin))/104;
         check(start>=0&&start/64+1<STRIDE,"tip overrun");
         int j=start/64,d=start%64;
         for(int z=0;z<104;z++){
             auto p=atlas[k].table[z]+j;
             U a=p[0]>>d;if(d)a|=p[1]<<(64-d);
             v.v[z]|=a&all;
         }
      }
   }
};
struct Row{Slice x,y;};
void literal(int r,const Tip&tip,Row&t){
   t={};
   if(2*r+69010>=N){
      for(auto&d:pure[1]){
          int k=int(d.x.size());
          t.x.series(d.e,d.e+k*(r-*max_element(d.x.begin(),d.x.end())),k);
          Axis a(d.x,r);
          for(int v:a.ends)t.x.set(d.e+v);
      }
   }
   if(2*r+LOW>=N+PERIOD-1){for(U&v:t.y.v)v=all;return;}
   // Only single-parameter charts with at least two growing matches can reach
   // this band here. This includes the two-growth, one-cell chart.
   check(r+226098<N,"one growth");
   for(int m=1;m<=2;m++)for(auto [k,a,b]:stems[m])if(k>=2)t.y.series(a,k*r+b,k);
   tip.two(r,t.y);
   for(const Double&d:coupled){
      if(d.e+r*int(d.a.size()+d.b.size()+bool(d.c))>=N)d.add(r,t.y);
   }
}
struct Sum{int a=0,b=0,c=0,d=0,e=0;};
using Total=array<Sum,PERIOD>;
Total full;
array<int,PERIOD> mass;
U entry1[104]{};
mutex mergeLock;
atomic<int> next_s{0};
void vertical(){
   Total sums{};
   while(true){
      int s=next_s++;
      if(s>=104)break;
      Tip here(s),there((s+1)%104);
      Row a,b;
      for(int r=R+s;r<N+PERIOD;r+=104){
         literal(r,here,a);literal(r+1,there,b);
         for(int z=0;z<104;z++){
           U x=a.x.v[z],y=a.y.v[z],j=b.x.v[z],k=b.y.v[z];
           check(!(x&~y)&&!(j&~k),"inclusion");
           U u=x^j,v=y^k,w=(x^entry1[z])|(~y&all);
           check(!(u&v),"jump");
           U diff=u|v;
           if(r==R)check(!y,"initial segment");
           if(r==N+PERIOD-1)check(!w&&!diff,"terminal segment");
           int ix=z*60;
           while(diff){
              int t=__builtin_ctzll(diff);auto&z0=sums[ix+t];
              z0.a+=int((u>>t)&1);z0.b+=int((v>>t)&1);z0.c++;
              diff&=diff-1;
           }
           if(!w)continue;
           if(!y){for(int t=0;t<60;t++){auto&z0=sums[ix+t];z0.d++;z0.e++;}}
           else{
              while(w){
                 int t=__builtin_ctzll(w);auto&z0=sums[ix+t];
                 z0.d+=int(!(y>>t&1));z0.e++;w&=w-1;
              }
           }
         }
      }
   }
   lock_guard<mutex> lock(mergeLock);
   for(int i=0;i<PERIOD;i++){
      auto v=sums[i];auto&f=full[i%60*104+i/60];
      f.a+=v.a;f.b+=v.b;f.c+=v.c;f.d+=v.d;f.e+=v.e;
   }
}
int main(int argc,char**argv)try{
   if(argc!=6){cerr<<"usage: columns_direct points.bin rays.bin block(0/1) threads output.txt\n";return 1;}
   import_data(argv[1],argv[2]);
   int block=stoi(argv[3]),jobs=stoi(argv[4]);
   check((block==0||block==1)&&1<=jobs&&jobs<=104,"input range");
   N=H0+block*PERIOD;
   for(int i=0;i<PERIOD;i++){
      mass[i]=2;
      for(auto&v:pure[1])if((N+i-v.e)%(104*v.x.size())==0){
         mass[i]=1;entry1[i%104]|=U(1)<<(i/104);
      }
   }
   vector<thread>v;
   for(int i=0;i<jobs;i++)v.emplace_back(vertical);
   for(auto&t:v)t.join();
   ofstream g(argv[5]);
   for(int i=0;i<PERIOD;i++){
      auto t=full[i];
      g<<i<<" "<<mass[i]<<" "<<t.a<<" "<<t.b<<" "<<t.c<<" "<<t.d+R-5<<" "<<t.e+R-5<<"\n";
   }
   g.close();check(bool(g),"output");cout<<"independent projection "<<N<<".."<<N+PERIOD-1<<" PASS\n";
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}
