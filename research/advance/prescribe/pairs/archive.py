"""Pack or compare the cross-checked index. Run in the scratch directory."""
import argparse
from pathlib import Path
import lzma
import struct

HERE=Path(__file__).resolve().parent
SPAN=267794

def archive(write):
    for name in ('points','segments','rays'):
        data=Path(name+'.bin').read_bytes()
        dest=HERE/(name+'.xz')
        if write:dest.write_bytes(lzma.compress(data,preset=3))
        if lzma.decompress(dest.read_bytes())!=data:raise ValueError(name)
        print(name,len(data),dest.stat().st_size)
    dest=HERE/'early.xzpack'
    if write:
        blocks=[]
        with open('early.bin','rb')as src:
            for _ in range(11,105):
                buf=src.read(4*SPAN)
                if len(buf)!=4*SPAN:raise EOFError()
                blocks.append(lzma.compress(buf,preset=3))
            if src.read(1):raise ValueError('trailing input')
        with dest.open('wb')as out:
            out.write(struct.pack('<94I',*map(len,blocks)))
            out.writelines(blocks)
    with dest.open('rb')as f,open('early.bin','rb')as src:
        for n in struct.unpack('<94I',f.read(4*94)):
            z=src.read(4*SPAN)
            if len(z)!=4*SPAN or lzma.decompress(f.read(n))!=z:raise ValueError('early row')
        if f.read(1)or src.read(1):raise ValueError('extra data')
    print('early',4*SPAN*94,dest.stat().st_size)
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='replace packaged indices')
    archive(p.parse_args().write)
