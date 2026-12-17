"""Check unmodified file contents on any platform, with the Python standard library."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
import argparse
import sys
import zipfile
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
    return entries


def supplement(entries, archive):
    """Check exact ZIP membership without extracting, or require the full overlay."""
    from contextlib import nullcontext
    from license_inventory import digest, supplement_entries

    expected = supplement_entries()
    if entries.intersection(expected):
        raise SystemExit('Supplement overlaps the base distribution.')
    with (zipfile.ZipFile(archive) if archive else nullcontext()) as package:
        if package:
            names = package.namelist()
            if len(names) != len(expected) or set(names) != expected.keys():
                raise SystemExit('Unexpected, duplicate or missing ZIP entries.')
        for name, (size, sha) in expected.items():
            if package:
                info = package.getinfo(name)
                if info.file_size != size or (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise SystemExit('Unexpected size or symbolic link: ' + name)
                stream = package.open(info)
            else:
                path = root / name
                if (not path.resolve().is_relative_to(root) or path.is_symlink()
                        or not path.is_file() or path.stat().st_size != size):
                    raise SystemExit('Missing, unsafe or wrong size: ' + name)
                stream = path.open('rb')
            with stream:
                if digest(stream) != sha:
                    raise SystemExit('Changed supplement file: ' + name)
    print('PASS',len(expected),'supplement files match volume-ii/SUPPLEMENT.tsv.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--supplement', type=Path, metavar='ZIP', help='also verify the data ZIP in place')
    mode.add_argument('--restored', action='store_true', help='also verify all unpacked supplemental data')
    options = parser.parse_args()
    entries = check()
    if options.supplement or options.restored:
        supplement(entries, options.supplement)

