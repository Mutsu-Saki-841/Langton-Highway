"""Check the width-two clauses of LOCAL-TIME.md without fixing an initial board."""
from collections import Counter
from cycle_remainders import sample
from two_rows import step


def scan(legal, cap):
    w = sample()[1]*2
    done = Counter()
    start = {}
    board = {}
    truncated = Counter()

    def path(x, y, dx, dy, word):
        if y not in (0,1):
            lo,hi = sorted((min(u for u,v in start),max(u for u,v in start)))
            assert x in range(lo,hi+1)
            assert 0 in (lo,hi)
            for u in range(lo+1,hi):
                assert start[u,0]+start[u,1]==1
            done[word]+=1
            return
        if len(word)==cap:
            truncated[cap]+=1
            return
        old=board.get((x,y))
        for bit in ((0,1) if old is None else (old,)):
            if legal and word[-7:]+str(bit) not in w:
                continue
            board[x,y]=1-bit
            start.setdefault((x,y),bit)
            path(*step(x,y,dx,dy,bit),word+str(bit))
            if old is None:
                del board[x,y],start[x,y]
            else:
                board[x,y]=old
    path(0,0,0,1,'')
    return done,truncated


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('run without -O')
    lang,open_words=scan(True,24)
    assert not open_words and len(lang)==16
    assert Counter(map(len,lang))=={2:2,4:4,6:4,8:1,12:3,18:1,24:1}
    print('All legal width-two segments', sorted(lang,key=lambda x:(len(x),x)))
    whole,_ = scan(False,300)
    assert set(lang)<=set(whole)
    print(len(whole),'arbitrary segments of length at most 300 satisfy the interior colour rule')
