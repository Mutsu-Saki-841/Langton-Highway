// Width-dependent sets of EXACT totals, not the cumulative inequality.
// Compile C++17. Input: either of record.py's two physical chart streams.
// A progression endpoint is stored as 104*a*Q+b, where r=104*Q+s.
// The event sweep proves an affine formula for every Q in each class mod 60.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
int quot(int n,int d){return n<0?-((-n+d-1)/d):n/d;}
int rem(int n,int d){return n-d*quot(n,d);}
void test(bool b,const char*why){if(!b)throw logic_error(why);}
struct Chart{int e;vector<int> A,B,C;};
vector<Chart> board[3];
constexpr int R0=312000,Q0=R0/104,PER=6240, LOW=65469;
static_assert(R0%PER==0);
constexpr int ONE=106259;
int base[3],skip=0;
void load(const char*name){
  ifstream f(name,ios::binary);
  vector<int> occ[3];occ[1].resize(ONE);occ[2].resize(ONE);
  occ[1][9977]=occ[2][9977]=1;
  int stops[208]={},early[104]={},cnt[3]={},ml=0;
  for(int i=0;i<2359806;++i){
    array<int,113> row;
    test(bool(f.read((char*)row.data(),sizeof(row))),"chart input");
    int m=row[0],e=row[5],l=row[9],h=row[10];
    test((m==1||m==2)&&e>0&&e<=(m==1?106258:267793)&&l+h<=8&&h<=5,"price range");
    Chart z{e,{}, {}, {}};
    for(int j=0;j<l+h;++j){
      int t=row[105+j],x=(t&65535)+1,k=t>>16;
      ml=max(ml,x);
      test(k>=0&&k<=3&&(k!=0)==(j>=l),"growth tags");
      if(k)(k==1?z.A:k==2?z.B:z.C).push_back(x);
    }
    for(int b=m;b<=2;++b)if(e<ONE)occ[b][e]=1;
    if(!h)continue;
    test(e>=1267,"moving entry bound");
    ++cnt[m];
    if(m==1){
       test(z.A.size()==size_t(h)&&h<=2,"one-site shape");
       for(int j=e;j<ONE;j+=104*h)occ[1][j]=occ[2][j]=1;
    }
    if(h==1){
       test(z.A.size()==1&&e-z.A[0]<=226098,"single cap");
       if(m==2&&e<=11808&&e>=z.A[0])early[e%104]=1;
    }
    if(h==2&&z.A.size()==2){
       test(e<=170459,"two-cap entry");
       int b=e-2*max(z.A[0],z.A[1]);stops[e%208]=max(stops[e%208],b);
    }
    if(m==1||h>=2)board[m].push_back(z);
    if(m==1&&h>=2)board[2].push_back(z);
  }
  test(f.peek()==EOF&&ml==9849&&cnt[1]==22&&cnt[2]==83181,"chart census");
  test(*min_element(stops,stops+208)==LOW&&*min_element(early,early+104)==1,"lower interval");
  // Positive bound at every 955..11807. Smaller values never move in this range of r.
  test(*min_element(occ[2].begin()+955,occ[2].begin()+11808)==1,"small positives");
  base[1]=accumulate(occ[1].begin(),occ[1].end(),0);
  base[2]=accumulate(occ[2].begin(),occ[2].begin()+955,0);
  test(base[2]==596&&!occ[2][954],"small negatives");
  for(int m=1;m<=2;m++)cout<<"mass "<<m<<" initial part "<<base[m]<<" variable charts "<<board[m].size()<<"\n";
}
struct Progression{
  int a,b,c,d,p; // inclusive endpoints, step 104p
};
using List=vector<Progression>;
// One free axis, before the first clipping and at all clipped points.
List expand(const vector<int>&A,int s){
   if(A.empty())return {{0,0,0,0,1}};
   int lo=quot(s-*max_element(A.begin(),A.end()),104);
   int hi=-quot(*min_element(A.begin(),A.end())-s,104);
   int k=int(A.size());
   test(Q0+lo>=1&&hi>=lo,"positive free length");
   List P={{0,0,k,104*k*lo,k}};
   for(int i=lo+1;i<=hi;i++){
      int b=0;for(int x:A)b+=min(104*i,s-x);
      P.push_back({k,b,k,b,1});
   }
   return P;
}
void reduce(const Chart&z,int s,List &out){
   auto A=expand(z.A,s),B=expand(z.B,s);
   int k=int(z.A.size()),l=int(z.B.size()),t=0,u=0,P=0;
   test(k>=1,"first-axis tag");
   if(!z.C.empty()){
      test(z.C.size()==1&&((k==1&&(l==1||l==0))||(k==2&&l==1)),"coupled chart");
      // Joint cap reached at u+v=Q+t. Below, both individual axes are free.
      int x=z.C[0];t=-quot(x-s,104);
      test(Q0+t>=2&&A[0].d/(104*k)>t&&(!l||B[0].d/(104*l)>t),"separated joint cap");
      if(k==2)out.push_back({0,z.e,0,z.e,1}); // below-cap steps omit precisely index 1
      int p=k==1&&l==1?2:1;
      out.push_back({0,z.e+(k==2?208:0),k+1,z.e+104*(k+1)*(t-1),p});
      u=s-x;P=1;
   }else if(l)test(min(k,l)==1||k==l,"sum of progressions");
   for(auto a:A)for(auto b:B){
      bool v=a.a<a.c,w=b.a<b.c;
      int h=v&&w?gcd(k,l):v?k:w?l:1;
      Progression r{a.a+b.a+P,a.b+b.b+z.e+u,a.c+b.c+P,a.d+b.d+z.e+u,h};
      if(P&&v&&w){r.a++;r.b+=104*t;}
      out.push_back(r);
   }
}

// In one column n=104*y+z an event is at y=a*Q+b. Positive p starts
// one congruence, negative p ends it. A zero p starts a counting interval.
struct Edge{
  int a,b,p,i,j;
  bool operator<(const Edge&t)const{return a!=t.a?a<t.a:b<t.b;}
  int point(int q)const{return a*q+b;}
};
using I=long long;
using U=uint64_t;
constexpr U full=(U(1)<<60)-1;
struct Tally{ int gap; array<int,6> num{},step{}; };
using Answers=array<Tally,PER>;
Answers result[3];
U bits[32768];
int pops[32768];
void masks(){
  int k=0;
  for(int g=1;g<=5;g++)for(int h=0;h<g;h++){
    U m=0;for(int i=h;i<60;i+=g)m|=U(1)<<i;
    int l=1<<k++;
    for(int j=0;j<l;j++)bits[l+j]=bits[j]|m;
  }
  for(int j=0;j<32768;j++)pops[j]=__builtin_popcountll(bits[j]);
}
int upto(int k,int y){
  return pops[k]*(y/60)+__builtin_popcountll(bits[k]&((U(1)<<(y%60))-1));
}
void count(vector<Edge>&E,int z,int s,int mass){
   sort(E.begin(),E.end());
   for(int i=1;i<(int)E.size();i++){
      Edge x=E[i-1],y=E[i];
      int delta=y.point(Q0)-x.point(Q0);
      test(delta>=0&&((y.a==x.a)||delta>=60),"event stability");
      if(x.a!=y.a)skip=max(skip,-quot(y.b-x.b-60,y.a-x.a));
   }
   for(int w=0;w<60;w++){
      int q=Q0+w,r=104*q+s;
      auto&ans=result[mass][104*w+s];
      int active=0,level=-1,last=0,a=0,counts[15]={};
      for(auto e:E){
         int y=e.point(q);
         if(level>=0&&level<6&&last<y){
            int d=e.a-a;
            ans.num[level]+=upto(active,y)-upto(active,last);
            ans.step[level]+=pops[active]*d;
            if(mass==2&&a==2&&bits[active]!=full){
               U miss=full^bits[active];
               int b=last%60;
               int h=(miss>>b)?__builtin_ctzll(miss>>b):60-b+__builtin_ctzll(miss);
               if(last+h<y)ans.gap=min(ans.gap,104*(last+h)+z-2*r);
            }
         }
         last=y;a=e.a;
         if(!e.p){level=e.i;continue;}
         int p=abs(e.p),u=p*(p-1)/2+(p==1?0:rem(e.i*w+e.j,p));
         int t=counts[u]+(e.p>0?1:-1);
         test(t>=0,"unmatched end");counts[u]=t;
         if(t==0)active&=~(1<<u);else active|=1<<u;
      }
      test(level==6&&active==0,"sweep end");
   }
}
void sweep(int s,int m){
   List L;
   for(const auto&t:board[m])reduce(t,s,L);
   if(s==0)cout<<"mass "<<m<<" progressions at s=0 "<<L.size()<<"\n";
   for(int j=0;j<60;j++){
      auto&a=result[m][104*j+s];
      int r=R0+104*j+s;
      if(m==2){
        a.gap=1000000;
        a.num[0]=r-954+base[m];a.num[1]=r;a.num[2]=LOW;
        a.step[0]=a.step[1]=PER;
      }else a.num[0]=base[m];
   }
   vector<Edge> lines[104];
   int h=(m==1?0:2),b=(m==1?ONE:2*s+LOW+1);
   for(int z=0;z<104;z++){
       lines[z].push_back({h,-quot(z-b,104),0,h,0});
       for(int k=h+1;k<=6;k++)
          lines[z].push_back({k,-quot(z-k*s-1,104),0,k,0});
   }
   for(auto [a,x,c,y,p]:L){
      test(p>=1&&p<=5&&a<=c&&c<6&&104*Q0*(c-a)+y-x>=0,"endpoints");
      test((c-a)%p==0&&(y-x)%(104*p)==0,"residue at other end");
      test(104LL*c*Q0+y<=6LL*R0+6*s,"right fence");
      if(c<h||(c==h&&y<b)){
         test(104LL*c*Q0+y<104LL*h*Q0+b,"discard at left");
         continue;
      }
      int z=rem(x,104),lo=(x-z)/104,hi=(y-z)/104;
      lines[z].push_back({a,lo,p,a,lo});
      lines[z].push_back({c,hi+1,-p,a,lo});
   }
   for(int z=0;z<104;z++)count(lines[z],z,s,m);
}
#ifndef SCALE_COLUMNS
int main(int argc,char **argv)try{
  if(argc!=3){cerr<<"scale stream.raw answers.txt\n";return 1;}
  load(argv[1]);masks();
  for(int m=1;m<=2;++m)for(int s=0;s<104;++s)sweep(s,m);
  ofstream f(argv[2]);
  for(int j=0;j<PER;j++){
     f<<j;
     int r=R0+j;
     for(int m=1;m<=2;++m){
        auto&a=result[m][j];
        for(int t=0;t<6;t++){
           test(0<=a.num[t]&&a.num[t]<=r&&a.step[t]<=PER&&a.step[t]>=0,"counts");
           f<<" "<<a.num[t]<<" "<<a.step[t];
        }
     }
     int g=result[2][j].gap;
     test(g>LOW&&g<r,"first gap in third interval");f<<" "<<g<<"\n";
  }
  f.close();test(bool(f),"output");
  cout<<"sufficient Q for visited events "<<skip<<", table starts at r="<<R0<<"\nPASS\n";
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}
#endif
