// Transposed check: fix a target, vary all window lengths.
// Use the progression lists from scale.cpp, but no horizontal sweep data.
#define SCALE_COLUMNS
#include "scale.cpp"
constexpr int T0=1872000, STOP=(T0+PER)/104;
static_assert(T0==300*PER&&T0==6*R0);
constexpr int COUNT=STOP-Q0, SIZE=(COUNT+63)/64;
struct Vec{
  U x[SIZE]{};
  // Inclusive in the quotient Q=floor(r/104). Zero is never a free mask.
  void fill(int a,int b,int parity){
    a=max(a,Q0)-Q0;b=min(b,STOP-1)-Q0;
    if(b<a)return;
    U pattern=parity<0?~U(0):(U(0x5555555555555555ULL)<<parity);
    U u=(~U(0)<<(a%64))&pattern,v=(~U(0)>>(63-(b%64)))&pattern;
    int i=a/64,j=b/64;
    if(i==j){x[i]|=u&v;return;}
    x[i++]|=u;
    while(i<j)x[i++]|=pattern;
    x[i]|=v;
  }
};
struct Column{Vec one,two;};
using Batch=array<Column,PER>;
struct Summary{int one=0,two=0,turn=0,missing=0,wrong=0,entry=0;};
int pop(U x){return __builtin_popcountll(x);}
array<Summary,PER> V;
Batch leftC,rightC,firstC;
void build(Batch&data,int s){
  data={};
  for(int t=0;t<PER;t++)data[t].two.fill(-quot(2*s+LOW-(T0+t),208),STOP,-1);
  for(int m=1;m<=2;m++){
    List L;
    for(auto&f:board[m])reduce(f,s,L);
    for(auto [a,b,c,d,p]:L){
       // y=(n-b)/104 must be a*Q modulo p.
       if(!c){test(!a&&b>0&&d>=b&&d<267794,"fixed point");continue;}
       test(c>=1&&(a==0||p<=2)&&p>=1,"modulus of a moving start");
       test(b-a*s>0&&b-a*s<267794,"lower strip");
       test(d-c*s>0&&d-c*s<267794,"upper strip");
       // In boundary j=4 the 15 extra periods of Q must not flip any parity test.
       test(!(a<=4&&c>=4&&p==2&&a%2==1),"fourth boundary");
       int start=rem(b,104);
       for(int t=start;t<PER;t+=104){
          int n=T0+t;
          int l=-quot(d-n,104*c),h=(a?quot(n-b,104*a):STOP);
          if(l>h||l>=STOP||h<Q0)continue;
          int k=(n-b)/104,parity=-1;
          if(a%p==0){if(k%p)continue;}
          else{test(a%2&&p==2,"parity test");parity=k%2;}
          auto&out=m==1?data[t].one:data[t].two;
          out.fill(l,h,parity);
       }
    }
  }
}
void compare(const Batch&A,const Batch&B,bool advance){
   int tail=COUNT%64;
   for(int t=0;t<PER;t++){
     auto&v=V[t];auto&a=A[t];auto&b=B[t];
     const int n=T0+t;
     for(int j=0;j<SIZE;j++){
       U valid=(j==SIZE-1&&tail)?(U(1)<<tail)-1:~U(0);
       U x=a.one.x[j],y=a.two.x[j],z=b.one.x[j],w=b.two.x[j];
       test(!(x&~y)&&!((x|y)&~valid),"nesting");
       if(advance){
          z>>=1;w>>=1;
          if(j+1<SIZE){
             z|=b.one.x[j+1]<<63;w|=b.two.x[j+1]<<63;
          }else{
             U end=U(1)<<((COUNT-1)%64);
             if(v.entry==1)z|=end;
             w|=end;
             test((x&end)==(z&end)&&(y&end),"terminal segment");
          }
       }
       test(!((x^z)&(y^w)),"jump of two");
       v.one+=pop(x^z);v.two+=pop(y^w);v.turn+=pop((x^z)|(y^w));
       v.missing+=pop(valid&~y);
       v.wrong+=pop(v.entry==1?(valid&~x):((valid&~y)|x));
     }
   }
}
int main(int argc,char**argv)try{
  if(argc!=3){cerr<<"usage: scale_columns stream.raw output.txt\n";return 1;}
  load(argv[1]);
  Batch *a=&leftC,*b=&rightC;
  build(*a,0);firstC=*a;
  // Below R0 all prices are at least three. At r>=STOP*104 the
  // constant classification agrees with the ray entry criterion.
  for(int t=0;t<PER;++t){
     auto&v=V[t];v.entry=2;
     for(auto&x:board[1])if((T0+t-x.e)%(104*x.A.size())==0)v.entry=1;
     v.wrong=v.missing=R0-5;
     test(!(firstC[t].two.x[0]&1),"initial segment");
  }
  for(int s=1;s<104;++s){build(*b,s);compare(*a,*b,false);swap(a,b);}
  compare(*a,firstC,true);
  ofstream out(argv[2]);
  for(int t=0;t<PER;t++){
     auto&v=V[t];
     out<<t<<" "<<v.entry<<" "<<v.one<<" "<<v.two<<" "<<v.turn<<" "<<v.missing<<" "<<v.wrong<<"\n";
  }
  out.close();test(bool(out),"write");cout<<"PASS\n";
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}
