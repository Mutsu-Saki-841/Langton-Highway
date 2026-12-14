"""Generate a one-/two-cell coverage check with additional price histograms.

No edit of the underlying proof checker is needed.  In every chart the
short-window counts up to 19 are constant under either period insertion.
Pass the desired source output path.  Compile on a 64-bit target.
"""
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
source=(here/'../pair/check.cpp').read_text(encoding='ascii')

def add(mark,body):
    global source
    if source.count(mark)!=1:
        raise ValueError("Cannot locate the unique source hook: "+mark)
    source=source.replace(mark,body+'\n'+mark)

add(' int slopes[2]{},power=0;', ' vector<array<int,3>> rising;')
add('    power=slopes[0]=slopes[1]=0;', '    rising.clear();')
add('           if(t>=20){', '           int was1=slopes[0], was2=slopes[1];')
add('              ++power;intercept-=l+1;', '              rising.push_back({l,slopes[0]-was1,slopes[1]-was2});')
add('struct Branch {',r'''
struct Bin {
  int count[3]{};
  int x=0,y=0,e=0,rad=0;
  void touch(int a,int b,int t){
    int r=max(radius(a),radius(b));
    if(!x || tie(r,t,a,b)<tie(rad,e,x,y)){
       rad=r;x=a;y=b;e=t;
    }
  }
};
struct Prices {
  vector<Bin> tab[3][11];
  unsigned char possible[7502][126]{};
  int distant[3][1528]{};
  const int probes[3]={786,954,1506};
  void beyond(const State &s){
    if(s.shortfall[20]>1506||s.at(125)>1506||(!s.power&&s.E<786))return;
    for(int r=126;r<=1527;r++){
      Wide hi=s.at(r),lo=hi;
      for(auto w:s.rising)lo-=max(0,r-w[0]-1);
      if(lo>1506)break;
      for(int j=0;j<3;j++){
        int q=probes[j];
        if(distant[j][r]||hi<q||lo>q)continue;
        for(int a=0;a<=(s.slopes[0]?15:0)&&!distant[j][r];a++)
        for(int b=0;b<=(s.slopes[1]?15:0);b++){
          Wide t=hi;
          for(auto w:s.rising)t-=max(0,r-w[0]-1-104*(a*w[1]+b*w[2]));
          if(t==q){distant[j][r]=1;break;}
        }
      }
    }
  }
  void mark(int m,const State& s){
    beyond(s);
    for(int j=5;j<20;j++)if(s.shortfall[j]<=7501)possible[s.shortfall[j]][j]|=1<<m;
    if(s.shortfall[20]>7501)return;
    int f[126]{};
    for(int d:s.finite)if(d<=125)++f[d];
    int left=s.power+int(s.finite.size());
    int k=s.shortfall[20];
    for(int r=20;r<=125&&k<=7501;r++){
      possible[k][r]|=1<<m;
      k+=left;left-=f[r];
    }
  }
  void put(int m,Pair z,const State& s,int dim){
    mark(m,s);
    for(int j=5;j<=10;j++){
      int k=s.shortfall[j];
      auto &list=tab[m][j];
      if(k<0||k>200000)throw logic_error("price range");
      if(list.size()<=size_t(k))list.resize(k+1);
      auto &q=list[k];q.count[dim]++;q.touch(z.x,z.y,s.E);
    }
  }
  void merge(const Prices& src){
    for(int j=0;j<3;j++)for(int r=126;r<=1527;r++)distant[j][r]|=src.distant[j][r];
    for(int j=0;j<=7501;j++)for(int r=5;r<=125;r++)
      possible[j][r]|=src.possible[j][r];
    for(int m:{1,2})for(int j=5;j<=10;j++){
      auto &a=tab[m][j];const auto &b=src.tab[m][j];
      if(a.size()<b.size())a.resize(b.size());
      for(size_t k=0;k<b.size();k++)if(b[k].x){
        a[k].touch(b[k].x,b[k].y,b[k].e);
        for(int d=0;d<3;d++)a[k].count[d]+=b[k].count[d];
      }
    }
  }
  void print(){
    State a;a.walk<true>({},{},{},start+104);mark(0,a);
    ofstream d("distant.txt",ios::binary);
    for(int j=0;j<3;j++){
      d<<probes[j]<<" ";
      for(int r=126;r<=1527;r++)d<<distant[j][r];
      d<<"\n";
    }
    d.close();require(bool(d),"distant test");
    ofstream o("possible.txt",ios::binary);
    for(int j=0;j<=7501;j++){
      for(int r=5;r<=125;r++)o<<int(possible[j][r]);
      o<<"\n";
    }
    o.close();require(bool(o),"reachability");
    ofstream f("price-bins.txt",ios::binary);
    f<<"m r k points rays quadrants E x1 y1 x2 y2\n";
    for(int m:{1,2})for(int j=5;j<=10;j++){
      const auto &a=tab[m][j];
      for(size_t k=0;k<a.size();k++)if(a[k].x){
         auto &b=a[k];
         f<<m<<" "<<j<<" "<<k;
         for(int c:b.count)f<<" "<<c;
         f<<" "<<b.e<<" "<<xy(b.x)<<" "<<(m==2?xy(b.y):"0 0")<<"\n";
      }
    }
    f.close();require(bool(f),"price bins");
  }
};
Prices totalcost;
''')
add('  istringstream spec;', '  Prices cost;')
add('    ++freq[make_tuple(m,s.E,', '    cost.put(m,z,s,int(A.c!=0)+int(B.c!=0));')
add('    work+=b->s.steps;', '    totalcost.merge(b->cost);')
add(' sort(ties.begin(),ties.end());',' totalcost.print();')
Path(sys.argv[1]).write_text(source,encoding='ascii',newline='\n')

