from captri import *
def evaluate(z,pat,rows=3):
 G=reggraph(z,pat)
 bad,sol=proof(G,10,16,5,25)
 print(len(z),len(pat),len(G[0]),len(bad),len(sol),flush=True)
 for w,i,v in bad[:rows]:
    print(len(w),i,parse(w).replace(T22,'t'),len(v[0]),parse(v[0]).replace(T22,'t'))
def pairadd(z,pat,ex):
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for t in ex:pat.add((x,p,4,'^'+t))
 return z,pat
if __name__=='__main__':
 z,pat=pairadd(*get('caps'),['1000010'+t for t in (B,C,A+B)])
 save('endtri',z,pat)
 evaluate(z,pat)
