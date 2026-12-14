# 有限读词的判定与计数

对应综合稿“有限读词的识别与精确计数”和英文稿 [language.tex](../paper/language.tex)。窗口长度记为 k，读词总长记为 n。只看已经读出的有限词，允许在末位停止。不同初态给出同一读词时只计一次。运行目录为本目录，Python 3.10 以上版本，保留断言。保留同级 [local](../local/) 目录，脚本会导入其中的基本词操作。

## 先用存档表复算

~~~sh
python -B spiral.py
python -B ten.py
python -B extent.py
python -B ../local/memory.py
python -B recheck.py
python -B series.py --at 10 5200
python -B series.py --at 12 5200
python -B series.py --at 13 5200
python -B series.py --at 14 5200
~~~

末四条应输出 47776581、45694955、30466、107。`spiral.py` 检查九位构造的访问冲突。`ten.py` 重建 150 位重叠图及其连接，`extent.py` 的有限上界见 [extent.txt](extent.txt)。`memory.py` 核对 13、14 位最小失败词。`recheck.py` 读取 [tables](tables/) 下的两份三列计数（前一列为长度），在临时目录重建 [counts.json](counts.json)，再逐项对照存档物理词计数 d10 与 d12 至 5200，最后调用 `series.py --full` 的检查。单独的 `--full` 检查极点、正则情形和图上主项，省去长表重建。表的数学依据是正文的间距截断和分子次数界。

`series.py --at K N` 用整数运算。物理词查询支持 10 ≤ K ≤ 21 及所有非负 N。更大的 K 支持 N ≥ K 或 N ≤ 20。`--kind minimal` 和 `--kind return` 用于 10 ≤ K ≤ 12 且 N ≥ K，分别计最小失败词和末位首次回到起点的词。十、十一位的短输入约定见正文。

## 从头枚举原始表

下面是 64 位 Linux 或兼容终端的示例。用新目录接收输出再逐行比较。每个工作线程要为长度 4700 分配约 89 MB 的格子，还需足够的递归栈。可将线程数 4 下调。Windows 用支持 C++17 的编译器，按需增大链接器的栈保留量，原生程序的 CSV 输出需保存为 ASCII 或 UTF-8。

~~~sh
mkdir -p replay
c++ -O3 -std=c++17 -pthread count.cpp -o replay/count
./replay/count 10 4700 4 > replay/series10.csv
./replay/count 12 4700 4 > replay/series12.csv
python -B -c "from pathlib import Path as P; import series as s; assert all(s.read_table(P('replay'),k)==s.read_table(P('tables'),k) for k in (10,12)); print('PASS')"
~~~

若需用自建表生成一份新分子文件，在本目录另行执行下列一行，输出在 replay 目录。`series.py --build DIR` 默认会写回脚本旁的 counts.json，下面示例更改输出目标以保护分发文件。

~~~sh
python -B -c "from pathlib import Path as P; import json,series as s; old=s.DATA; s.DATA=P('replay/counts.json'); s.build(P('replay')); assert json.loads(s.DATA.read_bytes())==json.loads(old.read_bytes()); print('PASS')"
~~~

枚举从各个不同的合法前缀出发，无需图文件。长度 k 至 4700 的物理词计数和分别为 43856689940 和 41161485591。另两份 d 表只提供到 5200 的物理词核对值。若需重新生成其中的物理计数，把 4700 替换为 5200，取输出前两列核对即可。存档 [build.log](build.log) 是原始重建记录。
