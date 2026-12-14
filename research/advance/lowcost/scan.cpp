// Independent audit of the square seeds of exact five-letter costs 0..3.
// C++17, no inputs. The only mathematical data here are the rule and W.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <vector>
using namespace std;

constexpr int B=4096, O=2048*B+2048, P=104, T=1536, R=104;
constexpr int dir[4]={B,1,-B,-1};
const string W="1011000011011000011000011010000101111000010010000111"
               "1010000100001111010000101100111100110000110010110110";

void check(bool ok,const char* message){
    if(!ok){cerr<<"FAILED "<<message<<'\n';exit(1);}
}
int X(int z){return z%B-2048;}
int Y(int z){return z/B-2048;}
int offset(int i){return i%4+B*(i/4);}
unsigned char black[B*B],tile[B*B],bit[10100];
int pos[10100];
long long moves=0,ray_steps=0;
vector<array<int,2>> trie(1);
bool bad5[32];

void dictionary(){
    check(W.size()==P,"period length");
    for(int j=0;j<P;++j){
        int u=0;
        for(int t=0;t<R;++t){
            int c=W[(j+t)%P]-'0';
            if(!trie[u][c]){
                trie[u][c]=(int)trie.size();
                trie.push_back({});
            }
            u=trie[u][c];
        }
    }
    for(int mask=0;mask<32;++mask){
        int u=0;
        for(int i=4;i>=0;--i){u=trie[u][(mask>>i)&1];if(!u)break;}
        bad5[mask]=!u;
        check(bad5[mask]==(mask==0||mask==10||mask==14||mask==17||mask==31),
              "five-letter dictionary");
    }
}

// Leave the board at the end of the trace, including on early rejection.
int walk(int a,int mask,int horizon,int& used,bool prune){
    for(int j=0;j<16;++j)if(mask>>j&1)black[a+offset(j)]=1;
    int q=O,h=0,code=0,f=0;
    used=0;
    while(used<horizon){
        if(horizon>T)check(abs(X(q))<2000&&abs(Y(q))<2000,"blank grid margin");
        const int b=black[q];
        bit[used]=(unsigned char)b;
        pos[used++]=q;
        black[q]^=1;
        h=(h+1-2*b+4)&3;
        q+=dir[h];
        code=(code*2+b)&31;
        if(used>=5&&bad5[code]){
            ++f;
            if(prune&&f==4)break;
        }
    }
    pos[used]=q;
    moves+=used;
    return f;
}

void reset(int a,int len){
    for(int i=0;i<len;++i)black[pos[i]]=0;
    for(int j=0;j<16;++j)black[a+offset(j)]=0;
}

// For every point z read in the final tile, compare the board just before
// the tile at z+jd with the final board at z+(j+1)d for every j>=0.
int certify(int a,int len){
    int s=len-P,phase=-1,turn=0;
    for(int i=0;i<P;++i){
        turn+=1-2*bit[s+i];
        int j=0;
        while(j<P&&bit[s+j]==W[(i+j)%P]-'0')++j;
        if(j==P){check(phase<0,"ambiguous period");phase=i;}
        tile[pos[s+i]]^=1;
    }
    int d=pos[len]-pos[s],dx=X(pos[len])-X(pos[s]),dy=Y(pos[len])-Y(pos[s]);
    check(phase>=0&&turn%4==0&&abs(dx)==2&&abs(dy)==2,"terminal period");
    int l=X(a),r=l+3,b=Y(a),t=b+3;
    for(int i=0;i<len;++i){
        int x=X(pos[i]),y=Y(pos[i]);
        l=min(l,x);r=max(r,x);b=min(b,y);t=max(t,y);
    }
    check(l>=-2000&&r<=2000&&b>=-2000&&t<=2000,"future comparison margin");
    for(int i=s;i<len;++i){
        int q=pos[i],x=X(q),y=Y(q);
        while(l<=x&&x<=r&&b<=y&&y<=t){
            check((black[q]^tile[q])==black[q+d],"future interference");
            q+=d;x+=dx;y+=dy;
            ++ray_steps;
        }
    }
    for(int i=s;i<len;++i)tile[pos[i]]^=1;
    while(s>0&&bit[s-1]==bit[s-1+P])--s;
    return s;
}

using Owner=tuple<int,int,int,int>; // mask, x, y, E
struct Best{
    int value=-1,count=0,second=-1;
    Owner first;
    vector<Owner> all;
    void add(int v,const Owner& key,bool collect){
        if(v>value){
            second=value;value=v;count=0;first=key;all.clear();
        }
        if(v==value){
            ++count;first=min(first,key);
            if(collect)all.push_back(key);
        }else second=max(second,v);
    }
};
Best best[4][R+1];
int total[4];

bool report_all(int f,int r){
    // Include every tie at positive lengths >= 6. At lengths 1..5 the
    // score is constant within one cost, so list just the 409 free seeds.
    return r>=6||(f==0&&(r==1||r==5));
}
void record(int a,int mask,int f){
    int e=certify(a,T),hist[R+1]={};
    Owner key={mask,X(a),Y(a),e};
    best[f][0].add(e,key,false);
    ++total[f];
    for(int i=0;i<e;++i){
        int u=0,k=0;
        while(k<R&&trie[u][bit[i+k]]){
            u=trie[u][bit[i+k]];
            ++k;
        }
        ++hist[k];
    }
    int v=0;
    for(int r=1;r<=R;++r){
        v+=hist[r-1];
        if(r==5)check(f==v,"streaming cost versus cyclic dictionary");
        best[f][r].add(v,key,report_all(f,r));
    }
}

void emit(const string& prefix,const Owner& key){
    auto [m,x,y,e]=key;
    cout<<prefix<<','<<m<<','<<x<<','<<y<<','<<e<<'\n';
}

int main(){
    dictionary();
    int len;
    check(walk(O,0,9977+P,len,false)==199,"blank five-letter count");
    check(certify(O,len)==9977,"blank onset");
    for(int i=0;i<P;++i)check(bit[9977+i]==W[i]-'0',"reference phase");
    map<int,int> anchors;
    int code=0,n=0;
    for(int i=0;i<len;++i){
        for(int j=0;j<16;++j)anchors[pos[i]-offset(j)]|=1<<j;
        code=(code*2+bit[i])&31;
        if(i>=4&&code==10){
            cerr<<"blank motif "<<n+1<<" ends at "<<i<<'\n';
            if(++n==4)break;
        }
    }
    reset(O,len);
    check(n==4,"blank fourth motif");
    moves=0;ray_steps=0;
    vector<int> masks;
    for(int m=1;m<65536;++m)if((m&15)&&(m&0x1111))masks.push_back(m);
    long long tested=0;
    for(auto [a,hit]:anchors){
        check(abs(X(a))<=326&&abs(Y(a))<=326,"anchor margin");
        for(int m:masks){
            if(!(m&hit))continue;
            ++tested;
            int f=walk(a,m,T,len,true);
            if(f<4)record(a,m,f);
            reset(a,len);
        }
    }
    cerr<<"anchors "<<anchors.size()<<", normalized masks "<<masks.size()
        <<", product "<<anchors.size()*masks.size()<<", tested "<<tested
        <<", steps "<<moves<<", future comparisons "<<ray_steps<<'\n';
    cout<<"kind,N5,r,value,ties,runner_up,mask,x,y,E\n";
    for(int f=0;f<4;++f){
        check(total[f]>0,"empty cost");
        cerr<<"N5 "<<f<<", count "<<total[f]<<", greatest E "<<best[f][0].value<<'\n';
        for(int r=0;r<=R;++r){
            auto& b=best[f][r];
            string cols=","+to_string(f)+","+to_string(r)+","+to_string(b.value)
                       +","+to_string(b.count)+","+to_string(b.second);
            emit("best"+cols,b.first);
            if(report_all(f,r)){
                sort(b.all.begin(),b.all.end());
                check(b.all.size()==(size_t)b.count,"owner multiplicity");
                for(const auto& z:b.all)emit("owner"+cols,z);
            }
        }
    }
    return 0;
}

