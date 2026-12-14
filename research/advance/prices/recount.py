"""Rebuild all price histograms by instrumenting the separate chart producer.

Usage: python -B recount.py <output.cpp>
Run executable with census output path and worker count as in ../pair/PAIR.md.
Secondary outputs recount.txt, envelope.txt and margin.txt go to cwd.
"""
from pathlib import Path
import sys,csv
here=Path(__file__).resolve().parent
s=(here/'../pair/pair.cpp').read_text(encoding='utf-8')
coef=list(csv.DictReader((here/'coefficients.csv').open(encoding='ascii')))
def add(mark,text):
    global s
    if s.count(mark)!=1:
        raise ValueError("ambiguous source hook "+mark)
    s=s.replace(mark,text+'\n'+mark)
table=',\n'.join('{'+','.join([v['slope'],v['intercept_X'],v['intercept_A']])+'}'for v in coef)
add('struct Search{',r'''
const int target[100][3]={
'''+table+r'''
};
struct Winner{
  int score=-100000000,worst=0;
  Key key{};
  void put(int n,int r,Key a){
    if(n>score||(n==score&&a<key)){score=n;key=a;worst=r;}
  }
};
struct Combo {
  int peak[20]{},endE=0;
  int stat[20]{},stationary=0;
  Winner beat[2];
  void merge(const Combo& b){
    for(int r=5;r<20;r++){peak[r]=max(peak[r],b.peak[r]);stat[r]=max(stat[r],b.stat[r]);}
    stationary=max(stationary,b.stationary);
    endE=max(endE,b.endE);
    for(int i=0;i<2;i++)beat[i].put(b.beat[i].score,b.beat[i].worst,b.beat[i].key);
  }
};
struct Checksum{
  vector<array<int,3>> q[3][11];
  map<int,Combo> scores;
  void add(int m,const Sim& sim,Key k){
    int d=int(k.i.live())+int(k.j.live());
    for(int r=5;r<=10;r++){
      auto &tab=q[m][r];size_t j=sim.cost[r];
      if(j>=tab.size())tab.resize(j+1);
      ++tab[j][d];
    }
    int b=sim.cost[5];
    Combo &x=scores[b];x.endE=max(x.endE,sim.E);
    if(d==0)x.stationary=max(x.stationary,sim.E);
    for(int r=6;r<20;r++){
      x.peak[r]=max(x.peak[r],sim.cost[r]);
      if(d==0)x.stat[r]=max(x.stat[r],sim.cost[r]);
    }
    if(b<225)return;
    int cost[105]{};
    for(int r=6;r<20;r++)cost[r]=sim.cost[r];
    int freq[105]{},alpha=sim.E,terms=0,constant=0;
    for(auto w:sim.matches){
      int l=w.b-w.a;alpha-=l+1;
      if(sim.grows(w,k.i)||sim.grows(w,k.j))terms++;
      else{constant++;if(l<104)freq[l+1]++;}
    }
    int val=alpha+19*(constant+terms);
    for(int r=20;r<=104;r++){val+=constant+terms;cost[r]=val;constant-=freq[r];}
    for(int i=0;i<2;i++){
      int least=100000000,which=0;
      for(int r=6;r<=104;r++){
        int v=cost[r]-target[r-5][0]*b-target[r-5][i+1];
        if(v<least){which=r;least=v;}
      }
      int at=104*b-(i==0?23165:22969)+1;
      int last=sim.E-(220*b-(i==0?37653:37205));
      for(auto w:sim.matches){
        if(sim.grows(w,k.i)||sim.grows(w,k.j))last+=at-1-(w.b-w.a);
        else last-=max(0,w.b-w.a+1-at);
      }
      if(last<least){which=at;least=last;}
      x.beat[i].put(least,which,k);
    }
  }
  void merge(const Checksum& t){
    for(int m=1;m<=2;m++)for(int r=5;r<=10;r++){
      auto &a=q[m][r];const auto&b=t.q[m][r];a.resize(max(a.size(),b.size()));
      for(size_t j=0;j<b.size();j++)for(int d=0;d<3;d++)a[j][d]+=b[j][d];
    }
    for(auto &e:t.scores)scores[e.first].merge(e.second);
  }
  void write(){
    ofstream f("recount.txt",ios::binary),g("envelope.txt",ios::binary),o("margin.txt",ios::binary);
    for(int m=1;m<=2;m++)for(int r=5;r<=10;r++){
       auto &v=q[m][r];
       for(size_t j=0;j<v.size();j++){
         auto a=v[j];
         if(a[0]+a[1]+a[2])f<<m<<" "<<r<<" "<<j<<" "<<a[0]<<" "<<a[1]<<" "<<a[2]<<"\n";
       }
    }
    for(auto &[b,x]:scores){
      g<<b<<" "<<x.endE<<" "<<x.stationary;
      for(int r=6;r<20;r++)g<<" "<<x.peak[r];
      for(int r=6;r<20;r++)g<<" "<<x.stat[r];
      g<<"\n";
      if(b>=225)for(int i=0;i<2;i++)
          o<<b<<" "<<i<<" "<<x.beat[i].score<<" "<<x.beat[i].worst<<" "<<x.beat[i].key.str()<<"\n";
    }
    f.close();g.close();o.close();need(bool(f)&&bool(g)&&bool(o),"recount output");
  }
};
Checksum combined;
''')
add('   ++dist[make_tuple(mass,sim.E,x,y)];','   (void)mass;')
add(' Distribution dist;', ' Checksum current;')
add('    two.push(sim,{s,a,b});','    current.add(2,sim,{s,a,b});')
add('   for(auto& task:part.tasks){','   current.add(1,sim,part.root);')
add('   for(auto &[k,n]:w->dist)totalDist[k]+=n;', '   combined.merge(w->current);')
add(' if(failure||done!=upto-lo)return 2;', ' if(!failure&&done==upto-lo)combined.write();')
Path(sys.argv[1]).write_text(s,encoding='utf-8',newline='\n')

