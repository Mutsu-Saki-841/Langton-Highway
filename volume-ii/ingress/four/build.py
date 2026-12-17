"""Create four-contact programs locally by pinning the first contact.
The three-contact sources are only read. No change is made to them.
"""
import argparse,os,re,subprocess,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
TREE=HERE.parents[1]/'triples'/'all'
def need(a,*why):
    if not a:raise ValueError(why)
def make(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for f in ['common.h','points.cpp','sweep.cpp','surface.cpp','residual.cpp','witness.cpp']:
        s=(TREE/f).read_text(encoding='utf8')
        def change(a,b,k=1):
            nonlocal s
            need(s.count(a)==k,'source changed',f,a)
            s=s.replace(a,b)
        if f=='common.h':
            change('int group=-1','int fixed=-1;\nint group=-1')
            change('Input s{};', '''Input s{};
    fixed=point(a[7],a[8]);
    need(a[9]==0&&d<2,"fixed header");
    a[7]=a[8]=0;''')
            change('board[s.p]=board[s.q]=1;', '''need(fixed!=s.p&&fixed!=s.q,"pin");
        board[fixed]=board[s.p]=board[s.q]=1;''')
            change('if(z[i]==s.p)need(second<0,"contact order");',
              '''if(z[i]==s.p)need((board[fixed]&2)&&second<0,"contact order");''')
            change('0,proj(s.p,ax),proj(s.q,ax)','0,proj(fixed,ax),proj(s.p,ax),proj(s.q,ax)',2)
            change('board[s.p]&board[s.q]&2','board[fixed]&board[s.p]&board[s.q]&2')
        if f in ('points.cpp','sweep.cpp'):
            u='s' if f=='points.cpp' else 'u'
            change('ink[i]['+u+'.p]=','ink[i][fixed]=ink[i]['+u+'.p]=')
            change('x.c['+u+'.p]=','x.c[fixed]=x.c['+u+'.p]=')
        if f in ('sweep.cpp','surface.cpp'):
            change('for(int z:{s.p,s.q})','for(int z:{s.p,s.q,fixed})')
        if f=='sweep.cpp':
            change('int l=1,r=levels;','int l=std::max(1,proj(fixed,a)+1),r=levels;')
        if f=='surface.cpp':
            change('for(int j:s.z){need(!ink[j]', '''need(!ink[fixed],"uncleared");
    ink[fixed]=1;
    for(int j:s.z){need(!ink[j]''')
            change('best=0;\n            for(int j:s.z)','best=std::max(0,proj(fixed,terminal));\n            for(int j:s.z)')
            change('for(int j:s.z)ink[j]=0;','for(int j:s.z)ink[j]=0;\n    ink[fixed]=0;')
        if f in ('surface.cpp','residual.cpp'):
            change('int l=1,r=L0;','int l=std::max(1,proj(fixed,g.a)+1),r=L0;')
        if f=='residual.cpp':
            change('for(int i=0;i<d;i++){\n            auto& g=s.g[i];',
               '''int px,py;
        need(std::scanf("%d%d",&px,&py)==2,"anchor");
        fixed=point(px,py);
        for(int i=0;i<d;i++){
            auto& g=s.g[i];''')
        if f=='witness.cpp':
            change('P sites[3];','P sites[4];')
            change('for(int i=0;i<3;i++)\n            insist(gap[j]', 'for(int i=0;i<4;i++)\n            insist(gap[j]')
            change('continuation(e,sites,3)','continuation(e,sites,4)')
        (dest/f).write_text(s,encoding='utf8',newline='\n')
    (dest/'plan.cpp').write_bytes((HERE/'plan.cpp').read_bytes())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path);p.add_argument('--cxx',default='g++')
    p.add_argument('--no-native',action='store_true');p.add_argument('--just-build',action='store_true')
    a=p.parse_args()
    make(a.dest)
    if a.just_build:return
    for b in ['base','plan','points','sweep','surface','residual','witness']:
        src=(HERE if b=='base' else a.dest)/(b+'.cpp')
        flags=['-O3','-std=c++17','-Wall','-Wextra','-DLANES=4']
        if not a.no_native:flags.append('-march=native')
        out=a.dest/(b+('.exe' if os.name=='nt' else ''))
        subprocess.run([a.cxx,*flags,str(src),'-o',str(out)],check=True)
        print('compiled',b,flush=True)
if __name__=='__main__':main()
