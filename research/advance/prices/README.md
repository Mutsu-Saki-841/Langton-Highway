# 先定缺陷总数，再求最少初始黑格

从原点朝北出发，白右黑左，读后翻色再前进。窗口合格表示它在标准 104 位读词的无限周期延拓中出现。\(N_r\) 是整个轨道上不合格的起点总数，重叠也计数。\(E\) 是**最早**永久读标准周期的时刻。本文使用的初态都只有有限个黑格。

## 查询

在本目录用 Python 3.10 以上版本执行。查询只依赖标准库。

~~~sh
python -B exact.py 0 --replay
python -B exact.py 1 --mass 3 --replay
python -B exact.py 10000 --family A --window 10
python -B triples/short.py 10 1000000
python -B ../prescribe/total.py 56 212 --uniform --replay
~~~

`exact.py` 专门反解 \(N_5=b\)。默认返回最少黑格。`--mass` 还可指定任何不低于最小值的黑格数，所有附加格都会被读到。`--family` 选择指定构造，可能用格更多。`--window` 给出同一初态的另一项计数。四个显式族可用公式直接求值。对其他初态此选项会实际展开轨道。`--replay` 需要与 \(E\) 成正比的内存和时间，请先检查输出的入轨时刻。

[短窗求解器](triples/TRIPLES.md) 逐点给出 \(5\le r\le10\) 的完整最小值。对这六个长度，即使不预设永久入轨，下界仍适用。要求任意长度时使用[统一求解器](../prescribe/README.md)。

| 窗长 | 从此以后都能用至多三格 | 只用一格的最大值 | 至多两格的最大值 |
|---:|---:|---:|---:|
|5|0|2850|7501|
|6|3|11371|29901|
|7|10|21896|57247|
|8|22|35423|92461|
|9|31|46989|122604|
|10|45|56163|146154|

特别地，零个五位缺陷且用格最少的初态唯一，为 \(\{(-2,-4),(0,-6),(1,-5)\}\)。它在 451 步入轨，仍有 76 个十位缺陷。全白初态有 199 个五位缺陷。\(1\) 到 \(2950\) 个五位缺陷都可用不超过两格达到，\(2951\) 是第一个需要三格的正整数。对于 \(b\ge225\) 可用

\[
 A_b=\{(422-2b,450-2b),(424-2b,452-2b),(427-2b,460-2b)\}.
\]

此时 \(N_5=b,\ N_{10}=47b-5274,\ E=220b-37205\)。同等五位缺陷下，它在每个 \(r\ge6\) 都严格超过原来 \(4\times4\) 范围内的构造 \(X_b\)。三个点的包围盒是 \(6\times11\)，故这个比较并不改变原几何范围的极值定理。

## 证据分工

1. [一格与两格的穷尽证明](../pair/PAIR.md) 给出全部有效初态的参数化。`price-bins.txt.gz` 的每行依次记质量、窗长、计数、孤立点数、射线数、二维族数、一组见证的入轨时刻和两对坐标。质量为一时末两项填零。每个维数计参数族的条数，具有自由参数的族本身有无穷多个摆放。删除永不读取的初始格不影响最小值。
2. `zero.py` 排除其他三格及以下零价格初态，`three.py` 验证 A、B、C、X 四个族的穿越、永久尾、匹配区间和 [系数](coefficients.csv)。[独立检查](cross/CROSS.md) 还提供 Lean 文件，[投影说明](cross/PROJECTION.md) 讨论能否从局部观察中区分四族。
3. [小目标](small/SMALL.md) 给出短窗例外所需的额外下界。[小矩形](small/RECTANGLE.md)、[逐点求解](tiny/TINY.md) 和 [对角线](tiny/DIAGONAL.md) 处理所有窗长。几种程序的枚举对象、退出准则和成本不同，复现命令见各自文件。
4. [三格构造](triples/TRIPLES.md) 用 918 个有限代表和周期 1780 的往返段覆盖短窗的全部大目标。[补格](triples/SLOTS.md) 说明如何在保持指定计数的条件下增加真正被访问的黑格。[发现过程](triples/REBUILD.md) 仅供追溯，正例可直接检查。
5. `envelope.txt.gz` 和 `margin.txt.gz` 分开记录逐窗上界与同一初态跨全部窗长的最差差值。`single.py` 另行检查一格情形。比较的量词和解析约化见 [英文稿的比较部分](../paper/prices-compare.tex)。同时严格超过 \(X_b\) 所需的最少初始黑格在 \(225\le b\le239\) 为二，此后为三。

## 复算

先用存档做快速检查。

~~~sh
python -B zero.py
python -B three.py
python -B single.py
python -B audit.py
cd triples
c++ -std=c++17 -O3 audit.cpp -o audit
python -B verify_short.py ./audit --pairs
python -B literal.py
~~~

若要重做一格、两格的两份全坐标投影，回到 `prices` 目录执行以下命令。使用空的工作目录，64 位 C++17，按机器情况调节工作线程数。Windows 可用 `zig c++`，运行时写出 `.exe` 后缀。不要关闭 Python 断言。

~~~sh
mkdir work
python -B project.py work/projected.cpp
python -B recount.py work/anew.cpp
cd work
c++ -std=c++17 -O3 -pthread projected.cpp -o projected
c++ -std=c++17 -O3 -pthread anew.cpp -o anew
./projected ../../pair/census.txt 8
./anew anew.txt 8
python -B ../audit.py .
~~~

重算会对照两种枚举得到的所有非零频数，复核区间投影和全窗比较。[核查输出](audit.txt) 包含直方图、边界差值和大整数抽查。两个程序各模拟约 600 亿步。快速读取存档与从头穷尽的证据力度不同。三格大目标的正例不要求证明所有三格初态都收敛。
