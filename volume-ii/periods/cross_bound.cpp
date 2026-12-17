// SPDX-License-Identifier: MIT
// Joint spacing of record starts in two perpendicular diagonal projections.
#include <vector>
#include <array>
#include <map>
#include <unordered_map>
#include <set>
#include <iostream>
#include <fstream>
#include <string>
#include <algorithm>
#include <cstdlib>
using namespace std;
const string V="0000111101", W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int R=230,S=461,O=R*(S+1),D[4]={S,1,-S,-1};
static bool legal[256];
static string heads[316];static vector<pair<int,string>> histories[2];
static int level(int z){return z/S+z%S-2*R;}
static int lateral(int z){return z%S-z/S;}
static int board[S*S];
static long long counttry=0;
struct Pre {string bits;vector<pair<int,int>> post;int mx[2];};
static vector<Pre> prior[2][316];
static long long tracks=0;
// Test the existence of an extension through target time +102.
static bool nextGood(int z,int h,int q,int n,int end,int gate,int a){
 if(n==end)return true;
 if(n<gate&&level(z)>=2)return false;
 int old=board[z];
 for(int b=0;b<2;b++){
    if(old?old!=1+b:b&&level(z)>=(a?-2:0))continue;
    int w=(2*q+b)&255;if(!legal[w])continue;
    int f=(h+1+2*b)&3;board[z]=2-b;
    bool ok=nextGood(z+D[f],f,w,n+1,end,gate,a);
    board[z]=old;if(ok)return true;
 }
 return false;
}
// Store the last colour written on each source prehistory site.
static void build(int a,int i,const string&w){
 Pre p{w,{}, {-1000,-1000}};
 int z=O,h=0;
 for(int j=44;j>=0;--j){
    z-=D[h];int b=w[j]-'0';
    if(!board[z]){board[z]=2-b;p.post.push_back({z,2-b});}
    h=(h+3+2*b)&3;p.mx[0]=max(p.mx[0],-lateral(z));p.mx[1]=max(p.mx[1],lateral(z));
 }
 for(auto [v,c]:p.post)board[v]=0;
 prior[a][i].push_back(p);
}
// The 45 bits preceding the target overlap the 62-bit source head for
// every t tested. Sign + means a target north-arrival faces east in the
// source frame. The opposite heading is sign -.
static int test(int a,int b,int t,const string& seq,int i,const string& target,int expect){
 int pos[230],head[230],newcell[230],n=0,z=O,h=0,q=0,countNew=0;
 ++counttry;
 bool ok=true;
 for(int i=0;i<t+62;i++){
    int bit=seq[i]-'0';
    q=(2*q+bit)&255;
    if(i>=7&&!legal[q]){ok=false;break;}
    if(i<(a?242:124)&&level(z)>=2){ok=false;break;}
    if(board[z]?board[z]!=1+bit:bit&&(level(z)>=0||z==O-S)){ok=false;break;}
    if(!board[z])newcell[countNew++]=z;
    pos[n]=z;head[n]=h;n++;board[z]=2-bit;
    h=(h+1+2*bit)&3;z+=D[h];
 }
 int sign=ok?(head[t]==1?1:head[t]==3?-1:0):0;
 if(expect&&expect!=sign)sign=0;
 int newlevel=sign?sign*lateral(pos[t]):0;
 for(int j=0;j<t&&sign;j++){
   if(sign*lateral(pos[j])>=newlevel-(b&&j<t-10?2:0))sign=0;
 }
 if(sign){
    for(int j=0;j<countNew;j++)board[newcell[j]]=0;
    for(int j=0;j<n;j++)if(!board[pos[j]])board[pos[j]]=seq[j]-'0'+1;
    bool valid=false;
    vector<const Pre*> possible;
    for(auto& u:prior[a][i]){
       if(t<45&&u.bits.compare(t,45-t,target,0,45-t))continue;
       if(u.mx[sign>0]>=newlevel-(b&&t>=10?2:0))continue;
       bool good=true;
       for(auto [v,c]:u.post)if(board[v]&&board[v]!=c){good=false;break;}
       if(good)possible.push_back(&u);
    }
    for(int j=0;j<n;j++)board[pos[j]]=2-(seq[j]-'0');
    for(auto r:possible){
       int save[45],ns=0;
       for(auto [v,c]:r->post)if(!board[v]){board[v]=c;save[ns++]=v;}
       ++tracks;
       valid=nextGood(z,h,q,t+62,t+102,a?242:124,a);
       for(int j=0;j<ns;j++)board[save[j]]=0;
       if(valid)break;
    }
    if(!valid)sign=0;
 }
 for(int j=0;j<countNew;j++)board[newcell[j]]=0;
 return sign;
}
int main(){
 ifstream f("heads-certified.txt");for(string&w:heads)f>>w;
 for(int i=0;i<104;i++)legal[stoi((W+W).substr(i,8),nullptr,2)]=true;
 for(int b:{0,1}){
  ifstream in(b?"V35.txt":"histories.txt");string u;int i;
  while(in>>i>>u){histories[b].push_back({i,u+(b?V:"")+heads[i]});build(b,i,u+(b?V:""));}
 }
 int minus[2][2]={{41,51},{69,79}};
 int plus[2][2]={{97,107},{107,107}};
 if(histories[0].size()!=78334||histories[1].size()!=460)return 2;
 for(int a:{0,1})for(int b:{0,1}){
   set<int> ids;
   for(const auto& [i,t]:histories[a])ids.insert(i);
   counttry=tracks=0;
   for(int t=1;t<plus[a][b];t+=2){
       int low=max(0,t-45),len=62-low,begin=45+low-t;
       unordered_map<string,vector<int>> match;
       for(int i:ids)match[heads[i].substr(low)].push_back(i);
       for(const auto& [j,s]:histories[b]){
          auto it=match.find(s.substr(begin,len));
          if(it==match.end())continue;
          for(int i:it->second){
            string word=heads[i]+s.substr(begin+len);
            if(word.size()!=size_t(62+t))return 3;
            // Check both signs below the negative threshold. Above that
            // threshold only a positive example would disprove the bound.
            int sign=test(a,b,t,word,i,s,t<minus[a][b]?0:1);
            if(sign!=0){
                cerr<<"unresolved "<<i<<" "<<j<<" "<<t<<" "<<sign<<"\n";return 1;
            }
          }
       }
   }
   cout<<(a?'B':'A')<<(b?'B':'A')<<" minima "<<minus[a][b]<<","<<plus[a][b]
       <<" overlaps "<<counttry<<" extensions "<<tracks<<"\n"<<flush;
 }
}
