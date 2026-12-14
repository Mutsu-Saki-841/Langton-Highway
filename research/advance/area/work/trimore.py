from triact import *
def plusall():
 z,pat=get("act10")
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for w in (A+W[17:37],A+W[25:45],A+D[:32],A+B[:-1]+W[16:23],A+A+W[25:40],B[:4],D[:7],A+B[:4]):
        pat.add((x,p,4,'^'+w))
 return z,pat
if __name__=='__main__':
 z,pat=plusall()
 save('more10',z,pat)
 rawtest(z,pat)
