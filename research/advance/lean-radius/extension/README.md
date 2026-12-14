# 把五个预算门槛推广到三个几何类的并集

[MainExtension.lean](MainExtension.lean) 中的初态为任意全局棋盘，蚂蚁位于原点且朝北，另须满足 [Domain](../../lean-exclusion/ExBoxes.lean) 的三个条件之一。

* 所有黑格可装入某个 \(4\times4\) 方框。
* 所有黑格可装入某个正整数边长、面积不超过 12 的矩形。
* 黑格四连通，且不超过七格。

这里包括空集。允许任意整数平移。横纵方向在给定的北向坐标系中区分。令 \(f=N_5\)。预算为 \(b\) 时，可以要求恰好 \(f=b\)，也可以要求 \(f\le b\)。

## 结论

每个允许初态都存在首次永久入轨时间和所有窗口的有限缺陷数。下表的两种预算一旦达到对应门槛，\(N_r\) 的精确最大值就是第二列。每个门槛减一处都存在严格超过该直线的实际初态，故门槛最小。

| 窗长 \(r\) | 最大值 | 恰好 \(f=b\) | 至多 \(f\le b\) |
| --- | ---: | ---: | ---: |
| 6 | \(7b-586\) | 285 | 285 |
| 7 | \(16b-1671\) | 280 | 282 |
| 8 | \(24b-2208\) | 299 | 300 |
| 9 | \(36b-3841\) | 280 | 284 |
| 10 | \(47b-5463\) | 280 | 281 |

超过或达到相应门槛时，唯一最优初态是形状 `0x453A`，锚点为 \((425-2b,454-2b)\)。唯一性针对整个棋盘状态。格子的不同列举顺序表示同一棋盘。

**较小预算的区别。** 取十二个连续黑格 \((x,-2)\)，\(x=3,\ldots,14\)。首次永久入轨时间恰为 1647，\(N_5=8\)。该棋盘同时严格超过五列原方框极值，两种预算口径均成立。

| \(f=8\) 或 \(f\le8\) | \(N_6\) | \(N_7\) | \(N_8\) | \(N_9\) | \(N_{10}\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| \(4\times4\) 精确最大值 | 77 | 171 | 298 | 416 | 519 |
| 上述十二格棋盘 | 85 | 173 | 387 | 517 | 606 |

最后一行仅给出并集中的一个可行值。完整低预算菜单的 Lean 证明只覆盖方框。联合预算与半径的余项、增长率和等号分类在 [上一级](../README.md) 也只对方框表述。

## 归约

设一列的仿射式为 \(A\)，两个门槛为 \(e,w\)。所需排除只有一条分段比较

\[
 N_r < A\bigl(\text{若 } f<e \text{ 则取 } w \text{，否则取 } f\bigr).
\]

预算足够大时，恰好预算直接用 \(f=b\)。至多预算用 \(f\le b\) 和 \(w\le b\)。仿射式严格递增，故新增位置都不能取等。

1. [ExtraKernel.lean](ExtraKernel.lean) 在整个规范目录内筛掉坐标已落在 \(4\times4\) 范围的形状。余下 9910 个，另有独立的长度检查。两次分段的合并分别对真实列表给出全称布尔证明。近端 39 段每段至多 256 形，远端 10 段每段至多 1024 形。
2. [ExtraReplay.lean](ExtraReplay.lean) 复用 [PlusKernel.lean](../PlusKernel.lean) 的六个费用计数器。普通射线首端若不能立刻复制，就逐个向后检查。复制所需的两个过线表包含观测寄存器。短窗口收费在复制带内恒为零。对每个 \(k\ge0\)，复制后仍有永久尾部且 \(N_5,\ldots,N_{10}\) 不变。这个筛查对补集没有预先跳过的特殊射线。
3. [ExtraCoverage.lean](ExtraCoverage.lean) 先用全域几何覆盖，再将方框测试成功的形状重新规范化。空集与完全未触碰的棋盘沿用全白读数。其余按首次触碰的近端、远端分类套用上一步。
4. [ExtraBudget.lean](ExtraBudget.lean) 把严格排除与既有方框精确极值结合。[ExtraRow.lean](ExtraRow.lean) 从头复算十二格反例，前一位与候选相位的前驱不同，然后核实相位零的永久尾部。对应的原生测试见 [ExtraData.lean](ExtraData.lean)。

## 独立复核

保留仓库目录结构和上级目录，使用 Python 3.10 以上及 Lean 4.30.0。命令在本目录执行。小样本核对十二格行、方框查询值及补集大小。所有命令均无需预编译缓存。

~~~sh
python ../spotcheck.py
python extra_check.py --mode sample
python extra_check.py --mode proofs --replay
python extra_check.py --part RadiusExtraFrontPart09216
python extra_check.py --mode all --jobs 4 --replay --log union.log --timings union.tsv
python ../verify.py --mode union --record union.tsv --log union.log
~~~

完整模式会重新执行四个方框批组和两个补集批组，导出 [MainExtension.lean](MainExtension.lean) 的无计算前提定理。大批组依赖 Lean 原生执行，计算信任范围与时间见 [上级记录](../README.md)。[UNION.tsv](UNION.tsv) 与 [UNION-AXIOMS.tsv](UNION-AXIOMS.tsv) 保存实际复核摘要。
