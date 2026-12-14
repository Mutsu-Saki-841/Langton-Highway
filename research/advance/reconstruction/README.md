# 读词的熵、子词频数与重构

对应中文稿第二十八、二十九章，英文稿 `reconstruct.tex` 和 `sparse.tex`。频数按全部重叠起点计。读数只确定被读到的初色。规范化种子只保留首访黑格。

## 在本目录复核

下列命令只用 Python 3.10 及以上版本的标准库。不得用 `-O` 关闭断言。

~~~sh
python -B check.py
python -B bridges.py
python -B pack.py
python -B decks.py
python -B sparsecheck.py
~~~

- `check.py` 读取随附文本，比较两套不可分桥枚举在 1 至 62 的公共部分，检查至 50 的更新恒等式，比较至 41 的禁词法与直接法，并做整数幂比较。它没有重新生成大表。
- `bridges.py` 检查短词、桥的编码与解码、同格交替和无限尾。`pack.py` 与 `decks.py` 负责连接和小例。用 `python -B decks.py --entry 48 --out examples` 可输出图中的一对种子。
- `sparsecheck.py` 对同一类构造的三张棋盘逐步回放，核对第 2048 阶的子词频数和标准尾。加 `--save examples` 可保存棋盘。`python -B sparse.py 1000000 1000 --save custom.txt` 按默认间距生成指定时刻和质量的例子。

## 从头生成计数

在新的工作副本用 64 位 C++17 与线程支持。以下是 POSIX 命令，Windows 可用 `zig c++` 并按平台补充 `.exe`。长词计数、禁词文件和转移自动机所需资源远大于上述检查，特别是长度 41 的自动机含 21049207 个安全状态。

~~~sh
mkdir replay
for p in words primitive renewal forbidden transfer
do
  c++ -std=c++17 -O3 -pthread "$p.cpp" -o "replay/$p"
done
replay/words 50 6 > replay/words.txt
replay/primitive 62 6 > replay/primitive.txt
replay/renewal 66 6 > replay/renewal.txt
for k in 33 37 41
do
  replay/forbidden "$k" "replay/ban$k.txt"
done
replay/transfer replay/ban37.txt 130 > replay/upper37.txt
replay/transfer replay/ban41.txt 130 > replay/upper41.txt
replay/transfer replay/ban33.txt 90 1 2 1602000 > replay/weight33.txt
replay/transfer replay/ban37.txt 100 1 2 1599000 > replay/weight37.txt
~~~

以标准输出为准，节点诊断在标准错误。比较前统一换行。`words.txt` 的 50 位物理词数为 325132280476，桥数为 6188800144。`primitive.txt` 是论文中使用的 62 项下界。`renewal.txt` 为另一路径的校验，后四项不用于替换正文的截断长度。区间 (1.625166,1.625167) 描述有限截断方程的根。全文给出的增长常数上界是 1.656636。
