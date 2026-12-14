// Derive a portable inverse index from TWO independent chart exports.
// The uncompressed input files are native-endian scratch files, one per program.
// Only the little-endian results are distributed as data. Compile as C++17.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
constexpr int H=105, M=267794, L=8, N=2359806;
using Raw=array<int,H+L>;
using Seg=array<int,4>; // intercept, left, right, representative 1-based id
using Small=uint32_t;
static_assert(sizeof(Raw)==(H+L)*4);
void need(bool b,const char*s){if(!b)throw logic_error(s);}
vector<Raw> load(const string &file){
 ifstream f(file,ios::binary);
 vector<Raw> v(N);
 need(bool(f.read((char*)v.data(),sizeof(Raw)*N))&&f.peek()==EOF,"incorrect record count");
 sort(v.begin(),v.end());
 return v;
}
struct File{
 ofstream out;
 File(const string& name):out(name,ios::binary){need(bool(out),"output file");}
 void put(Small n){for(int j=0;j<4;j++){out.put(char(n&255));n>>=8;}}
 void done(){out.close();need(bool(out),"write");}
};
bool order(const Seg&a,const Seg&b){
 if(a[0]!=b[0])return a[0]<b[0];
 if(a[1]!=b[1])return a[1]<b[1];
 if(a[2]!=b[2])return a[2]>b[2];
 return a[3]<b[3];
}
void compact(vector<Seg> &s){
 sort(s.begin(),s.end(),order);
 size_t k=0;
 for(auto a:s){
   // In a fixed intercept, all preceding intervals have left end <= a[1].
   // Retain only the intervals that set a new record on the right.
   if(k==0||a[0]!=s[k-1][0]||a[2]>s[k-1][2])s[k++]=a;
 }
 s.resize(k);
}
void check_equal(const vector<Raw>&v,const vector<Raw>&w){
 for(int i=0;i<N;i++)if(v[i]!=w[i]){
    cerr<<"mismatch at record "<<i<<"\n";
    for(auto l:{v[i],w[i]}){for(auto x:l)cerr<<x<<" ";cerr<<"\n";}
    throw logic_error("two physical exporters disagree");
 }
 cout<<"identical complete chart projections "<<N<<"\n";
}
Small point(int x,int y){
 need(abs(x)<8192&&abs(y)<8192,"bad point");
 return Small(x+8192)+(Small(y+8192)<<16);
}
int main(int argc,char**argv)try{
 if(argc!=3){cerr<<"usage: index cart.raw diag.raw\n";return 1;}
 auto v=load(argv[1]);check_equal(v,load(argv[2]));
 vector<Small> shortrows(H*M);
 vector<Seg> group[3][L+1];
 vector<int> moving[3];
 vector<int> ids(N+1);
 int minL[4]={65536,65536,65536,65536};
 int dim[3]{},bound=0;
 for(int i=1;i<=N;i++){
    const Raw&p=v[i-1];
    const int m=p[0],e=p[5],t=p[9]+p[10];
    need((m==1||m==2)&&e>=0&&e<M&&p[6]>=0&&p[6]<104&&
        p[9]>=0&&p[10]>=0&&t<=L,"chart range");
    need(bool(p[7])==bool(p[10])&&(!p[8]||p[7]),"motion");
    ++dim[int(p[7]!=0)+int(p[8]!=0)];
    for(int r=11;r<H;++r){
       need(p[r]>=0&&p[r]<=e&&(r==11||p[r]>=p[r-1]),"short bounds");
       auto &a=shortrows[M*r+p[r]];if(!a)a=i;
    }
    int val[L],b=e,mask=0;
    for(int j=0;j<t;j++){
       int k=p[H+j]>>16,l=p[H+j]&65535;
       need(k>=0&&k<4&&l>=H&&l<20000&&bool(k)==(j>=p[9]),"length or mask");
       val[j]=l;mask|=k;minL[k]=min(minL[k],l);
       b-=l+1;bound=max(bound,l);
    }
    need(mask==int(p[7]!=0)+2*int(p[8]!=0),"unused cut");
    if(mask){
       ids[i]=1;
       moving[m].push_back(i);
    }
    sort(val,val+t);
    int start=H;
    for(int j=0;j<t;j++){
       if(val[j]>=start)group[m][t-j].push_back({b,start,val[j],i});
       b+=val[j]+1;start=val[j]+1;
    }
    need(b==e,"intercept identity");
    group[m][0].push_back({b,start,1000000,i});
 }
 cout<<"dimension counts";for(auto d:dim)cout<<" "<<d;
 cout<<"; minimum lengths by tag";for(auto d:minL)cout<<" "<<d;
 cout<<"; greatest length "<<bound<<"\n";
 need(minL[1]>=H&&minL[2]>=H&&minL[3]>=H,"early motion");
 for(auto a:shortrows)if(a)ids[a]=1;
 for(int m=1;m<=2;m++){
   cout<<"mass "<<m<<" intervals by slope";
   for(auto &g:group[m]){
     compact(g);
     cout<<" "<<g.size();
     for(auto&a:g)ids[a[3]]=1;
   }
   cout<<" moving "<<moving[m].size()<<"\n";
 }
 File seeds("points.bin"),early("early.bin"),tail("segments.bin"),live("rays.bin");
 int n=0;
 for(int i=1;i<=N;++i)if(ids[i]){
    auto&p=v[i-1];ids[i]=++n;
    seeds.put(point(p[1],p[2]));
    seeds.put(p[0]==1?0:point(p[3],p[4]));
    seeds.put(128*p[5]+p[6]);
 }
 cout<<"stored roots "<<n<<"\n";
 int64_t cards=0;
 for(int r=11;r<H;r++)for(int t=0;t<M;t++){
    int a=shortrows[M*r+t];early.put(ids[a]);cards+=a!=0;
 }
 for(int m=1;m<=2;m++){
    for(auto &g:group[m]){
       tail.put(Small(g.size()));
       for(auto &a:g){
          for(int j=0;j<3;++j)tail.put(a[j]);
          tail.put(ids[a[3]]);
       }
    }
    live.put(Small(moving[m].size()));
    for(int i:moving[m]){
       const auto&p=v[i-1];
       live.put(ids[i]);live.put(p[7]);live.put(p[8]);
       for(int j=0;j<L;j++)live.put(p[H+j]);
    }
 }
 seeds.done();early.done();tail.done();live.done();
 cout<<"attained early pairs before blank "<<cards<<"\nPASS\n";return 0;
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
