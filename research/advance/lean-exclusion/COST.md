# 精确五位缺陷下的四个极值

这份补充材料与[十八条例外射线](PROOF.md)使用相同的无限整数棋盘。初始蚂蚁在原点朝北，白格右转，黑格左转。每步读取当前格、翻色并移动一格。初始黑格集合为 $S$。用 $E$ 表示此后完全按标准词某个相位读数的**最早**时刻。用 $N_r$ 表示从第零步起，按起点计数的非标准 $r$ 位窗口总数，包括重叠窗口。取
```math
 f=N_5,\qquad g=N_{10},\qquad
 R_\infty=\max_{p\in S}\max(|p_x|,|p_y|),\quad
 R_1=\max_{p\in S}(|p_x|+|p_y|).
```
讨论四极值时 $f$ 足够大，初态一定非空。Lean 直接对各个黑格作断言，可以避开空集取最大值的约定。

## 范围和结论

支撑 $S$ 可在平面上任意平移，满足下面任一条件即可。

* 能放入 $4\times4$ 方框。
* 能放入面积不超过 12 的正整数边长矩形。
* 四邻连通，至多七格。

掩码编码中第 $i$ 位代表 $(i\bmod w,\lfloor i/w\rfloor)$，最低位为第零位，再加表内位置。未标明时行宽 $w=4$。初态按实际黑格集合识别，紧框之外的空白边不影响结果。

**固定准确的 $f\ge8012$。** 四个最大值分别为
```math
 \boxed{\max E=220f-37653,\quad \max g=47f-5463,\quad
 \max R_\infty=2f-425,\quad \max R_1=4f-880.}
```
每一个最大值的唯一初态都是掩码 `0x453A` 放在
```math
 b=(425-2f,\ 454-2f).
```
它属于方框类。实际黑格 $b+(0,1)$ 同时达到两个距离上界。[MainCost.lean](MainCost.lean) 的 `joint_extrema` 使用 [ExCostShape.lean](ExCostShape.lean) 的 `Envelope`。后者规定其它初态的四个不等式均严格。

**8012 不能换成 8011。** 在 $4\times4$ 内，把 `0x8FB5` 放在 $(-127,-104)+n(-2,-2)$，任意 $n\ge0$ 有
```math
 (f,g,E)=(8011,\ 157967,\ 300854+312n).
```
锚点是实际黑格。因而固定 $f=8011$ 时，首入时刻和两个距离均无上界。若把限制改成 $f\le B$，每个 $B\ge8011$ 都保留这个无界族。[MainCostWitness.lean](MainCostWitness.lean) 中 `critical_line` 给出整条射线的精确值，`four_needs_8012` 用更少的计算依赖单独证明无界性。

**只优化 $g$。** 在方框类上，给定准确的 $f\ge280$，唯一最大值为 $47f-5463$。给定预算 $f\le B$ 且 $B\ge281$，唯一最大值为 $47B-5463$。两种情形都由上面的 `0x453A` 实现，预算版取 $f=B$。该初态的 $E=220f-37653$ 对每个 $f\ge280$ 都成立。两个门槛分别由 `0xBD9F` 位于 $(-11,6)$ 的例子证实最小，其 $(E,f,g)=(16148,279,7701)$，而 $47\cdot280-5463=7697$。

整个并集上，`domain_max_at_most` 给出同样的唯一最大值，充分条件为 $B\ge3814$，代入 $B=f$ 也得到准确预算版。独立的[扩大形状域附录](../lean-radius/extension/README.md) 将整个并集上这两种门槛也分别证明为 280 和 281。更精细的窗口和预算规律可参看 [budget](../budget/README.md)，本次 Lean 证书没有覆盖该处的多窗口逆问题。

## 例外半射线之外

取[基础核验](PROOF.md)中列明的半射线，使用各自 $272\le -x-y<276$ 的归一根。位于这些半射线之外时，
```math
 f\le8630,\qquad g\le173750.
```
两个数都已在方框类上取到。此处“之外”由**具体位置**定义，即使同一图形的另一种平移落在表内也没有影响。

并集上在半射线之外且 $f\ge8012$ 的初态恰为下表六个。前五个属于方框类，最后一行采用 12 列编码，实际紧框为 $11\times1$。相位从词 $W$ 的第零位计。

| 掩码行宽 | 掩码 | 位置 | E | 入轨时相位 | N₅ | N₁₀ |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | `0x0CA3` | (20,-5) | 300655 | 24 | 8630 | 169247 |
| 4 | `0x6F7C` | (-80,-63) | 304348 | 103 | 8315 | 165583 |
| 4 | `0x8AFF` | (-33,-5) | 287142 | 24 | 8147 | 160028 |
| 4 | `0xB2F3` | (-92,-75) | 320197 | 99 | 8605 | 173750 |
| 4 | `0xC473` | (-75,-55) | 296191 | 103 | 8110 | 161359 |
| 12 | `0x06D9` | (-89,-52) | 292744 | 98 | 8255 | 161856 |

`timed_isolates` 同时给出必要性和充分性。`square_five_only` 取出其中的五个方框位置。`six_distinct` 按实际黑格集合区分六行。`timed_examples` 只需运行六个小例子的计数与首入检查。

## 精确反演与计数

令 $\mathcal F(f)$ 是指定范围中 $N_5=f$ 的全部**绝对初态**。设
```math
 \mathcal D=\{0,12,16,23,26,33,36,37,38,54\},\qquad
 \mathcal H_\square=\{8110,8147,8315,8605,8630\},
 \qquad\mathcal H_\cup=\mathcal H_\square\cup\{8255\}.
```
当 $f\ge8012$ 时，
```math
 |\mathcal F(f)|=17+\mathbf1_{\{f\bmod 63\in\mathcal D\}}+
                         \mathbf1_{\{f\in\mathcal H\}}.
```
方框类取 $\mathcal H=\mathcal H_\square$，整个并集取 $\mathcal H=\mathcal H_\cup$。两个范围中，19 个初态都只在 $f=8605$ 出现。从 $n\ge8012$ 起，计数对每个 $f\ge n$ 都满足 $|\mathcal F(f+d)|=|\mathcal F(f)|$，其中 $d>0$，当且仅当 $n\ge8631$ 且 $63\mid d$。因此最小最终周期是 63，最早的周期起点为 8631。

[MainCostFibres.lean](MainCostFibres.lean) 中 `exact_fibre` 给出一个没有重复的精确枚举，`decode_pair` 同时给出每项的 $E$ 和 $g$，`pair_unique` 和 `inverse_unique` 证明给定 $f\ge8012$ 后，**只再知道 $E$ 或只再知道 $g$ 就唯一确定实际初态**。对于 $g$，8011 的无穷族说明此门槛最小。这里没有判断仅增加 $E$ 这一项时的最小门槛。`infinite_8011` 直接证明 $(8011,157967)$ 的反演无法被任何有限列表穷尽。

算术部分见 [ExCostFibreCode.lean](ExCostFibreCode.lean) 和 [ExCostFibres.lean](ExCostFibres.lean)。十七条短分支的 $E-220f$ 各异， $g-47f$ 也各异。长分支按固定十个余类以 63 为步长增加 $f$，在同一价格只可能出现一次。两项都严格分层，短分支满足 $E>110f$ 和 $g>22f$，长分支满足
```math
 100f-220000\le E\le110f,\qquad 21f-2475\le g\le22f,
```
而相同价格上的单点满足 $E\le320197<100f-220000$ 和 $g<21f-2475$。`Fibre.period` 和 `Fibre.range` 分别给出上述周期与计数范围。`Fibre.Scope true` 取方框类，`Fibre.Scope false` 取整个并集。

## 证明导读

1. [ExCostKernel.lean](ExCostKernel.lean) 对同一次真实访问流维护两个计数器。从读到第十位起，每步完成一个十位窗口，前五位同时完成相同起点的五位判定。所有物理可行的五位读数中，唯一非标准词是 $01010$。[ExCostRate.lean](ExCostRate.lean) 用原稿的五位引理及循环因子定义证明查表正确，且在终止检测时尚未收费的九个起点全都合法。
2. [ExCostFast.lean](ExCostFast.lean) 证明近端有限模拟的两个无符号 32 位计数器都不溢出。一次模拟最多执行 371100 步，截止、越界或尾证书失败都会让该次检查失败，不能靠燃料耗尽接受一个初态。多个初态可复用带标签的字节棋盘。穷举对每一个成功返回的 $(f,g)$ 作比较，包含方框内的严格界和取等条件。
3. [ExCostTrace.lean](ExCostTrace.lean) 和 [ExCostCases.lean](ExCostCases.lean) 处理其余无限多平移。过线表带有二十位历史。对于通过同步的普通条带，复制每一份都为两种费用贡献零。这里允许把头九步也按填充的历史收费，真实值分别介于原始计数减九和原始计数之间。`permittedPair` 在这个较宽区间仍保证所需不等式。若较早位置不能直接复制，先用有限模拟检验，再沿同一射线向后尝试。归约仍由全白路径首次触碰和整数分层得到，未依赖原稿的坐标 CSV。
4. [ExCostShape.lean](ExCostShape.lean) 代入十八条正例的已证公式。十相位的深分支用十个余数及增量比较，其余分支为仿射计算。普通位置若 $f\ge8012$，由直接核验的时间上限、坐标范围和 $g\le173750$ 已足以推出四个严格界。对 $g$ 单独求界时， $47\cdot3814-5463=173795>173750$。[ExCostTen.lean](ExCostTen.lean) 进一步使用方框专门检查得到 280 与 281 两个门槛。
5. [ExCostClock.lean](ExCostClock.lean) 核对声称的最早时间 $e$。先在第 $e-1$ 步查出与候选相位前驱不同的一位，再逐位复算到相位零的入口，在此核验完整的无穷尾。若更早入轨，周期 104 会强迫第 $e-1$ 位与第 $e+103$ 位相等，矛盾。
6. [ExCostTiming.lean](ExCostTiming.lean) 在 8011 族上直接检验 $n=0,\ldots,7$。从 $n=8$ 的位置 $(-143,-120)$ 开始，用第 22 与 26 层之间的重复条带，每份恰有 312 步。两张各 81 项的过线表平移后相同，条带内每个 21 位收费窗口都合法。首入时在高侧，前一位是 1，标准相位零的前一位是 0。复制同步保留首入时间的这项判别。另一份较短的 [ExCostCritical.lean](ExCostCritical.lean) 利用远处初态与全白棋盘的长前缀相同，直接给出 $E>4k$ 与无界性，其中 $k=n-8$。

## 复算

在本目录使用 Python 3.10 以上版本和 Lean 4.30.0。保留仓库目录结构，详见[环境说明](README.md)。这组命令与 `check.py` 的基础排除独立。重新执行本组不需要先跑基础大批次。

~~~sh
python cost_spotcheck.py
python cost_verify.py
python cost_check.py --mode sample
python cost_check.py --mode kernel --replay
python cost_check.py --mode proofs --replay
python cost_check.py --part ExCostRaysPart67584
python cost_check.py --mode all --jobs 4 --replay --log cost.txt --timings cost.tsv
python cost_verify.py --record cost.tsv --log cost.txt
~~~

* `cost_spotcheck.py` 读取本文表格和 [PROOF.md](PROOF.md) 的 104 位词。从集合棋盘逐步执行，核对六个孤点、十个极大位置样本、十个 8011 位置样本、279 的反例，以及两条过线表。程序还逐一恢复十个长分支余类，并比较 $8012$ 至 $8693$ 的全部公式候选。无穷延拓使用新旧棋盘在将来查询集合上的对称差，独立于 Lean 的 22 条终端射线表示。
* `cost_verify.py` 比对六行表格及源代码闭包的散列值。加 `--log` 后还会比对依赖表。它不执行原生枚举。
* `sample` 只做十项小型计算。`kernel` 核对计数器与全域归约的条件定理。它裁掉未使用的原版声明，并让原版 `MotifFive` 只导入该引理实际需要的 `MotifCore`。35 个审计声明没有原生计算依赖。`proofs` 加入正例及所有小型见证，可独立复算 `critical_line` 等定理。
* `all` 在 67766 个规范形状上重新检查 255403993 个有限位置及 2192508 条候选射线，包含其中另有证明的十八条。265 个近端分段及 67 个射线分段由 Lean 内的列表切片产生，两个合并证明检查没有遗漏列表元素。它与基础排除共用几何归约及物理模型，但两次原生程序运行独立。完整枚举依赖 `native_decide`，须信任编译器及运行时。`leanchecker --fresh` 复核证明项，原生计算仍需从源码重新执行。

## 已完成的构建和依赖

使用 Lean 4.30.0 的 Windows x86-64 发行版。原生全量在独立空目录内从源码重建，按费用较高的分段优先排队，工作进程数在 1 至 7 间调节。全部分段汇合后构建主文件，并调用 `leanchecker --fresh -v ExAudit`。下表的模块数包括报告模块 `ExAudit`，原生项是全部受审声明所依赖的不同原生计算名称总数。

| 模式 | 模块 | 主动审计声明 | 原生项 | 实测总秒数 | 其中回放秒数 |
|---|---:|---:|---:|---:|---:|
| `kernel` | 45 | 35 | 0 | 303.45 | 218.36 |
| `proofs` | 81 | 111 | 26 | 551.76 | 236.39 |
| `all` | 417 | 126 | 360 | 26235.19 | 265.64 |

`sample` 用 16.09 秒。单独重建 `ExCostRaysPart67584` 用 25.80 秒，与全量构建产出的同名 `.olean` 逐字节一致。全量各模块的进程用时之和为 57011.70 秒，近端 52701.82 秒，射线 4025.55 秒，均不计额外回放。一个原生分段工作进程实测工作集约 405 MiB。复算时应另为串行证明及回放预留内存，建议见 [环境说明](README.md)。

[完整模块记录](COST-RECORD.tsv)、[内核模式记录](COST-KERNEL.tsv) 逐项列出规范化源码 SHA-256 和用时。[声明依赖表](COST-AXIOMS.tsv) 记录标准公理及原生计算名称的数量和集合摘要。全量与内核的源文件、两份实际依赖报告均已逐项比对，独立棋盘抽查通过。下表分开列出读者可能关心的声明所用的两组原生计算数。几个声明可共用同一组。

| `Langton.Exclusion.Cost` 下的声明 | 本复核包 | 原版 |
|---|---:|---:|
| `census`、`ordinary`、`large_cases` | 335 | 0 |
| `joint_extrema`、`square_max_exact` | 335 | 16 |
| `square_five_only` | 336 | 0 |
| `timed_isolates` | 337 | 0 |
| `exact_fibre`、`pair_unique` | 337 | 16 |
| `four_needs_8012` | 2 | 0 |
| `critical_line` | 3 | 0 |
| `timed_winner` | 2 | 12 |

有限核验所依赖的条带证明、回放语义和棋盘等价条件可按模块独立查看。`--mode all --extract DIR` 只向空目录导出所需源码，便于审阅。
