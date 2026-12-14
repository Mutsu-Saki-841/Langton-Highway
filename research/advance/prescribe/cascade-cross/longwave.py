"""A primitive 21456-letter reverse wave following four standard passes and U.

Python 3.10+, no third-party packages. The default run checks the example
from its three black cells at q=0,1,2. --all checks all forty variants.
"""
from argparse import ArgumentParser
from hashlib import sha256
from cascade_api import W, words, need

STANDARD=W.encode('ascii')
PERIOD=21456
P=(6240,6240,6240,6240,17800,PERIOD)
GROW=sum(P)
WINDOWS=(5,6,46,66,99,100)
SHA='0c9e526f203c0d9093107c15774e8b11641cf738336b688ea6a450c195bbce55'
# E at q=2 for the two phase choices in column order. These are candidates,
# checked by direct walks below.
LATE=((452314,466288),(477081,465210),(466922,475773),(495138,478782),
      (484688,499834),(483610,498740),(494173,498130),(497182,522897),
      (518234,512738),(517140,540954))


def sites(j,e,i,q):
    k=85+6*j+e+60*q
    return (complex(-277-2*k,-258-2*k),complex(-229+2*i-2*k,-250-2*k),25+4j)


def walk(seed,n):
    p,d=0j,1j
    board=set(seed)
    pos=[]
    bits=bytearray()
    seen=set()
    for _ in range(n):
        if p in seed:
            seen.add(p)
        pos.append(p)
        black=p in board
        if black:
            board.remove(p)
            d*=1j
        else:
            board.add(p)
            d*=-1j
        bits.append(48+black)
        p+=d
    need(len(seen)==3,'unvisited cell')
    pos.append(p)
    return bytes(bits),pos,board


def terminal(bits,pos,ink,E):
    w=STANDARD*2
    phase=w.find(bits[E:E+104])
    need(0<=phase<104 and w[phase-1]!=bits[E-1],'earliest phase')
    need(bits[E:]==w[phase:phase+104]*60,'terminal block')
    t=len(bits)-104
    delta=pos[t+104]-pos[t]
    need(abs(delta.real)==abs(delta.imag)==2,'terminal speed')
    need(pos[t]-pos[t-104]==delta and pos[t+1]-pos[t]==pos[t-103]-pos[t-104],
         'terminal heading')
    before=ink.copy()
    for p in pos[t:t+104]:
        before.symmetric_difference_update([p])
    bad=before.symmetric_difference({p-delta for p in ink})
    # If z is a forward translate of a footprint point, projection along
    # delta has increased by a nonnegative multiple of |delta|^2=8.
    def project(p):
        v=p*delta.conjugate()
        return int(v.real),int(v.imag)
    lo={}
    for p in pos[t:t+104]:
        x,y=project(p)
        lo[y,x%8]=min(x,lo.get((y,x%8),x))
    need(len(lo)==22,'terminal rays')
    for p in bad:
        x,y=project(p)
        need(x<lo.get((y,x%8),x+1),'infinite meeting')
    return phase


def cycle(word,a):
    return (word*2)[a:a+len(word)]


def cost(z,r,n=None):
    good={cycle(STANDARD,p)[:r] for p in range(104)}
    if n is None:
        n=len(z)
        z=z*2
    return sum(z[t:t+r] not in good for t in range(n))


def make_wave():
    text,pos,_=walk(sites(0,0,0,0),267469+PERIOD)
    a=267469
    c=text[a:]
    need(len(c)==PERIOD and sha256(c).hexdigest()==SHA,'reverse word')
    need((c+c).find(c,1)==PERIOD,'shorter primitive period')
    need(pos[a]==-307-296j and pos[a+1]-pos[a] in (1j,-1j)
         and pos[a]-pos[a-1]==1 and pos[-1]-pos[a]==120+120j,'defining pose')
    v=[int(p.real-p.imag) for p in pos[a:-1]]
    need((min(v),max(v))==(-38,36),'transverse range')
    need(c.count(b'1')==10354,'black count')
    return c


def check(j,e,i,q,c,u):
    E=LATE[j][e]-(2-q)*GROW-84*i
    seed=sites(j,e,i,q)
    text,pos,ink=walk(seed,E+6240)
    phase=terminal(text,pos,ink,E)
    b=j+10*q
    z=6*b+e
    spans=[(9997,32429+104*z),(83475+104*z,105820+208*z),
           (119892+208*z,140427+312*z),(181205+312*z-84*i,198307+416*z-84*i),
           (215562+416*z-84*i,260092+4276*b+491*e-84*i)]
    a=267469+4276*b+7586*e-84*i
    end=a
    while end<E and text[end]==c[(end-a+8882*e)%len(c)]:
        end+=1
    spans.append((a,end))
    def H(p):return int(-p.real-p.imag)
    h=list(map(H,pos))
    # Strict common slit for q=2. Compute the corresponding weaker
    # endpoint test also on the initial two shorter representatives.
    low=soft_low=0
    high=soft_high=min(map(H,seed[:2]))
    prev=0
    for n,((a,t),period,word) in enumerate(zip(spans,P,(STANDARD,)*4+(u,c),strict=True)):
        need(prev<=a<t<=E and t-a>=2*period,('length',j,e,i,q,n))
        limit=len(word)
        ph=(word+word).find(text[a:a+limit])
        need(0<=ph<limit and (n<5 or ph==8882*e),('rotation',j,e,i,q,n))
        rep=cycle(word,ph)*((t-a+limit-1)//limit)
        need(text[a:t]==rep[:t-a],('wave',j,e,i,q,n))
        if n<4:
            need(text[a-1]!=word[(ph-1)%limit] and text[t]!=word[(ph+t-a)%limit],
                 ('maximal W',j,e,i,q,n))
        drift=(-120-120j)*(-1)**n
        need(pos[a+period]-pos[a]==drift and
             pos[a+1+period]-pos[a+period]==pos[a+1]-pos[a],
             ('displacement',j,e,i,q,n))
        if n%2:
            h0=min(h[prev:a]);h1=min(h[a:a+period]);l1=max(h[t-period:t])
            high=min(high,h0)
            soft_high=min(soft_high,h0)
        else:
            l0=max(h[prev:a]);l1=max(h[a:a+period]);h1=min(h[t-period:t])
            low=max(low,l0)
            soft_low=max(soft_low,l0)
        low=max(low,l1)
        high=min(high,h1)
        soft_low=max(soft_low,l1-240)
        soft_high=min(soft_high,h1+240)
        prev=t
    lower=max(h[prev:E+6240])
    low=max(low,lower)
    soft_low=max(soft_low,lower)
    if q==2:
        need(low<400 and high>=640,('strict cut',j,e,i,low,high))
    need(soft_low<315 and soft_high>=555,('relaxed cut',j,e,i,q,soft_low,soft_high))
    # The two finite representatives are physically valid independently
    # of any slit. Comparing their prices with q=2 below checks the extension.
    prices=tuple(cost(text,r,E) for r in WINDOWS)
    return (E,phase,end-a,low+1,high-240,soft_low+1,soft_high-240,*prices)


def run(all_variants=False):
    u=words()[0].encode('ascii')
    c=make_wave()
    good99={cycle(STANDARD,p)[:99] for p in range(104)}
    two=c+c
    need([p for p in range(PERIOD) if two[p:p+99] in good99]==[19493],
         'unique 99-letter match')
    delta=tuple(10*cost(u,r)+cost(c,r) for r in WINDOWS)
    need(delta==(959,4027,39010,39202,39255,39256),'rates')
    print('primitive',len(c),'sha256',sha256(c).hexdigest())
    print('Delta E N5 N6 N46 N66 N99 N100',GROW,*delta)
    print('j e i q E phase C_length cut_min cut_max soft_min soft_max N5 N6 N46 N66 N99 N100')
    count=0
    for j in range(10 if all_variants else 1):
        for e in range(2 if all_variants else 1):
            for i in range(2 if all_variants else 1):
                base=check(j,e,i,0,c,u)
                for q in (0,1,2):
                    data=base if not q else check(j,e,i,q,c,u)
                    need(data[:3]==(base[0]+GROW*q,base[1],base[2]+PERIOD*q),
                         ('affine lengths',j,e,i,q))
                    need(all(x==x0+q*d for x,x0,d in zip(data[7:],base[7:],delta,strict=True)),
                         ('affine prices',j,e,i,q))
                    print(j,e,i,q,*data,flush=True)
                    count+=1
    print('verified',count,'physical walks and',count//3,'infinite families')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true')
    run(parser.parse_args().all)
