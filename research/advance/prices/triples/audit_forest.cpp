// Independent closure audit. Discover every production from W alone.
// C++17, no precomputed productions or candidate list. Uses same C++
// trajectory reader as audit_passages.cpp, independent of Python.
#define PASSAGES_AS_LIBRARY
#include "audit_passages.cpp"
#include <bitset>
#include <functional>

constexpr int L=360;
using Line=bitset<L>;
using Field=map<int,Line>;
struct Action {
    Field input,domain,toggle;
};
Field placed(const Field& data,int s,int a,int c) {
    Field z;
    for(auto& [r,row]:data) {
        auto& b=z[s*(r-a)];
        for(int j=0;j<L;j++)b[j]=row[rem(s*j+c,L)];
    }
    return z;
}
void add(Field& a,const Field& b) {
    for(auto& [r,z]:b) {
        need((a[r]&z).none(),"two disjoint components required");
        a[r]|=z;
    }
}
void run(Field& state,const Action& v){
    for(auto& [r,z]:v.domain){
        Line b;
        if(v.input.count(r))b=v.input.at(r);
        need((state[r]&z)==b,"input clash");
        if(state[r].none())state.erase(r);
    }
    for(auto& [r,z]:v.toggle) {
        state[r]^=z;
        if(state[r].none())state.erase(r);
    }
}
struct Candidate {
    Pose pose;
    vector<pair<int,Line>> hit;
};
map<int,Field> black;
map<int,Action> spec;
map<int,Placed> recipe;
map<int,vector<Candidate>> candidates;
map<int,int> tested;
map<int,int> horizontal;

void setup(){
    for(auto& [p,v]:bank) {
        Point z{0,0},h{0,1};
        for(char c:v.word) {
            h=turn(h,c=='1'?-1:1);
            z=z+h;
        }
        horizontal[p]=upright(z)%2;
        auto& f=spec[p];
        for(auto& [key,b]:v.in){
            auto [l,x]=key;
            for(int j=x;j<L;j+=v.m){
                f.domain[l].set(j);
                if(b)f.input[l].set(j);
                if(v.mask[l-v.low][x])f.toggle[l].set(j);
            }
        }
        need((p==104)==f.input.empty());
    }
    need(spec.size()==23);
}

// Build the candidate index incrementally. For each newly discovered
// nonempty component, test every placement in every target.
void extend(int u) {
    auto& b=black.at(u);
    int m=bank.at(u).m;
    need(!b.empty() && placed(b,1,0,m)==b);
    for(int s:{1,-1})for(int c=0;c<m;c++) {
        auto image=placed(b,s,0,c);
        for(auto& [p,v]:bank) {
            auto& dest=spec.at(p);
            auto& slots=candidates[p];
            int lo=v.low-image.rbegin()->first;
            int hi=v.high-image.begin()->first;
            struct Record {int row; Line cols; Line bad;};
            vector<Record> checks;
            for(auto& [j,D]:dest.domain){
                Line b=D;
                if(dest.input.count(j))b^=dest.input.at(j);
                checks.push_back({j,D,b});
            }
            for(int gap=lo;gap<=hi;gap++){
                tested[p]++;
                bool ok=true;
                Candidate item{{u,s,-s*gap,c},{}};
                auto i=checks.begin();auto j=image.begin();
                while(i!=checks.end() && j!=image.end()){
                    if(i->row<j->first+gap){++i;continue;}
                    if(i->row>j->first+gap){++j;continue;}
                    if((i->bad&j->second).any()){ok=false;break;}
                    auto z=i->cols&j->second;
                    if(z.any())item.hit.push_back({i->row,z});
                    ++i;++j;
                }
                if(ok && !item.hit.empty())slots.push_back(std::move(item));
            }
        }
    }
}

// A relaxation of geometric disjointness. Require an exact partition of
// the touched black sites and ignore all overlaps away from the target.
// Branch on an uncovered site with fewest incident candidates.
struct Cover {
    vector<Placed> answers;
    map<Pose,int> forced;
    int nodes=0;
    vector<Candidate>& items;
    vector<pair<int,int>> order;
    Field remaining;
    Placed stack;
    explicit Cover(int p):items(candidates[p]),remaining(spec.at(p).input){
        map<int,array<int,L>> total;
        for(auto& q:items)for(auto& [r,b]:q.hit){
            auto& count=total[r];
            for(int i=0;i<L;i++)count[i]+=int(b[i]);
        }
        vector<tuple<int,int,int>> track;
        for(auto& q:items)for(auto& [r,b]:q.hit){
            auto& count=total.at(r);
            for(int i=0;i<L;i++)if(b[i] && count[i]==1)forced[q.pose]++;
        }
        for(auto& [r,b]:remaining)for(int i=0;i<L;i++)if(b[i])
            track.emplace_back(total[r][i],r,i);
        sort(track.begin(),track.end());
        for(auto [count,r,i]:track)order.emplace_back(r,i);
        solve(0);
    }
    void solve(size_t from){
        ++nodes;
        while(from<order.size() && !remaining.at(order[from].first)[order[from].second])++from;
        if(from==order.size()){
            auto a=stack;
            sort(a.begin(),a.end());
            answers.push_back(a);
            return;
        }
        auto [l,i]=order[from];
        for(auto& t:items){
            bool covers=false;
            for(auto& [r,b]:t.hit)if(r==l && b[i]){covers=true;break;}
            if(!covers)continue;
            bool ok=true;
            for(auto& [r,b]:t.hit)if((remaining.at(r)&b)!=b){ok=false;break;}
            if(!ok)continue;
            stack.push_back(t.pose);
            for(auto& [r,b]:t.hit)remaining.at(r)^=b;
            solve(from+1);
            for(auto& [r,b]:t.hit)remaining.at(r)^=b;
            stack.pop_back();
        }
    }
};

struct Node {Pose pose; int depends;};
using Tree=vector<Node>;
map<int,Tree> trees;
int orders(int p){
    auto& all=trees.at(p);
    int n=int(all.size());
    vector<int> index(n);
    iota(index.begin(),index.end(),0);
    vector<Action> act;
    int radius=0;
    for(auto& vertex:all) {
        auto [u,s,a,c]=vertex.pose;
        auto& f=spec.at(u);
        act.push_back({placed(f.input,s,a,c),placed(f.domain,s,a,c),placed(f.toggle,s,a,c)});
        for(auto& [l,b]:act.back().domain)radius=max(radius,abs(l));
    }
    need(radius<=78);
    int count=0;
    do {
        int seen=0;
        for(int j:index){
            if(all[j].depends&~seen)break;
            seen|=1<<j;
        }
        if(seen+1!=1<<n)continue;
        ++count;
        Field F;
        for(int j:index)run(F,act[j]);
        need(F==black.at(p),"topological order");
    } while(next_permutation(index.begin(),index.end()));
    need(count>0);
    return count;
}
void discover(int p,const Placed& inputs){
    need(!recipe.count(p));
    auto& tr=trees[p];
    int root=0;
    Field F;
    for(auto [u,s,a,c]:inputs){
        need(bank.at(p).m%bank.at(u).m==0 && rem(a,2)==(horizontal[p]^horizontal[u]));
        add(F,placed(black.at(u),s,a,c));
        int shift=int(tr.size());
        for(auto& child:trees.at(u)) {
            auto [v,t,b,d]=child.pose;
            tr.push_back({{v,s*t,t*a+b,rem(t*c+d,bank.at(v).m)},child.depends<<shift});
        }
        root|=1<<(tr.size()-1);
    }
    tr.push_back({{p,1,0,0},root});
    need(tr.size()<=7);
    run(F,spec.at(p));
    black[p]=std::move(F);
    recipe[p]=inputs;
    extend(p);
}

void closure(){
    setup();
    discover(104,{});
    while(recipe.size()<bank.size()){
        size_t old=recipe.size();
        for(auto& [p,f]:spec)if(!recipe.count(p)){
            Cover c(p);
            if(!c.answers.empty()) {
                need(c.answers.size()==1,"multiple preliminary covers for "+to_string(p));
                discover(p,c.answers[0]);
            }
        }
        need(old<recipe.size(),"closure stopped");
    }
    int raw=0,total=0,calls=0,extensions=0;
    set<int> active;
    for(auto& [p,f]:spec) {
        Cover c(p);
        need(c.answers==vector<Placed>{recipe.at(p)},"global uniqueness "+to_string(p));
        need(c.forced.size()==recipe.at(p).size());
        for(auto& t:recipe.at(p))need(c.forced.at(t)>=60,"private sites");
        int q=orders(p);
        cout<<"target "<<p<<" "<<tested[p]<<" "<<c.items.size()<<" "<<c.nodes<<" "<<q;
        for(auto [u,s,a,b]:recipe.at(p)){
            cout<<" ("<<u<<","<<s<<","<<a<<","<<b<<")";
            active.insert(u);
        }
        cout<<'\n';
        raw+=tested[p];total+=int(c.items.size());calls+=c.nodes;extensions+=q;
    }
    need(active==set<int>{104,1780,1204,2324,3032,5060});
    cout<<"universe "<<raw<<" retained "<<total<<" dfs "<<calls<<" orders "<<extensions<<'\n';
    need(raw==5423176 && total==14104 && calls==61 && extensions==158);
}

// Independent weight computation. Longest cyclic match at each start,
// then a histogram, without constructing any sets of length-r factors.
map<int,array<int,266>> rates;
int weight(int u,int r){
    if(u==104)return 0;
    return 360/bank.at(u).m*(r ? rates.at(u)[r]:u);
}
void prices(){
    for(auto& [p,v]:bank)if(p!=104) {
        array<int,266> a{};
        for(int i=0;i<p;i++){
            int best=0;
            for(int j=0;j<104;j++){
                int len=0;
                while(len<=265 && W[(j+len)%104]==v.word[(i+len)%p])++len;
                best=max(best,len);
            }
            need(best<265);
            a[best+1]++;
        }
        for(int j=1;j<=265;j++)a[j]+=a[j-1];
        need(a[265]==p);
        rates[p]=a;
    }
    for(int r=0;r<=265;r++)if(r==0 || r>=5) {
        map<int,int> value;
        int sign[4]={0,-1,-1,-1};
        map<int,set<int>> argmax;
        for(auto& [p,all]:trees){
            int n=0,cost=0;
            for(auto& item:all){
                n+=int(item.pose[0]==104);
                cost+=weight(item.pose[0],r);
            }
            need(n>=1 && n<=3 && 2*int(all.size())<=5*n);
            value[p]=cost;
            if(cost>sign[n]){
                sign[n]=cost;
                argmax[n].clear();
            }
            if(cost==sign[n])argmax[n].insert(p);
        }
        set<int> last{(r && r<=181)?5664:1624};
        if(r==181)last.insert(1624);
        need(argmax[1]==set<int>{116} && argmax[2]==set<int>{5212} && argmax[3]==last);
        int a=sign[1],b=sign[2],c=sign[3],d=value[2324];
        need(b>d && d>2*a && d>value[1780] && c>a+b && 2*b>a+c);
        need((r && r<=32)?(3*b<2*c):(3*b>2*c));
        if(r>=24 || r==0){
            int dep=-11*weight(116,r)+522*(weight(2508,r)-weight(2524,r))
                   +1044*(weight(5492,r)-weight(5432,r));
            need(dep==(r==24 ? 1980:0),"kernel");
        }
    }
}
using ll=long long;
const ll P=1000000007;
ll inv(ll x){
    ll y=1;
    for(ll m=P-2;m;m>>=1){
        if(m&1)y=y*x%P;
        x=x*x%P;
    }
    return y;
}
ll determinant(const vector<int>& rows){
    vector<vector<ll>> a;
    for(int r:rows){
        vector<ll> row;
        for(auto& [u,f]:rates)row.push_back(weight(u,r));
        need(row.size()==rows.size());
        a.push_back(row);
    }
    ll det=1;
    for(size_t i=0;i<rows.size();i++) {
        if(!a[i][i]) {
            size_t j=i+1;
            while(j<rows.size() && !a[j][i])j++;
            need(j<rows.size(),"singular");
            swap(a[i],a[j]);
            det=P-det;
        }
        det=det*a[i][i]%P;
        ll p=inv(a[i][i]);
        for(size_t j=i+1;j<rows.size();j++){
            ll k=a[j][i]*p%P;
            for(size_t h=i;h<rows.size();h++)
                a[j][h]=(a[j][h]-k*a[i][h]%P+P)%P;
        }
    }
    return det;
}
void ranks(){
    vector<int> a,b;
    for(int r=5;r<=26;r++)a.push_back(r);
    for(int r=24;r<=47;r++)if(r!=34 && r!=45)b.push_back(r);
    cout<<"determinants mod "<<P<<" "<<determinant(a)<<" "<<determinant(b);
    need(determinant(a)==847765498 && determinant(b)==210626002);
    a.back()=0;
    need(determinant(a)==575240084);
    cout<<" "<<determinant(a)<<"\n";
}
int main(int argc,char** argv) {
    try{
        ifstream in(argc>1?argv[1]:"waves.dat");
        need(bool(in),"input");
        int rows=0,total=0;
        for(string s;getline(in,s);){
            istringstream row(s);
            vector<int> values;
            for(int x;row>>x;)values.push_back(x);
            if(values.empty())continue;
            apply_row(values);
            ++rows;total+=values[6];
        }
        need(rows==31 && total==6839722 && actual.size()==20);
        reference({{-91,-59},{-91,-56},{-88,-59},{-86,-65},{-85,-59},{-84,-64}},19183,14723,116);
        reference({{-399,-372},{-600,-579},{-200,-217}},192508,167037,2752);
        closure();
        prices();
        ranks();
        cout<<"PASS\n";
    }catch(const exception& e){
        cerr<<"Audit failed: "<<e.what()<<'\n';return 1;
    }
}
