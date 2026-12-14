"""Exact eventual coverage thresholds of these 530 strips, at every length."""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from ledger import ceiling, require


def full_progressions(values,step):
    """Each base produces its entire increasing arithmetic progression."""
    first=[None]*step
    for y in values:
        c=y%step
        if first[c] is None or y<first[c]:
            first[c]=y
    require(None not in first,'missing residue class')
    return max(first)-step+1


def separator(rows):
    left=[None]*220
    right=[None]*116
    count=0
    for x in rows:
        require(x.offset>=0)
        if x.longest>=201:
            continue
        count+=1
        a,b=x.a.E%220,x.offset%116
        if left[a] is None or left[a].plane<x.plane:
            left[a]=x
        if right[b] is None or right[b].plane>x.plane:
            right[b]=x
    require(None not in left and None not in right)
    lower=max(x.plane for x in right)
    upper=min(x.plane for x in left)
    require(lower<=26*20800<=upper,'separator')
    high=max(x.a.E for x in rows)
    K=high-219
    require(K<=ceiling(201))
    # Every n>=K is covered. Show K-1 really is missed for long r, and
    # compute the very last r at which it can still be reached.
    N=K-1
    sat=[i for i,x in enumerate(rows) if (x.a.E-N)%220==0]
    require(sat and all(rows[i].a.E>N for i in sat))
    candidates=[]
    residues=[0]*116
    for i,x in enumerate(rows):
        k=max(0,(N-x.a.E+219)//220)
        r=N-x.offset-116*k
        candidates.append((r,i,k))
        residues[r%116]=max(residues[r%116],r)
    last,index,k=max(candidates)
    require(min(residues)>max(x.longest for x in rows))
    require(rows[index].value(last,k,None)==N)
    print('Clean long rows',count,'/ 530, separator interval',lower,upper)
    print('Uniform threshold',K,'initial E cap',high,
          'rows congruent to the last gap',sat)
    print('Last length attaining',N,'is',last,'row',index,'copies',k)
    return K,last+1,residues


def fixed_prefix(rows,step,r0):
    """The designated W interval is still long at every copy count."""
    values={}
    for r in range(5,201):
        d=step.get(r,116)
        values[r]=full_progressions((x.base[r-5] for x in rows),d)
        require(values[r]<=ceiling(r),('short uniform cut',r,values[r]))
    # For the 27 exceptional rows these extra matches must still be
    # subtracted before taking the minimum in each progression.
    longbits=[(x.offset,[l for l in x.extras if l>=201]) for x in rows]
    for r in range(201,r0):
        def val(pair):
            offset,m=pair
            return offset+r-(sum(l-r+1 for l in m if l>=r) if m else 0)
        values[r]=full_progressions(map(val,longbits),116)
    return values


def transition(rows,T,K,r0,fixed):
    """Maintain the exact coverage mask of 0..K-1 as r increases.

    With no remaining short-match correction, the kth point of a row
    changes from a translating progression to the constant E+220k when
    r reaches L+2+104k. A retiring minimum can shift its residue minimum
    by at most 116. Thus each change adds one saturated point and deletes
    at most one point from the advancing union.
    """
    require(r0<=min(x.a.length for x in rows)+1)
    members=defaultdict(list)
    advance=[]
    events=defaultdict(list)
    for i,x in enumerate(rows):
        z=x.offset
        members[z%116].append(i)
        advance.append(z)
        for k,n in enumerate(range(x.a.E,K,220)):
            change=x.a.length+2+104*k
            require(change>r0)
            if change<=fixed:
                events[change].append((i,n))
    require(len(members)==116)
    window=(1<<K)-1
    progression=sum(1<<i for i in range(0,K,116))
    moving=0
    for ids in members.values():
        m=min(advance[i] for i in ids)
        moving |= progression<<(m+r0)
    moving &= window
    sat=0
    T[r0]=(window^moving).bit_length()
    require(T[r0]==full_progressions((x.offset+r0 for x in rows),116))
    for r in range(r0+1,fixed+1):
        moving=(moving<<1)&window
        for i,n in events.get(r,()):
            prev=advance[i]
            require(r+prev==n+1)
            ids=members[prev%116]
            advance[i]+=116
            if n+1<K and all(advance[j]>prev for j in ids):
                require((moving>>(n+1))&1)
                moving ^=1<<(n+1)
            sat |= 1<<n
        T[r]=(window^(sat|moving)).bit_length()
    print('Progression-to-constant changes',sum(map(len,events.values())),
          'from r='+str(r0)+' through r='+str(fixed))


def direct(rows,step,K,r):
    """Finite union from scratch, independent of the update rule."""
    bitmask=(1<<K)-1
    d=step.get(r,116)
    tail=sum(1<<n for n in range(0,K,d))
    seen=0
    for x in rows:
        if r<25:
            start=x.base[r-5]
        else:
            k=max(0,(r-x.a.length-1+103)//104)
            shift=x.correction(r)
            for n in range(x.a.E-shift,min(K,x.a.E-shift+220*k),220):
                seen |= 1<<n
            start=x.offset+r+116*k-shift
        if start<K:
            seen |= tail<<start
    return (bitmask&~seen).bit_length()


def inverse(rows,T,K,r0,fixed):
    """A second computation, scanning targets downwards rather than lengths.

    For n<K and r>=r0, the saturated solutions cover a suffix of the r-axis.
    Each other solution belongs to a 116-step progression *downwards*. For
    every r, the first missed n during this scan is its largest missed n.
    """
    width=fixed-r0+1
    pending=(1<<width)-1
    lower=[fixed+1]*K
    terms=[]
    for x in rows:
        for k,n in enumerate(range(x.a.E,K,220)):
            lower[n]=min(lower[n],x.a.length+1+104*k)
        terms.append((x.a.E,x.offset%116,x.offset+r0))
    down=[]
    for j in range(width):
        down.append((1<<j) | (down[j-116] if j>=116 else 0))
    for n in range(K-1,-1,-1):
        if not pending:
            break
        # Distinct offsets modulo 116 yield disjoint residue classes.
        upto=[-1]*116
        for E,g,A in terms:
            v=n-A if n<=E else n-A-116*((n-E+219)//220)
            if v>upto[g]:
                upto[g]=v
        known=0
        for v in upto:
            if v>=0:
                if v>=width:
                    v-=116*((v-width)//116+1)
                known|=down[v]
        high_mask=(1<<max(0,lower[n]-r0))-1
        new=pending & high_mask & ~known
        pending^=new
        while new:
            j=new.bit_length()-1
            require(T[j+r0]==n+1,('inverse threshold',j+r0,T[j+r0],n+1))
            new^=1<<j
    require(not pending)
    print('Reverse target sweep agrees for all',width,'lengths from',r0,'through',fixed)


def profile(rows,step,dest=None):
    K,stable,residues=separator(rows)
    require(K==48275 and stable==17888)
    r0=max(x.longest for x in rows)+1
    require(r0==3147)
    T=fixed_prefix(rows,step,r0)
    transition(rows,T,K,r0,stable)
    inverse(rows,T,K,r0,stable)
    require(len(T)==stable-4 and max(T.values())==T[stable]==K>T[stable-1])
    require((min(residues),max(residues))==(13018,17887))
    require(all((T[r]==K)==(r>residues[r%116]) for r in range(r0,stable+1)))
    print('Last reachable lengths for target',K-1,'by residue lie between',
          min(residues),'and',max(residues))
    p=rows[129]
    require(p.value(201,0,step)==28198 and p.correction(201)==491)
    # Boundary and off-grid checks by a second, direct union.
    probes=set(range(5,stable+1,263))
    probes.update((5,6,10,20,24,25,26,45,46,200,201,r0-1,r0,r0+1,
                   3244,3245,3246,stable-1,stable,stable+1,10**6))
    for r in probes:
        require(T.get(r,K)==direct(rows,step,K,r),('direct probe',r))
    print('Largest coverage threshold (last gap + 1) over each interval:')
    for a,b in [(5,10),(11,15),(16,25),(26,45),(46,200),(201,3146),
                (3147,stable-1),(stable,stable)]:
        peak=max(T[r] for r in range(a,b+1))
        where=next(r for r in range(a,b+1) if T[r]==peak)
        print(f'  {a}..{b} -> {peak} (first at {where})')
    print('First length with threshold',K,':',min(r for r,t in T.items() if t==K))
    print('Independent direct-union probes',len(probes))
    raw='r,threshold\n'+''.join(f'{r},{T[r]}\n' for r in range(5,stable+1))
    print('Threshold CSV SHA256',sha256(raw.encode('ascii')).hexdigest())
    if dest:
        Path(dest).write_bytes(raw.encode('ascii'))
    return T
