"""Check unmodified file contents on any platform, with the Python standard library."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
import sys
root=Path(__file__).resolve().parent

def check():
    manifest=root/'SHA256SUMS'
    entries=set()
    failures=[]
    for i,line in enumerate(manifest.read_text(encoding='utf-8').splitlines(),1):
        h,sep,name=line.partition("  ")
        if not sep or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):
            raise ValueError(f"Bad manifest line {i}")
        rel=PurePosixPath(name)
        path=root/rel
        if (not name or name in entries or rel.is_absolute() or '..' in rel.parts
            or '\\' in name or ':' in name or not path.resolve().is_relative_to(root)):
            raise ValueError(f"Invalid path on line {i}")
        entries.add(name)
        obj=sha256()
        try:
            with path.open('rb') as f:
                while block:=f.read(1<<20):
                    obj.update(block)
            if obj.hexdigest()!=h:failures.append(('changed',name))
        except OSError as e:failures.append((str(e),name))
    for kind,name in failures:print(kind,name)
    if failures or not entries:sys.exit('Verification failed.')
    print('PASS',len(entries),'files match SHA256SUMS. Integrity only. This does not check mathematical claims. Extra local files are ignored.')
if __name__=='__main__':check()

