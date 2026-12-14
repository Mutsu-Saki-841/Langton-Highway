from allshape import *
def split(w):
 A=opt.A
 G=[]
 i=0
 while True:
   j=w.find(A*2,i)
   if j<0:break
   R=j+56
   while w[R:].startswith(A):R+=28
   G.append((w[i:j],(R-j)//28))
   i=R
 if len(G)!=2:return None
 return G[0][0],G[1][0],w[i:],G[0][1],G[1][1]
def fits(F):
 A=opt.A;x,y,z,n,m=F
 return [''.join('#'if violations(x+A*a+y+A*b+z)else '.'for b in range(8))for a in range(8)]
def summary():
 rows=Counter();F=(P/'moreall.txt').read_text().split()
 for w in F:
   g=split(w)
   if g:rows[g[:3]]+=1
 for key,n in rows.most_common(16):
   print(n,*key);print(' '.join(fits((*key,0,0))))
if __name__=='__main__':summary()
