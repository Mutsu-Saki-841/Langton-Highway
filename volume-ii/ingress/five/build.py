"""Derive five-site solvers by pinning the first two sites in every board.
No edits to the three-site programs. Build with --plain for the scalar checks.
"""
import argparse,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
SRC=HERE.parents[1]/'triples'/'all'
def make(dest):
    dest.mkdir(exist_ok=True,parents=True)
    for f in ['common.h','points.cpp','sweep.cpp','surface.cpp','residual.cpp','witness.cpp']:
        s=(SRC/f).read_text(encoding='utf8')
        def edit(a,b,k=1):
            nonlocal s
            if s.count(a)!=k:raise RuntimeError(f'{f} count {s.count(a)} should be {k} for {a!r}')
            s=s.replace(a,b)
        if f=='common.h':
            edit('int group=-1','int pin1=-1,pin2=-1;\nint group=-1')
            edit('int16_t a[10];need(std::fread(a,2,10,f)==10','int16_t a[14];need(std::fread(a,2,14,f)==14')
            edit('Input s{};', '''Input s{};
    pin1=point(a[10],a[11]);pin2=point(a[12],a[13]);
    need(pin1!=pin2,"distinct anchors");''')
            edit('else{\n            need(h&&','else{\n            need(proj(pin1,h)<=c-11&&proj(pin2,h)<=c-11,"fixed side");\n            need(h&&')
            edit('board[s.p]=board[s.q]=1;','''need(pin1!=s.p&&pin2!=s.p&&pin1!=s.q&&pin2!=s.q,"pinned collision");
        board[pin1]=board[pin2]=board[s.p]=board[s.q]=1;''')
            edit('if(z[i]==s.p)need(second<0,"contact order");',
                 '''if(z[i]==pin2)need(board[pin1]&2,"first two");
                if(z[i]==s.p)need((board[pin2]&2)&&second<0,"third");
                if(z[i]==s.q)need(board[s.p]&2,"fourth");''')
            edit('0,proj(s.p,ax),proj(s.q,ax)','0,proj(pin1,ax),proj(pin2,ax),proj(s.p,ax),proj(s.q,ax)',2)
            edit('board[s.p]&board[s.q]&2','board[pin1]&board[pin2]&board[s.p]&board[s.q]&2')
            # With no parent parameter the new contact is fixed if it is
            # below the terminal level. A nonnegative y would be impossible.
            edit('if(a<B)near.push_back(t);','if(a<B){if(s.dim||Y(z[t])<0)near.push_back(t);}')
        if f in ('points.cpp','sweep.cpp','surface.cpp'):
            edit('20*group','28*group')
            if f=='points.cpp':edit('last<=2274567','last<=30000000')
            if f=='sweep.cpp':edit('last<=(dim?82675:2274567)','last<=30000000')
            if f=='surface.cpp':edit('last<=(dim==1?82675:506)','last<=30000000')
        if f in ('points.cpp','sweep.cpp'):
            v='s' if f=='points.cpp' else 'u'
            edit('ink[i]['+v+'.p]=','ink[i][pin1]=ink[i][pin2]=ink[i]['+v+'.p]=')
            edit('x.c['+v+'.p]=','x.c[pin1]=x.c[pin2]=x.c['+v+'.p]=')
        if f in ('sweep.cpp','surface.cpp'):
            edit('for(int z:{s.p,s.q})','for(int z:{s.p,s.q,pin1,pin2})')
        if f=='sweep.cpp':
            edit('int l=1,r=levels;','int l=std::max({1,proj(pin1,a)+1,proj(pin2,a)+1}),r=levels;')
            edit('c[o.p]=c[o.q]=','c[pin1]=c[pin2]=c[o.p]=c[o.q]=',2)
        if f=='surface.cpp':
            edit('#ifdef CACHE_PATH\n#include <immintrin.h>', '#ifdef CACHE_PATH\n#error "Do not cache unpinned paths"\n#include <immintrin.h>')
            edit('for(int j:s.z){need(!ink[j]','''need(!ink[pin1]&&!ink[pin2]&&pin1!=pin2,"uncleared pins");
    ink[pin1]=ink[pin2]=1;
    for(int j:s.z){need(!ink[j]''')
            edit('best=0;\n            for(int j:s.z)','best=std::max({0,proj(pin1,terminal),proj(pin2,terminal)});\n            for(int j:s.z)')
            edit('for(int j:s.z)ink[j]=0;','for(int j:s.z)ink[j]=0;\n    ink[pin1]=ink[pin2]=0;')
        if f in ('surface.cpp','residual.cpp'):
            edit('int l=1,r=L0;','int l=std::max({1,proj(pin1,g.a)+1,proj(pin2,g.a)+1}),r=L0;')
        if f=='residual.cpp':
            edit('for(int i=0;i<d;i++){\n            auto& g=s.g[i];',
                '''int ax,ay,bx,by;
        need(std::scanf("%d%d%d%d",&ax,&ay,&bx,&by)==4,"anchors");
        pin1=point(ax,ay);pin2=point(bx,by);
        for(int i=0;i<d;i++){
            auto& g=s.g[i];''')
        if f=='witness.cpp':
            edit('P sites[3];','P sites[5];')
            edit('for(int i=0;i<3;i++)\n            insist(gap[j]', 'for(int i=0;i<5;i++)\n            insist(gap[j]')
            edit('continuation(e,sites,3)','continuation(e,sites,5)')
        (dest/f).write_text(s,encoding='utf8',newline='\n')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--cxx',default='g++')
    ap.add_argument('--plain',action='store_true')
    ap.add_argument('--sources-only',action='store_true')
    a=ap.parse_args()
    make(a.dest)
    if a.sources_only:return
    for name in ('next','points','sweep','surface','residual','witness'):
        opts=['-std=c++17','-O3','-Wall','-Wextra','-I'+str(SRC)]
        if not a.plain:
            opts+=['-march=native']
            if name in ('points','sweep'):opts+=['-DDIRECT_LANES','-DROLL32','-DLANES=4']
            if name=='sweep':opts+=['-DOUTER_PREFIX','-DEDGE16','-mavx2']
            if name=='surface':opts+=['-DDIRECT_TURN','-DEDGE16','-mavx2']
        source=(HERE if name=='next' else a.dest)/(name+'.cpp')
        if os.name=='nt':opts+=['-Wl,--stack,67108864']
        exe=a.dest/(name+('.exe' if os.name=='nt' else ''))
        subprocess.run([a.cxx,*opts,str(source),'-o',str(exe)],check=True)
        print('compiled',name,flush=True)
if __name__=='__main__':main()
