# 从第一卷到第二卷，哪些结论变了

[项目首页](../README.md) · [两卷读法](roadmap.md) · [未决问题](open-problems.md) · [第一卷定理](claims.md) · [第二卷定理](../volume-ii/guide/claims.md)

第一卷正文、英文论文及随卷程序保留成稿时的结论。下表按数学问题说明两卷之间的关系。需要引用最强结论时，请一并核对右栏的假设。

| 问题 | 第一卷 | 第二卷 |
|---|---|---|
| 任意平移与任意摆放 | [三个几何域](claims.md#三个几何域与十八类)内，整幅图形可平移任意远 | [任意三格](../volume-ii/guide/claims.md#c-1-2)允许各格独立选址。两类定理各有独自覆盖的初态 |
| 恰好产生指定次数的缺陷 | [第 24 章](../book/highway.pdf#page=350)对部分输入只知最少三格、至多四格 | [定理 13.4](../volume-ii/guide/claims.md#c-13-4)对全部窗长 $`r\ge5`$、目标 $`n\ge0`$ 给出最少格数的算法 |
| 最终八位合法时，活动黑格保持在多少格以内就能保证入轨？ | [28 格](../research/advance/compact-eight/FRONTIER.md) | [30 格](../volume-ii/record/RECORD.md)，仍要求充分晚的每个时刻都满足上限 |
| 八位合法时，能否把反例的存在性归约到平移周期？ | [预算至多 61](../research/advance/compact-eight/ACTIVE.md) | [预算至多 67](../volume-ii/connections/sixtyseven.md) 可归约。预算至多 90 时另有[存在性判定算法](../volume-ii/connections/axis_limit.md) |
| 永不入轨会累积多少九位缺陷？ | [每个固定有限初态至少为平方根量级](../papers/02-local-legality/README.md) | [定理 25.1](../volume-ii/guide/claims.md#c-25-1)把缺陷与活动量联合估计。在活动量最终至多 30 的附加条件下，缺陷至少线性增长 |

## 两种半径，两种极值

第一卷[第 5 章](claims.md#方框内的两种约束)限制的是图形锚点的坐标。锚点由横纵坐标的最小值组成，本身可能是白格。第二卷第 10 章把每个初黑都限制在原点的切比雪夫半径 $`R`$ 内，记至多三格的最迟入轨时间为 $`J_3(R)`$。即使对同一张棋盘，这两种半径也可能不同。

- [第二卷定理 1.2](../volume-ii/triples/all/RESULTS.md)和[三格英文论文](../volume-ii/output/pdf/three-black-cells.pdf#page=1)给出 $`E\le730R+971194`$，足以证明全平面入轨。
- [第二卷推论 10.2](../volume-ii/guide/claims.md#c-10-2)把截距降到最小值 631,910，斜率仍为 730。半径 178 时有[达到等号的摆放](../volume-ii/book/extrema.tex#L424-L436)。
- [第二卷定理 10.1](../volume-ii/output/pdf/volume-II.pdf#page=55)还给出了每个整数半径下的精确值。小半径查表，$`R\ge1089`$ 时有

```math
J_3(R)=504386+33580\left\lfloor\frac{R-399}{46}\right\rfloor .
```

第一卷关于十八种图形的分类依然适用。固定这十八种图形中的任一种和窗长 $`r\ge5`$，改变平移量就能让缺陷总数任意大。三格无界构造中，格子之间的距离本身可以随参数改变，因此与紧凑域内的最小格数并无冲突。

## 三格还是四格

设 $`\mu_r(n)`$ 是在最终入轨的初态中，让长度 $`r`$ 的坏窗恰好出现 $`n`$ 次所需的最少初黑数。第一卷[旧表](../research/advance/prescribe/triple/gaps.txt)把余下的问题集中在 297 条等差数列上。两例说明第二卷补充了哪两种证据。

| 窗长 | 目标 | 最少格数 | 决定答案的证据 |
|---:|---:|---:|---|
| 463 | 381,969 | 3 | 第一卷已排除两格。第二卷给出[三个坐标](../volume-ii/book/inverse.tex#L14-L19)，重放后恰好达到目标 |
| 1,203 | 716,254 | 4 | 已有四格构造，还要用[全平面覆盖与余数计算](../volume-ii/triples/spectrum/INVERSE.md)排除每个三格摆放 |

所以，运行第一卷程序时，第一例仍会得到 `minimum_proved: false`。要查询两卷合起来的答案，见[第二卷反演程序及核验](../volume-ii/triples/spectrum/RUN.md)。

**是否从某个目标起，三格对每个窗长都够用？** 取 $`U(n)=\max_{r\ge5}\mu_r(n)`$，允许每个窗长各选棋盘。第二卷证明有无穷多个目标满足 $`U(n)=4`$，因此这样的门槛不存在。指示序列 $`\mathbf1\{U(n)=4\}`$ 从 211 起进入周期，$`U(n)`$ 本身从 7,502 起进入周期。两者最小最终周期相同，有 634 个十进制数位。见[两个起点](../volume-ii/guide/claims.md#c-14-1)、[四格目标的自然密度](../volume-ii/guide/claims.md#c-14-3)和[最小周期核验](../volume-ii/guide/claims.md#c-14-5)。

## 两个速度上界为何可以同时使用

记 $`L(T)`$ 为前 $`T`$ 步到过的最大曼哈顿距离，$`R(T)`$ 为最大切比雪夫距离。两卷均从固定有限初态出发。

| 轨迹条件 | 距离和上界 |
|---|---|
| 永不入轨，且八位缺陷 $`N_8(T)=o(T)`$ | [第一卷的稀疏缺陷估计](../research/advance/compact-eight/SPEED.md)给出 $`\limsup L(T)/T\le1/52`$ |
| 永不入轨，对八位缺陷无要求 | [第二卷定理 31.1](../volume-ii/guide/claims.md#c-31-1)给出 $`\limsup L(T)/T\le1/31`$ 和 $`\limsup R(T)/T\le1/62`$ |

第一行对附加条件成立的轨迹仍给出更紧的曼哈顿距离上界。第二行来自入轨前的有限时间不等式，可以用来[从一次位置记录确认入轨](methods.md#在新列前数往返)。
