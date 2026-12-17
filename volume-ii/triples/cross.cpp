// Independent Cartesian replay. Recover W from the blank board, verify the
// final three cycles, recompute contacts and defects, and certify shorter
// eight-cycle blocks. No calls to main.cpp or shared simulation code.
// g++ -O3 -std=c++17 cross.cpp -o cross && ./cross parents.txt table.txt
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
namespace {
constexpr int side=8192,C=4096,center=C*(side+1);
constexpr int step[]={1,side,-1,-side}; // east north west south
int row,group=-1,index0,needed;
int64_t length,blocks;
uint8_t grid[side*side]; // 1=black, 2=has been read
vector<int> clearable,pos;
string reads,standard;
bool valid9[512];
struct Gate{int a,m,l;};
struct Choice{int gate,site,t;};
vector<Choice> choices;
array<Gate,3> base;
int P,Q,pilot1,pilot2;
void ck(bool p,const char* s){
    if(!p){cerr<<"row "<<row<<" group "<<group<<" "<<s<<"\n";exit(2);}
}
int point(int x,int y){
    ck(-C<x&&x<C-1&&-C<y&&y<C-1,"board limits");return center+x+side*y;
}
int measure(int z,int a){
    int k=z%side-C+(abs(a)==1?1:-1)*(z/side-C);
    return a>0?k:-k;
}
int translated(int z,int a){
    int u=(a<0?-512:512);
    return point(z%side-C+u,z/side-C+(abs(a)==1?u:-u));
}
int rel(int z,Gate g){
    int k=measure(z,g.a)-g.l;return k<0?-1:(k<4?0:1);
}
void walk(int n,int mass,int *seed,int *hit){
    for(int j:clearable)grid[j]=0;
    clearable.clear();
    for(int i=0;i<mass;i++){
        ck(!grid[seed[i]],"seeds coincide");
        grid[seed[i]]=1;clearable.push_back(seed[i]);
    }
    int z=center,h=1,count=0;
    pos.resize(n+1);reads.resize(n);
    for(int i=0;i<n;i++){
        ck(z>side&&z<side*side-side&&z%side!=0&&z%side!=side-1,"plane guard");
        pos[i]=z;
        int old=grid[z];
        if(!old)clearable.push_back(z);
        if(old==1){
            ck(count<mass&&i==hit[count]&&seed[count]==z,"fresh contact");
            ++count;
        }
        reads[i]=(old&1)+'0';
        grid[z]=(old^1)|2;
        h=(h+((old&1)?1:3))&3;
        z+=step[h];
    }
    pos[n]=z;
    ck(count==mass,"missing site");
    length+=n;
}
void verify(int group0,int id,int source,int rc,int x[],Gate g[],int hit[],
            int E,int n,int axis,int expected[],int N){
    bool isP=id<0;
    int mass=isP?2:3;
    ck(0<n&&n<=3000000&&abs(axis)>=1&&abs(axis)<=2,"tail data");
    ck(x[0]==P&&x[1]==Q,"first two inputs");
    for(int i=0;i<3;i++){
        ck(abs(g[i].a)>=1&&abs(g[i].a)<=2&&g[i].l>0,"strip input");
        for(int j=0;j<mass;j++)
            ck(rel(x[j],g[i])==((g[i].m&(1<<j))?1:-1),"separating strip");
        for(int j=0;j<i;j++)ck(g[i].a!=g[j].a||abs(g[i].l-g[j].l)>4,"strips overlap");
    }
    if(isP){
        ck(!rc&&id==-1&&source==-1&&g[2].a==axis&&g[2].m==0,"parent");
        for(int j=0;j<2;j++)ck(g[j].a==base[j].a&&g[j].m==base[j].m,"parent flags");
        copy(g,g+3,base.begin());pilot1=hit[0];pilot2=hit[1];
    }else{
        ck(id==index0++&&id<int(choices.size()),"child number");
        auto c=choices[id];
        ck(source==c.gate&&x[2]==c.site&&hit[2]==c.t&&hit[0]==pilot1&&hit[1]==pilot2,"third contact");
        multiset<pair<int,int>> desired;
        for(int i=0;i<2;i++)desired.emplace(base[i].a,base[i].m+(rel(x[2],base[i])>0?4:0));
        desired.emplace(base[source].a,base[source].m+4);
        for(int i=0;i<3;i++){
            auto it=desired.find({g[i].a,g[i].m});
            ck(it!=desired.end(),"split flags");desired.erase(it);
        }
    }
    walk(n,mass,x,hit);
    ck(n>=312&&reads.substr(n-312)==standard+standard+standard,"last three periods");
    int u=measure(pos[n-104],axis);
    ck(measure(pos[n],axis)==u+4,"axis of drift");
    for(int j=0;j<mass;j++)ck(measure(x[j],axis)<u,"seed barrier");
    for(int i=0;i<n-312;i++)ck(measure(pos[i],axis)<u,"prefix barrier");
    for(int i=n-104;i<n;i++){
        ck(u<=measure(pos[i],axis)&&measure(pos[i],axis)<=u+10,"projection");
        for(int j=0;j<3;j++){
            int d=rel(pos[i],g[j]);
            ck(d&&(abs(g[j].a)!=abs(axis)||d==(axis==g[j].a?1:-1)),"uncut tail");
        }
    }
    int t=n-104;
    while(t>0&&reads[t-1]==reads[t+103])--t;
    ck(t==E,"entry");
    int k=0,D=0;
    // Count the defects also crossing the putative E.
    for(int i=0;i<E+8;i++){
        k=((k<<1)+(reads[i]=='1'))&511;if(i>=8&&!valid9[k])++D;
    }
    ck(D==N,"defects");
    if(rc){
        ck(!isP&&group0==107&&id==53&&source==0&&x[2]==point(-280,-297)
            &&x[0]==point(-591,-564)&&x[1]==point(-1124,-1103)&&
            g[0].m==7&&g[1].m==3&&g[2].m==2,"unexpected wave");
        ++needed;return;
    }
    if(isP){
        choices.clear();int outside=0;
        for(int j:clearable)grid[j]=0;
        for(int i=0;i<n;i++){
            int z=pos[i];
            if(i>hit[1]&&!grid[z]){
                for(int j=0;j<3;j++)if(!rel(z,g[j])){
                    choices.push_back({j,z,i});
                    outside+=j==2;
                }
            }
            grid[z]=1;
        }
        ck(outside==22,"exterior rays");
    }
    // All visits of a strip must be in straight eight-period corridors.
    int cursor=0,got[6]={};
    for(int i=0;i<n;i++){
        int j=0;
        while(j<3&&rel(pos[i],g[j]))++j;
        if(j==3)continue;
        Gate cut=g[j];
        const int w=8*104;
        int found=-1;
        for(int s=max(cursor,i-w+1);s<=i&&s+w<=n;++s){
            int a=measure(pos[s],cut.a),b=measure(pos[s+w],cut.a);
            if(min(a,b)+10>=cut.l||max(a,b)-10<cut.l+4||abs(b-a)!=32)continue;
            if(reads.compare(s,104,standard)||reads.compare(s,7*104,reads,s+104,7*104))continue;
            bool ok=true;
            for(int z=0;z<mass;z++)if(hit[z]>=s&&hit[z]<s+w)ok=false;
            for(int m=0;m<3&&ok;m++)if(m!=j){
                int q=rel(pos[s],g[m]);
                if(!q)ok=false;
                for(int z=s+1;z<=s+w;z++)if(rel(pos[z],g[m])!=q)ok=false;
            }
            if(ok){found=s;break;}
        }
        ck(found>=0,"missing local eightfold");
        ck(found>=E||found+w-20<E,"E through new window");
        got[2*j]++;got[2*j+1]+=found<E;
        ++blocks;
        cursor=found+w;
        i=cursor-1;
    }
    for(int i=0;i<6;i++)ck(got[i]==expected[i],"slope");
    if(isP)ck(got[4]==1&&got[5]==0,"exterior event");
}
}
int main(int argc,char**argv){
    ck(argc==3,"use parents.txt table.txt");
    walk(9977+104,0,nullptr,nullptr);
    standard=reads.substr(9977);
    string b=standard+standard;
    set<string> distinct;
    for(int i=0;i<104;i++){
        valid9[stoi(b.substr(i,9),nullptr,2)]=true;
        distinct.insert(b.substr(i,20));
    }
    ck(distinct.size()==104,"ambiguous phase");
    ifstream parents(argv[1]),table(argv[2]);
    int cnt=0;
    string kind;
    while(table>>kind&&kind!="end"){
        ++row;
        int g,id,a,rc,site[3],hit[3],e,n,axis,num[6],N;
        Gate band[3];
        table>>g>>id>>a>>rc;
        for(int&z:site){int x,y;table>>x>>y;ck(bool(table),"input");z=point(x,y);}
        for(auto &r:band)table>>r.a>>r.m>>r.l;
        for(int&k:hit)table>>k;
        table>>e>>n>>axis;
        for(int&k:num)table>>k;
        table>>N;
        ck(bool(table),"row");
        if(kind=="P"){
            ck(g==++group&&index0==int(choices.size())&&id==-1,"missing child");
            index0=0;
            int p,q,x,y;parents>>p>>q>>x>>y;
            P=point(p,q);Q=point(x,y);
            for(int i=0;i<2;i++){
                int m,z;
                parents>>z>>m;ck(bool(parents),"parents file");
                base[i]={z,m,0};
                if(m&1)P=translated(P,z);
                if(m&2)Q=translated(Q,z);
            }
        }else{
            ck(kind=="C"&&id>=0&&group==g,"unknown row");
            ++cnt;
        }
        verify(g,id,a,rc,site,band,hit,e,n,axis,num,N);
    }
    ck(kind=="end"&&group==505&&index0==int(choices.size())&&cnt==13750&&needed==1,"coverage");
    cout<<"cartesian rows "<<row<<" children "<<cnt<<" special "<<needed
        <<" replayed "<<length<<" eightfold "<<blocks<<"\n";
}
