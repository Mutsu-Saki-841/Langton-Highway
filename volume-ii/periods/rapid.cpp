// SPDX-License-Identifier: MIT
// Exact meet-in-the-middle record spacing check. See RECORDS.md.
// Coordinates x (east), y (north).  A board byte is 0 for unknown,
// 1 for known white, 2 for known black. No approximate hash comparison.
#include <map>
#include <set>
#include <unordered_set>
#include <unordered_map>
#include <vector>
#include <string>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <chrono>
#include <cstdlib>
using namespace std;
using U=unsigned long long;
static const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static const string V="0000111101";
constexpr int R=450,S=901,O=R*(S+1),MAXD=128,N=316;
constexpr int delta[4]={S,1,-S,-1};
static int legal[128],rev[128];
static string heads[N];
static int trie[30000][2],endhead[30000],amount=1;
static int middle,limit,depth,base,source,bound;
static U visits=0,hits=0,total=0,traces=0,joins=0;
static unsigned char board[S*S],scar[S*S];
static char front[500];
static int origin[256],nOrigin=0;
static int minGap=10000,maxGap=-1,minJ=1000,maxJ=-1000;
static int lev(int z){return z%S+z/S-2*R;}
[[noreturn]]static void fail(const char* s){cerr<<s<<"\n";exit(1);}
struct Atom {int z;int c;};
struct Trail {int low,n;U a,b;};
static vector<Atom> constraints;
static vector<Trail> tails;
static vector<int> bag[2*MAXD+4][4][128];
static unordered_set<U> last45;
static bool firstV,plain;
static set<int> accepted;
static ofstream out;
static vector<pair<int,int>> knownBefore[N];
static vector<map<int,int>> possibilities[N];
static U prior[S*S][2];
// Intersect the final colours over every admitted source history.
static void makepast(const string& src){
    ifstream file(src); if(!file)fail("need histories");
    map<int,set<pair<int,int>>> common;
    string w;int idx;
    while(file>>idx>>w){
       if(firstV)w+=V;
       if(w.size()!=45||idx<0||idx>=N)fail("length");

       int cur=O,h=0;map<int,int> post;
       for(int i=44;i>=0;i--){
          cur-=delta[h];int b=w[i]-'0';post.emplace(cur,2-b);
          h=(h+3+2*b)&3;
       }
       if(firstV)possibilities[idx].push_back(post);
       if(!common.count(idx))common[idx].insert(post.begin(),post.end());
       else{
          auto& options=common[idx];
          for(auto it=options.begin();it!=options.end();){
             auto p=post.find(it->first);
             if(p==post.end()||p->second!=it->second)it=options.erase(it);
             else ++it;
          }
       }
    }
    for(int i=0;i<N;i++){knownBefore[i].assign(common[i].begin(),common[i].end());}
}
static void insert(int i) {
 string word=(middle?V:"")+heads[i];
 int u=0;
 for(char c:word) {int b=c-'0';if(!trie[u][b])trie[u][b]=amount++;u=trie[u][b];}
 endhead[u]=i+1;
}
// Relative origin here is the NEXT record. At an earlier visit the
// colour is the complement of the next read there. The n-th bit of
// a,b is the (n+1)-st predecessor read. At a leaf keep all requirements
// on the join board, including the common start of the terminal head.
static void backwardNode(int z,int h,int q,int n,U a,U b){
 if(n==(middle?35:45)&&!last45.count(a))return;
 if(n==depth){
    int r=lev(z)+2;
    if(r>1||r< -MAXD)fail("bad level");
    int lo=constraints.size();
    // list all first-read requirements, in order of increasing distance from join
    for(int j=0;j<nOrigin;j++){
       int pt=origin[j];
       constraints.push_back({pt-z,scar[pt]});
    }
    auto fin=constraints.begin()+lo;
    sort(fin,constraints.end(),[=](Atom A,Atom B){
       auto weight=[=](Atom X){
          int p=z+X.z;
          if(lev(p)>=(firstV?-4:-2) && X.c==2)return -1000-(abs(p%S-R)+abs(p/S-R));
          return abs(p%S-z%S)+abs(p/S-z/S);
       };
       int x=weight(A),y=weight(B);return x!=y?x<y:A.z<B.z;
    });
    int id=tails.size();
    tails.push_back({lo,nOrigin,a,b});
    for(int last=0;last<128;last++){
      int cur=last;bool ok=true;
      for(int j=6;j>=0;j--){
         int bit=q>>j&1;
         if(!(legal[cur]>>bit&1)){ok=false;break;}
         cur=(2*cur+bit)&127;
      }
      if(ok)bag[r+MAXD][h][last].push_back(id);
    }
    return;
 }
 z-=delta[h];int l=lev(z);
 if(l>=0)return;
 int old=scar[z],mask=rev[q];
 if(old)mask&=3^old;
 if(l==-1)mask&=n==0?2:1;
 if(!old)origin[nOrigin++]=z;
 for(int bit=0;bit<2;bit++)if(mask>>bit&1){
    scar[z]=bit+1;
    backwardNode(z,(h+3+2*bit)&3,(q>>1)+(bit<<6),n+1,
      n<64?a|(U(bit)<<n):a,n<64?b:b|(U(bit)<<(n-64)));
 }
 if(!old)--nOrigin;
 scar[z]=old;
}
static void join(int z,int h,int q,int u,int gap,int j){
 ++joins;
 if(endhead[u]){
    ++hits;
    if(out.is_open())out<<source<<" "<<endhead[u]-1<<" "<<j<<" "<<string(front,gap)<<"\n";
    if(gap<minGap||j<minJ||j>maxJ||hits<3){
       cout<<"gap="<<gap<<" j="<<j<<" i="<<source<<" h="<<endhead[u]-1<<" word="<<string(front,gap)<<"\n"<<flush;
    }
    minGap=min(minGap,gap);maxGap=max(maxGap,gap);minJ=min(minJ,j);maxJ=max(maxJ,j);
    return;
 }
 auto old=board[z];
 int mask=legal[q]&(old?old:3);
 for(int b=0;b<2;b++)if(trie[u][b]&&(mask>>b&1)){
    board[z]=2-b;
    int g=(h+1+2*b)&3;
    join(z+delta[g],g,(2*q+b)&127,trie[u][b],gap,j);
 }
 board[z]=old;
}
// Only a necessary condition was cached. Compare the entire board now,
// then replay the chosen suffix and try all terminal heads.
static void tryTail(int z,int h,int q,int n,const Trail& t){
 ++total;
 for(int k=t.low;k<t.low+t.n;k++){
    Atom r=constraints[k];
    int o=board[z+r.z];
    if(o&&o!=r.c)return;
 }
 ++traces;
 int path[MAXD];unsigned char saved[MAXD];
 for(int i=depth-1;i>=0;i--){
    int b=(i<64?t.a>>i:t.b>>(i-64))&1;
    path[i]=z;saved[i]=board[z];
    if((board[z]&&board[z]!=(1<<b))||!(legal[q]>>b&1))fail("stitch");
    board[z]=2-b;
    front[n+depth-1-i]='0'+b;
    h=(h+1+2*b)&3;z+=delta[h];q=(2*q+b)&127;
 }
 if(h!=0||lev(z)!=2)fail("port");
 join(z,h,q,0,n+depth,(z%S-z/S)/2);
 for(int i=0;i<depth;i++)board[path[i]]=saved[i];
}
struct Span{int from,to;};
struct Key{U a,b;bool operator==(const Key&k)const{return a==k.a&&b==k.b;}};
struct Hash{size_t operator()(Key k)const{return k.a*0xa0761d6478bd642fULL^k.b;}};
static unordered_map<Key,Span,Hash> memo;
struct Admit{int z,c,id;};
static vector<Admit> matches;
static unsigned char partial[S*S];
static const int LOOK=20, SIDE=10;
static U cover[4][16];
static void toggle(int z,int level){
 if(level>=-2 && level<2)cover[level+2][(z%S)>>6]^=1ULL<<((z%S)&63);
}
static U readRow(int k,int x){
 int start=x>>6,b=x&63;
 return ((cover[k][start]>>b)|(b?(cover[k][start+1]<<(64-b)):0))&2097151;
}
static Span compatible(int z,int h,int q,int level,int local){
   // Last 20 reads and incoming heading reconstruct their relative cells
   // and post-flip colours. Encode also the height and 21 columns on
   // rows s=0,1 (plus -2,-1 if the first source is preceded by V).
   // Exactly 51 and 63 significant bits fit in the two 64-bit fields.
   U first=U(local)|(U(h)<<LOOK)|(U(level+MAXD)<<(LOOK+2));U second=0;
   int pt=O+(z%S-R-SIDE)*(1-S);
   int px=z%S-SIDE;
   first=(first<<21)|readRow(3,px);
   second=readRow(2,px);
   if(firstV)second|=(readRow(1,px)<<21)|(readRow(0,px)<<42);
   Key sig{first,second}; auto it=memo.find(sig);
   if(it!=memo.end())return it->second;
   if(memo.size()>1800000 || matches.size()>25000000){memo.clear();matches.clear();}
   int history[LOOK];
   int p=z,f=h;
   for(int k=0;k<LOOK;k++){
      p-=delta[f];history[k]=p;partial[p]=board[p];
      f=(f+3+2*((local>>k)&1))&3;
   }
   for(int j=0,v=pt;j<2*SIDE+1;j++,v+=1-S){
      partial[v]=board[v];partial[v+S]=board[v+S];
      if(firstV){partial[v-S]=board[v-S];partial[v-2*S]=board[v-2*S];}
   }
   int begin=matches.size();
   for(int i:bag[level+MAXD][h][q]){
      auto t=tails[i];
      bool ok=true;
      Admit gate{0,0,i};
      for(int k=t.low;k<t.low+t.n;k++){
         const auto& a=constraints[k];int old=partial[z+a.z];
         if(old&&old!=a.c){ok=false;break;}
         if(!old&&!gate.c)gate={a.z,a.c,i};
      }
      if(ok)matches.push_back(gate);
   }
   for(int y:history)partial[y]=0;
   for(int j=0,v=pt;j<2*SIDE+1;j++,v+=1-S){partial[v]=partial[v+S]=partial[v-S]=partial[v-2*S]=0;}
   Span r{begin,(int)matches.size()};memo.emplace(sig,r);return r;
}
static int dist[R+2][4][128];
struct State{int l,h,q;};
static void reach(){
 vector<State> pending;
 for(int l=-R;l<=1;l++)for(int h=0;h<4;h++)for(int q=0;q<128;q++){
    if(l>=-MAXD&&!bag[MAXD+l][h][q].empty())pending.push_back({l,h,q});
    else dist[l+R][h][q]=1000;
 }
 for(size_t i=0;i<pending.size();i++){
    auto [l,h,q]=pending[i];
    int p=l+(h<2?-1:1);if(p < -R || p>1)continue;
    int f=(h+3+2*(q&1))&3;
    for(int b=0;b<2;b++){
       int r=(q>>1)+(b<<6);
       if((legal[r]>>(q&1)&1)&&dist[p+R][f][r]>dist[l+R][h][q]+1){
          dist[p+R][f][r]=dist[l+R][h][q]+1;
          pending.push_back({p,f,r});
       }
    }
 }
}
static void forwardNode(int z,int h,int q,int level,int n,int local,U alive){
 if(level==2||dist[level+R][h][q]+n>bound)return;
 ++visits;
 if(level>=-MAXD && n+depth>=base && !bag[level+MAXD][h][q].empty()){
    if(plain) {
        for(int i : bag[level+MAXD][h][q])tryTail(z,h,q,n,tails[i]);
    } else {
        Span r=compatible(z,h,q,level,local);
        for(int i=r.from;i<r.to;i++){
           auto a=matches[i];int t=board[z+a.z];
           if(!a.c||!t||t==a.c)tryTail(z,h,q,n,tails[a.id]);
        }
    }
 }
 if(n>=bound)return;
 int old=board[z],mask=legal[q]&(old?old:3);
 if(level>=(firstV?-2:0))toggle(z,level);
 for(int b=0;b<2;b++)if(mask>>b&1){
    U next=alive;
    if(!old && firstV){next&=~prior[z][b];if(!next)continue;}
    board[z]=2-b;front[n]='0'+b;
    int g=(h+1+2*b)&3;
    forwardNode(z+delta[g],g,(2*q+b)&127,level+(g<2?1:-1),n+1,(local*2+b)&((1<<LOOK)-1),next);
 }
 if(level>=(firstV?-2:0))toggle(z,level);
 board[z]=old;
}
int main(int argc,char**argv){
 auto tic=chrono::steady_clock::now();
 if(argc<5 || argc>7)fail("record_gap AA|AB|BA|BB min max reverse [output|-] [plain]");
 string mode=argv[1];
 if(mode!="AA" && mode!="AB" && mode!="BA" && mode!="BB")fail("mode");
 firstV=mode[0]=='B';middle=mode[1]=='B';plain=argc==7;
 if(plain && string(argv[6])!="plain")fail("cache mode");
 base=stoi(argv[2]);limit=stoi(argv[3]);depth=stoi(argv[4]);
 if(depth<45||depth>120||base<depth+62||limit+72>=R||base>limit)fail("parameters");
 bound=limit-depth;
 ifstream fin("heads-certified.txt");
 for(int i=0;i<N;i++){if(!(fin>>heads[i])||heads[i].size()!=62)fail("input");}
 makepast(firstV?"V35.txt":"histories.txt");
 int idx;string w;ifstream check("V35.txt");int lines=0;
 while(check>>idx>>w){
    if(w.size()!=35||idx<0||idx>=N)fail("V size");
    accepted.insert(idx);lines++;
    if(middle)last45.insert(stoull(w,nullptr,2));
 }
 if(accepted.size()!=11||lines!=460)fail("bad V35 input");
 if(!middle){
    ifstream hists("histories.txt");lines=0;
    while(hists>>idx>>w){
       if(w.size()!=45||idx<0||idx>=N)fail("length");
       last45.insert(stoull(w,nullptr,2));lines++;
    }
    if(lines!=78334)fail("histories");
 }
 if(argc>=6 && string(argv[5])!="-"){
    out.open(argv[5],ios::binary);
    if(!out)fail("output");
 }
 for(int i=0;i<N;i++)if(!middle||accepted.count(i))insert(i);
 if(W.size()!=104||amount>30000)fail("W");
 for(int i=0;i<104;i++){
    int x=stoi((W+W).substr(i,8),nullptr,2);
    legal[x>>1]|=1<<(x&1);rev[x&127]|=1<<(x>>7);
 }
 string common=(middle?V:"")+heads[0].substr(0,20);
 if(middle){
    common=V+heads[*accepted.begin()];
    for(int i:accepted){
       string r=V+heads[i];
       while(r.compare(0,common.size(),common))common.pop_back();
    }
    if(common.size()!=57)fail("common");
    cout<<"trunk="<<common<<" size="<<common.size()<<" histories="<<last45.size()<<"\n"<<flush;
 }
 for(int z=0;z<S*S;z++)board[z]=lev(z)>=(firstV?-2:0)||z==O-S?1:0;
 int z=O,h=0;
 for(char c:common){
    int b=c-'0';
    if(!scar[z]){origin[nOrigin++]=z;scar[z]=b+1;}
    h=(h+1+2*b)&3;z+=delta[h];
 }
 backwardNode(O,0,stoi(common.substr(0,7),nullptr,2),0,0,0);
 cout<<"reverse="<<tails.size()<<" require="<<constraints.size()<<"\n"<<flush;
 reach();
 for(source=0;source<N;source++) {
    if(firstV && !accepted.count(source))continue;
    for(auto [key,col]:knownBefore[source])board[key]=col;
    int cur=O,g=0,q=0,p[62],old[62],n=0;
    for(char c:heads[source]){
       int b=c-'0';
       if(board[cur]&&board[cur]!=(1<<b))fail("input color");
       p[n]=cur;old[n]=board[cur];front[n++]=c;board[cur]=2-b;
       g=(g+1+2*b)&3;cur+=delta[g];q=(2*q+b)&127;
    }
    for(auto& row:cover)for(auto& v:row)v=0;
    for(int k=firstV?-2:0;k<=1;k++)for(int x=-200;x<=200;x++){
       int z=O+x+(k-x)*S;if(board[z]==2)toggle(z,k);
    }
    U alive=1;
    if(firstV){
       alive=0;
       for(size_t i=0;i<possibilities[source].size();i++){
          if(i>=64)fail("too many");
          alive|=1ULL<<i;
          for(auto [z,c]:possibilities[source][i])prior[z][2-c]|=1ULL<<i;
       }
       if(!alive)fail("no permitted history");
    }
    forwardNode(cur,g,q,lev(cur),n,stoi(heads[source].substr(62-LOOK),nullptr,2),alive);
    for(auto& row:possibilities[source])for(auto [z,c]:row)prior[z][2-c]=0;
    for(int i=61;i>=0;i--)board[p[i]]=old[i];
    for(auto [key,col]:knownBefore[source])board[key]=lev(key)>=(firstV?-2:0)||key==O-S?1:0;
 }
 cout<<"mode="<<mode<<" memo="<<memo.size()<<" candidates="<<matches.size()<<" middle="<<middle<<" base="<<base<<" limit="<<limit<<" depth="<<depth<<" nodes="<<visits<<" pairs="<<total<<" colors="<<traces<<" join="<<joins<<" hits="<<hits<<" min="<<minGap<<" max="<<maxGap<<" j=["<<minJ<<","<<maxJ<<"] sec="<<chrono::duration<double>(chrono::steady_clock::now()-tic).count()<<"\n";
 if(out.is_open()){out.close();if(!out)fail("write");}
 if(mode!="AA" && hits)fail("unresolved record");
}
