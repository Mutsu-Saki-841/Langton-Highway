// Cross-check a table from rapid.cpp against one common preceding board,
// all 45-bit histories and a 102-bit physical continuation. Record frame N.
#include <algorithm>
#include <array>
#include <bitset>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
#include <map>
#include <cstdlib>
using namespace std;
constexpr int H=450,L=2*H+1,O=H*(L+1),S=316;
const int D[4]={L,1,-L,-1};
using U=unsigned long long;
using M=bitset<448>;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string V="0000111101";
string head[S];
vector<string> before[S];
unordered_set<U> match[S];
int mask[128];
unsigned char cells[L*L],tagged[L*L];
struct Restrict{M good[2];};
static Restrict filter[97*97];
int id(int z){return (z%L-H+48)*97+z/L-H+48;}
vector<int> keys;
M all;
void need(bool q){if(!q){cerr<<"inconsistent input\n";exit(1);}}
void prepare(int i){
    for(int k:keys)tagged[k]=0;
    keys.clear();all.reset();
    need(before[i].size()<=448);
    for(size_t j=0;j<before[i].size();j++)all[j]=1;
    for(size_t j=0;j<before[i].size();j++){
        auto &w=before[i][j];need(w.size()==45);
        set<int> seen;
        int p=O,g=0;
        for(int k=44;k>=0;k--){
            p-=D[g];
            int b=w[k]-48;
            if(seen.insert(p).second){
                if(!tagged[p]){
                    keys.push_back(p);tagged[p]=1;
                    for(auto &z:filter[id(p)].good)z=all;
                }
                filter[id(p)].good[b].reset(j); // post-flip colour must be 1-b
            }
            g=(g+3+2*b)&3;
        }
    }
}
int visits;
bool extend(int z,int h,int word,M eligible,int left){
    if(left==0||++visits>4096)return true; // uncertain branches are retained
    int old=cells[z];
    int bits=mask[word]&(old?old:(z%L+z/L>=2*H?1:3));
    bool ok=false;
    for(int b=0;b<2&&!ok;b++)if(bits>>b&1){
        M use=eligible;
        if(!old&&tagged[z]){use&=filter[id(z)].good[b];if(use.none())continue;}
        cells[z]=2-b;
        int g=(h+1+2*b)&3;
        ok=extend(z+D[g],g,(2*word+b)&127,use,left-1);
    }
    cells[z]=old;
    return ok;
}
long long totals[5],guard;
int path[501];
bool accept(int b,int j,const string& s,int via,int want){
    ++totals[0];
    U q=0;
    for(size_t k=s.size()-(via?35:45);k<s.size();k++)q=q*2+s[k]-48;
    if(!match[b].count(q))return false;
    ++totals[1];
    if(!all.any())return false;
    int z=O,h=0,u=0,n=0;
    M eligible=all;
    string w=s+(via?V:"")+head[b];
    bool valid=true;
    for(char c:w){
        if(n==int(s.size()))need(z==O+1+j+(1-j)*L&&!h);
        int v=c-48;
        need((v==0||v==1)&&(n<7||(mask[u]>>v&1)));
        if(cells[z])need(cells[z]==1+v);
        else{
            need(!v||z%L+z/L<2*H);
            if(tagged[z]){eligible&=filter[id(z)].good[v];if(!eligible.any()){valid=false;break;}}
        }
        path[n++]=z;cells[z]=2-v;
        h=(h+1+2*v)&3;
        z+=D[h];u=(2*u+v)&127;
    }
    if(valid){
        ++totals[2];visits=0;
        valid=extend(z,h,u,eligible,want-62);
        guard+=visits>4096;
        totals[3]+=valid;
    }
    while(n>0)cells[path[--n]]=0;
    return valid;
}

int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argc!=5)return 2;
    string mode=argv[1];need(mode.size()==2);
    bool via=mode[1]=='B';
    int want=atoi(argv[2]);need(62<=want&&want<=144);
    ifstream src(argv[3]);ofstream dest(argv[4],ios::binary);
    ifstream hs("heads-certified.txt"),hist("histories.txt"),vh("V35.txt");
    need(src&&dest&&hs&&hist&&vh);
    for(auto &s:head)need(bool(hs>>s)&&s.size()==62);
    string t;
    int i,n=0,m=0;
    while(hist>>i>>t){
        need(0<=i&&i<S&&t.size()==45);n++;
        if(mode[0]=='A')before[i].push_back(t);
        if(!via)match[i].insert(stoull(t,nullptr,2));
    }
    while(vh>>i>>t){
        need(0<=i&&i<S&&t.size()==35);m++;
        if(mode[0]=='B')before[i].push_back(t+V);
        if(via)match[i].insert(stoull(t,nullptr,2));
    }
    need(n==78334&&m==460);
    for(int j=0;j<104;j++){
        int v=stoi((W+W).substr(j,8),nullptr,2);
        mask[v>>1]|=1<<(v&1);
    }
    int a,b,j,current=-1;map<int,long long> sizes;
    while(src>>a>>b>>j>>t){
        need(0<=a&&a<S&&0<=b&&b<S&&t.size()>=62&&t.size()<=378&&t.size()+want+10<2*H-4);
        need(t.compare(0,62,head[a])==0);
        if(a!=current){current=a;prepare(a);}
        if(accept(b,j,t,via,want)){
            dest<<a<<' '<<b<<' '<<j<<' '<<t<<'\n';
            sizes[t.size()+(via?10:0)]++;
        }
    }
    need(src.eof());
    dest.close();need(bool(dest));
    cout<<"selected "<<mode<<" future "<<want<<" input "<<totals[0]<<" target "<<totals[1]
        <<" compatible "<<totals[2]<<" continued "<<totals[3]<<" overestimate "<<guard<<'\n';
    for(auto [g,k]:sizes)cout<<g<<' '<<k<<'\n';
}
