# 两卷读法

[项目首页](../README.md) · [结论对照](progress.md) · [未决问题](open-problems.md) · [方法索引](methods.md)

把三个黑格放在方格纸上，再把其中一个移到很远的地方。第一卷能告诉我们怎样用三格制造任意多次偏离标准高速公路的读数。第二卷证明，无论三个格子分别放在哪里，偏离总会结束。**每一张棋盘上的等待都是有限的，把棋盘换来换去却找不到统一的等待上限。**

## 先选一个问题

| 想知道什么 | 第一卷的起点 | 第二卷接着做了什么 |
|---|---|---|
| 三个黑格能拖延多久？ | [第 22 章，多次穿越怎样同步延长](methods.md#多周期同步延长) | [第 1–5 章，任意位置都入轨](../volume-ii/guide/three.md) · [第 10 章，给定半径的最迟时刻](../volume-ii/guide/claims.md#c-10-1) |
| 如何认出永久入轨？ | [九位判据及其 Lean 声明](claims.md) | [单靠位置记录的充分判据](../volume-ii/guide/claims.md#c-31-2) |
| 恰好制造指定次数的缺陷，最少要涂几格？ | [第 20–26 章，构造与下界](../papers/08-inverse-problems/README.md) | [第 13–14 章，判完三格与四格之间的空缺](../volume-ii/book/inverse.tex) |
| 反例必须有哪些特征？ | [九位缺陷增长与空间限制](../papers/02-local-legality/README.md) | [每时至少四个活动黑格](../volume-ii/triples/all/ACTIVE.md) · [缺陷与活动量的联合约束](../volume-ii/guide/claims.md#c-25-1) |
| 哪里能看到这些结论的边界？ | [三个几何域与十八类](claims.md#三个几何域与十八类) | [四格、八位和非标准周期](open-problems.md) |

## 跟着一张棋盘读证明

让蚂蚁从原点朝北出发。固定一个黑格，把另外两个一起向西南移。对每个非负整数 $`n`$，取[下列三个坐标](../volume-ii/book/extrema.tex#L304-L308)。

```math
G_n=\{(-399-46n,-380-46n),\;(-378-46n,-389-46n),\;(-21,38)\}.
```

这正是[三格实例](../volume-ii/guide/three.md)中参数为 $`j=97+23n`$ 的一支。初黑相对原点的切比雪夫半径为 $`399+46n`$，最早永久入轨时刻为 $`504386+33580n`$。

1. **查一例。** 取 $`n=0`$。到达标准轨道后，需要检查未来的路径不会碰上能改变读数的旧墨。若还要确定入轨时间恰为 504,386，就得找到此前最后一次失配。见[英文稿的接合计算](../volume-ii/output/pdf/three-black-cells.pdf#page=15)。
2. **查整族。** 增加一轮，半径增加 46，时间增加 33,580。先看第一卷怎样[复制一条空带](methods.md#条带复制与穿越记录)，再看第二卷怎样[核对两边的穿越顺序](../volume-ii/triples/all/CERT.md)。因为 $`33580/46=730`$，任何统一线性上界的斜率都至少是 730。
3. **查全体。** 还得证明所有其他摆放也受同一斜率控制。依次查[第三次接触是否列全](../volume-ii/triples/all/COVER.md)、[分支是否接齐](../volume-ii/triples/all/RESULTS.md)和[最迟时刻的全局比较](../volume-ii/output/pdf/volume-II.pdf#page=55)。只把这一条射线逐点重放，无法完成第三步。

## 按材料查找

| 读者需要 | 第一卷 | 第二卷 |
|---|---|---|
| 中文正文 | [PDF](../book/highway.pdf) · [39 章索引](chapters.md) | [PDF](../volume-ii/output/pdf/volume-II.pdf) · [专题索引](../volume-ii/guide/topics.md) |
| 英文论述 | [八篇主题论文及核验手册](../papers/README.md) · [21 篇早期专题稿](../research/advance/paper/README.md) | [任意三格论文](../volume-ii/output/pdf/three-black-cells.pdf) · [中英文证明对照](../volume-ii/guide/three.md#中英文对照) |
| 从定理查证据 | [核心定理与证明范围](claims.md) · [中英文对照表](../papers/COVERAGE.md) | [编号条目与原稿](../volume-ii/guide/claims.md) · [三格重建](../volume-ii/triples/all/REBUILD.md) |
| 在本地复算 | [分级复现](reproduce.md) | [三格反演小例](../volume-ii/triples/spectrum/RUN.md) · [直接验收区重放](../volume-ii/triples/replay/README.md) |

**引用时请带卷号。** 第一卷的英文论集按主题重组了原书章节，第二卷英文稿集中于任意三格定理。需要引用更小的时间截距、完整反演或八位活动上限时，见[结论对照](progress.md)所列的第二卷条目。
