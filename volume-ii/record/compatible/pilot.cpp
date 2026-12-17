// Diagnostic for 45-bit compatible histories, not a closure certificate.
#include <array>
#include <algorithm>
#include <vector>
#include <string>
#include <iostream>
#include <fstream>
#include <map>
#include <cassert>
#include <cstdlib>
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int N=512,O=(N/2)*(N+1),delta[4]={N,1,-N,-1},P=316;
struct Bits{
    unsigned long long x[7];
    bool live()const{for(auto v:x)if(v)return true;return false;}
    void set(int j){x[j/64]|=1ull<<(j%64);}
    void clear(int j){x[j/64]&=~(1ull<<(j%64));}
};
unsigned char cell[N*N],nextbits[128],first[N*N],forbid[N*N];
Bits ok[N*N][2];
int head,todo=128,powers=29;
unsigned long long ways[48][4],seen[P],both[P];
vector<string> pred[P];
int pos[300],w[300];
void walk(int t,int z,int dir,int word,int paid,Bits possible){
    if(t==todo){
        auto &ct=ways[paid];
        ++ct[0];++seen[head];
        bool q=possible.live();
        if(q){++ct[1];++both[head];}
        int v=0,m=0;
        for(int i=t-1;i>=0;i--){
            int u=pos[i];
            v+=w[i]-(first[u]==2);
            first[u]=1+w[i];m=max(m,v);
        }
        for(int i=0;i<t;i++)first[pos[i]]=0;
        assert(v==paid);
        if(m<=powers+4){ct[2]++;ct[3]+=q;}
        return;
    }
    int old=cell[z];
    int mask=nextbits[word];
    if(old)mask&=old;
    else if(paid>=powers)mask&=1;
    for(int b=0;b<=1;b++)if(mask>>b&1){
        Bits on=possible;
        if(!old&&forbid[z])for(int j=0;j<7;j++)on.x[j]&=ok[z][b].x[j];
        int h=(dir+1+2*b)%4;pos[t]=z;w[t]=b;
        cell[z]=2-b;
        walk(t+1,z+delta[h],h,(2*word+b)&127,paid+(b&&!old),on);
    }
    cell[z]=old;
}
int main(int argc,char **argv){
    assert(argc==5);ifstream a(argv[1]),d(argv[2]);todo=atoi(argv[3]);powers=atoi(argv[4]);
    assert(a&&d&&todo<=240&&todo>=62&&powers<48);
    for(int i=0;i<104;i++){
        int n=0;
        for(int k=0;k<7;k++)n=2*n+W[(i+k)%104]-48;
        nextbits[n]|=1<<(W[(i+7)%104]-48);
    }
    string s;int i;
    while(d>>i>>s)pred[i].push_back(s);
    for(int y=0;y<N;y++)for(int x=0;x<N;x++)if(x+y>=N)cell[y*N+x]=1;
    cell[O-N]=1;
    while(a>>s){
        assert(head<P&&s.size()==62&&pred[head].size()<=7*64);
        Bits all{};
        for(int j=0;j<int(pred[head].size());j++)all.set(j);
        vector<int> unique;
        for(int j=0;j<int(pred[head].size());j++){
            auto word=pred[head][j];
            int z=O,h=0;
            map<int,int> r;
            for(int k=44;k>=0;k--){
                z-=delta[h];int b=word[k]-48;
                r.emplace(z,1-b);
                h=(h+3+2*b)%4;
            }
            for(auto [v,b]:r){
                if(!forbid[v]){unique.push_back(v);forbid[v]=1;ok[v][0]=ok[v][1]=all;}
                ok[v][1-b].clear(j);
            }
        }
        int h=0,z=O,u=0,paid=0;
        Bits mask=all;
        for(int j=0;j<62;j++){
            int b=s[j]-48,old=cell[z];
            if(!old&&forbid[z])for(int k=0;k<7;k++)mask.x[k]&=ok[z][b].x[k];
            assert(!old||old==1+b);
            u=(2*u+b)&127;paid+=b&&!old;
            pos[j]=z;w[j]=b;
            cell[z]=2-b;h=(h+1+2*b)%4;z+=delta[h];
        }
        for(int k=0;k<7;k++)assert(all.x[k]==mask.x[k]);
        if(paid<=powers)walk(62,z,h,u,paid,all);
        for(int j=0;j<62;j++){
            int v=pos[j];cell[v]=(v%N+v/N>=N||v==O-N)?1:0;
        }
        for(int v:unique)forbid[v]=0;
        ++head;
    }
    assert(head==P);
    unsigned long long n[4]={};
    for(int j=0;j<=powers;j++){
        cout<<j;
        for(int k=0;k<4;k++){cout<<' '<<ways[j][k];n[k]+=ways[j][k];}
        cout<<'\n';
    }
    cout<<"all";
    for(auto v:n)cout<<' '<<v;
    cout<<'\n';
    int active=0;
    for(int k=0;k<P;k++)active+=both[k]>0;
    cout<<"heads "<<active<<'\n';
}
