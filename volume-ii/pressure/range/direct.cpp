// Independent small-budget reference. No cached threshold arrays,
// no precomputed prefixes, no vector intrinsics. The board uses row,
// column coordinates and stores the letter of its last visit.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
using Count=unsigned long long;
int M,kind,cutoff;
constexpr int S=1111;
int seen[2*S+1][2*S+1];
std::string word;
std::string best;
Count nodes=0,forced=0,multiplicity=0;
void run(int r,int c,int dr,int dc,int peak,int maxLoss,int net,const std::vector<int>& q) {
    int n=int(word.size());
    ++nodes;
    if(n==S){std::cerr<<"depth guard\n";std::exit(3);}
    if(n>int(best.size())){best=word;multiplicity=1;}else if(n==int(best.size()))++multiplicity;
    int prev=seen[r+S][c+S];
    const std::string head="000010000111101";
    for(int b=0;b<2;b++){
        if(prev&&int(word[prev-1]-'0')==b)continue;
        if(kind==1&&n<int(head.size())&&head[n]-'0'!=b)continue;
        if(b&&!prev&&((r==1&&c==0)||(kind==1&&c-r>=2)))continue;
        // Evaluate all suffixes again, including every cut. White steps
        // need no new peak, but are recomputed for symmetry.
        auto v=q;v.push_back(0);
        if(b)for(int j=prev;j<=n;j++)v[j]++;
        int start=v[0],big=0,small=start,gain=0;
        for(int a:v){
            big=std::max(big,a);
            small=std::min(small,a);
            gain=std::max(gain,a-small);
        }
        int g=net+(b?-1:1),mx=std::max(g,peak),loss=std::max(maxLoss,mx-g);
        bool yes=big<=M;
        if(kind==1)yes=yes&&g>=cutoff+4-M&&start<=M-4&&std::max(gain,loss)<=M-cutoff;
        else{
            yes=yes&&g>=0&&start<=cutoff;
            if(kind<0)yes=yes&&start+loss<=M;
            else yes=yes&&(kind==2?cutoff:start)+std::max(gain,loss)<=M;
        }
        if(yes){
            word.push_back(char('0'+b));seen[r+S][c+S]=n+1;
            int x=b?-dc:dc,y=b?dr:-dr;
            run(r+x,c+y,x,y,mx,loss,g,v);
            seen[r+S][c+S]=prev;word.pop_back();
        }else if(prev&&b)++forced;
    }
}
int main(int argc,char**argv){
    if(argc!=4)return 2;
    M=std::atoi(argv[1]);cutoff=std::atoi(argv[2]);kind=std::atoi(argv[3]);
    if(M<1||cutoff<0||cutoff>M||kind< -1||kind>2)return 2;
    run(0,0,-1,0,0,0,0,{0});
    std::cout<<nodes<<" "<<forced<<" "<<best.size()<<" "<<multiplicity<<"\n"<<best<<"\n";
}
