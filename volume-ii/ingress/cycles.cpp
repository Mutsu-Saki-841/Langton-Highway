// Extract cycle lengths and layer spans from replayed witness data.
// Include the generated four- or five-site verifier via -I.
#define WITNESS_DATA
#define WITNESS_LIB
#include "witness.cpp"
#include <tuple>
using namespace std;

static vector<array<int,3>> cycles(int e){
    // event index, seam label, successor
    vector<array<int,3>> ans;
    vector<int> hop(e),nxt(e,-1);
    for(int g=0;g<number;g++){
        auto b=strips[g];
        vector<int> low,high,inside;
        for(int j=0;j<e;j++){
            P x=path[j],y=path[j+1];
            if(b.has(x)){
                inside.push_back(j);
                if(b.has(y))nxt[j]=j+1;
            }
            if((x.dot(b.a)<b.lo)!=(y.dot(b.a)<b.lo))low.push_back(j);
            if((x.dot(b.a)<b.hi)!=(y.dot(b.a)<b.hi))high.push_back(j);
        }
        insist(low.size()==high.size(),"boundary pairing");
        for(size_t i=0;i<low.size();i++){
            int u=low[i],v=high[i];
            if(b.has(path[u])){
                insist(!b.has(path[v])&&b.has(path[v+1]),"going down");
                nxt[u]=v+1;hop[u]=-1;
            }else{
                insist(b.has(path[v])&&b.has(path[u+1]),"going up");
                nxt[v]=u+1;hop[v]=1;
            }
        }
        int count=0,D=b.hi-b.lo;
        for(int j:inside){
            if(nxt[j]==-2)continue;
            int h=0,l=0,a=0,c=0,m=0,M=0;
            int i=j;
            do{
                insist(0<=i&&i<e&&nxt[i]>=0&&b.has(path[i]),"permutation");
                a=min(a,l);c=max(c,l);
                int twice=path[i].u-path[i].v+l*D*(b.a==0?1:-1);
                insist(twice%2==0,"lattice");
                if(!h)m=M=twice;
                m=min(m,twice);M=max(M,twice);
                h++;l+=hop[i];
                int v=nxt[i];nxt[i]=-2;i=v;
            }while(i!=j);
            insist(abs(l)==1&&h>=D&&h%2==0,"cycle winding");
            insist((c-a-1)*D+1<h||c==a,"layer span");
            ans.push_back({h,c-a,(M-m)/2});
            count+=h;
        }
        insist(count==b.volume,"cycle volume");
    }
    return ans;
}

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int e;
    while(cin>>e){
        certify(e);
        auto list=cycles(e);
        cout<<key<<' '<<e<<' '<<list.size();
        for(auto w:list)for(int x:w)cout<<' '<<x;
        cout<<'\n';
        key++;
    }
    insist(cin.eof(),"truncated");
    cout<<"certified "<<key<<" latest "<<area<<" steps "<<examined<<'\n';
}
