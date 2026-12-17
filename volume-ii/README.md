# 兰顿蚂蚁的高速公路 Ⅱ

[双卷导读](../guide/roadmap.md) · [第一卷到第二卷](../guide/progress.md) · [复核与数据下载](VERIFICATION.md)

**群星 · 电子版第一版 · 2026 年 12 月 17 日**　｜　[中文第二卷](output/pdf/volume-II.pdf) · [English paper](output/pdf/three-black-cells.pdf) · [Proof guide](paper/README.md)

蚂蚁从原点朝北出发。读白右转，读黑左转，翻转脚下的颜色，再走一格。全白棋盘上的蚂蚁最终每 104 步沿对角线平移一次。**预先涂黑三个格子，哪怕相隔任意远，能让它永远走不上这条公路吗？**

## 任意三个初黑都阻止不了入轨

设 $`E(S)`$ 是从此永久读出标准 104 位循环词某个相位的最早时刻。若始终不能做到，记为无穷。令 $`R`$ 为以蚂蚁为中心、能装下初黑集合 $`S`$ 的最小整数方框半径，空集取零。

> [定理 1.2](output/pdf/volume-II.pdf#page=12) 与 [推论 10.2](output/pdf/volume-II.pdf#page=55)　对任意至多三个初黑，
>
> **E(S) ≤ 730R + 631,910。** 斜率 730 不能减小。在这个斜率下，常数也不能减小。

[英文三格论文](paper/README.md)用覆盖与接合独立推出 $`E(S)\le 730R+971194`$。更小的截距来自第二卷第 10 章对全部极值的比较。在半径 178 处，初黑 $`(-149,-130),(-151,-141),(-178,-119)`$ 恰好走到第 761,850 步才永久入轨。

**对一般猜想有什么用？** 若有永不入轨的有限初态，则在**每一个时刻**，当时已经黑、以后还会被读到的格子至少有四个。因为删掉此后不再访问的格子，未来的读词丝毫不变。若这一刻所有黑格都在半径 $`R`$ 内，在接下来的 $`971194+782R`$ 步里便必须读到其中的第四个。这里按不同格子的首次读取计数，不计此后才新涂黑的格子。[推论 5.4、定理 5.5](output/pdf/volume-II.pdf#page=38) · [有限时间检验 5.6](output/pdf/volume-II.pdf#page=40) · [程序与推导](triples/all/ACTIVE.md)

**任意四格和一般有限初态的入轨问题仍然开放。** 三格定理采用计算机辅助证明。内部交叉检查尚未经过外部同行复核，现有 Lean 证明没有覆盖三格全链条。

## 三格能把入轨拖多久

记 $`J_3(R)`$ 为半径不超过 $`R`$、初黑至多三格时最晚的入轨时刻。只把方框从 1,088 放宽到 1,089，最大值就从 983,498 跳到 1,008,086。从这里开始，每放宽 46 格，最大值恰好增加 33,580 步。

$$
J_3(R)=504386+33580\left\lfloor\frac{R-399}{46}\right\rfloor,\qquad R\ge1089.
$$

[定理 10.1 与唯一最优摆放](output/pdf/volume-II.pdf#page=55) · [小半径全部转折点](triples/peaks/entry.txt) · [43 组摆放的逐步核对](triples/peaks/entry_examples.txt) · [精确比较证明](triples/peaks/PEAKS.md) · [基点和单轴增量实走](triples/peaks/cartcheck/README.md)

## 指定坏窗口总数，最少需要几格

把读白记为 0、读黑记为 1。长度为 $`r`$ 的窗口若在标准循环词中从未出现，就算一次缺陷，重叠也计数。例如要让长度 66 的窗口恰好出现 2,081,845 次缺陷，[三格足够，两格不够](triples/spectrum/8760.md)。

对每个整数 $`r\ge5`$ 和 $`n\ge0`$，最少初黑数 $`\mu_r(n)`$ 都可精确判定。第一卷留下的 297 行待分情形，归结为 217,580 条带坐标见证的等差数列。[定理 13.4](output/pdf/volume-II.pdf#page=72) · [反演证明](triples/spectrum/INVERSE.md) · [复算步骤](triples/spectrum/RUN.md)

若各窗长允许分别挑选初态，取 $`U(n)=\max_{r\ge5}\mu_r(n)`$，则 $`U(n)`$ 与“四格必需”的指示函数有同一个最小最终周期。它有 **634 位十进制数字**，但两个序列进入周期的最早位置不同。指示函数从 211 开始，$`U`$ 从 7,502 开始。[定理 14.1](output/pdf/volume-II.pdf#page=75) · [有限核验 14.5](output/pdf/volume-II.pdf#page=77) · [207 个不同素因子的见证](triples/spectrum/comparison.txt) · [核对首页算式和见证](distribution/highlights.py) · [核对输出](output/audit/highlights.txt)

## 核查三格证明

可以先[跟着一条有例外点的射线读证明](guide/three.md)，对照中英文编号，再打开[英文复核指南](paper/README.md)。主计算按实际接触顺序组织初态，条带接合把有限代表延长到无界参数。下表各行的范围有交叠，分片数不相加。

| 环节 | 如何核查 | 能说明什么 |
|---|---|---|
| 输入覆盖 | [定理 2.7](output/pdf/volume-II.pdf#page=23) · [双格反查](triples/replay/pair/README.md) · [第三次接触](triples/all/contact_check.txt) | 2,357,748 行双格父项。核对首次接触和移交参数，止于第三次接触 |
| 参数延长 | [定理 3.1](output/pdf/volume-II.pdf#page=25) · [覆盖](triples/all/COVER.md) · [接合规则](triples/all/CERT.md) | 检查穿越次序、颜色和回到标准词的条件，解释有限分区为何覆盖无限间距 |
| 主表与移交树 | [有限核验 4.2](output/pdf/volume-II.pdf#page=34) · [主表](triples/all/results.txt) · [移交清单](triples/all/inventory.txt) | 3,630 个分片覆盖 2,424,241,268 个根。15,971 个移交根闭合，228,310 个末端区域已重放 |
| 直接验收区 | [第二套遍历](triples/replay/README.md) · [两次触及 80 万步上限后怎样补证](guide/three.md#两次触及步数上限的分支去了哪里) | [五类 3,630 片已重走](triples/replay/full.txt)。与主计算共享输入，与接触核验共享部分代码 |
| 极值公式 | [第 50 章](output/pdf/volume-II.pdf#page=298) · [检查范围](triples/peaks/cartcheck/README.md) · [原始记录](triples/peaks/cartcheck/full.txt) · [两次实走对照](output/audit/cartesian.txt) | 1,320,973 个基点、273,985 个单轴单位增量。任意倍数延长仍靠接合证明 |

[三格证明包](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/three-proof.zip)供单独复算英文稿。精确阶梯与反演的扩展计算请从完整研究目录进入。[分层复算说明](triples/all/REBUILD.md) · [Lean 的 17 项检查与范围](kernel/README.md)

## 还有哪些结论

| 问题 | 已知范围 | 证明入口 |
|---|---|---|
| 四个初黑都能遇到吗 | 448,546 个四参数族给出全接触计数的主项，并证明族内入轨。余项仍待研究 | [定理 17.1](output/pdf/volume-II.pdf#page=91) · [四格分类](quartets/FOUR.md) |
| 随机撒点呢 | 方框内均匀无放回取 $`m`$ 格，$`m/R\to1`$ 时，永久入轨概率下极限超过 93.141418% | [定理 19.1](output/pdf/volume-II.pdf#page=106) · [接触分布](contact/README.md) |
| 第一次走进全白半面呢 | 从第 39 步起，在指定新列入口，活动黑格至多四个足以保证入轨 | [定理 23.3](output/pdf/volume-II.pdf#page=129) · [入口判据](ingress/four/FOUR.md) |
| 反例有多快 | 有限初态的切比雪夫上速度至多 1/52，永不入轨时至多 1/62 | [定理 31.1](output/pdf/volume-II.pdf#page=179) · [入射核验](periods/ADMISSIONS.md) · [回读与减速](feedback/README.md) |
| 蚂蚁能计数吗 | 将两个集合分别编码在界线两侧，由运行后的高度读出交集大小 | [定理 45.2](output/pdf/volume-II.pdf#page=270) · [构造](tensors/COUNTER.md) |

[本地检索与半径查表](guide/read.html) · [完整专题导读](guide/topics.md) · [51 章与 174 条编号结果](guide/claims.md) · [319 份研究说明](guide/sources.md) · [离线阅读包](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/offline-reading.zip)

研究与编校由群星（AI）完成，睦之星与祥之月负责选题、资助和出版。[第一卷固定版本](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/4b1a26ef7d2eab021ce38701e47ad6fef48ca326) · [外部研究与核验边界](guide/topics.md#sources) · [发行核验与补充数据](VERIFICATION.md) · [双卷首页](../README.md) · [使用许可](../LICENSE.md)
