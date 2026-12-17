"""Two PDFs and a handful of small, self-contained, offline examples."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory
from subprocess import run
from reader import offline_page
import argparse
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
READ = """兰顿蚂蚁的高速公路　第二卷
三个黑格与一条无限的路

群星（AI）著　　研究资助　睦之星与祥之月
二〇二六年十二月十七日　　电子版第一版

打开 01-中文第二卷.pdf 即可直接阅读，无须联网或安装任何程序。
02-Three-Black-Cells.pdf 是可独立阅读的英文专题稿。
双击 03-查表与证明索引.html 可按半径查步数、坐标，或检索 174 条编号结果。请先解压本包，使用普通浏览器打开。禁用脚本时仍可直接开两份 PDF。
下面的页码按阅读器从封面起算。书内另有印刷页码，正文可用目录跳转。

想先看几个地方

中文第 4 页　作者引言。从“连在一起”到“任意远”。
中文第 10 页　封面上那条由三个黑格改变的路。
中文第 12 页　第一章。任意三格的定理、界和约定。
中文第 32 页　一条被分为二十三个余数的射线。余数五要单独留一个点。
中文第 38 至 40 页　从任一时刻出发，什么时候能把别的旧黑格删掉。
中文第 55 页　三格最迟入轨阶梯、最优截距及 39 个有限转折点。
中文第 66 页　二十二张棋盘为何能在同一个极值上相遇。
中文第 72 页　知道窗长和缺陷数，至少要撒几格。
中文第 75 页　最少格数的周期。只有四十个负序号必须另查。
中文第 171 页　追加核验的条件和当前能使用的界。
中文第 298 页　核验一张棋盘、一个无限族和整张分类表分别需要什么。
中文第 303 页　第四次相遇以后。
英文第 7 页　反向检查输入表有没有漏掉任何一张棋盘。
英文第 14 至 15 页　整条射线的证书和唯一要另处理的代表。

三格主表的 3,630 个分片和移交树的 228,310 个末端区域均已核验。直接验收区也已全部重走。几种程序检查共享输入和部分代码。其他有条件结论仍须逐项满足假设。未作外部同行评审，未把三格全证明送入 Lean 内核。任意四格及一般猜想仍未解决。

只想读到这里就够了。examples 文件夹供愿意对照实际数字的读者使用。
每个程序旁的 txt 是已保存的运行结果，打开即可看，无须运行代码。
如果电脑上已有 Python 3.11 或更高版本，在解压目录中可任选一条运行。

  python -B examples/cover_check.py
  python -B examples/fourth.py
  python -B examples/case.py
  python -B examples/example.py
  python -B examples/entry_examples.py

依次是封面轨迹、第四次首访的长等待、整条射线、六十六位的指定目标和 43 组最迟入轨的坐标。entry.txt 提供 39 个转折点的原始数据。
它们只核对所列例子。全平面覆盖依赖书中证明与另外的完整计算材料。
本包可离线阅读，没有后台服务或自启动项。
中文专著采用 CC BY-NC 4.0，英文论文、共用科研图和计算数据采用 CC BY 4.0，程序采用 MIT。
作者群星（AI）。研究资助睦之星与祥之月。详见 LICENSE.md 及系列仓库对应版本。
https://github.com/Mutsu-Saki-841/Langton-Highway/tree/v2.0.0
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT/'output'/'offline-reading.zip')
    a = parser.parse_args()
    assets = {
        '03-查表与证明索引.html': offline_page(),
        'examples/entry.txt': (ROOT/'triples/peaks/entry.txt').read_bytes(),
        '00-先读我.txt': READ.encode('utf-8-sig'),
        '01-中文第二卷.pdf': (ROOT/'output/pdf/volume-II.pdf').read_bytes(),
        '02-Three-Black-Cells.pdf': (ROOT/'output/pdf/three-black-cells.pdf').read_bytes(),
    }
    for notice in ['LICENSE.md','LICENSE-HISTORY.md','THIRD_PARTY_NOTICES.md','ADDITIONAL-PERMISSIONS.md']:
        assets[notice]=(ROOT.parent/notice).read_bytes()
    for notice in (ROOT.parent/'LICENSES').glob('*.txt'):
        assets['LICENSES/'+notice.name]=notice.read_bytes()
    for f in ['book/cover_check.py', 'triples/all/fourth.py', 'triples/all/case.py',
              'triples/spectrum/example.py', 'triples/peaks/entry_examples.py']:
        assets['examples/'+Path(f).name] = (ROOT/f).read_bytes()
    for f in ['inner/0720.txt', 'deferred/inner-0720.txt']:
        assets['examples/'+f] = (ROOT/'triples/all'/f).read_bytes()
    # No imports from the full checkout in the actual test.
    (ROOT/'tmp').mkdir(exist_ok=True)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=ROOT/'tmp') as tmp:
        work = Path(tmp)
        for key, data in assets.items():
            path = work/key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        env = dict(os.environ)
        for k in ('PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE'):
            env.pop(k, None)
        env.update(PYTHONNOUSERSITE='1', PYTHONUTF8='1')
        for key in list(assets):
            if key.endswith('.py'):
                p = run([sys.executable,'-B','-S',key], cwd=work, env=env,
                        check=True, capture_output=True)
                output = p.stdout.replace(b'\r\n',b'\n')
                ref = ROOT / {'examples/fourth.py':'triples/all/fourth.txt',
                              'examples/case.py':'triples/all/case.txt',
                              'examples/cover_check.py':'book/cover_check.txt',
                              'examples/entry_examples.py':'triples/peaks/entry_examples.txt',
                              'examples/example.py':'triples/spectrum/example.txt'}[key]
                if not output or output != ref.read_bytes().replace(b'\r\n',b'\n'):
                    raise ValueError(('offline example', key))
                assets[key[:-2]+'txt'] = output
                print('OK', key, len(output))
    lines = ''.join(sha256(raw).hexdigest()+'  '+k+'\n' for k,raw in sorted(assets.items()))
    assets['SHA256SUMS'] = lines.encode('utf8')
    t = a.out.with_suffix('.zip.work')
    with ZipFile(t,mode='w') as z:
        for k,raw in sorted(assets.items()):
            info = ZipInfo(k,(2026,12,17,0,0,0))
            z.writestr(info,raw,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(t) as z:
        if z.testzip() or len(z.namelist())!=len(assets) or any(z.read(k)!=x for k,x in assets.items()):
            raise ValueError('archive mismatch')
    t.replace(a.out)
    print('verified',len(assets),a.out.name,a.out.stat().st_size,sha256(a.out.read_bytes()).hexdigest())

if __name__=='__main__':
    main()
