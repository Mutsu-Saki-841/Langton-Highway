from fastbit import *
from trif import run3
if __name__=='__main__':
 z,pat=get("drplus")
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for w in (B,D,A+B,A+A+B):
        pat.add((x,p,4,'^'+w))
 save('tri10',z,pat)
 rawtest(z,pat)
 dry(z,pat,steps=35,name='post10',maxlen=230)
