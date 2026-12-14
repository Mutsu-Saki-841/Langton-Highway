// Bound the exponential factor growth by a positive vector.
// Input: one obstruction per line, in complementary pairs.
// States retain the longest eligible proper prefix of an obstruction
// in the sequence of successive XORs, so complementary words coalesce.
// All certificate inequalities use only exact 64-bit operations.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Edge=array<int,2>;
using I=uint64_t;
const I M=1000000, LIM=2000000000000ull;
void need(bool ok){if(!ok)throw runtime_error("failed invariant");}
int main(int argc,char**argv)try{
    need(argc==3||argc==5||argc==6);
    I aweight=1,bweight=1;
    if(argc>=5){
        aweight=stoul(argv[3]);bweight=stoul(argv[4]);
        need(aweight>0 && aweight<=bweight && bweight<=10000);
        cout<<"weight on vertices with one successor "<<aweight<<'/'<<bweight<<'\n';
    }
    ifstream io(argv[1]);
    need(bool(io));
    int steps=stoi(argv[2]);need(steps>=1);
    vector<Edge> out(2); // zero for rejection, root 1
    vector<int> fail;
    string a,b;
    size_t num=0;int longest=0;
    while(io>>a){
        need(bool(io>>b) && a.size()==b.size() && a.size()>=5 && a.size()<=65);
        int p=1;
        for(size_t j=0;j<a.size();j++){
            need((a[j]=='0'||a[j]=='1') && a[j]+b[j]=='0'+'1');
            if(j==0)continue;
            int i=int(a[j]!=a[j-1]),v=out[p][i];
            need(v>=0);
            if(j+1==a.size()){
                need(v==0);out[p][i]=-1;
            }else{
                if(v==0){v=int(out.size());out[p][i]=v;out.push_back({0,0});}
                p=v;
            }
        }
        longest=max(longest,int(a.size()));num+=2;
    }
    need(io.eof() && num);
    int n=int(out.size());
    cout<<"obstructions "<<num<<" max length "<<longest<<" safe states "<<n-1<<endl;
    {
        fail.resize(n,0);vector<int> todo{1};
        for(size_t j=0;j<todo.size();j++){
            int p=todo[j];
            for(int i:{0,1}){
                int &v=out[p][i];
                int f=p==1?1:out[fail[p]][i];
                if(v!=0)need(f>0); // a missing child may lead to a forbidden suffix
                if(v==-1){v=0;continue;}
                if(!v){v=f;continue;}
                fail[v]=f;todo.push_back(v);
            }
        }
        need(int(todo.size())==n-1);
    }
    fail.clear();fail.shrink_to_fit();
    vector<I> v(n,1),z(n);
    v[0]=0;
    I best=2*M;
    for(int t=1;t<=steps;t++){
        I peak=0;
        for(int j=1;j<n;j++){
            I x=v[out[j][0]]+v[out[j][1]];
            need(x<=2*LIM && x>0);
            if(!out[j][0]||!out[j][1])x=(x*aweight+bweight-1)/bweight;
            z[j]=x;peak=max(x,peak);
        }
        if(aweight==bweight && t<longest && t<42)cout<<"length "<<t+1<<" total "<<2*z[1]<<'\n';
        if(t%10==0||t==steps){
            I upper=0;
            for(int j=1;j<n;j++){
                need(v[j]>0);
                upper=max(upper,(z[j]*M+v[j]-1)/v[j]);
            }
            if(argc==6)cout<<"root "<<v[1]<<' '<<z[1]<<'\n';
            best=min(best,upper);
            cout<<"step "<<t<<" peak "<<peak<<" bound times 10^6 "<<upper<<endl;
        }
        if(peak>LIM)for(int j=1;j<n;j++)z[j]=(z[j]+1)/2;
        v.swap(z);
    }
    if(argc==6){
        I target=stoul(argv[5]);need(target>=M && target<=2*M);
        need(*max_element(v.begin(),v.end())<=LIM);
        for(int t=0;t<120;t++){
            int updates=0;
            for(int j=1;j<n;j++){
                I x=v[out[j][0]]+v[out[j][1]];
                if(!out[j][0]||!out[j][1])x=(x*aweight+bweight-1)/bweight;
                I lo=(x*M+target-1)/target;
                if(lo>v[j]){
                    need(lo<=4000000000000ull);v[j]=lo;
                    updates++;
                }
            }
            if(!updates){
                cout<<"relaxation finished "<<t<<" target "<<target<<'\n';
                best=min(best,target);
                break;
            }
        }
    }
    cout<<"best numerator "<<best<<" denominator "<<M<<"\nPASS\n";
    return 0;
}catch(const exception&e){cerr<<e.what()<<"\n";return 2;}
