# 兰顿蚂蚁的局部窗口判据与整数证书

本目录可以单独复核。使用 Python 3.10 或以上版本，在本目录执行下列命令。程序只依赖标准库，所有检查都用整数。脚本从标准 104 周期重新构图，日志用于对照，不作为计算输入。

## 首选结果

* [九位缺陷线性控制](NINE-LINEAR.md) 给出有限初始黑格数 $m$ 下的估计 $N_r\le217m+(351000+r-1)(N_9+1)$，并证明九位和十位的最后坏起点相等。最短逐时刻反例和初态坐标见 [NINE.md 第 4 节](NINE.md)。八位是否从有限支撑推出最终入轨，仍是不同的问题。
* [精确入轨时刻的独立复核](ONSET.md) 用全无限轨道的首次颜色逆推，给出九位始终合法时准确入轨时刻的最小初始质量、每个质量下的最晚入轨时刻和唯一的极值流。
* [九至十二位的最优亏额常数](DEFICIT.md) 证明 $D\le322+\min(114N_9,57N_{10},38N_{11},29N_{12})$。四个截距分别最优，固定各自最优截距时系数也分别最优。
* [净损失与八位螺旋](MASS.md) 证明 $|w|\ge9$ 时 $H\le\min(2N_9+5,3N_9+4)$，并给出八位合法、黑格净损失无界的有限螺旋族。初始质量随参数增长。
* [正则性分界](MEMORY.md) 区分物理可行性和读数的局部窗口约束。物理可行且 $k$ 合法的有限词语言恰在 $k\ge13$ 时为正则语言。
* [任意着色的局部强制](LOCALITY.md) 不限制初始着色，证明十四位判据及其严格边界。它也给出一族质量递增的有限初态，用于检验部分窗口计数常数。

## 主结果复核

~~~text
python -B nine_linear.py
python -B nine_bounds.py
python -B onset_check.py
python -B deficit.py
python -B mass.py
python -B memory.py
python -B locality.py
~~~

两份九位线性程序共享 [nine-linear-scores.txt](nine-linear-scores.txt) 中的奇偶评分表。第一份检查图、分组、标准周期、每条边的不等式以及一步反例，给出较宽预算。第二份以同一评分表核对较小常数。它们均须与 [nine.py](nine.py)、[bounded.py](bounded.py)、[locality.py](locality.py) 放在一起。最优亏额程序依赖 [locality.py](locality.py)、[deficit-certificate.txt](deficit-certificate.txt) 中的 114 个冲突词和 [deficit-extra.txt](deficit-extra.txt) 中的 43 个附加词。净损失程序只依赖 `locality.py` 和 [deficit-forbidden.txt](deficit-forbidden.txt) 中七个被单独回放的冲突词。正则性程序重新枚举 [minimal-forbidden.csv](minimal-forbidden.csv) 记录的禁词。各程序的结果分别见 [九位图](nine-linear-check.txt)、[常数](nine-bounds-check.txt)、[入轨极值](onset-check.txt)、[最优亏额](deficit-check.txt)、[净损失](mass-check.txt)、[正则性](memory-check.txt) 和 [十四位](locality-check.txt)。

## 对照证明

[十位线性控制](BOUNDED.md) 使用保护方块和另一份局部计分。[九位不区分奇偶的证明](NINE.md) 先给出较大的充分界，同时给出主证明所用的分组原理与一步反例。两份对照证明可以单独运行。

~~~text
python -B bounded.py
python -B nine.py
~~~

[十位核验结果](bounded-check.txt) · [对照评分表](nine-scores.txt) · [九位对照核验结果](nine-check.txt)

## 归档清单

主文和对照证明一并归档时，以下文件就是本目录的全部交付物，无需缓存或搜索程序。

~~~text
README.md
LOCALITY.md   locality.py        locality-check.txt
BOUNDED.md    bounded.py         bounded-check.txt
NINE.md       nine.py            nine-check.txt          nine-scores.txt
NINE-LINEAR.md                   nine-linear-scores.txt
              nine_linear.py     nine-linear-check.txt
              nine_bounds.py     nine-bounds-check.txt
ONSET.md      onset_check.py     onset-check.txt
DEFICIT.md    deficit.py         deficit-check.txt       deficit-certificate.txt
                                                         deficit-extra.txt
MASS.md       mass.py            mass-check.txt          deficit-forbidden.txt
MEMORY.md     memory.py          memory-check.txt        minimal-forbidden.csv
~~~

各文档附有相应文献定位。基础词图、十位吸引定理、原九位亏额界等既有结果参见 Hao Ke 的 [Local Factor Rigidity and Mass–Defect Bounds for Langton’s Ant](https://www.kehao.me/papers/langtons-ant-factors/)。这里的复核从已列出的定义和整数证书开始，不依赖该文配套求解环境。
