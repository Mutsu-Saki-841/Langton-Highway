// Audit enumerator for small finite-target lower bounds.
// Uses diagonal coordinates, last-visit signs, and the suffix automaton of
// the finite cyclic factor language truncated at the requested order.
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

const string period =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
struct Transition { int vertex[2]={}; bool failed[2]={}; };
vector<Transition> edges;

void build(int order){
    string tape=period;
    while(tape.size()<order+period.size())tape+=period;
    map<string,int> index;
    index.emplace("",0);
    for(int i=0;i<(int)period.size();++i){
        for(int k=1;k<=order;++k)index.emplace(tape.substr(i,k),int(index.size()));
    }
    edges.resize(index.size());
    for(const auto &entry:index){
        auto &edge=edges[entry.second];
        for(int bit:{0,1}){
            string s=entry.first+char('0'+bit);
            while(index.count(s)==0)s.erase(s.begin());
            edge.vertex[bit]=index.at(s);
            edge.failed[bit]=int(s.size())<order;
        }
    }
}

constexpr int c=1001;
signed char seen[2*c+1][2*c+1];
array<pair<int,int>,20> spots;
const int du[]={1,1,-1,-1};
const int dv[]={-1,1,1,-1};
int maxInk,width,budget,depth;
uint64_t calls,kept;

void visit(int u,int v,int face,int used,int length,int vertex,int price){
    ++calls;
    if(length==depth){
        ++kept;
        cout<<price<<' '<<used;
        for(int i=0;i<used;++i)cout<<' '<<spots[i].first<<' '<<spots[i].second;
        cout<<'\n';
        return;
    }
    signed char &cell=seen[c+u][c+v];
    const int previous=cell;
    int low=previous>0, high=previous ? low : (used<maxInk);
    const Transition &e=edges[vertex];
    for(int bit=low;bit<=high;++bit){
        int nextPrice=price+(length+1>=width && e.failed[bit]);
        if(nextPrice>budget)continue;
        bool extra=bit && !previous;
        if(extra)spots[used]={(u+v)/2,(u-v)/2};
        cell=bit ? -1 : 1;
        int nextFace=(face+(bit ? -1 : 1)+4)%4;
        visit(u+du[nextFace],v+dv[nextFace],nextFace,used+int(extra),
              length+1,e.vertex[bit],nextPrice);
    }
    cell=previous;
}

int main(int argc,char**argv){
    if(argc!=5)return 2;
    maxInk=stoi(argv[1]);width=stoi(argv[2]);budget=stoi(argv[3]);depth=stoi(argv[4]);
    if(maxInk<0||maxInk>20||width<1||width>231||budget<0||depth<1||depth>=c)
        throw runtime_error("invalid bound");
    ios::sync_with_stdio(false);
    build(width);
    visit(0,0,0,0,0,0,0);
    cout.flush();
    if(!cout.good())throw runtime_error("output error");
    cerr<<"nodes "<<calls<<" hits "<<kept<<'\n';
}

