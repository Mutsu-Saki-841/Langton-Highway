from cegar import *
U='0010111100001001000011110100'
X=('00110100001011', '1110100001001000011110100001011')
C='0011110011000011001011011010110000110100001011'
Z=('00', '110000100100001111010000100001111010000100',
   '00111100110000110010110011110011000011001011011010110000110100001011110000100100001111010000100001111010')
PAT=[((opt.C,),opt.B,opt.D),(X,C,Z)]
def install():
 initial=frozenset((z,idx,0) for idx,(xx,y,zz)in enumerate(PAT)for z in zz)
 @lru_cache(None)
 def prepend(b,partial):
    out=set(initial)
    for w,j,flag in partial:
        if w[-1]!=b:continue
        if len(w)>1:out.add((w[:-1],j,flag))
        elif flag==0:out.update(((opt.A,j,0),(PAT[j][1],j,1)))
        elif flag==1:
            out.add((opt.A,j,1))
            out.update((x,j,2)for x in PAT[j][0])
        else:return None
    return frozenset(out)
 opt.fold_prepend=prepend
 opt.INITIAL=initial
def test():
 A=opt.A
 for xx,y,zz in PAT:
    for x in xx:
       for z in zz:
          for n in range(24):
            for m in range(24):
               if not violations(x+A*n+y+A*m+z):
                   raise ValueError((x,n,y,m,z))
          print("pass",x,z)
if __name__=='__main__':test()
