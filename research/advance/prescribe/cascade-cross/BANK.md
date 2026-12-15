# 5,701 根的双波查询表

**结论。** 用严格端部检验得到的 116,104 个双波根中，选出 5,701 个。与已独立复算的 [42,376 个单波根](../wave-cross/README.md) 合并，两种规模的双波表在 $45\le r\le1412,\ n\ge119166$ 上给出完全相同的可达判定。在单波缺失的 313 个 $(r,a)$ 上，对所有 $n\ge0$ 且 $n\equiv a\pmod{1780}$ 都保留完全相同的覆盖。这里没有加入其他单波补充、有限字典或其他类型的波。

严格双波族从 $q=0$ 开始。本节的查询、缺口和归约均独立于 [README.md](README.md) 中另行讨论的端部放宽和负参数。所列缺口只针对指定的两库合并，其他种子仍可能命中。

## 查询

只需 [cascade_query.py](cascade_query.py)、[bank.txt.gz](bank.txt.gz) 及 Python 3.10 以上标准库。调用返回双波子表内的一份见证，未命中时返回 `None`。

```python
from cascade_query import witness
w = witness(120, 110723)
print(w['sites'], w['phase'], w['entry'], w['mass'], w['root'], w['q'])
```

本例给出三个黑格 $(-375,-367),(-403,-339),(-6,8)$，永久相位 0，最早入轨时刻 146992，子表第 1580 根，参数 $q=3$。命令行调用 `python -B cascade_query.py 120 110723` 输出 JSON。`root` 与 `source` 分别为子表和全表的零基行号，`certificate` 是扩张后的严格输入行，可交给 [cascadecheck.cpp](cascadecheck.cpp) 重放。物理重放受程序的步数容量限制，查询公式允许任意大整数。

查询支持任意整数 $r\ge1,n\ge0$。 $r<5$ 时只有 $n=0$。 $5\le r\le66$ 用存档的起价与两波循环计数得到斜率。较长窗口用[匹配长度公式](README.md)。当 $r$ 不超过所有可动标准段长度加一的最小值 7025 时，每根都是一条等差数列，按余类保留起价最低的根即可。更大的 $r$ 下，把各根的可动长度加一 $X_i$ 降序排列，枚举满足 $X_i+1872q\ge r$ 的前缀。给定前缀后价格是 $q$ 的仿射函数，斜率至少为 7664，整除检验之后再核对前缀两侧的不等式。边界取等时两式相同。这样在子表内不会漏解。

`bank.txt.gz` 逐行保存 `source`、完整严格根输入、永久相位、 $N_5,\dots,N_{66}$、其余长度至少 66 的极大有限标准匹配数和非降序长度，保留重数。原始运动从三个坐标和标记独立重放。相位与价格仅用于核对和快速查询。

## 归约的数学依据

设 $F=1780$ 为本区间的单波增量， $b=b_r$ 为双波增量。 $45\le r\le64$ 时 $b=7624+2(r-45)$， $r=65$ 时 $b=7663$，其后 $b=7664$。程序从每个根的标记核对可动标准匹配长度加一至少为 1412。全表每条根的参数从零向上无界，因此每个余类只需记录最低价，记单波为 $A_r(a)$，双波为 $B_r(e)$，空类取 $+\infty$。

1. 当 $A_r(a)=+\infty$ 时，令 $g=\gcd(F,b)$、 $H=Fb/g$。取 $w=a+jF$， $0\le j<b/g$，则 $w\bmod b$ 恰好遍历与 $a$ 相容的余类 $e$。若 $B_r(e)$ 也无穷，整条联合余类缺失。否则在 $n\equiv w\pmod H$ 中，从
   \[
     n_0=w+H\left\lceil\frac{B_r(e)-w}{H}\right\rceil
   \]
   起全部命中，更低者全部缺失。只要子表命中 $n_0$，它就保住这条联合余类上原有的每一个命中。这样的目标有 601,186 个。另有 419 条联合空余类。
2. 当 $A_r(a)$ 有限时，检查 $A_r(a)-F,A_r(a)-2F,\ldots$ 直到低于 119166。保留双波已修补的每个值，共 3,513 个。更高部分全部由单波实现。
3. 另单独要求命中 12 个指定点，长度分别是 68、120、183。它们的具体坐标与参数由复验程序重算，包含低于 119166 的 $(120,110723)$。
4. 同一 $(r,e)$ 下的多个目标只保留最小一个，因每根的步长都是 $b$。最终有 604,692 个条件。每个条件与能实现它的根相连，共有 8,384,522 条边。其中 582 个不同的根是某个条件唯一可用的选择。

[greedy.cpp](greedy.cpp) 先选必需根。随后给候选数为 $s$ 的条件分别试三种权重 $1$、 $1+\lfloor8192/s\rfloor$ 和 $1+\lfloor65536/s^2\rfloor$。每步选择未覆盖权重总和最大的根，平局取全表行号最小者，最后逆序删去冗余根。三次结果分别为 5,816、5,716 和 5,701 个根。最小的一份保留全部条件，且删掉其中任一根都会破坏至少一个上述条件。这里没有证明全局最小基数。

## 结果文件的口径

[todo.txt](todo.txt) 是由原始单波根导出的 313 对 $(r,a)$，涉及 300 个不同的 $r$。同一长度的多条空余类均保留。

| 两库合并时所用双波表 | 始终缺失的联合余类 | 其余 $n\ge119166$ 的有限缺口 |
| --- | --- | --- |
| 全部 116,104 根 | [419 条](full-gaps.txt) | [87 对](full-finite.txt) |
| 选出 5,701 根 | [419 条](gaps.txt) | [87 对](finite.txt) |

两份余类文件逐字节相同，两份有限缺口亦然。余类文件每行 `r a b e` 表示 $n\bmod1780=a,\ n\bmod b=e$。有限缺口为 `r n`，其中 51 对属于单波空类，其余 36 对属于单波非空类。极大的有限缺口为 $(356,157420)$。例如 $r=46$ 时余类文件中有 $a=1355$、 $b=7626$、 $e\in\{803,5649\}$， $r=66$ 时有 $a=1025$、 $b=7664$、 $e=4901$。

## 复验

在本目录运行。快速复验只需要紧凑查询表、附带的文本表、轨迹词及 Python 标准库。它用模逆从双波端独立求 601,186 条可达联合余类上各自的首个价格，核对 419 条始终空缺的联合余类和 51 个来自单波空类的有限缺口，检查 12 个指定点和跨越全部可动段边界的大整数反演。

```sh
python -B -O verify_bank.py
```

逐格复验子表与完整的联合价格投影需要保留相邻的 `wave-cross` 目录及 `../../prices/triples/wave.txt`。C++17 命令示例为

```sh
c++ -O3 -std=c++17 -pthread cascadecheck.cpp -o cascadecheck
c++ -O3 -std=c++17 -pthread ../wave-cross/wavecheck.cpp -o wavecheck
c++ -O3 -std=c++17 residues.cpp -o residues
python -B -O verify_bank.py --cascadecheck ./cascadecheck --wavecheck ./wavecheck --residues ./residues --jobs 2
```

只传 `--cascadecheck ./cascadecheck` 就能复核 5,701 个双波根及 12 个实际扩张点。包括单波时，从 42,376 个单波根重新计算所有单波价格。完全独立地生成 419 行与 87 行结果，不依赖未选根。

以下步骤额外需要完整版的 `full/` 目录，其中保留 `joined.double.dat.gz` 和 `original.ids.gz`。该目录可从只使用子表的发行包中省略。完整模式对 116,104 个根逐个物理重放，核对所有价格摘要，再运行确定性选择。验证会从长度表独立求出各联合余类的首个价格，与子表的模逆结果比对。

```sh
c++ -O3 -std=c++17 greedy.cpp -o greedy
python -B -O verify_bank.py --cascadecheck ./cascadecheck --wavecheck ./wavecheck --residues ./residues --full --greedy ./greedy --jobs 2
```

全表中的 104,761 个旧根可按旧顺序无损恢复，另外新增 11,343 个根。恢复首批输入可在本目录执行

```python
from archive import ROOTS, ORIGINAL, read, lines
from pathlib import Path
raw = read(ROOTS).splitlines()
ids = map(int, read(ORIGINAL).splitlines())
Path('second_cascade.dat').write_bytes(lines(raw[i] for i in ids))
```

`archive.py --build-from` 是使用原始实验输入的制表步骤。常规验证均为只读，另用临时目录执行外部程序。各项核验记录见 [bank-checked.txt](bank-checked.txt)。
