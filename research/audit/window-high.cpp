// Supplementary replay of the high-onset screens on lengths 5..21.
#define main archived_replay_driver
#include "check.cpp"
#undef main
namespace {
using Tallies=array<int,17>;
constexpr int Threshold=190000;
struct SuffixMachine {
    // A state is the longest suffix in the set of all cyclic factors of
    // length at most 21. Every prefix of such a factor is in the set.
    struct Node { int next[2]; int length; };
    vector<Node> nodes;
    explicit SuffixMachine(const Empty& empty){
        map<string,int> words;
        words[""]=0;
        for(int offset=0;offset<Period;++offset){
            string w;
            for(int j=0;j<21;++j){
                w+=char('0'+empty.word[(offset+j)%Period]);
                words.emplace(w,int(words.size()));
            }
        }
        nodes.resize(words.size());
        for(const auto& entry:words){
            auto& node=nodes[entry.second];
            node.length=int(entry.first.size());
            for(int bit=0;bit<=1;++bit){
                string p=entry.first+char('0'+bit);
                while(!words.count(p))p.erase(0,1);
                node.next[bit]=words.at(p);
            }
        }
        cerr<<"legal suffix states="<<nodes.size()<<endl;
    }
    template<class B> Tallies observe(B bit,int E)const{
        array<int,22> freq{};
        const int T=E+20;
        int state=0;
        for(int t=0;t<T;++t){
            state=nodes[state].next[bit(t)];
            ++freq[nodes[state].length];
        }
        Tallies out{};
        int valid=0;
        for(int r=21;r>=5;--r){
            valid+=freq[r];
            out[r-5]=T+1-r-valid;
        }
        return out;
    }
};
struct Peaks {
    int tested=0,slow=0;
    array<Peak,17> winners{};
    void include(const Peaks& o){
        tested+=o.tested;slow+=o.slow;
        for(int j=0;j<17;++j)winners[j].merge(o.winners[j]);
    }
};
struct WorkerHigh {
    Replay sim;
    const SuffixMachine& suffix;
    array<Peaks,3> byKind{};
    WorkerHigh(const Empty& b,const SuffixMachine& s):sim(b),suffix(s){}
    void visit(int kind,int mask,const vector<Point>& z,Point b,int prediction=-1){
        const Answer a=sim.run(z,b);
        if(prediction>=0 && a.E!=prediction)throw runtime_error("predicted onset");
        Peaks& out=byKind[kind];
        ++out.tested;
        if(a.E<Threshold)return;
        ++out.slow;
        auto n=suffix.observe([&](int t){return sim.read(t);},a.E);
        if(n[5]!=a.D)throw runtime_error("N10 mismatch");
        for(int j=0;j<17;++j)out.winners[j].add(n[j],mask,b);
    }
    void process(const Domain& domain,const Work& w){
        int mask=w.mask;
        auto z=domain.box.shape(mask);
        int reach=0;
        for(auto p:z)reach=max(reach,-height(p));
        for(auto a:domain.anchors)if((a.hit&mask)&&(a.near&mask))visit(0,mask,z,a.p);
        for(auto c:w.certs){
            const int prev=(height(c.b)-reach-Height)/(4*c.k);
            for(int j=1;j<=prev;++j){
                int d=2*c.k*j;
                visit(1,mask,z,c.b+Point{d,d});
            }
            if(c.E<Threshold)continue;
            require(c.k==1 && !c.extra && c.delay%104==0,"nonordinary high ray");
            for(int j=0;j<10;++j)visit(2,mask,z,c.b-Point{2*j,2*j},c.E+c.delay*j);
        }
    }
};
}
int main(int argc,char** argv){
    try{
        int n=argc>1?stoi(argv[1]):1;
        require(n>=1 && n<=32,"threads");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        Empty blank;
        Domain domain(blank,boxes[0]);
        Unit remote(blank,domain,true);
        SuffixMachine machine(blank);
        auto inactive=machine.observe([&](int t){return blank.bits[t];},Onset);
        cerr<<"blank N5..N21";
        for(auto k:inactive)cerr<<" "<<k;
        cerr<<endl;
        map<int,int> direct;
        for(int i=0;i<16;++i){
            string dir=string("tmp/direct/chunk")+(i<10?"0":"")+to_string(i);
            for(auto f:shards(dir,"stats")){
                csv(f,"mask,direct,extra,rays,steps,missing,maxE,mE,xE,yE,maxD,mD,xD,yD,slopes",
                    [&](const string& row){
                        string tail;
                        auto v=fields<14>(row,&tail);
                        require(!v[5] && direct.emplace(int(v[0]),int(v[6])).second,"direct record");
                    });
            }
        }
        require(direct.size()==remote.tasks.size(),"mask coverage");
        vector<size_t> work;
        for(size_t i=0;i<remote.tasks.size();++i){
            const auto& w=remote.tasks[i];
            if(max(w.target.E.value,direct.at(w.mask))>=Threshold)work.push_back(i);
        }
        require(work.size()==270,"screen size");
        atomic<size_t> next{0};
        vector<array<Peaks,3>> shardsOut(n);
        vector<thread> jobs;
        vector<string> errors(n);
        for(int j=0;j<n;++j)jobs.emplace_back([&,j](){
            try{
                WorkerHigh worker(blank,machine);
                for(;;){
                    size_t i=next.fetch_add(1);
                    if(i>=work.size())break;
                    worker.process(domain,remote.tasks[work[i]]);
                }
                shardsOut[j]=worker.byKind;
            }catch(const exception& e){errors[j]=e.what();}
        });
        for(auto& t:jobs)t.join();
        for(const auto& e:errors)if(!e.empty())throw runtime_error(e);
        array<Peaks,3> peaks{};
        for(const auto& shard:shardsOut)for(int j=0;j<3;++j)peaks[j].include(shard[j]);
        const string header="kind,tested,slow,r,N,mask,bx,by";
        set<string> computed;
        cout<<header<<endl;
        for(int k=0;k<3;++k){
            const auto& p=peaks[k];
            for(int j=0;j<17;++j){
                string row=to_string(k)+","+to_string(p.tested)+","+to_string(p.slow)+","+
                           to_string(j+5)+","+show(p.winners[j]);
                computed.insert(row);
                cout<<row<<"\n";
            }
        }
        csv("data/peaks.csv",header,[&](const string& row){
            require(computed.erase(row)==1,"unexpected published row "+row);
        });
        require(computed.empty(),"missing published peak");
        cerr<<"PASS all 51 tuples"<<endl;
        return 0;
    }catch(const exception& e){cerr<<"FAIL "<<e.what()<<endl;return 1;}
}
