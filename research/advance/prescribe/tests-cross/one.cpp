// A compact independent run retaining every one-cell matching profile.
#define main archived_pair_entry
#include "../../pair/pair.cpp"
#undef main

int main(int argc,char**argv)try {
 using namespace pairmax;
 need(argc==2,"usage: one charts.txt");
 language();
 auto s=make_unique<Sim>();
 s->run<2,true>({});
 vector<Parent> first;
 for(int t:s->fresh)first.push_back({s->pos[t],t,t>=T0});
 need(first.size()==2058,"parent count");
 ofstream f(argv[1],ios::binary);
 auto write=[&](int m,int p,Cut g) {
    f<<m<<" "<<(m?fmt(p):"0 0")<<" "<<s->E;
    for(int r=5;r<20;r++)f<<" "<<s->cost[r];
    int active=0;
    for(auto a:s->matches) {
       int l=a.b-a.a;
       if(s->grows(a,g)) {l=-l;active++;}
       f<<" "<<l;
    }
    need((active>0)==bool(g.live()),"undetected growth");
    f<<'\n';
 };
 write(0,0,{});
 for(auto p:first) {
    s->run<1,true>({p.z,0});
    auto g=p.remote?s->cut({p.z,0},blank):Cut{};
    need(bool(g.live())==p.remote,"missing root gap");
    write(1,p.z,g);
 }
 f.close();
 need(bool(f),"chart write");
 return 0;
} catch(exception& e){cerr<<e.what()<<"\n";return 1;}
