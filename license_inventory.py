"""Generate or verify LICENSE-MAP.csv in a clean release tree, with no Git dependency.

The CSV records the principal licence for project-owned content. Its basis,
related path and notes flag exceptions. See LICENSE.md for mixed works.
ZIP entries are listed using archive!/name. Single-stream archives and the
pair index use logical names for decompressed content. A DOCX is one work.
"""
import argparse
import base64
import csv
import gzip
import hashlib
import io
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import struct
import zipfile
import zlib


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "LICENSE-MAP.csv"
BY, NC = "CC-BY-4.0", "CC-BY-NC-4.0"
HISTORY = "既有 CC0 不受影响，见 LICENSE-HISTORY.md"
EMBEDDED = "嵌入字体等第三方材料见 THIRD_PARTY_NOTICES.md"
EXTRACTS = "共用科研图及独立代码另见 LICENSE.md"
CHINESE_ZIP = "research/output/langton-thesis-cn-source.zip"
POINTER_ZIP = "research/advance/prescribe/pointers.zip"
FIGURES = "research/advance/paper/"
DECLARATIONS = {
    "LICENSE.md", "LICENSE-HISTORY.md", "ADDITIONAL-PERMISSIONS.md",
    "THIRD_PARTY_NOTICES.md",
    "volume-ii/periods/MIT.txt", "volume-ii/record/MIT.txt",
}
CODE = {".py", ".cpp", ".c", ".cs", ".csproj", ".js", ".cjs", ".css",
        ".h", ".hpp", ".inc", ".src"}
DATA = {".csv", ".tsv", ".json", ".bin", ".idx", ".dat", ".txt", ".log", ".ids"}
FIELDS = ("path", "sha256", "license", "basis", "related", "notes")

# The second volume redraws these plates with different lettering and geometry.
# Checked against book/diagrams.py and paper/figures.py (split, join, profile).
# Require review if either edition changes, even if the names stay the same.
VOLUME_II_PLATES = (
    ("split", "one-mark",
     "8c71babb35e7148a470b69fd55e5af85b907c7fe639ee73db92ae3ecce59e793",
     "64f16baa0ae2ce82247440674a3e0ca58fcf5b38abd864c96634e82b71a907c1"),
    ("join", "two-cut",
     "859c2c2d23143e69ef08502289843f653848b44f41676760858da6dfeffa2a58",
     "05f485baff9790e1f79dd2c9cda43f8cb82eec44e95b4c5737f397483d60ca7a"),
    ("three-orbit", "three-orbit",
     "2803e48208ae2badb0a65d413b1ef8ef6c307bbdad1bd38b4bc4c25c8909cf9f",
     "2ed1e6e742b775fcb4dc38c49e230392fed81a7e6d9f6404543260cc73a49301"),
)


def supplement_entries():
    """Data restored alongside the sources has its own item-by-item inventory."""
    entries = {}
    with (ROOT / "volume-ii/SUPPLEMENT.tsv").open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        if next(rows, None) != ["sha256", "bytes", "path", "license"]:
            raise ValueError("Unexpected SUPPLEMENT.tsv header")
        for sha, size, rel, licence in rows:
            path = PurePosixPath(rel)
            if (not rel.startswith("volume-ii/") or path.as_posix() != rel
                    or ".." in path.parts or "\\" in rel or ":" in rel or rel in entries
                    or not rel.endswith((".txt", ".txt.gz", ".dat", ".bycost"))
                    or not re.fullmatch("[0-9a-f]{64}", sha) or not size.isdecimal()
                    or classify(rel, {})[0] != licence or licence != BY):
                raise ValueError(f"Review supplement row {rows.line_num}: {rel}")
            entries[rel] = (int(size), sha)
    if not entries:
        raise ValueError("Empty SUPPLEMENT.tsv")
    return entries


def release_files():
    """Skip local build products and the two cyclic manifests."""
    skip_dirs = {"book/build", "work", "research/tmp", "research/run-all"}
    skip_dirs.update("research/crosscheck/" + s for s in (".dotnet", ".nuget", "bin", "obj"))
    skip_dirs.update("volume-ii/periods/" + s for s in (".dotnet", ".nuget", "bin", "obj"))
    temporary = (".pyc", ".pyo", ".exe", ".dll", ".pdb", ".obj", ".o", ".olean",
                 ".ilean", ".synctex.gz")
    supplement = supplement_entries()
    for folder, dirs, files in os.walk(ROOT):
        base = Path(folder).relative_to(ROOT)
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", ".lake"}
                   and (base / d).as_posix() not in skip_dirs]
        for name in dirs + files:
            if (ROOT / base / name).is_symlink():
                raise ValueError(f"Review symbolic link before release: {base / name}")
        for name in files:
            rel = (base / name).as_posix()
            if rel in supplement:
                size, sha = supplement[rel]
                path = ROOT / rel
                with path.open("rb") as stream:
                    if path.stat().st_size != size or digest(stream) != sha:
                        raise ValueError(f"Changed supplement file: {rel}")
                continue
            if (rel in {"SHA256SUMS", OUTPUT.name} or name in {".git", ".DS_Store", "Thumbs.db"}
                    or name.startswith("~$") or name.endswith(temporary)):
                continue
            yield rel


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1 << 20), b""):
        h.update(block)
    return h.hexdigest()


def contents(path):
    """Read without extracting files or executing any archived code."""
    with path.open("rb") as raw:
        yield "", digest(raw)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = info.filename
                parts = PurePosixPath(name)
                if (parts.is_absolute() or ".." in parts.parts or "\\" in name
                        or parts.as_posix() != name or "!/" in name or ":" in name):
                    raise ValueError(f"Invalid member {name} in {path}")
                with archive.open(info) as member:
                    yield name, digest(member)
    elif path.suffix in {".gz", ".xz"}:
        opener = gzip.open if path.suffix == ".gz" else lzma.open
        with opener(path, "rb") as stream:
            yield path.stem + (".bin" if path.suffix == ".xz" else ""), digest(stream)
    elif path.suffix == ".xzpack":
        # Binary format in research/advance/prescribe/pairs/archive.py
        with path.open("rb") as stream:
            for r, size in enumerate(struct.unpack("<94I", stream.read(376)), 11):
                row = lzma.decompress(stream.read(size))
                if len(row) != 267794 * 4:
                    raise ValueError(f"Unexpected block size: {path} r={r}")
                yield f"r-{r}.bin", hashlib.sha256(row).hexdigest()
            if stream.read(1):
                raise ValueError(f"Trailing data in {path}")


def drawing(pdf):
    """Compare drawing instructions in this release's one-page ReportLab plates.

    Only used on the known bilingual plate pairs. Ignore lettering and one
    duplicate fill-colour command in the English residues.pdf. A changed PDF
    layout or encoding requires a fresh review, never a filename-only match.
    """
    obj = re.search(rb"/Contents (\d+) 0 R", pdf)[1]
    start = pdf.index(b"\n" + obj + b" 0 obj\n")
    start = pdf.index(b"\nstream\n", start) + len(b"\nstream\n")
    payload = pdf[start:pdf.index(b"~>", start) + 2]
    page = zlib.decompress(base64.a85decode(payload, adobe=True))
    lines = []
    for line in page.splitlines():
        if any(op in line for op in (b"BT", b"ET", b"Tj")):
            continue
        if lines and line == lines[-1] and line.endswith(b" rg"):
            continue
        lines.append(line)
    if not lines:
        raise ValueError("Empty drawing")
    return lines


def shared_plates(hashes):
    """Cross-check localized figures in the book, Chinese drafts and English papers."""
    pairs = {}
    for rel in hashes:
        if not rel.endswith(".pdf") or not rel.startswith(
            ("book/src/", "research/advance/thesis-cn/", CHINESE_ZIP + "!/thesis-cn/")
        ):
            continue
        english = FIGURES + PurePosixPath(rel).name
        if english not in hashes:
            continue
        if hashes[rel] == hashes[english]:
            pairs[rel] = ("中英文科研图同一文件", english)
            continue
        if "!/" in rel:
            outer, member = rel.split("!/")
            with zipfile.ZipFile(ROOT / outer) as archive:
                pdf = archive.read(member)
        else:
            pdf = (ROOT / rel).read_bytes()
        if drawing(pdf) != drawing((ROOT / english).read_bytes()):
            raise ValueError(f"Review changed bilingual plates: {rel} and {english}")
        pairs[rel] = ("中英文科研图同组，绘图指令相符", english)
    for cn, en, cn_sha, en_sha in VOLUME_II_PLATES:
        rel = f"volume-ii/book/fig/{cn}.pdf"
        english = f"volume-ii/paper/{en}.pdf"
        if hashes.get(rel) != cn_sha or hashes.get(english) != en_sha:
            raise ValueError(f"Review missing or changed bilingual plates: {rel} and {english}")
        pairs[rel] = ("第二卷中英文科研图同组，分别绘制", english)
    return pairs


def classify(rel, shared):
    """Return principal licence, reason, cross-reference, and qualifications."""
    outer, _, member = rel.partition("!/")
    f = PurePosixPath(member or rel)
    ext = f.suffix
    if rel.startswith("LICENSES/") or rel in DECLARATIONS:
        return "NOASSERTION", "许可原文或声明，依其原义", "", "第三方条款按原文保留"
    if rel in shared:
        basis, ref = shared[rel]
        return BY, basis, ref, EMBEDDED
    if rel == "papers/common/monograph.tex":
        return "MIT", "英文论文共用排版模板", "", "内嵌的英文论文说明适用 CC BY 4.0"
    if rel.startswith("papers/") and rel != "papers/REVIEW.md" and ext in {".bib", ".md", ".tex", ".pdf"}:
        return BY, "英文专题论文、附册、科研图及导航", "", EMBEDDED if ext == ".pdf" else "独立代码另见 LICENSE.md"
    if ext == ".lean":
        return "Apache-2.0", "Lean 形式化源码", "", ""
    if ext in CODE or f.name in {".gitignore", ".gitattributes", "requirements.txt"}:
        note = "内含书稿和图文另见 LICENSE.md" if rel.startswith(("book/", "volume-ii/book/")) else ""
        if not member and ext == ".py" and b".lean" in (ROOT / rel).read_bytes():
            note = "程序所含或生成的 Lean 源码适用 Apache-2.0"
        return "MIT", "程序、测试或构建配置", "", note
    if ext == ".html":
        return "MIT", "网页程序及样式", "", "导航与数据 CC BY，研究笔记和书稿 CC BY-NC，见 LICENSE.md"
    if rel == CHINESE_ZIP:
        return "NOASSERTION", "中文历史稿源码包，分成员授权", "", "见本表 !/ 成员行"
    if rel in {"book/highway.pdf", "book/highway.docx", "volume-ii/output/pdf/volume-II.pdf"}:
        return NC, "中文专著", "ADDITIONAL-PERMISSIONS.md", EXTRACTS + "，" + EMBEDDED
    if rel.startswith("volume-ii/"):
        if rel.startswith("volume-ii/book/") and ext in {".tex", ".pdf"}:
            return NC, "第二卷正文、排版或专属图版", "ADDITIONAL-PERMISSIONS.md", EMBEDDED if ext == ".pdf" else EXTRACTS
        if (rel.startswith("volume-ii/paper/") and ext in {".md", ".tex", ".pdf"}
                or rel == "volume-ii/output/pdf/three-black-cells.pdf"):
            return BY, "三格英文论文、附图及索引", "", EMBEDDED if ext == ".pdf" else "独立代码另见 LICENSE.md"
        if ext == ".md" and (f.name in {"README.md", "VERIFICATION.md"} or rel.startswith("volume-ii/guide/")):
            return BY, "第二卷导航与复核指南", "", "引用的书稿、封面另见 LICENSE.md"
        if rel == "volume-ii/SUPPLEMENT.tsv":
            return BY, "第二卷补充数据清单", "", HISTORY
        if ext in {".out", ".bycost"} or (outer.endswith(".gz") and member == "pairs"):
            return BY, "计算输出与配对记录，仅限剩余权利", "", HISTORY
        if ext == ".zip":
            raise ValueError(f"Review Volume II bundle and its member licences: {rel}")
    if rel in {"guide/highway.svg", "guide/atlas.svg", "guide/windows.svg", "guide/staircase.svg"}:
        return BY, "中英文首页共用的科研图", "", ""
    if rel == "guide/cover.png":
        return NC, "专著封面", "ADDITIONAL-PERMISSIONS.md", ""
    if rel.startswith(("research/advance/paper/", "research/paper/",
                       "research/output/pdf/companions/")) or rel == "research/output/pdf/langton.pdf":
        if ext in {".tex", ".pdf", ".md"}:
            return BY, "英文论文、附图及索引", "", EMBEDDED if ext == ".pdf" else "独立代码另见 LICENSE.md"
    if (rel in {"README.md", "README.en.md", "CITATION.cff", "book/README.md", "book/tocpages.json"}
            or rel in {"research/START-HERE.md", "research/review/INDEX.md", "research/review/layout.json"}
            or (rel.startswith("guide/") and ext == ".md" and "REVIEW" not in f.name)):
        return BY, "导航与引用元数据", "", "引用的书稿、封面另见 LICENSE.md"
    if rel.startswith("book/src/") and ext in {".tex", ".pdf"}:
        return NC, "专著正文、排版或专属图版", "ADDITIONAL-PERMISSIONS.md", EMBEDDED if ext == ".pdf" else EXTRACTS
    if (outer == CHINESE_ZIP or rel.startswith(("research/advance/thesis-cn/",
                                               "research/output/pdf/langton-thesis-cn"))) and ext in {".md", ".tex", ".pdf"}:
        return NC, "中文历史稿或专属图版", "", EXTRACTS + ("，" + EMBEDDED if ext == ".pdf" else "")
    if ext == ".md":
        return NC, "研究笔记、证明或审计说明", "", "程序与数据另见 LICENSE.md"
    if "SHA256" in f.name or ext == ".sha256":
        return BY, "校验记录，仅限剩余权利", "", HISTORY
    if (ext in DATA or ext in {".zip", ".gz", ".xz", ".xzpack"} or outer == POINTER_ZIP
            or rel in {"research/advance/area/work/s21", "research/advance/area/work/s21b"}):
        return BY, "数据、证书或运行记录，仅限剩余权利", "", HISTORY
    raise ValueError(f"Review unclassified material: {rel}")


def render():
    hashes = {}
    for rel in release_files():
        for member, sha in contents(ROOT / rel):
            key = f"{rel}!/{member}" if member else rel
            if key in hashes:
                raise ValueError(f"Duplicate path {key}")
            hashes[key] = sha
    pairs = shared_plates(hashes)
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    # A verbatim copy in the compilation must point back to the earlier source,
    # even though papers/ sorts ahead of research/ in the output CSV.
    originals = {}
    for rel in sorted(hashes, key=lambda path: (path.startswith("papers/"), path)):
        originals.setdefault(hashes[rel], rel)
    first = {}
    for rel, sha in sorted(hashes.items()):
        licence, basis, ref, notes = classify(rel, pairs)
        previous, terms = first.setdefault(sha, (rel, licence))
        if terms != licence:
            raise ValueError(f"Conflicting labels for identical bytes: {previous}, {rel}")
        original = originals[sha]
        if original != rel and not ref:
            ref = original
            basis += "，同哈希"
        writer.writerow((rel, sha, licence, basis, ref, notes))
    members = sum("!/" in rel for rel in hashes)
    print(f"{len(hashes) - members} files, {members} archive entries, {len(pairs)} shared plate copies")
    return out.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate the CSV in a clean tree")
    mode.add_argument("--check", action="store_true", help="compare all records without writing")
    args = parser.parse_args()
    data = render()
    if args.write:
        OUTPUT.write_bytes(data)
        print(f"Wrote {OUTPUT.name}. Refresh SHA256SUMS after this step.")
    elif OUTPUT.read_bytes() == data:
        print(f"PASS {OUTPUT.name}")
    else:
        def index(content):
            rows = csv.DictReader(io.StringIO(content.decode("utf-8")))
            return {row["path"]: row for row in rows}
        before, after = index(OUTPUT.read_bytes()), index(data)
        for rel in sorted(before.keys() | after.keys()):
            if before.get(rel) != after.get(rel):
                print("removed" if rel not in after else "added" if rel not in before else "changed", rel)
        raise SystemExit(f"{OUTPUT.name} does not match the release tree.")


if __name__ == "__main__":
    main()
