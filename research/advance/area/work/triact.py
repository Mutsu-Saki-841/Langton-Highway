from tri10 import *
def endpoints():
 tails=set()
 for line in (P/'shorttails.txt').read_text().splitlines():
    y,i,w,loss,_,a,b,r,z=line.split()
    if y=='0'and int(loss)==-2 and int(a)<=3:
        t=z[:105 if i=='17' else 70 if w=='1111000010'else 55]
        if t.startswith(D):continue
        tails.add(t)
 return tails
def begin():
 z,pat=get('post10')
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for t in endpoints():
        pat.add((x,p,4,'^'+t))
 return z,pat
if __name__=='__main__':
 z,pat=begin()
 save('act10',z,pat);rawtest(z,pat)
