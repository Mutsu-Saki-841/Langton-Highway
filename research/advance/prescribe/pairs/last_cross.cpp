// Second, direct projection for the last width of price disagreement.
// Feed either *unsorted* 113-integer chart stream (record.py) and the
// small six-width data from last_cross.py. No segment/motion indexes used.
#include <array>
#include <vector>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <cstdint>
using namespace std;
constexpr int M=106259, S=13222, T=610, H=105;
using Chart=array<int,113>;
using Row=array<unsigned char,S>;
vector<Row> small(T);
vector<int> entry(M,3),first(M,M+256),last(M,4),good(S,M+256);
array<int,104> large;
long long prices=0;
int rayMin=M, movingMin=M,unsat=M;
int maxOneE=0,maxOneStop=0;
struct Piece{
 int e,n,x[8];
 int value(int r)const{
    int a=e;for(int j=0;j<n;j++)a-=max(0,x[j]-r);
    return a;
 }
};
vector<Piece> ones,very;
void want(bool a,const char*why){if(!a)throw runtime_error(why);}
void readRaw(const Chart&v){
 int m=v[0],e=v[5],d=v[10],t=v[9]+d;
 want(m==1||m==2,"mass");
 int L=0;
 Piece z{};z.e=e;z.n=t;
 for(int j=0;j<t;j++)L=max(L,z.x[j]=(v[H+j]&65535)+1);
 if(m==1){maxOneE=max(maxOneE,e);maxOneStop=max(maxOneStop,L);}
 if(e<S){
   if(m==2)good[e]=min(good[e],L);
   entry[e]=min(m,entry[e]);
 }
 for(int r=11;r<H;r++)if(v[r]<S)small[r][v[r]]=min(int(small[r][v[r]]),m);
 if(v[104]<S){
    for(int r=H;r<T;r++){
       int n=z.value(r);
       if(n>=S)break;
       small[r][n]=min(int(small[r][n]),m);
    }
 }
 if(d){
    for(int j=v[9];j<t;j++)rayMin=min(rayMin,z.x[j]);
    movingMin=min(movingMin,z.value(T));
    if(m==2&&d==1&&t==1&&e-L>=10012)
        large[e%104]=min(large[e%104],e);
 }
 if(m==2&&L>T)unsat=min(unsat,z.value(T));
 if(m!=1)return;
 auto put=[&](){
    int hi=*max_element(z.x,z.x+8);
    if(z.e<M){
        first[z.e]=min(first[z.e],max(H,hi));
        entry[z.e]=1;
    }
    if(hi>T)ones.push_back(z);
    if(z.value(T)<S&&hi>T)very.push_back(z);
 };
 put();
 if(d){
    want(!v[8]&&d<=2,"quadrant");
    // Increase both lengths without solving any inverse formula.
    for(int step=1;step<=(M+124)/104+1;step++){
        z.e+=104*d;
        for(int j=v[9];j<t;j++)z.x[j]+=104;
        put();
    }
 }
}
int main(int argc,char**argv) try {
 if(argc!=4){cerr<<"usage: last_cross file.raw short.txt computed.txt\n";return 1;}
 for(auto&v:small)v.fill(3);
 large.fill(M);
 ifstream in(argv[1],ios::binary);Chart v;
 for(int i=0;i<2359806;i++){
    want(bool(in.read((char*)v.data(),sizeof(v))),"missing chart");
    readRaw(v);
 }
 want(in.peek()==EOF,"extra chart");in.close();
 want(rayMin>T&&unsat>=955&&movingMin>=955&&*max_element(large.begin(),large.end())<=11808,"coverage");
 want(maxOneE==M-1&&maxOneStop==3210,"one-site extent");
 cout<<"min moving length plus one "<<rayMin<<", min unsaturated two-site at 610 "<<unsat
     <<", min moving at 610 "<<movingMin<<"\n";
 for(int n=211;n<S;n++){
    if(entry[n]==2)want(good[n]<=T,"no stable root at 610");
    if(n>=955)want(entry[n]<=2,"missing entry");
 }
 for(const auto&p:very){
    for(int r=T;r<S+20;r++){
       int n=p.value(r);
       if(n>=S)break;
       if(entry[n]!=1)last[n]=max(last[n],r);
    }
 }
 ifstream aux(argv[2]);
 for(int r=5;r<T;r++){
    int blank;
    want(bool(aux>>blank),"blank");
    if(r<=10){
       for(int n=211,t;n<S;n++){want(bool(aux>>t),"short costs");small[r][n]=t;}
    }
    if(blank<S)small[r][blank]=0;
 }
 // Independently derive all 106048 entry labels in scope.
 entry[9977]=0;last[9977]=4;
 for(int r=5;r<T;r++){
    for(int n=211;n<S;n++)if(small[r][n]!=entry[n])last[n]=max(last[n],r);
 }
 // For a one-site time n>=S with first[n]<610 we need the direct
 // comparison at short widths as well. Re-read the original stream.
 vector<array<int,113>> low;
 in.open(argv[1],ios::binary);
 for(int i=0;i<2359806;i++){
    want(bool(in.read((char*)v.data(),sizeof(v))),"second read");
    if(v[0]==1)low.push_back(v);
 }
 want(low.size()==2058,"one-site count");
 vector<int> seen(M,0);
 for(int r=11;r<T;r++){
    for(auto&a:low){
        int n=a[5];
        if(r<H)n=a[r];
        else for(int j=0;j<a[9]+a[10];j++)n-=max(0,1+(a[H+j]&65535)-r);
        seen[n]=r;
    }
    for(int n=S;n<M;n++)if(entry[n]==1&&seen[n]!=r)last[n]=r;
 }
 int count;
 want(bool(aux>>count),"one-site short projections");
 vector<int> mask(M,0);
 for(int i=0;i<count;i++){
    int r,n;want(bool(aux>>r>>n),"one-site short value");
    mask[n]|=1<<r;
 }
 for(int n=S;n<M;n++)if(entry[n]==1)for(int r=5;r<=10;r++)
    if(!(mask[n]&(1<<r)))last[n]=max(last[n],r);
 // At a one-site time all widths from first[n] are already covered.
 // Directly inspect every smaller width down to the first missing one.
 for(int n=211;n<M;n++)if(entry[n]==1){
    want(first[n]<=n+20,"entry has no permanent upper witness");
    for(int r=first[n]-1;r>=T;r--){
        bool found=false;
        for(auto&p:ones){
            prices++;
            if(p.value(r)==n){found=true;break;}
        }
        if(!found){last[n]=r;break;}
    }
 }
 ofstream out(argv[3]);int num=0;
 for(int n=211;n<M;n++)if(n<S||entry[n]==1){
    out<<n<<" "<<entry[n]<<" "<<last[n]+1<<"\n";num++;
 }
 out.close();want(bool(out),"output");
 cout<<"one-site extended terms "<<ones.size()<<" direct long evaluations "<<prices
     <<" last-price rows "<<num<<"\nPASS\n";
} catch(exception&e){cerr<<e.what()<<"\n";return 2;}
