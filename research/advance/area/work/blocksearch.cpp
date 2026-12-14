#include <array>
#include <iostream>
#include <string>
#include <algorithm>
#include <vector>
using namespace std;
const string s[5]={"000111101000010","010000111101000010","1111000010010000111101000010","1100111100110000110010110110101100001101000010","1100111100110000110010110110101100001101100001100001101000010"};
const int md=45,G=2048;
struct pose{int i=G*1024+1024,h=0;};
int step[4]={G,1,-G,-1};
int8_t board[G*G];
struct event{int i;int8_t c;};
vector<event>log0;
void undo(int n){
 while(log0.size()>n){auto el=log0.back();log0.pop_back();board[el.i]=el.c;}}
bool run(pose &p,const string &w){
 for(char c:w){
    auto old=board[p.i];
    if(old==c)return false;
    log0.push_back({p.i,old});
    board[p.i]=c;
    p.h=(p.h+(c=='0'?1:3))&3;
    p.i+=step[p.h];
 }
 return true;
}
long long visited[md],hits[md];
int maxd=16; bool term=false;
string path;
struct tail{int h,a,b,x,y,z;string p,w;};
vector<tail>tails[2];
int best1=16,best2=9,u=5,v=5,nb=0,maxb=6,maxc=8;
int least[50];
void dfs(pose p,int count){
 int n=path.size();
 visited[n]++;
 hits[n]=max(hits[n],(long long)count);
 if(count>1&&nb<least[count]){
   cout<<"least "<<count<<" "<<nb<<" "<<path<<endl;least[count]=nb;
 }
 if(count>=2){
    for(auto &t:tails[path.back()=='D']){
      int x=nb+t.x, y=nb*2+t.y, z=3*nb+count+t.z;
      if(z*u<=best1*x&&z*v<=best2*y)continue;
      int l=log0.size();pose q=p;
      if(run(q,t.w)){
         if(z*u>best1*x){best1=z;u=x;}
         if(z*v>best2*y){best2=z;v=y;}
         cout<<path<<" "<<t.p<<" "<<t.h<<" "<<x<<" "<<y<<" "<<z<<" "<<count<<endl;
      }
      undo(l);
    }
 }
 if(n>=maxd||term)return;
 for(int k:{3,1,2,0}){
    if(!n&&k>1)continue;
    if(k==1&&nb>=maxb)continue;
    if(k==2&&n>=maxc&&path.find_last_not_of('C')+maxc<n)continue;
    pose q=p;
    int l=log0.size();
    if(run(q,s[k])){
      bool mark=!n||(path.back()=='D'&&k<=1);
      path+=('A'+k);
      nb+=k==1;dfs(q,count+mark);nb-=k==1;
      path.pop_back();
    }
    undo(l);
 }
}
int main(int argc,char**argv){
 int y;tail t;
 while(cin>>y>>t.h>>t.p>>t.a>>t.b>>t.x>>t.y>>t.z>>t.w)tails[y].push_back(t);
 if(argc>1)maxd=atoi(argv[1]);
 if(argc>2)maxb=atoi(argv[2]);
 if(argc>3)maxc=atoi(argv[3]);
 for(auto &x:least)x=100;
 pose p;
 if(!run(p,"01101000010"))return 1;
 dfs(p,0);
 for(int i=0;i<=maxd;i++)cout<<i<<" "<<visited[i]<<" "<<hits[i]<<"\n";
}
