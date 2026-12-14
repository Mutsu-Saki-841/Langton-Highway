"""Reuse the independent square arithmetic, adapting only its radius guard."""
from pathlib import Path
import sys
source=(Path(__file__).resolve().parent.parent/'coverage/verify.cpp').read_text(encoding='utf-8')
p=source[:source.index('int main(int argc,char** argv)')]
for before,after in [('MAX_RHO=209','MAX_RHO=1023'),('{210,211}','{1024,1025}'),
                     ('R=210 and R=211','R=1024 and R=1025')]:
    assert p.count(before)==1
    p=p.replace(before,after)
(Path(sys.argv[1])/'coverage.inc').write_text(p,encoding='utf-8')
