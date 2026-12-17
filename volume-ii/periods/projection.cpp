// SPDX-License-Identifier: MIT
// Independent C++17 reconstruction of the local-mask and history lists.
// The list files are read for comparison only; they do not drive the search.
#include <array>
#include <vector>
#include <unordered_map>
#include <set>
#include <iostream>
#include <fstream>
#include <string>
#include <cstdlib>
#include <algorithm>
using namespace std;
using U=unsigned long long;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string V="0000111101";
const int R=120,S=241,O=R*(S+1),D[4]={S,1,-S,-1},AREA=21,FULL=(1<<AREA)-1;
static bool legal[9][256];
static int label[S*S],location[AREA];
static U observed[1<<AREA];
static bool exterior[1<<AREA];
static vector<pair<int,int>> entries;
static vector<int> positions[7];
static unordered_map<U,bool> memo;
static unsigned char initial[S*S],moving[S*S];
static vector<string> heads;
static int generated=0,standard=0;
static unsigned long long tested=0,enumerated=0;
static void require(bool v,const char*what){if(!v){cerr<<what<<"\n";exit(1);}}
static int level(int z){return z/S+z%S-2*R;}
static int handle(int z,int h){return 2*label[z]+h/2;}
static int advance(int h,int b){return (h+1+2*b)%4;}
static void explore(){
  fill(label,label+S*S,-1);
  int k=0;
  for(int y=2;y>=-3;--y)for(int x=2;x>=-3;--x)if(x+y<0){
    int p=O+x+S*y;
    label[p]=k;location[k++]=p;
    positions[-x-y].push_back(p);
  }
  require(k==AREA,"area");
  for(int z:location)for(int h=0;h<4;h++){
    int p=z-D[h];
    if((level(z)-h)%2==0&&level(p)<0&&label[p]<0)entries.emplace_back(z,h);
  }
  require(entries.size()==6,"ports");
  vector<int> q={0};exterior[0]=true;
  for(size_t j=0;j<q.size();j++){
    for(auto [z,h]:entries){
      int a=q[j],w=0,len=0;
      while(label[z]>=0){
        observed[a]|=U(1)<<handle(z,h);
        int bit=1<<label[z];
        int b=!!(a&bit);
        len=min(len+1,8);w=(2*w+b)&255;
        if(!legal[len][w])break;
        a^=bit;h=advance(h,b);z+=D[h];
      }
      if(label[z]<0&&level(z)<0&&!exterior[a]){
        exterior[a]=true;q.push_back(a);
      }
    }
  }
  cout<<"external="<<q.size()<<" ports="<<entries.size()<<"\n"<<flush;
  require(q.size()==262364,"outside");
}
static bool witness(int id,int care,int ink){
 U key=(U(id)<<42)|(U(care)<<21)|U(ink);
 auto f=memo.find(key);if(f!=memo.end())return f->second;
 bool ok=false;
 int free=FULL^care;
 for(int m=free;;m=(m-1)&free){
    ++enumerated;
    if((observed[m|ink]>>id)&1){ok=true;break;}
    if(!m)break;
 }
 if(memo.size()>1600000)memo.clear();
 memo.emplace(key,ok);
 return ok;
}
static bool fit(int z,int h){
 int l=-level(z);
 if(l>6)return true;
 require(l>0&&(l-h)%2==0,"level");
 for(int home:positions[l]){
   int delta=z-home,care=0,ink=0;
   for(int k=0;k<AREA;k++){
      int b=initial[location[k]+delta];
      care|=int(b!=0)<<k;ink|=int(b==2)<<k;
   }
   if(!witness(handle(home,h),care,ink))return false;
 }
 return true;
}
static bool reverse_search(int z,int h,int word,int n,int goal,U repr,set<string>*result){
 if(n==goal){
   if(result){
      string line;
      for(int t=goal-1;t>=0;--t)line+=char('0'+((repr>>t)&1));
      result->insert(line);
   }
   return true;
 }
 ++tested;
 z-=D[h];const int r=level(z);if(r>=0)return false;
 int old=initial[z];bool ok=false;
 for(int b=0;b<2;b++){
   if(old==1+b||!legal[8][(b<<7)|word])continue;
   if(r==-1 && b!=(n==0))continue;
   int g=(h+3+2*b)%4;
   initial[z]=1+b;
   if(fit(z,g)&&reverse_search(z,g,(b<<6)|(word>>1),n+1,goal,repr|(U(b)<<n),result))ok=true;
   initial[z]=old;
   if(!result&&ok)break;
 }
 return ok;
}
static bool histories(const string& word,int goal,set<string>*result){
 fill(initial,initial+S*S,0);fill(moving,moving+S*S,0);
 int z=O,h=0,code=1,k=1;
 for(char c:word){
   int b=c-'0';
   k=min(k+1,8);code=(code*2+b)&255;
   if(!legal[k][code])return false;
   if(moving[z]){if(moving[z]!=1+b)return false;}
   else{
      if(b&&(level(z)>=0||z==O-S))return false;
      initial[z]=1+b;
   }
   moving[z]=2-b;h=advance(h,b);z+=D[h];
 }
 return reverse_search(O,0,stoi(word.substr(0,7),nullptr,2),0,goal,0,result);
}
static unsigned char forwardBoard[S*S];
static string prefix;
static void generate(int z,int h,int code){
 int n=prefix.size();
 if(n==62){
   generated++;
   if((W+W).find(prefix)!=string::npos){++standard;require(prefix==(W+W).substr(55,62),"standard");return;}
   if(histories(prefix,25,nullptr))heads.push_back(prefix);
   return;
 }
 int old=forwardBoard[z];
 for(int b=0;b<2;b++){
   if(n==5&&b)continue;
   if((old&&old!=1+b)||(!old&&b&&(level(z)>=0||z==O-S)))continue;
   int q=(2*code+b)&255;
   if(!legal[min(n+2,8)][q])continue;
   int next=advance(h,b);
   prefix.push_back(char('0'+b));forwardBoard[z]=2-b;
   generate(z+D[next],next,q);
   forwardBoard[z]=old;prefix.pop_back();
 }
}
static void compare_file(const string& path,int size,bool precedingV){
 ifstream f(path);int n=0;
 for(int i=0;i<(int)heads.size();i++){
    set<string> rows;
    histories((precedingV?V:"")+heads[i],size,&rows);
    for(const auto& h:rows){
       string value;int idx;
       require(bool(f>>idx>>value)&&idx==i&&value==h,"history mismatch");
       n++;
    }
 }
 string more;
 require(!(f>>more),"extra history");
 cout<<"length="<<size<<" exact="<<n<<"\n"<<flush;
 require(n==(precedingV?460:78334),"history count");
}
int main(){
 for(int n=1;n<=8;n++)for(int j=0;j<104;j++)legal[n][stoi((W+W).substr(j,n),nullptr,2)]=true;
 explore();generate(O,0,1);
 cout<<"forward="<<generated<<" standard="<<standard<<" heads="<<heads.size()<<"\n"<<flush;
 require(generated==7242&&standard==1&&heads.size()==316,"heads");
 ifstream f("heads-certified.txt");string row;
 for(const auto& w:heads)require(bool(f>>row)&&row==w,"head file");
 require(!(f>>row),"extra head");
 compare_file("V35.txt",35,true);
 compare_file("histories.txt",45,false);
 cout<<"tested="<<tested<<" mask tests="<<enumerated<<"\n";
}
