// Project every point, ray and quadrant in the primary two-cell atlas.
// The verifier under advance/prices uses the *other* (check.cpp) engine.
// This program does not import that engine, any saved rows or any maxima.
#define main archived_pair_entry
#include "../../pair/pair.cpp"
#undef main
#include <limits>

namespace tests {
using namespace pairmax;
constexpr int B=7501, LAST=B+21, WDS=B/64+1, MAXPAR=72;
constexpr size_t CELLS=size_t(LAST+1)*WDS;
struct Image {
  vector<U> bits[3];
  int plateau[3][B+1];
  int maximum[3]{};
  int minGrowing=2000000,maxGrowing=0;
  U totals[3][3]{},probes=0,steps=0;
  Image() {
    for(int m=0;m<3;m++) {
      bits[m].resize(CELLS);
      fill(plateau[m],plateau[m]+B+1,LAST+1);
    }
  }
  void set(int m,int n,int r) {
    bits[m][size_t(r)*WDS+(n>>6)]|=U(1)<<(n&63);
  }
  void merge(const Image &a) {
    steps+=a.steps;probes+=a.probes;
    minGrowing=min(minGrowing,a.minGrowing);
    maxGrowing=max(maxGrowing,a.maxGrowing);
    for(int m=0;m<3;m++) {
      maximum[m]=max(maximum[m],a.maximum[m]);
      for(int i=0;i<3;i++) totals[m][i]+=a.totals[m][i];
      for(int n=0;n<=B;n++) plateau[m][n]=min(plateau[m][n],a.plateau[m][n]);
      for(size_t j=0;j<CELLS;j++) bits[m][j]|=a.bits[m][j];
    }
  }
  void save(const string& stem) {
    U one=1;need(*reinterpret_cast<unsigned char*>(&one)==1,"use a little-endian target");
    ofstream f(stem+".bits",ios::binary);
    for(int m=0;m<3;m++) {
      for(int n=0;n<=B;n++)for(int r=plateau[m][n];r<=LAST;r++)set(m,n,r);
      f.write(reinterpret_cast<const char*>(bits[m].data()),sizeof(U)*CELLS);
      cout<<"mass "<<m<<" charts "<<totals[m][0]<<" "<<totals[m][1]<<" "<<totals[m][2]
          <<" maximum N5 "<<maximum[m]<<'\n';
    }
    f.close();need(bool(f),"bitmap output");
    cout<<"growth lengths "<<minGrowing<<".."<<maxGrowing<<" projected far parameters "<<probes
        <<" physical second-site steps "<<steps<<"\n";
  }
};
struct Extend { int base,a,b; };
struct Audit {
 Sim sim;
 Partition children;
 Image out;
 vector<Extend> mobile;
 int at[LAST+1],loss[LAST+1];
 ostringstream plan;
 void chart(int m,Cut a={},Cut b={}) {
    ++out.totals[m][a.live()+b.live()];
    out.maximum[m]=max(out.maximum[m],sim.cost[5]);
    for(int r=5;r<20;r++) {
       int n=sim.cost[r]; if(n<0)throw runtime_error("negative charge");
       if(n<=B)out.set(m,n,r);
    }
    // At 20 and above, each match l contributes min(r-20,l-19) to
    // N_r - N_20. All growing l must reach at least 125 at the base.
    int val=sim.E, count=int(sim.matches.size()),activeA=0,activeB=0;
    int fixedMax=0, shortFreq[126]={};
    mobile.clear();
    for(auto w:sim.matches) {
       int l=w.b-w.a;
       if(l<20)throw runtime_error("interval");
       val-=l-19;
       if(l<=125)++shortFreq[l];
       int ai=a.live()&&sim.grows(w,a),bi=b.live()&&sim.grows(w,b);
       if(ai||bi) {
          if(l<125)throw runtime_error("growth under 125");
          mobile.push_back({l,ai,bi});
          out.minGrowing=min(out.minGrowing,l);out.maxGrowing=max(out.maxGrowing,l);
          activeA+=ai;activeB+=bi;
       } else fixedMax=max(fixedMax,l);
    }
    if(bool(activeA)!=bool(a.live())||bool(activeB)!=bool(b.live()))
       throw runtime_error("unobserved shift");
    if(val<sim.cost[19])throw runtime_error("short/long disagreement");
    for(int r=20;r<=125;r++) {
       if(val>B)return;
       out.set(m,val,r);
       val+=count;count-=shortFreq[r];
    }
    if(val>B)return;
    // Now val=N_126 at every parameter. The static part levels off at q.
    int q=sim.E;
    for(auto t:mobile) q-=t.base-19;
    int end=min(LAST,fixedMax);
    if(end>=126) {
       fill(loss+126,loss+end+1,0);
       for(auto w:sim.matches) {
          int l=w.b-w.a;
          if(126<=l&&l<=end && !(a.live()&&sim.grows(w,a)) && !(b.live()&&sim.grows(w,b)))
             ++loss[l];
       }
       int fixed=val-106*int(mobile.size()),slope=count;
       for(auto v:mobile)if(v.base>=126)--slope;
       for(int r=126;r<=end;r++) {
          at[r]=fixed;fixed+=slope;slope-=loss[r];
       }
       if(fixedMax<=LAST && (fixed!=q||slope!=0))throw runtime_error("static histogram");
    }
    const int na=a.live()?MAXPAR:0,nb=b.live()?MAXPAR:0;
    for(int i=0;i<=na;i++)for(int j=0;j<=nb;j++) {
       ++out.probes;
       int high=fixedMax,sa=2000000,sb=2000000,E=sim.E+P*(i*activeA+j*activeB);
       for(auto v:mobile) {
          int l=v.base+P*(i*v.a+j*v.b);
          high=max(high,l);
          if(v.a)sa=min(sa,l);
          if(v.b)sb=min(sb,l);
       }
       // Instead of writing the constant suffix repeatedly, record the
       // earliest plateau over all charts ending at this same E.
       if(E<=B)out.plateau[m][E]=min(out.plateau[m][E],max(126,high+1));
       // At earlier lengths an immediate predecessor parameter has
       // exactly the same cost. Those points have already been projected.
       int start=126;
       if(i>0)start=max(start,sa-102);
       if(j>0)start=max(start,sb-102);
       for(int r=start;r<=min(high,LAST);r++) {
          int n=r<=fixedMax?at[r]:q;
          for(auto v:mobile)n+=min(r-20,v.base-19+P*(i*v.a+j*v.b));
          if(n>B)break;
          out.set(m,n,r);
       }
    }
 }
 void fixed(Seed s) {
    sim.run<0,false>(s);out.steps+=sim.end;chart(2);
 }
 void half(Seed s,Shift a) {
    for(int k=0;k<=600;k++) {
       auto q=a.act(s,k);sim.run<0,true>(q);out.steps+=sim.end;
       auto c=sim.cut(q,a);
       chart(2,c);
       if(c.live()) {plan<<" "<<k<<" "<<c.c;return;}
    }
    throw runtime_error("unclosed ray");
 }
 void plane(Seed s,Shift a,Shift b) {
    for(int k:{0,8,16,32,64,128,256,512}) {
       auto v=b.act(a.act(s,k),k);sim.run<0,true>(v);out.steps+=sim.end;
       auto x=sim.cut(v,a),y=sim.cut(v,b);
       if(!x.live()||!y.live())continue;
       chart(2,x,y);
       plan<<" "<<k<<" "<<x.c<<" "<<y.c;
       for(int h=0;h<k;h++)half(a.act(s,h),b);
       for(int h=0;h<k;h++)half(b.act(a.act(s,k),h),a);
       return;
    }
    throw runtime_error("unclosed quadrant");
 }
 string replay(Parent p,int id) {
    children.make(sim,p);
    chart(1,children.root.i);
    plan.str("");plan.clear();
    plan<<"P "<<id<<" "<<children.summary<<"\nQ "<<id;
    for(auto task:children.tasks) {
       if(!task.i.sites)fixed(task.s);
       else if(!task.j.sites)half(task.s,task.i);
       else plane(task.s,task.i,task.j);
    }
    return plan.str();
 }
};
Image image;
vector<string> saved;
atomic<int> ticket{0},finished{0};
atomic<bool> broken{false};
int limit=0;
mutex lockOut;
void consume() {
 auto run=make_unique<Audit>();
 try {
    while(!broken.load()) {
       int i=ticket.fetch_add(1);if(i>=limit)break;
       saved[i]=run->replay(parents[i],i);
       int num=++finished;
       if(num%200==0) {lock_guard<mutex> l(lockOut);cerr<<"parents "<<num<<"/"<<limit<<endl;}
    }
    lock_guard<mutex> l(lockOut);image.merge(run->out);
 } catch(const exception& e) {
    broken.store(true);lock_guard<mutex> l(lockOut);cerr<<"failed "<<e.what()<<endl;
 }
}
int audit(int argc,char**argv) {
 need(argc==3||argc==4,"usage: project stem jobs [smoke_parent_limit]");
 int jobs=stoi(argv[2]);need(1<=jobs&&jobs<=6,"workers");
 language();
 {
    auto root=make_unique<Audit>();
    root->sim.run<2,true>({});root->chart(0);
    for(int t:root->sim.fresh)parents.push_back({root->sim.pos[t],t,t>=T0});
    need(parents.size()==2058,"root census");
    image.merge(root->out);
 }
 limit=argc==4?stoi(argv[3]):int(parents.size());
 need(0<limit&&limit<=int(parents.size()),"parent range");
 saved.resize(limit);
 vector<thread> workers;
 for(int j=0;j<jobs;j++)workers.emplace_back(consume);
 for(auto &t:workers)t.join();
 need(!broken.load()&&finished.load()==limit,"incomplete");
 string stem=argv[1];
 ofstream record(stem+".plan",ios::binary);
 for(auto& row:saved)record<<row<<'\n';
 record.close();need(bool(record),"plan output");
 image.save(stem);
 cout<<"parents "<<limit<<"/"<<parents.size()<<" PASS\n";
 return 0;
}
}
int main(int argc,char**argv)try{return tests::audit(argc,argv);}
catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
