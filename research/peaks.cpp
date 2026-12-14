// Re-evaluate all potentially extremal ordinary starts for lengths 11 to 21.
// Input is generated from the published shape and ray tables by tools/peaks.py.
// The trie computes all 17 defect counts from one pass over a read word.
#define ANT_NO_MAIN
#include "census.cpp"

namespace peak {
using namespace ant;
constexpr int cutoff=190000, limit=21;
struct Task { int kind;unsigned mask;int x,y,expected; };
struct Node {int child[2]={0,0};};
struct Trie {
    vector<Node> nodes{{}};
    Trie(){
        for(int phase=0;phase<104;phase++){
            int p=0;
            for(int j=0;j<limit;j++){
                auto bit=st.word[(phase+j)%104];
                if(!nodes[p].child[bit]){
                    nodes[p].child[bit]=int(nodes.size());
                    nodes.emplace_back();
                }
                p=nodes[p].child[bit];
            }
        }
    }
    array<int,limit+1> defects(const vector<uint8_t>& w,int E)const{
        array<int,limit+1> result{};
        for(int i=0;i<E;i++){
            int p=0;
            for(int j=1;j<=limit;j++){
                p=nodes[p].child[w[i+j-1]];
                if(!p){result[j]++;break;}
            }
        }
        for(int r=1;r<=limit;r++)result[r]+=result[r-1];
        return result;
    }
};
struct Table {
    long long tested=0,slow=0;
    array<Witness,limit+1> values{};
    void sample(Engine& e,const Trie& trie,const Patch& a,Point b,int expected){
        Result r=e.run(a,b);
        check(!expected||r.E==expected,"predicted branch onset");
        ++tested;
        if(r.E<cutoff)return;
        ++slow;
        auto d=trie.defects(e.bits,r.E);
        for(int i=5;i<=10;i++)check(d[i]==r.costs[i-5],"trie and online counters disagree");
        for(int i=5;i<=limit;i++)values[i].add(d[i],a.mask,b);
    }
    void merge(const Table& other){
        tested+=other.tested;slow+=other.slow;
        for(int i=5;i<=limit;i++)values[i].merge(other.values[i]);
    }
};
void test(int workers,const char* input,const char* output) {
    ifstream f(input);string row;
    check(bool(f),"input");
    vector<Task> tasks;
    while(getline(f,row)){
        Task t;
        check(sscanf(row.c_str(),"%d,%u,%d,%d,%d",&t.kind,&t.mask,&t.x,&t.y,&t.expected)==5,"input task");
        check(0<=t.kind&&t.kind<=2&&accept(t.mask,"4x4"),"scope");tasks.push_back(t);
    }
    check(!tasks.empty()&&f.eof(),"empty or unreadable list");
    Catalogue cat(256);Trie trie;atomic<size_t> next{0};
    atomic<bool> failed{false};
    vector<array<Table,3>> result(workers);
    vector<thread> team;
    for(int i=0;i<workers;i++)team.emplace_back([&,i](){
        Engine e;
        try{
            while(!failed){
                size_t j=next++;
                if(j>=tasks.size())break;
                auto t=tasks[j];Patch a(t.mask);
                Table& table=result[i][t.kind];
                if(t.kind==0){
                    auto points=cat.direct(a);
                    check(int(points.size())==t.expected,"direct incidence");
                    for(Point z:points)table.sample(e,trie,a,z,0);
                }else table.sample(e,trie,a,{t.x,t.y},t.expected);
            }
        }catch(const exception& ex){
            failed=true;cerr<<ex.what()<<endl;
        }
    });
    for(auto& u:team)u.join();
    check(!failed,"incomplete");
    ofstream out(output);
    out<<"kind,tested,slow,r,N,mask,bx,by\n";
    for(int j=0;j<3;++j){
        Table total;
        for(auto& t:result)total.merge(t[j]);
        cout<<j<<" tested="<<total.tested<<" slow="<<total.slow<<endl;
        for(int r=5;r<=limit;r++)
            out<<j<<','<<total.tested<<','<<total.slow<<','<<r<<','<<total.values[r].str()<<'\n';
    }
    out.close();check(bool(out),"failed to write output");
}
} // peak
int main(int argc,char** argv){
    try {
        using namespace peak;
        check(argc==4,"usage: peaks THREADS TASKS.csv OUTPUT.csv");
        int k=stoi(argv[1]);
        check(1<=k&&k<=64,"threads");
        test(k,argv[2],argv[3]);
        return 0;
    }catch(const exception& e){cerr<<e.what()<<endl;return 1;}
}
