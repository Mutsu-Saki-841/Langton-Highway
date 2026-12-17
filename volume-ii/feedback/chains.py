"""Tiny arithmetic checks for the 28- and 29-active bounds.

The geometric restrictions used below are proved in the text.
This program only enumerates integer words under those restrictions.
"""
from pristine import check


def extension(w,cap):
    # Only new suffixes need to be inspected. For 28 it suffices to check
    # lengths at most seven; for 29 check every contiguous block.
    for m in range(2,(min(7,len(w)) if cap==6 else len(w))+1):
        inner=w[1-m:-1]
        if max(inner,default=0)<=2 and inner.count(2)<=2 and sum(w[-m:])>cap:
            return False
    if cap==6:
        return w[-4:]!=(3,3,3,3)
    cores=tuple(q for q in w if q>=3)
    for i in range(1,len(cores)-2):
        if cores[i:i+2]==(3,3):return False
        if cores[i:i+4]==(3,4,3,4):return False
    return True


def count(cap,n):
    words=[()]
    hist=[]
    for j in range(n):
        words=[w+(q,) for w in words for q in range(1,cap+1)
               if extension(w+(q,),cap)]
        hist.append(len(words))
        if 0<len(words)<=2:print("last words at",j+1,words)
    print("active bound",cap+22,"integer counts",hist)
    return words,hist


if __name__=="__main__":
    a,h=count(6,9)
    check(h==[6,15,30,43,44,34,20,7,1])
    check(a==[(1,1,1,3,3,3,1,1,1)])
    b,h=count(7,16)
    check(h==[7,21,55,123,233,373,520,618,622,522,360,196,78,19,2,0])
    check(not b)
