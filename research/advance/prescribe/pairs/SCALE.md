# 窗口变化时，可达总数的种数与最少黑格数的变化

本页对应英文稿 `scale.tex` 与综合稿的“窗口长度与可达总数”一章。初始格数至多为 \(m\) 时，把全程可以出现的 \(r\) 位缺陷总数收集为集合 \(A_m(r)\)，其大小为 \(a_m(r)\)。同一数值只计一次。给定 \(r,n\) 的单点逆问题见 [两格反演](README.md) 和 [全质量查询](../README.md)。

## 一、查询

以下命令在本目录运行，只依赖 Python 3.10 以上版本的标准库。查询对大整数使用整数运算。

~~~sh
python -B scale.py 312150
python -B scale.py 1322826
python -B scale.py 1000000000000
python -B switches.py 1872569
python -B switches.py 1877088
~~~

第一组给出同一窗口下不同目标的种数（`totals`），及窗长加一的有符号变化。`blocks` 依次计 \(jr<n\le(j+1)r,\ j=0,\ldots,5\)。在公式的适用范围内没有遗漏的目标。`first_missed_from_955` 为不小于 955 的首个两格不可达总数。各项只在已证明的范围返回。两格集合含一格与空棋盘。

| 量 | 最早适用窗长 | 最小准周期或周期 |
|---|---:|---:|
| \(a_1\) | 96247 | 208 |
| \(a_2\) | 217974 | 6240 |
| 一格的六段计数同时成立 | 106258 | 208 |
| 两格的六段计数同时成立 | 250574 | 6240 |
| 首个未达目标减去 \(2r\) | 142320 | 3120 |

这里准周期表示在各个余类上由一次式给出。`scale.txt.gz` 以 \(r=312000+i+6240q\) 为准，首列 \(i=0,\ldots,6239\)。随后是至多一格、至多两格的各六组常数项和 \(q\) 的系数，末列为首个未达目标相对 \(2r\) 的偏移。反向外推只适用于上表逐项指定的范围。个别段的公式失效时，段与段之间的误差仍可抵消，总数公式的起点要单独核对。

第二组固定目标 \(n\ge1872000\)，从 \(r=5\) 逐次加长。`changes_at_one` 与 `changes_at_two` 统计“至多一格”“至多两格”两个判断分别改变几次。`switches_capped_at_three` 在把所有至少三格的结果暂记为 3 后，统计最少格数改变的次数。`widths_above_two` 统计两格不能达到的窗长数，`widths_disagreeing_with_entry` 统计最少格数不等于指定入轨代价 \(\lambda(n)\) 的窗长数。这两项计数没有截断误差。`switches_lower`、`switches_upper` 是真实改变次数的已证界，只有 `uncertain_at` 中给出一个未定窗长时才相差 2。

`switches.txt.gz` 按 \(n=1872000+i+6240q\) 列出 \(i,\lambda\)、上述两次判断的改变数、截断后改变数、两格未达与代价不等的窗长数，最后三列为后三项对 \(q\) 的增量。一格判断的改变数不变，两格判断的增量等于截断后改变数的增量。

## 二、证明的分工

1. [物理分区](../../pair/PAIR.md) 与本目录 [索引重建](README.md) 给出全部静止、单参、双参记录。两格问题的基础分类不可由抽样代替。
2. `scale.cpp` 按 \(r\bmod104\) 生成每条记录的整数等差段，对端点排序。端点间的有效余数按 60 位集精确求并。它检查斜率不同的相邻端点在 \(r\ge312000\) 的顺序与分离，因而得到对无限多个窗口有效的式子。`scale_masks.py` 从增长标记直接求中间区域的余数判据，独立核对各段的首项系数。`scale_check.py` 对所有余类核对准周期、首缺口和相邻变化。要核查首缺口相对 \(2r\) 所在的区间从 82068 起有效，还需要下一步。
3. `scale_direct.cpp` 用另一种方法按实际宽度建立可达目标位集，核查 9849 至 324479 的每一个窗长。若编译时定义 `SINGLE_WIDTH`，则直接遍历每个自由参数直至饱和，双参记录也遍历整个有限矩形。该慢速模式只做重点复核。
4. `scale_columns.cpp` 将上面的等差段反向投到窗长轴。`scale_columns_direct.cpp` 按实际窗长对 6240 个目标同时求并，重做相邻比较，核对基段与下一段。两个程序分别依赖 `scale.cpp` 与 `scale_direct.cpp`。`switch_check.py` 根据分区内部的循环词重算斜率，检查基段及四个无遗漏的例子。普遍递推依赖正文的边界平移论证。
5. 两套计数实现共用物理分类与数学上的分段公式。独立实现能检查投影、截断、去重、跨余类接缝等环节，不能排除共同的建模错误。这部分没有整体形式化。

## 三、从已交付数据复核

先在本目录做不需编译的核对。它们校验表间关系和余数计数，不负责重建物理分类。

~~~sh
python -B scale_masks.py
python -B scale_check.py
python -B switch_check.py
python -B scale_check.py --extract check-data
~~~

原生程序采用 64 位平台，建议用支持 `__builtin_popcountll`、`__builtin_ctzll` 的 GCC 或 Clang。下列命令在 `check-data` 中运行。Windows 可使用 `zig c++`，生成程序加 `.exe`。最后一组显式矩形遍历很慢，可单独重放。

~~~sh
c++ -O3 -std=c++17 -pthread ../scale_direct.cpp -o direct
./direct points.bin rays.bin scale.txt 9849 6
c++ -O3 -std=c++17 -pthread ../scale_columns_direct.cpp -o vertical
./vertical points.bin rays.bin 0 5 base.txt
./vertical points.bin rays.bin 1 5 next.txt
python -B ../switch_check.py --direct base.txt --second next.txt
c++ -O3 -std=c++17 -pthread -DSINGLE_WIDTH ../scale_direct.cpp -o literal
./literal points.bin rays.bin 82067 96246 142319 217973 312150 312151 1322826 1322827
~~~

## 四、从未排序物理记录重建符号表

先完成 [README.md 第四节](README.md) 的两个独立物理导出。在含 `diag.raw` 和 `cart.raw` 的工作目录中运行，源码相对路径按该节约定。两次 `--table` 与 `--base` 都执行比较，未指定 `--write` 时不改动分发档案。

~~~sh
c++ -O3 -std=c++17 ../scale.cpp -o scale
c++ -O3 -std=c++17 ../scale_columns.cpp -o columns
./scale diag.raw scale.txt
./columns cart.raw columns.txt
python -B ../scale_check.py --table scale.txt
python -B ../switch_check.py --base columns.txt
~~~

本次使用的核对记录为 [余数](scale-masks.txt)、[符号表](scale-check.txt)、[逐窗位集](scale-direct.txt)、[逐参数](scale-literal.txt) 和 [逐目标](switch-check.txt)。所有计数均为整数，文中有理数按分子分母计算。
