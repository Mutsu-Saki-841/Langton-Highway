# 什么时候能从窗口缺陷数读出最早入轨时刻

下面的 $N_r$ 是整条无限读数的窗口总数。它是按起点计数的整数，重叠窗口分别计算。仅仅在一次有限模拟中看见两个计数器相等，不能套用本页判据。 $E$ 指此后永久遵循 104 位标准词某个相位的最早时刻。

## 两个相等的总数

**定理。** 初始黑格有限。任取整数 $0\le p<q$ 且 $q\ge13$。如果 $N_p=N_q=c$ 是有限整数，那么从第 $c$ 步起永久标准，并且 $E=c$。这里没有预设轨道最终入轨。若已经知道最早时刻 $E$，则
```math
 N_p=N_q\quad\Longleftrightarrow\quad N_p=E .
```
对任意这样的 $p$，要求上述判据在所有有限初态上成立的最小较长窗口就是 $\max(13,p+1)$。

每个坏 $p$ 窗口都是坏 $q$ 窗口。两个总数有限且相等，说明两组坏起点完全相同。任一好 $p$ 起点 $i$ 必然也有好 $q$ 窗口，因此 $i+1$ 的 $p$ 窗口也好。逐步重复，从 $i$ 起所有十三位窗口都好。由[十三位强制定理](../lean13/README.md)，从 $i$ 起已经永久标准。所以坏起点恰是 $0,\ldots,c-1$。若 $q<13$，该参考中的 14 格反例读作 $1W^\infty$，有 $N_p=N_q=0$ 而 $E=1$。

从第十二位起，只要还没达到 $E$ 总数就必须严格增加。对已有最早时刻的有限初态，任取 $r\ge12$ 和 $k\ge0$，
```math
 \min(E,N_r+k)\le N_{r+k}\le E.
```
因此 $q\ge r+(E-N_r)$ 时已有 $N_q=E$。特别地 $N_{E+12}=E$，常数 12 不能再降，同一反例达到界。若能逐次查询完整总数，可以从长度 12 开始，遇到第一次相邻总数相等就得到 $E$。这个过程的终止保证针对已入轨的情形。

[MainPlateau.lean](MainPlateau.lean) 的命名空间为 `Langton.Exclusion.Observation`。`Counted s r c` 表示对足够大的起点数 $n$，前 $n$ 个起点中的坏窗口数恒为 $c$。`plateau`、`equal_iff`、`growth`、`saturates`、`exact_boundary`、`exact_offset` 分别给出上述判据、增长和最短性。

## 固定的有限清单会遗漏什么

即使初态能放在 $4\times4$ 中、 $N_5=8011$ 且 $N_{10}=157967$，预先选取的任意有限窗口清单都可能对应无穷多个入轨时刻。以下是一个比单次碰撞更强的结论。

令 $s_k$ 为掩码 `0x8FB5` 放在 $(-143,-120)+k(-2,-2)$ 的初态。由[费用补充](COST.md)， $E_k=303350+312k$，两项短计数恰好是上面的两个数。令 $h(x,y)=-x-y$。

**对角定理。** 存在一个固定的整数列 $(a_r)_{r\ge0}$，满足
```math
 \begin{gathered}
 a_5=8011,\qquad a_{10}=157967,\qquad
 0\le a_r\le400020\max(1,r-20),\\
 a_{r+1}>a_r\quad(r\ge12).
 \end{gathered}
```
任取 $H,M\ge0$，总存在 $k>M$，使 $E_k>H$，并同时有

* 初始棋盘在 $h<H$ 的整个半平面上全白。
* 前 $H$ 位读数与全白初态相同。
* 所有 $0\le r\le H$ 均满足 $N_r(s_k)=a_r$。

没有任何初始着色能使全部 $N_r=a_r$，这里甚至允许无限多黑格。

证明使用两层选择。第一层由 81 项的有序穿越表和每次复制的零项二十一位费用，得到每个固定长度的统一上界。该计算只需检验这一条射线。第二层依次固定第零、第一、第二等坐标。每一步当前坐标只能取有限多个值，其中至少一个在上一步保留的无穷下标中出现无穷多次。整个过程给出 $a_r$。任一有限前缀都能在任意大的下标上实现，不要求无穷多个保留集合有公共下标。

对 $r\ge12$，选到足够大的 $k$ 使 $E_k>a_r$ 且第 $r,r+1$ 两个总数都已选定。上节判据给出 $a_{r+1}>a_r$。若有某个初态实现了全部总数，由 $N_{14}<\infty$，足够晚的每个十四位窗口都好。[十四位强制定理](../lean/Forcing.lean) 对任意初始着色都成立，故它将永久入轨，此后所有长度的总数都不超过某个共同的有限时刻，与严格增长矛盾。

[ObsSelection.lean](ObsSelection.lean) 证明一般逐坐标选择引理 `Series.common`。[MainObservation.lean](MainObservation.lean) 中 `finite_illusion` 是最终结论。`eventually14` 和 `no_board` 在纯内核文件中证明任意初态上的排除。这个证明不给出各坐标达到常值的最小复制次数。按极大匹配求取常值和稳定时刻是正文的另一条计算路线。

## 独立复核

在本目录运行，使用 Python 3.10 以上和 Lean 4.30.0。保留相邻 `lean`、`lean13` 和仓库根目录 `formal` 的源码。可指定 `--lean`。无需既有编译目录、预编译对象或外部数据文件。

~~~sh
python -B observer_check.py --mode kernel --replay --log obs-kernel.txt
python -B observer_check.py --mode sample --replay --log obs.txt
python -B observer_verify.py --log obs.txt --kernel-log obs-kernel.txt
~~~

| 构建 | 模块数 | 依赖审计 | 含回放用时 | 其中回放 |
|---|---:|---|---:|---:|
| 纯内核 | 58 | 24 项均无计算公理 | 360.97 秒 | 229.16 秒 |
| 加入射线 | 95 | 31 项合计两个原生计算声明 | 592.36 秒 | 262.20 秒 |

实际依赖见 [OBS-AXIOMS.tsv](OBS-AXIOMS.tsv)。两组源码的散列与进程用时分别存于 [OBS-KERNEL.tsv](OBS-KERNEL.tsv) 和 [OBS-RECORD.tsv](OBS-RECORD.tsv)。`observer_verify.py` 可不带参数核对源码收据。纯内核模式沿用[费用核验](COST.md)的依赖裁剪。射线模式包含原版完整依赖，最终对角定理只使用 `Cost.critical_ok` 与 `Cost.jump_ok` 两个原生计算声明。两者分别核验根处收费与最早时刻的过线同步，均用 `native_decide`，需要信任编译器和原生执行时。新进程的 `leanchecker --fresh -v ExAudit` 回放证明项。从源码重新构建会重做原生计算。
