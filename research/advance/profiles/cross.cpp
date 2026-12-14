// Independent checks in Cartesian coordinates. C++17.
// No access to the generator, Python tables or expected trajectories.
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <algorithm>
#include <vector>
#include <stdexcept>
#include <utility>
using namespace std;
using P=pair<int,int>;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
string rep(string w,int n){string r;while(n-->0)r+=w;return r;}
string rev(string w){reverse(w.begin(),w.end());for(char &b:w)b^=1;return w;}
void check(bool ok){if(!ok)throw runtime_error("cross-check failed");}
const string Z=rep(W,200);
struct Walker{
 int x=0,y=0,h=0;
 // East, north, west, south. left turns increment.
 map<P,int>c;
 int old()const{auto i=c.find({x,y});return i==c.end()?-1:i->second;}
 void go(int b){
   check(old()==-1||old()==b);
   c[{x,y}]=1-b;
   h=(h+(b?1:3))&3;
   x+=(h==0)-(h==2);y+=(h==1)-(h==3);
 }
 void back(int b,int v){
   x-=(h==0)-(h==2);y-=(h==1)-(h==3);
   h=(h+(b?3:1))&3;
   if(v<0)c.erase({x,y});else c[{x,y}]=v;
 }
 void run(const string&s){for(char b:s)go(b-'0');}
};
using Key=pair<char,int>;
map<Key,pair<int,string>> cert;
string link(Key a){
 string t=cert.at(a).second;
 return a.first=='W'?W.substr(0,a.second)+t:rev(t)+W.substr(104-a.second);
}
bool valid(string s,const string &q,int k){
 for(int i=k;i<=int(s.size());i++)
   if(q.find(s.substr(i-k,k))==string::npos)return false;
 return true;
}
bool impossible(Walker&p,string s,const string&A,int k,int limit){
 if(!limit)return false;
 int v=p.old();
 for(int b=0;b<2;b++){
    if(v>=0&&v!=b)continue;
    if(A.find(s.substr(s.size()-k+1)+char('0'+b))==string::npos)continue;
    p.go(b);bool f=impossible(p,s+char('0'+b),A,k,limit-1);
    p.back(b,v);if(!f)return false;
 }
 return true;
}
void inputs(){
 ifstream in("links.txt");char s;int a,b;string u;
 while(in>>s>>a>>b>>u)check(cert.emplace(Key{s,a},pair<int,string>{b,u}).second);
 check(in.eof()&&cert.size()==44);
 for(char s:string("WV")){
   string w=s=='W'?W:rev(W);
   Walker p;p.run(rep(w,6));int total=0;
   for(int i=0;i<104;i++){
     Key r{s,i};
     if(p.old()>=0)check(!cert.count(r));
     else{
        total++;
        auto [k,u]=cert.at(r);
        check(u.front()!=w[i]);
        string y=link(r);
        Walker l;l.run(rep(W,12)+y+rep(W,12));
        check(l.h==0&&valid(W+y+W,W+W,k));
        if(k<8){
          string prefix=w+w.substr(0,i);
          int b=1-(w[i]-48);
          string t=prefix.substr(prefix.size()-k)+char(48+b);
          if((w+w).find(t)!=string::npos){
            Walker c=p;c.go(b);
            check(impossible(c,t,w+w,k+1,23));
          }
        }
     }
     p.go(w[i]-48);
   }
   check(total==22);
 }
}
void combos(int k){
 set<int>S;int pairs=0;
 // Check every entry-exit pair, including phases with identical residue.
 for(auto&[b,x]:cert)if(b.first=='V'&&x.first>=k)
 for(auto&[a,y]:cert)if(a.first=='W'&&y.first>=k){
    int l=b.second+40*104+a.second;
    string s=rep(W,12)+link(b)+rep(W,40)+link(a)+rep(W,12);
    Walker p;p.run(s);
    check(p.h==0);
    size_t i=12*104+link(b).size()-b.second;
    check(s.substr(i,l)==Z.substr(104-b.second,l));
    check(s[i-1]!=Z[103-b.second] && s[i+l]!=W[a.second]);
    check(valid(s,W+W,k));
    S.insert(l%104);pairs++;
 }
 cout<<k<<"-legal: "<<pairs<<" pairs, "<<S.size()<<" residues\n";
 check(S.size()==vector<size_t>({102,101,88,60,32})[k-4]);
}
int main(){
 inputs();
 for(int k=4;k<=8;k++)combos(k);
 cout<<"PASS\n";
}
