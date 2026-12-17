"""Replay the lower witnesses and prove the two infinite entry families.
No recorded shard, trajectory, or table used. Python 3.10 or later.
"""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'spectrum'))
from example import path
def need(b,*x):
    if not b:raise ValueError(x)
W=path([],9977+104)[0][9977:]
good={(W+W)[i:i+66] for i in range(104)}
def replay(s,t,trace=False):
    w,hi,(x,y,u,v),(X,Y,U,V)=path(s,t+12*104,t)
    k=(W+W).index(w[t:t+104])
    need(w[t:]==(W[k:]+W[:k])*12 and (u,v)==(U,V))
    a,b=(X-x)//24,(Y-y)//24
    need(abs(a)==abs(b)==1 and (X-x,Y-y)==(24*a,24*b))
    p=x;q=y;h=[]
    for r in w[t:t+104]:
        h.append(a*p+b*q)
        u,v=(-v,u) if r==49 else (v,-u)
        p+=u;q+=v
    i=((1,1),(-1,1),(-1,-1),(1,-1)).index((a,b))
    need((p-x,q-y)==(2*a,2*b) and max(h)-min(h)<48 and min(h)+44>hi[i],min(h)+44,hi[i])
    e=t
    while e and w[e-1]==w[e+103]:e-=1
    n=sum(w[z:z+66] not in good for z in range(e))
    print('seed',*s,'T',t,'E',e,'N66',n,'phase',k,'margin',min(h)+44-hi[i],
          'hash',hashlib.sha256(w).hexdigest())
    if not trace:return e,n
    z=[]
    x=y=u=0;v=1
    for bit in w[:t+104]:
        z.append((x,y))
        u,v=(-v,u) if bit==49 else (v,-u)
        x+=u;y+=v
    return e,n,k,w,z,(a,b)
def seam(s,t,ax,ay,lo,d,m,e0,dt,dn):
    # Along ax*x+ay*y, keep [lo,lo+d) and insert m-1 identical copies.
    # Work in direct physical time with the uncompressed read events.
    _,_,k,w,z,(a,b)=replay(s,t,True)
    h=[ax*x+ay*y for x,y in z]
    seed=[ax*x+ay*y for x,y in s]
    hi=lo+d
    need(0<lo and d%4==0 and all(v<lo or v>=hi for v in seed))
    delta=ax*a+ay*b
    need((delta>=0 and min(h[t:])>=hi) or (delta<=0 and max(h[t:])<lo),'terminal strip')
    def edges(level):
        line=[];times=[]
        for i in range(1,t+1):
            if (h[i]<level)!=(h[i-1]<level):
                line.append(tuple((ay*z[j][0]-ax*z[j][1],h[j]-level) for j in (i-1,i)))
                times.append(i)
        return line,times
    l,lt=edges(lo);r,rt=edges(hi)
    need(l==r,'seam',len(l),len(r))
    print('band',lo,hi,'crossings at each cut',len(l),'number of copies',m)
    twin=dict(zip(lt,rt));twin.update(zip(rt,lt))
    inner={i for i in range(t) if lo<=h[i]<hi}
    need(len(inner)==dt,len(inner))
    # Every cycle inserts exactly one whole round per extra copy.
    tab=[];done=set()
    for start in sorted(inner):
        if start in done:continue
        index=start;lift=0;offset=[];bits=bytearray()
        while True:
            need(index in inner and index not in done)
            done.add(index);offset.append(lift);bits.append(w[index])
            index+=1
            if index not in inner:
                lift+=1 if h[index]>=hi else -1
                index=twin[index]
            if index==start:break
        n=len(bits)
        room=m-(max(offset)-min(offset))
        need(n>=20 and room>=3 and abs(lift)==1,room,n,lift)
        loop=bits*((n+65+n-1)//n)
        hits=sum(bytes(loop[i:i+66]) not in good for i in range(n))
        simple=(bits+bits).index(bits,1)
        tab.append((start,n,lift,room,hits,simple,bytes(bits)))
    need(sum(v[4] for v in tab)==dn,sum(v[4] for v in tab))
    def shift(copies):
        return [(x+ax*d//2*(copies-1),y+ay*d//2*(copies-1)) if h0>=hi else (x,y)
                for (x,y),h0 in zip(s,seed)]
    total=t+(m-1)*dt
    e,n66,k2,w2,_,_=replay(shift(m),total,True)
    need(e==e0 and k2==k,e,k,k2)
    # Locate the full turns by lifting all events.  The lift also checks
    # the insertion word against a completely separate physical execution.
    index=0;layer=-1;seen=set();order=bytearray()
    att={v[0]:[] for v in tab}
    while index<t:
        need((index,layer) not in seen and (index in inner)==(layer!=-1))
        seen.add((index,layer))
        if index in att:att[index].append(len(order))
        order.append(w[index])
        if index in inner:
            if index+1 not in inner:
                layer+=1 if h[index+1]>=hi else -1
                if 0<=layer<m:
                    index=twin[index+1];continue
                layer=-1
        elif index+1 in inner:
            layer=0 if h[index]<lo else m-1
        index+=1
    need(len(order)==total and bytes(order)==w2[:total])
    marks={};stages=[]
    for start,n,v,room,hits,simple,bits in tab:
        seq=att[start]
        j=next(i for i in seq if order[i:i+room*n]==bits*room)
        pos=j+2*n
        need(pos+66<e and pos not in marks)
        marks[pos]=bits
        stages.append((j,start,n,v,room,hits,simple,bits,tuple(z[start])))
        print('first',start,'winding',v,'length',n,'primitive',simple,
              'full rounds',room,'cyclic N66',hits,'insertion',pos)
    # Check the entire insertion with a second independent length.
    extra=5;direct=bytearray();last=0
    for pos in sorted(marks):
        direct.extend(w2[last:pos]);direct.extend(marks[pos]*extra);last=pos
    direct.extend(w2[last:])
    E,N,phase,u,_,_=replay(shift(m+extra),total+extra*dt,True)
    need(u==direct and k==phase and E==e+extra*dt and N==n66+extra*dn)
    print('family E',e,'+',dt,'n   N66',n66,'+',dn,'n')
    return sorted(stages),w2
def main():
    need(len({(W+W)[i:i+20] for i in range(104)})==104)
    for r,e,s in [
        (1,41982,[(-1,0),(1,-1),(1,0)]),
        (2,49695,[(2,2),(-2,-1),(0,1)]),
        (3,85742,[(-1,3),(-2,-1),(3,2)]),
        (4,117521,[(-1,4),(2,-3),(3,-4)]),
        (7,185768,[(7,1),(-7,0),(6,1)]),
        (46,354577,[(7,7),(-41,9),(11,46)]),
        (58,267793,[(-36,-11),(-2,-58)]),
        (170,410222,[(-117,-90),(-170,-149),(-73,-74)]),
        (237,619472,[(-161,-138),(-237,-64),(-86,75)])]:
        need(max(max(abs(a),abs(b)) for a,b in s)==r)
        need(replay(s,e+1000)[0]==e)
    seam([(11,5),(219,-233),(221,-232)],128873,1,-1,177,72,4,191129,20856,15240)
    seam([(-291,-266),(-434,-110),(-206,102)],714039,-1,-1,224,4,6,715594,832,0)
    seam([(-333,-314),(-312,-335),(15,-24)],342704,-1,-1,177,92,4,439744,32660,25403)
    seam([(-241,-222),(-221,-244),(15,-24)],200072,-1,-1,268,92,4,297423,32660,25403)
    print('All checks passed.')
if __name__=='__main__':main()
