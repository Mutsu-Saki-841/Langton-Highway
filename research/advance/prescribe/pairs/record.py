"""Export canonical chart data from the Cartesian program and its independent checker.

Each record has 113 signed 32-bit fields. The intermediate .raw files
are native-endian on one machine. The final index is portable.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent/'pair'
PROLOGUE=r'''
using Raw=array<int,113>;
static_assert(sizeof(int)==4 && sizeof(Raw)==113*4,"need 32-bit int");
namespace {
ofstream trace("charts.raw",ios::binary);
mutex trace_mutex;
void send(Raw &p){
   if(!(p[0]==1||p[0]==2)||p[6]<0||p[6]>=104||p[9]+p[10]>8)
      throw logic_error("invalid record");
   if(!p[7]&&p[8])throw logic_error("unpacked directions");
   sort(p.begin()+105,p.begin()+105+p[9]+p[10]);
   lock_guard<mutex> g(trace_mutex);
   trace.write(reinterpret_cast<const char*>(p.data()),sizeof(p));
}
void finish_export(){trace.close();if(!trace)throw logic_error("chart export failed");}
} // local storage
'''

CART=r'''
int code(Shift s){
 if(!s.sites)return 0;
 int f=s.x==s.y?s.x:2*s.x;
 return 4*(f+2)+s.sites;
}
void emit_chart(const Sim&s,Key k){
 Raw p{};
 p[0]=k.s.q?2:1;p[1]=X(k.s.p);p[2]=Y(k.s.p);
 if(k.s.q){p[3]=X(k.s.q);p[4]=Y(k.s.q);}
 p[5]=s.E;p[6]=(104-(s.end-s.E)%104)%104;
 p[7]=code(k.i.a);p[8]=code(k.j.a);
 for(int r=11;r<20;r++)p[r]=s.cost[r];
 int count=0,value=s.E,h[105]{};
 for(auto w:s.matches){
    int l=w.b-w.a;
    int m=int(s.grows(w,k.i))+2*int(s.grows(w,k.j));
    ++count;value-=l-19;
    if(l<105){
       if(m)throw logic_error("short moving interval");
       ++h[l];
    }else{
       if(l>=65536||p[9]+p[10]>=8)throw logic_error("length guard");
       p[105+p[9]+p[10]]=l+(m<<16);
       p[m?10:9]++;
    }
 }
 for(int r=20;r<=104;r++){p[r]=value;value+=count;count-=h[r];}
 send(p);
}
'''

DIAG=r'''
void emit_chart(int m,Pair z,const State&s,Plane A,Plane B){
 Raw p{};
 p[0]=m;
 p[1]=(u(z.x)+v(z.x))/2;p[2]=(u(z.x)-v(z.x))/2;
 if(m==2){p[3]=(u(z.y)+v(z.y))/2;p[4]=(u(z.y)-v(z.y))/2;}
 p[5]=s.E;p[6]=(104-(int(s.pos.size())-s.E)%104)%104;
 p[7]=A.c?4*(A.a.f+2)+A.a.which:0;p[8]=B.c?4*(B.a.f+2)+B.a.which:0;
 for(int r=11;r<=20;r++)p[r]=s.shortfall[r];
 int freq[105]{},n=s.power+int(s.finite.size());
 for(int l:s.finite){
    if(l<105)++freq[l];
    else{
       if(p[9]>=8||l>=65536)throw logic_error("fixed interval");
       p[105+p[9]++]=l;
    }
 }
 for(auto a:s.rising){
    if(a[0]<105||a[0]>=65536||p[9]+p[10]>=8||a[1]<1||a[1]>3)
       throw logic_error("changing interval");
    p[105+p[9]+p[10]++]=a[0]+65536*a[1];
 }
 for(int r=21;r<=104;r++){p[r]=p[r-1]+n;n-=freq[r-1];}
 send(p);
}
'''

def insert(s,marker,extra):
    if s.count(marker)!=1:raise ValueError("ambiguous hook "+marker)
    return s.replace(marker,extra+'\n'+marker)

def create(which):
    if which=='cart':
        s=(BASE/'pair.cpp').read_text(encoding='utf8')
        s=insert(s,'struct Search{',PROLOGUE+CART)
        s=insert(s,'    two.push(sim,{s,a,b});','    emit_chart(sim,{s,a,b});')
        s=insert(s,'one.push(sim,part.root);','emit_chart(sim,part.root);')
        s=insert(s,' ofstream file(argv[1]', ' finish_export();')
    elif which=='diag':
        s=(BASE/'check.cpp').read_text(encoding='utf8')
        s=insert(s,' int slopes[2]{},power=0;',' vector<array<int,2>> rising;')
        s=insert(s,'    power=slopes[0]=slopes[1]=0;', '    rising.clear();')
        s=insert(s,'           if(t>=20){','           int delta=slopes[0]+2*slopes[1];')
        s=insert(s,'              ++power;intercept-=l+1;', '              rising.push_back({l,slopes[0]+2*slopes[1]-delta});')
        s=insert(s,'struct Branch {',PROLOGUE+DIAG)
        s=insert(s,'    ++freq[make_tuple(m,s.E,', '    emit_chart(m,z,s,A,B);')
        s=insert(s,' sort(ties.begin(),ties.end());',' finish_export();')
    else:raise ValueError('cart or diag')
    return s

if __name__=='__main__':
    Path(sys.argv[2]).write_text(create(sys.argv[1]),encoding='ascii',newline='\n')
