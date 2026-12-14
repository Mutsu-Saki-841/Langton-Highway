// C++17. Verify a joint menu against every unit row, without the generator.
// Invoke through audit.py, which also reconstructs the inactive placement.
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using Wide = long long;
namespace fs = std::filesystem;
constexpr int MAX_RHO=209, BOUNDS=5;
const array<int,4> TEST{20,40,100,1000};
string where;
int lineno;
void require(bool ok,const char* why){
    if(!ok){cerr<<"FAIL "<<where<<":"<<lineno<<" "<<why<<'\n';exit(2);}
}

// The lower radius is the max norm of the base anchor. A short row has
// p=-1, a window r and a score v. A long row has 0..6 moving thresholds.
struct Item {
    int f=0,rho=0,p=0,r=0,v=0,a=0;
    array<int,6> move{};
    vector<pair<int,int>> bend;              // (L+1, multiplicity)
    array<Wide,BOUNDS> key{};                 // necessary tests for static part
    Wide onset(int radius)const{
        Wide w=a+104LL*p*((radius-rho)/2);
        for(int i=0;i<p;++i)w+=move[i];
        return w;
    }
    void parse(const string& line){
        require(line.size()>2&&line[1]==',',"missing tag");
        const char* pos=line.data()+2;
        const char* end=line.data()+line.size();
        auto take=[&](){
            int x=0;
            auto read=from_chars(pos,end,x);
            require(read.ec==errc()&&x>=-1000000&&x<=1000000,"invalid bounded integer");
            pos=read.ptr;
            if(pos!=end){require(*pos==','&&pos+1!=end,"field delimiter");++pos;}
            return x;
        };
        f=take();require(f>=0,"negative cost");
        if(line[0]=='S'){
            p=-1;r=take();v=take();
            require(5<=r&&r<=19&&v>=f&&(r!=5||v==f),"short fields");
        }else require(line[0]=='C',"unknown score type");
        int m=take(),x=take(),y=take();
        require(m>0&&m<65536&&(m&15)&&(m&0x1111),"unnormalized mask");
        rho=max(abs(x),abs(y));require(rho<=MAX_RHO,"radius out of range");
        if(line[0]=='S'){require(pos==end,"trailing short fields");return;}
        a=take();p=take();
        require(0<=p&&p<=6&&(!p||(x<0&&y<0)),"moving count or base geometry");
        for(int i=0;i<p;++i){
            move[i]=take();
            require(move[i]>20&&(!i||move[i-1]<=move[i]),"moving order");
        }
        bend.clear();
        for(int i=0;i<4;++i)key[i]=a+Wide(p)*TEST[i];
        key[4]=a;
        while(pos!=end){
            int u=take()+1,w=take();
            require(u>20&&w>0&&(bend.empty()||u>bend.back().first),"fixed breakpoints");
            bend.emplace_back(u,w);
            for(int i=0;i<4;++i)key[i]-=Wide(w)*max(0,u-TEST[i]);
        }
        require(f<=key[0]&&key[0]<=onset(rho),"score order");
    }
};

vector<Item> menu;
unordered_map<string,int> exact;
vector<int> found;

// Compare the entire real line s=r-104 floor(R/2), not a range of radii.
// For a fixed parity, the difference of penalties is constant at both
// ends. Evaluate it at every breakpoint from both rows and at the left end.
Wide penalty_gap(const Item& u,const Item& z,int parity){
    Wide bound=0;
    auto threshold=[&](const Item& row,int i){
        return row.move[i]-104*((row.rho+1-parity)/2);
    };
    for(const Item* owner:{&u,&z}){
        for(int i=0;i<owner->p;++i){
            int s=threshold(*owner,i);
            Wide d=0;
            for(int j=0;j<z.p;++j)
                d+=max(0,s-threshold(u,j))-max(0,s-threshold(z,j));
            bound=max(bound,d);
        }
    }
    return bound;
}

// For equal p the common p*r cancels. Integrate the slope difference
// backwards over the union of the two lists, including r=20 and infinity.
Wide static_gap(const Item& u,const Item& z,int& probes){
    int i=(int)u.bend.size(),j=(int)z.bend.size();
    auto next=[&](){
        return max(i?u.bend[i-1].first:20,j?z.bend[j-1].first:20);
    };
    int pos=next();
    Wide d=Wide(u.a)-z.a,low=d,slope=0;
    probes=2;
    while(i||j){
        int x=next();
        d+=slope*(pos-x);pos=x;
        low=min(low,d);++probes;
        if(i&&u.bend[i-1].first==x)slope-=u.bend[--i].second;
        if(j&&z.bend[j-1].first==x)slope+=z.bend[--j].second;
    }
    d+=slope*(pos-20);
    require(d==u.key[0]-z.key[0],"static endpoint check");
    return min(low,d);
}

struct Stats {
    Wide records=0,same=0,cheaper=0,nearer=0,both=0,checks=0,probes=0;
    Wide mobile=0,positive=0,asymmetric=0,onsets=0;
    void add(const Stats& x){
        records+=x.records;same+=x.same;cheaper+=x.cheaper;nearer+=x.nearer;
        both+=x.both;checks+=x.checks;probes+=x.probes;mobile+=x.mobile;
        positive+=x.positive;asymmetric+=x.asymmetric;onsets+=x.onsets;
    }
    void print(const string& name)const{
        cout<<name<<','<<records<<','<<same<<','<<cheaper<<','<<nearer<<','<<both
            <<','<<checks<<','<<probes<<','<<mobile<<','<<positive<<','
            <<asymmetric<<','<<onsets<<'\n';
    }
};
array<Stats,8> total;
bool valid(int id,const Item& z,Stats& stat){
    const auto& u=menu[id];
    require(u.p==z.p&&u.rho<=z.rho&&u.f<=z.f,"infeasible proposed owner");
    if(z.p<0)return u.r==z.r&&u.v>=z.v;
    ++stat.checks;
    int probes=0;
    Wide a=static_gap(u,z,probes);
    if(a<0)return false;
    Wide even=penalty_gap(u,z,0),odd=penalty_gap(u,z,1);
    if(a<max(even,odd))return false;
    stat.probes+=probes;stat.mobile+=4*z.p;
    stat.positive+=max(even,odd)>0;stat.asymmetric+=even!=odd;
    for(int r:{z.rho,z.rho+1}){
        require(u.onset(r)>=z.onset(r),"independent onset check");
        ++stat.onsets;
    }
    return true;
}

// Recheck the accepted pair directly. This does not integrate any slopes
// or use the normalized variable s. At R=210 and R=211 every row is
// feasible. Increasing R by two translates all moving knots by 104.
void replay(const Item& u,const Item& z){
    if(z.p<0)return;
    Wide margin=0;
    auto loss=[](const Item& row,int r,int R){
        const int shift=104*((R-row.rho)/2);
        Wide v=0;
        for(int i=0;i<row.p;++i)v+=max(0,r-row.move[i]-shift);
        return v;
    };
    for(int R:{210,211})for(const Item* row:{&u,&z})
        for(int i=0;i<row->p;++i){
            int r=row->move[i]+104*((R-row->rho)/2);
            margin=max(margin,loss(u,r,R)-loss(z,r,R));
        }
    auto base=[](const Item& row,int r){
        Wide v=Wide(row.a)+row.p*r;
        for(auto [t,k]:row.bend)v-=Wide(k)*max(0,t-r);
        return v;
    };
    require(Wide(u.a)-z.a>=margin&&base(u,20)-base(z,20)>=margin,
            "direct endpoints");
    for(const Item* row:{&u,&z})for(auto knot:row->bend){
        int r=knot.first;
        require(base(u,r)-base(z,r)>=margin,"direct breakpoint comparison");
    }
}

// Search accelerator only. Leaves are ordered by radius, then cost. A
// leaf becomes eligible on reaching its cost in the sorted source file.
// Each internal node stores coordinatewise upper bounds on the static
// part. Every accepted witness passes the separate full check above.
struct Tree {
    vector<int> leaf;
    vector<array<Wide,BOUNDS>> maxkey;
    int size=1;
    void prepare(vector<int>& slot){
        stable_sort(leaf.begin(),leaf.end(),[](int a,int b){
            return menu[a].rho<menu[b].rho;
        });
        while(size<(int)leaf.size())size*=2;
        maxkey.resize(2*size);
        for(int j=0;j<(int)leaf.size();++j)slot[leaf[j]]=size+j;
    }
    void clear(){for(auto& v:maxkey)v.fill(-1000000000);}
    void expose(int pos,const Item& u){
        while(pos){
            for(int j=0;j<BOUNDS;++j)maxkey[pos][j]=max(maxkey[pos][j],u.key[j]);
            pos>>=1;
        }
    }
    int find(const Item& z,Stats& stat,int node,int lo,int hi)const{
        if(lo>=(int)leaf.size()||menu[leaf[lo]].rho>z.rho)return -1;
        for(int j=0;j<BOUNDS;++j)if(maxkey[node][j]<z.key[j])return -1;
        if(hi-lo==1)return valid(leaf[lo],z,stat)?leaf[lo]:-1;
        int mid=lo+(hi-lo)/2;
        int r=find(z,stat,2*node+1,mid,hi);
        return r<0?find(z,stat,2*node,lo,mid):r;
    }
};
array<Tree,7> index_by_p;
vector<int> slot;
array<array<int,MAX_RHO+1>,15> short_best;
void read_menu(const fs::path& file){
    where=file.string();lineno=0;
    ifstream in(file);
    require(bool(in),"cannot open retained file");
    string line;
    while(getline(in,line)){
        ++lineno;
        require(!line.empty(),"empty line");
        if(line[0]!='C'&&line[0]!='S')continue;
        int id=(int)menu.size();
        require(exact.emplace(line,id).second,"repeated menu row");
        Item c;c.parse(line);
        require(menu.empty()||menu.back().f<=c.f,"menu order");
        if(c.p>=0)index_by_p[c.p].leaf.push_back(id);
        menu.push_back(std::move(c));
    }
    require(in.eof()&&!menu.empty(),"incomplete retained file");
    slot.resize(menu.size());found.resize(menu.size());
    for(auto& t:index_by_p)t.prepare(slot);
}
void activate(int id){
    const auto& u=menu[id];
    if(u.p>=0)index_by_p[u.p].expose(slot[id],u);
    else{
        auto& list=short_best[u.r-5];
        for(int h=u.rho;h<=MAX_RHO;++h){
            int j=list[h];
            if(j<0||u.v>menu[j].v)list[h]=id;
        }
    }
}

void audit(istream& in,const string& label,bool inactive,ostream& owners){
    where=label;lineno=0;
    for(auto& b:short_best)b.fill(-1);
    for(auto& t:index_by_p)t.clear();
    int at=0,last=-1;
    bool end=false;
    string line;
    Stats unit[2];
    Item z;
    while(getline(in,line)){
        ++lineno;
        require(!line.empty()&&!end,"unexpected input");
        if(line[0]=='T'){end=true;continue;}
        if(line[0]=='H'||line[0]=='K')continue;
        z.parse(line);
        require(z.f>=last,"unit not sorted by cost");last=z.f;
        while(at<(int)menu.size()&&menu[at].f<=z.f)activate(at++);
        auto& stat=unit[z.p>=0];
        auto& sums=total[z.p+1];
        Stats current;
        current.records=1;
        auto direct=exact.find(line);
        int id=-1;
        if(direct!=exact.end()){
            id=direct->second;++found[id];current.same=1;
            require(valid(id,z,current),"identity check");
        }else if(z.p<0){
            id=short_best[z.r-5][z.rho];
            require(id>=0&&valid(id,z,current),"uncovered short row");
        }else{
            auto& tree=index_by_p[z.p];
            id=tree.find(z,current,1,0,tree.size);
            if(id<0){cerr<<line<<'\n';require(false,"uncovered long row");}
        }
        current.cheaper=menu[id].f<z.f;
        current.nearer=menu[id].rho<z.rho;
        current.both=current.cheaper&&current.nearer;
        replay(menu[id],z);
        stat.add(current);
        if(!inactive)sums.add(current);
        // Portable zero-based menu index for an independent lookup.
        unsigned n=(unsigned)id;
        for(int k=0;k<4;++k)owners.put((char)((n>>(8*k))&255));
    }
    require(in.eof()&&(inactive?!end:end),"missing end of unit");
    if(inactive)require(unit[0].records==15&&unit[1].records==1,"blank coverage");
    unit[0].print(label+"_short");
    unit[1].print(label+"_long");
}

int main(int argc,char** argv){
    require(argc==3,"expected raw folder, witness file and inactive rows on stdin");
    fs::path folder=argv[1];
    ios::sync_with_stdio(false);
    read_menu(folder/"reduced.csv");
    cout<<"group,rows,identical,cheaper,nearer,both,curve_tests,static_checks,"
          "mobile_checks,positive_margin,parity_changes,onset_checks\n";
    require(!fs::exists(argv[2]),"witness file already exists");
    ofstream owners(argv[2],ios::binary);
    require(bool(owners),"temporary witness stream");
    for(int i=0;i<17;++i){
        string name=i==16?"rays":to_string(i);
        ifstream in(folder/(name+".csv"));
        require(bool(in),"cannot open unit");
        audit(in,name,false,owners);
    }
    audit(cin,"inactive",true,owners);
    owners.close();require(bool(owners),"witness stream");
    for(int i=0;i<(int)menu.size();++i){
        if(!found[i]){cerr<<"menu row "<<i<<'\n';require(false,"missing source");}
    }
    Stats curves;
    total[0].print("all_short");
    for(int p=0;p<=6;++p){total[p+1].print("p"+to_string(p));curves.add(total[p+1]);}
    curves.print("all_long");
    require(total[0].records==3544157&&curves.records==2452432,"raw population");
    require(menu.size()==99280,"retained population");
    cerr<<"Covered all unit rows plus the 16 inactive rows. Traced "<<found.size()
        <<" retained rows to "<<accumulate(found.begin(),found.end(),0LL)<<" source occurrences.\n";
}

