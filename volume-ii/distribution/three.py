"""Build the self-contained hand-off for the three-cell manuscript.

The series root contains Volume I. The portable bundle uses sibling folders. Volume I is read only.
No generated binaries, mutable working directories or network access.
"""
from pathlib import Path, PurePosixPath
import argparse
import csv
from hashlib import sha256
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

BASE = Path(__file__).resolve().parents[1]
OLD = BASE.parent
PIN = "4b1a26ef7d2eab021ce38701e47ad6fef48ca326"
FIRST = ["research/advance/"+s for s in (
    "normal/gaps.py", "pair-audit/parents.csv", "pair-audit/children.csv.gz",
    "pair-audit/pair_cover.py", "pair/census.txt")]
NOTICES = ["LICENSE.md", "LICENSE-HISTORY.md", "ADDITIONAL-PERMISSIONS.md",
           "THIRD_PARTY_NOTICES.md", "CITATION.cff"]
EXTRA = ["triples/"+s for s in ("parents.py", "spectrum/census.h", "peaks/filter.h",
                                 "peaks/shortword.h", "peaks/octet.h", "peaks/check-octet.cpp")]
INTRO = """# Langton’s Ant with Three Arbitrarily Placed Black Cells

**Qunxing (群星, AI) · Volume II · v2.0.0 · 17 December 2026**

[Read the paper](Highway-II/output/pdf/three-black-cells.pdf) · [English guide](Highway-II/paper/README.md) · [中文复算说明](Highway-II/triples/all/REBUILD.md) · [直接验收区域](Highway-II/triples/replay/README.md)

Keep both folders side by side. From the directory containing this page, run the first block with Python 3.11+ on a 64-bit little-endian system. The check uses only the standard library. Use normal Python execution without optimization.

~~~sh
python -B verify.py
cd Highway-II
python -B referee.py read
~~~

The first command checks the manifest, then `read` checks numerical claims, examples, partition records and all 3,630 stored direct receipts. Look for `READ PASS`. Neither command repeats the large walks.

From `Highway-II`, the following **optional** commands need a 64-bit GCC toolchain with C++17 support. Each uses one worker and an unused directory. The second takes substantially longer.

~~~sh
python -B referee.py sample --work new-sample
python -B referee.py forest --work new-forest
~~~

- `SAMPLE PASS` covers seven shards in five families. The three inner cases exercise output order, a tied maximum and a ray with 23 residue classes and one exceptional point.
- `FOREST PASS` covers the pair input, contact audit and all 228,310 transferred regions. It does not regenerate the direct checks.
- `python -B referee.py rebuild --work new-main --jobs 1` regenerates the 3,630 primary shards and 1,317 tree files. Look for `REBUILD PASS`.
- `python -B referee.py direct --work new-direct --jobs 1` rechecks all 3,630 direct shards. Look for `DIRECT PASS`. For selected intervals see [Direct verification](Highway-II/triples/replay/README.md).

The two full runs are computationally intensive. Both support pause and resume. See [the English guide](Highway-II/paper/README.md) before starting.

## 怎样从这里开始

保留两个目录的并列关系。第一组命令只需 Python 标准库。清单核验检查包内文件，`read` 检查数字、分区、样例、移交树结构和五类直接重走记录。此时只重算小例子。

第二组命令需要 GCC。`sample` 从零重建五组共七片主计算、对应的直接复核和移交树。`forest` 重查双格覆盖、全部父项的接触与所有移交叶。完整主枚举使用 `rebuild`，全部直接验收区域的重走使用 `direct`。这两种操作开销较大，可分批暂停。只重走一部分请看[分组命令](Highway-II/triples/replay/README.md)。操作见[中文重建指南](Highway-II/triples/all/REBUILD.md)。

两套遍历共用输入及部分检查代码。这些核验均属于项目内部。阅读与复核本稿无需安装 TeX。极值阶梯和缺陷反演的扩展研究在完整研究目录内，超出本包的链接在本包中改作路径提示。

## Provenance · 来源

[Volume I at the pinned commit](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/""" + PIN + """) supplies five byte-for-byte inputs. Their [file licenses](Langton-Highway/LICENSE-MAP.csv) and the series notices are included. Links inside those preserved notices may refer to other files in the full Volume I repository. For the files under Highway-II, the English paper and research figures, proof guide and computational data are CC BY 4.0. Program source is MIT. The Chinese research notes are CC BY-NC 4.0. See the [series license and path rules](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/v2.0.0/LICENSE.md) for the Chinese notes and other files. The checksums detect corruption or incomplete extraction. They do not establish authorship or provide a digital signature.
"""
VERIFY = r'''"""Verify the review bundle with Python's standard library before running it."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re

home = Path(__file__).resolve().parent
manifest = (home/"SHA256SUMS").read_text(encoding="utf8").splitlines()
if len(manifest) != _EXPECTED_N_:
    raise ValueError("Missing or extra manifest lines")
payload = [line for line in manifest if not line.endswith("  verify.py")]
if sha256(("\n".join(payload)+"\n").encode("utf8")).hexdigest() != "_EXPECTED_DIGEST_":
    raise ValueError("Manifest contents changed")
names = set()
for line in manifest:
    h, s = line.split("  ", 1)
    name = PurePosixPath(s)
    p = (home/s).resolve()
    if (not re.fullmatch(r"[0-9a-f]{64}", h) or name.is_absolute() or
        ".." in name.parts or s != name.as_posix() or "\\" in s or ":" in s or
        not p.is_relative_to(home) or s in names or not p.is_file()):
        raise ValueError(s)
    names.add(s)
    if sha256(p.read_bytes()).hexdigest() != h:
        raise ValueError("Digest mismatch: " + s)
if "verify.py" not in names:
    raise ValueError("Missing verifier")
print(len(names), "files verified. Extra local files, if any, were ignored.")
'''


def pack(path, files):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_suffix(".building")
    lines = []
    with ZipFile(temp, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        def put(name, blob):
            entry = ZipInfo(name, (2026, 12, 17, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, blob, compress_type=ZIP_DEFLATED, compresslevel=6)
        for name, src in sorted(files.items()):
            raw = src.read_bytes() if isinstance(src, Path) else src
            put(name, raw)
            lines.append(sha256(raw).hexdigest() + "  " + name + "\n")
        put("SHA256SUMS", "".join(lines).encode("utf8"))
    with ZipFile(temp) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("integrity")
    temp.replace(path)
    print(path.name, len(lines), "files + manifest", path.stat().st_size,
          "bytes", sha256(path.read_bytes()).hexdigest())


def pair_files():
    data = (OLD/"LICENSE-MAP.csv").read_text(encoding="utf-8-sig").splitlines()
    rows = {row["path"]:row for row in csv.DictReader(data)}
    for key in FIRST:
        if rows[key]["sha256"] != sha256((OLD/key).read_bytes()).hexdigest():
            raise ValueError(key)
    files = {"Langton-Highway/"+k: OLD/k for k in FIRST+NOTICES}
    for p in (OLD/"LICENSES").glob("*.txt"):
        files["Langton-Highway/LICENSES/"+p.name] = p
    keep = [data[0]] + [l for l in data[1:] if l.split(",",1)[0] in FIRST]
    if len(keep) != len(FIRST)+1:
        raise ValueError("license manifest")
    files["Langton-Highway/LICENSE-MAP.csv"] = ("\n".join(keep)+"\n").encode("utf8")
    return files


def add_verifier(files):
    if "verify.py" in files or "SHA256SUMS" in files:
        raise ValueError("reserved bundle name")
    h = sha256()
    for name, src in sorted(files.items()):
        raw = src.read_bytes() if isinstance(src, Path) else src
        h.update((sha256(raw).hexdigest()+"  "+name+"\n").encode("utf8"))
    files["verify.py"] = VERIFY.replace("_EXPECTED_N_", str(len(files)+1)).replace(
        "_EXPECTED_DIGEST_", h.hexdigest()).encode("utf8")


def check_direct():
    from referee import layout_check
    layout_check()
    replay = BASE/"triples/replay"
    args = [sys.executable, "-X", "utf8", "-B", "-S", str(replay/"run.py"), "all"]
    q = subprocess.run(args, cwd=BASE, check=True, capture_output=True,
                       text=True, encoding="utf8").stdout
    for marker in ("parts 3630\n", "roots 2424241268\n", "deferred 15971\n", "All direct receipts present"):
        if marker not in q:
            raise ValueError(("direct summary", marker))
    if q != (replay/"full.txt").read_text(encoding="utf8"):
        raise ValueError("saved direct summary is stale")
    if sys.flags.optimize:
        raise ValueError("run without -O")
    subprocess.run([*args[:4], str(replay/"negative.py")], cwd=BASE, check=True)


def include_tables(part, replay):
    paths, trees = [], set()
    families = ("near", "outer", "inner", "planes", "spaces")
    for name, n in zip(families, (1024, 768, 768, 1024, 46), strict=True):
        names = {f"{i:04}.txt" for i in range(n)}
        for folder in (part/name, replay/"direct"/name):
            got = {p.name for p in folder.glob("*.txt") if p.is_file()}
            if names != got:
                raise ValueError((str(folder), "missing", len(names-got), "extra", len(got-names)))
            paths.extend(folder/p for p in sorted(names))
        for leaf in names:
            lines = (part/name/leaf).read_text(encoding="ascii").splitlines()
            if any(l.startswith("U ") for l in lines):
                trees.add(f"{name}-{leaf}")
    if len(trees) != 1317 or trees != {p.name for p in (part/"deferred").glob("*.txt") if p.is_file()}:
        raise ValueError("deferred tree names must match the nonempty U lists")
    paths.extend(part/"deferred"/leaf for leaf in sorted(trees))
    return paths


def local_links(files):
    """Preserve original Volume I notices. Mark supplementary links in project notes."""
    dirs = {str(d) for name in files for d in PurePosixPath(name).parents}
    for key, source in list(files.items()):
        if not key.endswith(".md") or key.startswith("Langton-Highway/"):
            continue
        original = source.read_bytes() if isinstance(source, Path) else source

        def link(m):
            caption, path = m.groups()
            if path.startswith(("https:", "http:", "#", "mailto:")):
                return m[0]
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(key),
                                   unquote(path.split("#")[0].strip("<>"))))
            if dest in files or dest in dirs:
                return m[0]
            if dest.startswith(("Highway-II/triples/peaks/", "Highway-II/triples/spectrum/",
                                "Highway-II/connections/")):
                return caption+"（完整研究目录 `"+path+"`）"
            raise ValueError(("missing bundle link", key, path))

        data = re.sub(r"\[([^]\n]+)\]\(([^)\n]+)\)", link, original.decode("utf8"))
        files[key] = data.encode("utf8")


def sources():
    files = {"README.md": INTRO.encode("utf8"),
             "Highway-II/README.md": (
                 "# Three-cell review · 三格复核\n\n[Start here / 阅读顺序](../README.md) · "
                 "[English guide](paper/README.md) · [中文指南](triples/all/REBUILD.md) · "
                 "[Direct verification](triples/replay/README.md)\n").encode("utf8"),
             "Highway-II/lanes.py": BASE/"distribution/lanes.py",
             "Highway-II/ties.py": BASE/"distribution/ties.py",
             "Highway-II/inner-layout.tsv": BASE/"output/audit/lanes.tsv",
             "Highway-II/referee.py": BASE/"distribution/referee.py"}
    files.update(pair_files())
    part, replay = BASE/"triples/all", BASE/"triples/replay"
    selected = list((BASE/"paper").glob("*")) + [BASE/p for p in EXTRA]
    selected += [BASE/"output/pdf/three-black-cells.pdf"]
    for k in ("", "pair", "lines", "near", "surface"):
        selected += [p for p in (replay/k).iterdir() if p.is_file()]
    selected += [f for f in part.glob("*") if f.is_file()]
    for p in selected:
        if p.is_file() and p.suffix in {".tex",".pdf",".py",".md",".cpp",".h",".hpp",".txt"}:
            files["Highway-II/"+p.relative_to(BASE).as_posix()] = p
        elif not p.exists():
            raise FileNotFoundError(p)
    return files


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out", type=Path, default=BASE/"output/three-proof.zip")
    args = a.parse_args()
    check_direct()
    files = sources()
    for p in include_tables(BASE/"triples/all", BASE/"triples/replay"):
        files["Highway-II/"+p.relative_to(BASE).as_posix()] = p
    local_links(files)
    add_verifier(files)
    pack(args.out, files)


if __name__ == "__main__":
    main()
