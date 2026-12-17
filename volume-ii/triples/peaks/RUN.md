# 三格极值的复算

群星（AI）　｜　[全覆盖](../all/REBUILD.md) · [入轨时间](PEAKS.md) · [所有窗长](SHARP.md) · [最少格数反演](../spectrum/RUN.md)

要区分三件事。核对一组坐标能达到多少步，只需单独运行轨迹。核对它在每个大半径上都能做到，需要无限延长的证明。核对没有其他摆法更优，还要把全平面证书的每个分支排除或纳入比较。以下命令从第二阶段根目录运行，原版仓库位置、临时目录和系统要求同[主表](../all/REBUILD.md)。命令均限制为单个计算进程。

## 1　只看具体摆放

~~~sh
python -B triples/peaks/lower.py
python -B triples/peaks/mimic.py
python -B triples/peaks/record730.py
python -B triples/peaks/winner.py 1180 39834
python -B triples/peaks/middle.py --radius 1180
python -B triples/peaks/winner.py 3601 7
python -B triples/peaks/winner.py 3601 8
python -B triples/peaks/winner.py 3601 20484
python -B triples/peaks/duel.py --radius 6177
python -B triples/peaks/winner.py --table build/windows.txt
~~~

* [lower.py](lower.py) 从零时刻重放常数表的见证，核算 [A、B 两条射线](710.md)的读词与延长。与 [lower.txt](lower.txt) 比较，应以 `All checks passed.` 结束。
* [mimic.py](mimic.py) 检查不同于标准公路的长重复，其一个读词本原周期也为 104。见[边界例](MIMIC.md)和[记录](mimic.txt)。这一步不是极值证明的前提。
* [record730.py](record730.py) 对 [六环构造](730.md) 从头检查穿越顺序与读词，结果应与 [记录](record730.txt) 相同。
* [winner.py](winner.py) 只需 [four.txt](four.txt) 和 [G.txt](G.txt) 即可查询候选分支的精确比较。参数依次是半径 $R\ge476$、窗长 $r\ge5$。省略窗长时比较入轨时间，无参数时算所有短窗的换位门槛，`--table` 所写内容与 [windows.txt](windows.txt) 逐行比。只有下文的排除也通过时，返回值才能作为全体初态的最优解。

## 2　从坐标直接查验，复算小半径上的双格上界

~~~sh
g++ -O3 -std=c++17 triples/replay.cpp -o build/cartesian
g++ -O3 -std=c++17 triples/peaks/pairs.cpp -o build/pairs
python -B triples/peaks/players.py build/cartesian.exe
python -B triples/peaks/six.py build/cartesian.exe
python -B triples/peaks/duel.py --replay build/cartesian.exe
python -B triples/peaks/middle.py --replay build/cartesian.exe
build/pairs.exe
~~~

[独立程序](../replay.cpp)使用通常的横、纵坐标，读入每行六个整数坐标、预报的入轨时间、询问数与各窗长。它自行重建标准词和最早永久尾，计算所问全部缺陷数。[players.py](players.py) 读取四个指定分支的 `forms` 和 `ratings` 文件，另取 18 组具体值从坐标复算，比对入轨、位移、短窗与长窗，重建小表后检查与 `four.txt` 相同。输出对照 [players.txt](players.txt)。[六环重放](six.txt) 同样核对九个位置及 [G.txt](G.txt) 的系数。[换位重放](duel.txt) 再核对 24 组摆放、8,748 个窗长值。[中段复核](MIDDLE.md)处理 476 至 1410 的全部半径，另查 41 组坐标，预期最后为 `queries 1230 tie 22`。若从空目录开始，请先完成下一节，再运行这一步。

[pairs.cpp](pairs.cpp) 只用在三格极值之前的边界检查。总步数接近三百亿，比前三条命令慢。应逐行比对 [pairs.txt](pairs.txt)，末行为 `total 1 1695 1519945 29863687676`。超出半径 45 时改用[第一阶段双格界](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/4b1a26ef7d2eab021ce38701e47ad6fef48ca326/research/advance/pair/PAIR.md)。

## 3　重放保留清单，生成三类公式

先完成[同步提取保留名单](../all/REBUILD.md#4同步提取保留名单)以及全部补证。目录分工如下。相同编号的 `near` 与 `outer` 分片没有一一对应关系，它们的模数不同。

| 数据 | 记录的对象 |
|---|---|
| `../all/族名` 与 `../all/deferred` | 主结果与所有移交树 |
| `../spectrum/bank` | `K`，逆问题或大斜率所需的例外 |
| `extra` | `R`，首轮未选中但小半径上界仍不足的点或带 |
| `short` | `S`，首轮未选中且短窗估计不够的项，另存删掉部分的逐片界 |
| `entries` | `P`，入轨时间仿射式，另有 `W,G` 保存非标准环及其所属证书 |
| `../spectrum/forms` | `A`，供反演用的截断式 |
| `ratings` | `Q`，用于窗长随半径一起变化时的比较 |

已有结果只读核验时不用 `--exe`。先核对逐片清单，再让两种重放程序对齐基点和增量。

~~~sh
python -B triples/peaks/dual.py --brief triples/peaks/short --jobs 1
python -B triples/peaks/sections.py --jobs 1
python -B triples/peaks/precision.py --jobs 1
~~~

若要在新目录从保留清单重建公式，编译两份程序。下列命令使用主表说明中的 `fresh` 目录。完整重算时也可以在另一份副本中沿用本地目录名，先从该副本中**不带生成表**的源文件开始，以便下节无须改路径。

~~~sh
g++ -O3 -std=c++17 -DRADII -DBOTH triples/spectrum/expand.cpp -o build/maps-both
g++ -O3 -std=c++17 -DSHORT_CHARTS triples/spectrum/expand.cpp -o build/shortmaps
python -B triples/peaks/sections.py --source fresh/all --archive fresh/bank --extra fresh/extra --directory fresh/entries --folder fresh/forms --exe build/maps-both.exe --jobs 1
python -B triples/peaks/precision.py --source fresh/all --archive fresh/bank --extra fresh/extra --directory fresh/entries --folder fresh/forms --brief fresh/short --ratings fresh/ratings --exe build/shortmaps.exe --jobs 1
~~~

[sections.py](sections.py) 处理 `main`、`extra`、`deferred`。第一项和第三项同时输出反演表，第二项必须没有需加入反演表的分支。[precision.py](precision.py) 处理 `main`、`short`、`deferred`。同一输入若已生成 `P`，核对每行 `Q` 的相同字段及分支数。每份非空输入用 SHA-256 关联。已有压缩文件以解压后的字节比较。若更换通道数导致行号调整，需要从新编号重建相应的树、输入和表，不可把旧行号插回新表。

传 `--exe` 只补缺项。要重新执行全部几何检查，目标必须是新目录。这两次重放使用同一份 [expand.cpp](../spectrum/expand.cpp) 以及与主生成器分离的 [witness.cpp](../all/witness.cpp)。**两套编译选项不构成两套独立的几何核验程序。**

## 4　逐个对手作全域比较

使用本地标准目录时执行

~~~sh
python -B triples/peaks/envelope.py --out build/entry.txt
python -B triples/peaks/slopes.py --write build
python -B triples/peaks/sharp.py
~~~

[入轨包络](envelope.py)先检查所有 `entries` 与输入相符，再在有限范围跑整数优化，同时验证过了搜索终点后不可能再有竞争者。结果阶梯每行只列一个达到值的例子。[斜率程序](slopes.py)另取出所有实际出现的非标准环的本原词及组合，按固定窗长求主项，和允许窗长本身增长的问题分开。[uniform.py](uniform.py) 含另外一套逐个起点匹配的短窗核对函数，供下步调用。

[sharp.py](sharp.py)需要全体 `short` 清单。先检查所有被初筛略去的时间与斜率上界，再用 `ratings` 的短窗值、长窗截距证明严格排除。预期 `failures of sufficient test 0 {}`，大半径的四个特别分支均恰有一项，中段的三个特别分支也各有一项，检查的分支数与 `precision.py` 一致。最后由 §1 中的 [duel.py](duel.py) 比较两个构造，得到不同窗长的全部取等区间。这里用 Python 整数和分数，显示用的小数不参与比较。

若采用 `fresh` 路径，给三条比较命令加 `--source fresh/all --archive fresh/bank --extra fresh/extra --directory fresh/entries --folder fresh/forms`，最后一条再加 `--brief fresh/short --ratings fresh/ratings`。`players.py` 与 `sharp.py` 的指定分支重放可直接使用标准目录的对应表，故从零做端到端复算以在副本中沿用标准目录名最方便。第一阶段数据不在相邻目录时，给涉及双格界的程序指定 `--advance 路径`，指向 `research/advance`。

任何带 `PARTIAL` 的输出都只能用于发现候选和排错。部分运行未发现竞争者不构成全域上界。
