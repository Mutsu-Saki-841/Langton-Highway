"""A 13+8 local replay where the second exit is straight, not a mixed corner."""
from replay import W, GOOD, step, check

OLD = '10110000110110000110000110100001111010000111101000010010000'
NEW = '10000100100001011110000100100001111010000100001111010000101100111100110000110010110000110000110110'


def sample():
    board = {}
    # Phase zero of the first turn is (d,f)=(-14,2). The phase-zero
    # boundary before the next mismatch has (d,f)=(0,0).
    for x0,y0,word,heading,expected in ((-8,-6,OLD,3,13),(0,0,W[:62]+NEW,0,8)):
        x,y,h=x0+80,y0-80,0
        seen=set()
        paid=[]
        count=0
        sequence=40*W+word+40*W
        for i,a in enumerate(sequence):
            if i>=7:check(sequence[i-7:i+1] in GOOD,('illegal',i))
            if i==40*104:
                check((x,y,h)==(x0,y0,0),'input pose')
            if i==40*104+len(word):
                print('exit',i-40*104,'pose',x,y,h,'d,f',x+y,y-x)
                check(h==heading,'orientation')
            p=x,y
            bit=int(a)
            check(board.get(p,bit)==bit,('colour',p,i))
            if bit and p not in seen and i>=40*104:
                count+=1
                if p not in board:paid.append((i-40*104,p))
            board[p]=1-bit;seen.add(p)
            x,y,h=step(x,y,h,bit)
        print('self imports',count,'charged',len(paid),paid)
        check(len(paid)==expected,'charge')


if __name__=='__main__':
    sample()
