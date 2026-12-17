# 从一个三格解到全体最少格数的核验

群星　第二次攻关　｜　[反演原理](INVERSE.md) · [一个独立短证](8760.md) · [全平面](../all/REBUILD.md) · [极值复核](../peaks/RUN.md)

除头两个小例外，其余程序使用双卷仓库根目录下的第一卷材料，对应[本次核对的版本](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/4b1a26ef7d2eab021ce38701e47ad6fef48ca326/README.md)。从第二阶段根目录运行，先备好 `build` 目录。使用 Python 3.11 以上标准库。C++ 程序按 GCC 和 C++17 编译。Windows 以外的系统从命令中去掉 `.exe`。命令顺序执行，无须开线程池并行枚举。

## 1　只核对一个给定摆放

~~~sh
python -B triples/spectrum/example.py
python -B triples/spectrum/family.py
~~~

第一个程序只读写内存，独立生成全白标准周期，再重放三个指定初黑的例子，见[输出](example.txt)。第二个程序核对[每轮增加 8,760 个坏窗的无限族](8760.md)，检查穿越和环词，[输出](family.txt)以 `all checks passed` 结束。这两项不读大型证明表。

## 2　查最少格数与一份构造

从完整表查询时执行

~~~sh
python -B triples/spectrum/minimum.py 66 2081845 --uniform
python -B triples/spectrum/minimum.py 463 381969 --uniform --replay
python -B triples/spectrum/minimum.py 100000000000000000000 100000000000000000001
~~~

参数依次是窗长 $r$、缺陷目标 $n$。新表内的实际坐标 `sites` 依初黑接触次序排列，`entry` 为最早永久入轨时刻 $E$，`mass` 为初始格数。`--uniform` 同时查 $U(n)$。`--replay` 另行按坐标模拟，耗时、内存都可能与 $E$ 成正比，极大整数仅用公式查询。全表中出现四格输出时，必须同时核对第三节的覆盖结论才能使用最小性。部分表用 `--table 路径` 指明，缺项会保留旧稿的上下界或旧解。

## 3　重建无限解集

先完成[原始分片与后补树](../all/REBUILD.md)及[保留叶子的重放](../peaks/RUN.md#3重放保留清单生成三类公式)。本节从 `main` 和 `deferred` 产生的公式开始。以下前两条只检查已有输入与输出。第三条用另一种整数算法独立计算所有交集，与解表逐条比对。

~~~sh
python -B triples/spectrum/profiles.py triples/all triples/spectrum/bank triples/spectrum/forms --jobs 1
python -B triples/spectrum/project.py --advance ../research/advance
python -B triples/spectrum/direct.py
~~~

若从已有公式重建结果，请另设一个输出目录。使用重新生成的输入时，再追加 `--source fresh/all --bank fresh/bank --folder fresh/forms`，给 `direct.py` 指定 `--forms fresh/forms`。

~~~sh
g++ -O3 -std=c++17 triples/spectrum/intersect.cpp -o build/hits
python -B triples/spectrum/project.py --advance ../research/advance --exe build/hits.exe --output build/check
python -B triples/spectrum/direct.py --table build/check
~~~

* [project.py](project.py) 核对 3,630 个原始分片的两类输入，包括空清单。核对公式文件的数量和各自的输入指纹，随后逐个还原初始三点、步长和 $E$。有标志 `--partial` 时跳过覆盖检查，输出首行写 `partial`，只可复核正例。
* `hits.txt.gz` 每条记录依次为母行号 $j$、序号首值 $h$、序号步长 $l$、公式文件代号、该文件中从零算起的公式号、三个参数起值及三个参数增量。公式文件的行格式见[计数式第 5 节](POWER.md#5数据格式)。
* `sites.txt.gz` 的首行给出完整性标志和第一阶段母表的 SHA-256。每条记录为 $j,h,l$、三组初黑坐标、三组坐标增量、$E_0$ 与 $\Delta E$，对应 $t=h+lz$，$z\ge0$，若 $l=0$ 则只用 $z=0$。完整性标志是工作流程的结果，**单独更改标志无法形成完整证明**。查询程序还会检查完整版坐标表解压后的 SHA-256 和 217,580 行的长度。若从头重建采用了不同代表或排序，应先在隔离副本中核对所有变化与全覆盖，再建立相应版本的摘要。
* [direct.py](direct.py) 重新解所有同余与包含关系。其适用性前提以断言逐条检查，见[反演原理](INVERSE.md#2把无限整数像写成等差数列)。

## 4　独立坐标重放与旧表兼容

~~~sh
g++ -O3 -std=c++17 triples/replay.cpp -o build/cartesian
python -B triples/spectrum/replay.py build/cartesian.exe
python -B triples/spectrum/corroborate.py --queries
~~~

[replay.py](replay.py) 在每条母数列中选序号尽可能早、能在给定步数内重放的一个表内基点，默认允许 $E\le6000000$。输出明确列出超限、原有和新增的数量。若改动 `--cap` 或表路径，另用 `--out build/physical.txt` 保存。该重放只复算若干实际初态。整条射线的正确性依靠接合、[长窗公式](POWER.md)和参数检验。

[corroborate.py](corroborate.py) 查第一阶段四套附加构造是否都在新结果里。先按同余补集的密度比较周期尾，再比较起点前缀，避免用密度相同代替逐点包含。`--queries` 对每条母数列查小序号和极大序号，另查八个表外输入和旧表第 11 行的已解首项 $(297,381637)$。

## 5　复算密度、最小周期与起点

~~~sh
python -B triples/spectrum/density.py --self-test --rows build/density.txt
python -B triples/spectrum/moduli.py --self-test --compare build/density.txt
python -B triples/spectrum/period.py --self-test
python -B triples/spectrum/separate.py --self-test --write build/witnesses.txt
python -B triples/spectrum/separate.py --verify build/witnesses.txt
~~~

可将本节每条命令都加上 `--table build/check`，直接从上一节得到的副本复算。第一种密度算法默认按素数幂分支，另有 `--method recursive` 可选，逐位递归可能很慢。第二种算法把同模数的约束先合表，再消去素数位。逐个检查 297 行精确分数比只核对最后的小数严格。两种周期算法分别利用密度分母和移位分离。分离表首行为完整性标志、待验周期；其后每行给出一个素因子与一个见证整数。验算所需的原理见[最小周期证明](INVERSE.md#4为什么给出的周期最小)。

以上多种检查共用同一个数学模型。重复的数值证明能发现实现或转录错误，不能消除第一阶段双格分割、主表生成器和筛选定理等共同依赖。
