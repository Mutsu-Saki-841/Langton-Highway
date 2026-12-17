// Common definitions for the full three-contact cover.  C++17.
// A packed point is O+x+y*WID. First-coordinate east, second north.
#pragma once
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <map>
#include <vector>
#include <array>
namespace ant {
using U=unsigned long long;
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int HIGH=3000000;
#ifndef GRID
#define GRID 2099
#endif
constexpr int WID=GRID,R=WID/2,O=R*(WID+1),COUNT=WID*WID;
constexpr int move[]={WID,1,-WID,-1};
constexpr int axis[]={-2,1,2,-1};
int group=-1,index=-1;
void need(bool b,const char* msg){
    if(!b){
        std::fprintf(stderr,"UNRESOLVED %d %d %s\n",group,index,msg);
        std::exit(3);
    }
}
inline int X(int z){return z%WID-R;}
inline int Y(int z){return z/WID-R;}
inline int proj(int z,int a){
    int s=X(z)+(std::abs(a)==1?Y(z):-Y(z));
    return a>0?s:-s;
}
inline int inc(int a){
    return (a>0?2:-2)*(1+(std::abs(a)==1?WID:-WID));
}
inline bool inside(int z,int n=0){
    return std::max(std::abs(X(z)),std::abs(Y(z)))<=R-n;
}
int point(int x,int y){
    need(std::max(std::abs(x),std::abs(y))<R-2,"coordinate");
    return O+x+y*WID;
}
struct Gap{int a,m,c;};
struct Input{
    int p,q;
    Gap g[2];
    int dim;
};
Input read(FILE*f,int d){
    int16_t a[10];need(std::fread(a,2,10,f)==10,"short row");
    Input s{};
    s.p=point(a[0],a[1]);s.q=point(a[2],a[3]);
    need(s.p!=s.q,"overlap");s.dim=d;
    for(int k=0;k<2;k++){
        int h=a[4+3*k],m=a[5+3*k],c=a[6+3*k];
        if(k>=d)need(h==0&&m==0&&c==0,"dimension");
        else{
            need(h&&std::abs(h)<=2&&m>0&&m<4&&c>=11,"bad gap");
            for(int j=0;j<2;j++){
                int v=proj(j?s.q:s.p,h);
                need((m>>j&1)?v>=c+4:v<=c-11,"seed sides");
            }
            s.g[k]={h,m,c};
        }
    }
    return s;
}
// A fixed two-site orbit.  End the bounded list just below the level B
// of a clean phase-zero position. Every first visit above that level is a
// translate of one of the 22 recorded third sites.
struct Pilot{
    int z[HIGH+1],h[HIGH+1],f[HIGH+1],nf=0,second=-1;
    unsigned char w[HIGH+1],board[COUNT];
    int n=0,B=0,ax=0,root=0;
    std::vector<int> near;
    std::array<int,22> far{};
    void run(Input s){
        board[s.p]=board[s.q]=1;z[0]=O;h[0]=0;
        unsigned tgt=0,k=0;
        for(int i=72;i<104;i++)tgt=2*tgt+W[i]-'0';
        root=second=-1;nf=0;int last=-1,first=-1,hi=0;
        for(int i=0;;i++){
            need(i<HIGH && inside(z[i],1),"parent guard");
            int u=board[z[i]],b=u&1;
            if(u<2)f[nf++]=i;
            if(u==1){
                if(z[i]==s.p)need(second<0,"contact order");
                if(z[i]==s.q)second=i;
            }
            board[z[i]]=(u^1)|2;
            w[i]=(unsigned char)('0'+b);k=2*k+b;
            h[i+1]=(h[i]+1+2*b)&3;
            z[i+1]=z[i]+move[h[i+1]];
            n=i+1;
            if(root>=0){
                need(w[i]==W[i-root],"extension mismatch");
                if(n==root+104)break;
            }else if(k==tgt&&n>=104&&second>=0&&!std::memcmp(w+n-104,W,104)){
                ax=axis[h[n]];
                if(last!=n-104){
                    first=n-104;hi=std::max({0,proj(s.p,ax),proj(s.q,ax)});
                    for(int j=0;j<first;j++)hi=std::max(hi,proj(z[j],ax));
                }
                last=n;
                if(n-first>=312 && proj(z[n-104],ax)>hi){
                    B=proj(z[n],ax);root=n;
                }
            }
        }
        need((board[s.p]&board[s.q]&2)&&second>=0,"parent missing seed");
        near.clear();int nr=0;
        for(int j=0;j<nf;j++){
            int t=f[j];board[z[t]]=0;
            if(t>second){
                int a=proj(z[t],ax);
                if(a<B)near.push_back(t);
                else if(a<B+4){need(nr<22,"front overflow");far[nr++]=t;}
            }
        }
        need(nr==22&&B>std::max({0,proj(s.p,ax),proj(s.q,ax)}),"front deficit");
    }
};
U digest=0;
inline void logint(int x){digest=digest*1000003u+uint32_t(x);}
} // ant
