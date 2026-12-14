# 兰顿蚂蚁的半径、预算及并列极值

这里是 AI 辅助研究稿的 Lean 4.30.0 补充复核包。蚂蚁从原点朝北出发，白色右转，黑色左转。\(N_r\) 是全程不属于标准高速公路的 \(r\) 位窗口个数，按起点计。\(E\) 是最早的永久入轨时刻。半径 \(R\) 限制黑格集的规范锚点 \((\min x,\min y)\) 到原点的 \(\ell^\infty\) 距离。预算 \(B\) 通常限制 \(N_5\le B\)。无半径限制的费用定理另给 \(N_5=B\) 版本。

主域是所有能放入某个 \(4\times4\) 方框的非空黑格集。各形状不对旋转或反射取商。半径、费用和窗长都为整数。除明确指定区间的结果外，\(R,B\ge0,\ r\ge5\)。所有极大位置都按实际的形状与锚点计数。

## 结论入口

| 要核对的问题 | 数学说明与最终 Lean 声明 |
|---|---|
| 同一个初态从哪个半径起持续最优 | [主说明第二节](PROOF.md) 与 [MainRadius.lean](MainRadius.lean) 的 `time_threshold`、`joint_threshold`。单独最大化 \(E\) 是 864，同时最大化 \(E\) 和所有 \(N_r\) 是 1664。在 \(1644\le R\le1663\) 时，时间冠军的 \(N_6\) 恰差一。 |
| 只限半径的最优误差。只限预算的全部短窗极值 | [主说明第四、五节](PROOF.md) 与 [MainRadiusPlus.lean](MainRadiusPlus.lean)。覆盖 \(r=6,\ldots,10\) 时所有预算、两种口径、全部取胜位置及永久线性门槛。 |
| 同时限半径和预算时的统一最优误差、增长率和取等条件 | [主说明第六节](PROOF.md)、[MainJointBounds.lean](MainJointBounds.lean)、[MainJoint.lean](MainJoint.lean)。[取等区间](INTERVALS.md) 与 [MainJointBand.lean](MainJointBand.lean) 另分类两类并列、全部半径和窗长。 |
| 时刻或窗口极大值在相邻 63 个预算保持相同的范围 | [平台说明](plateau/README.md) 与 [MainJointPlateau.lean](plateau/MainJointPlateau.lean)。另给大参数下的端点算法。 |
| 每个预算和半径下的短窗极值及并列 | [短窗说明](corners/README.md) 与 [MainJointCorners.lean](corners/MainJointCorners.lean)。\(5\le r\le10\) 给出最大值，\(6\le r\le10\) 恢复全部取胜位置。另给出 28 端点规则在所有窗长下的精确适用矩形。 |
| 哪些预算和半径使并列数全局最多 | [MainJointCounts.lean](corners/MainJointCounts.lean)。\(r=6,\ldots,10\) 的五个最高重数依次为 3587、1773、2509、2214、1916。达到它们的全部参数及放置见[表格](corners/README.md)。 |
| 扩大形状类是否改变五个预算门槛 | [并集说明](extension/README.md) 与 [MainExtension.lean](extension/MainExtension.lean)。另纳入面积不超过 12 的矩形和至多七格的四连通集，允许空集。证明门槛与其后的唯一性不变，并给出低费用发生变化的十二格实例。 |

完整的 Lean 命名空间以 `Langton.Exclusion.Radius` 开始。各个 `Main*.lean` 中的定理直接使用真实棋盘或与之等价的判据。局部模块中的证书假设在这些文件中逐个消去。每个声明仍须保留其数学条件，如非空方框、预算口径和窗长区间。

另有 [可令并列数发散的最短窗口](corners/REMOTE.md)、[长窗系数](corners/COEFFICIENT.md)、[对角平移](corners/SIDE.md)、[最小预算清单](corners/SIDE-BUDGET.md) 和 [有限半径补充](corners/RIM.md)。它们用通常证明与独立程序核验，均在下列 Lean 闭包之外。

## 按需要复算

保留研究包目录结构，以下命令从 `advance/lean-radius` 运行。Python 3.10 或更新版本即可，不需要第三方 Python 包。正式证明使用 Lean 4.30.0 发行版，原生部分使用其中的 `leanc`，可选回放使用 `leanchecker`。如果 `lean` 不在搜索路径，在相应构建命令后加 `--lean /path/to/lean` 或 `--lean C:\path\to\lean.exe`。没有预编译目录或在线服务依赖。完整的 Lean 复核不要求先跑原版 C++、[基础排除](../lean-exclusion/README.md) 或[精确费用附录](../lean-exclusion/COST.md)的耗时批次。

**只看数值。** 可选下列命令。第一行读取正式记录，重建相应源码与依赖指纹。第二行独立核算轨道样本。最后两行直接查询平台和短窗并列。

~~~sh
python -B verify.py
python -B spotcheck.py --long --offers
python -B plateau/query.py 7572 1756 90380
python -B corners/short.py 7172 7268 6
~~~

**先用小型 Lean 复核。** 下列三种模式的主动审计声明均没有原生计算依赖。前两条验证主归约和有关机器的证明，保留未计算的有限前提。第三条独立验证区间、取整、数列和并列计数中的纯算术结论。

~~~sh
python -B radius_check.py --mode kernel --replay
python -B joint_check.py --mode kernel --replay
python -B joint_check.py --mode intervals --replay
~~~

**完整复核。** [full_check.py](full_check.py) 在同一次构建中包括本目录的所有主定理。各组共用的模块只做一次。第二行把此次重建的源文件散列和实际依赖逐项与发布记录比对。

~~~sh
python -B full_check.py --mode all --jobs 4 --replay --timings record.tsv --log audit.log
python -B verify.py --mode full --record record.tsv --log audit.log
~~~

**按主题选择。** 若只看某组结论，可以只执行下表中的一个入口。各脚本的 `--mode all` 会自动带上该组需要的其他模块。默认 `--mode sample` 只查小计算。`--mode proofs` 查相应的条件证明和若干见证，保留大批排除检验的前提。它们都不足以单独证明表中的全域排除。

| 主题 | 入口 | 合并的大组数 | 复核记录名 |
|---|---|---:|---|
| 半径及不限制半径的预算结论 | `radius_check.py` | 4 | `radius` |
| 再含联合误差等号及并列区间 | `joint_check.py` | 8 | `joint` |
| 方框及扩展并集门槛 | `extension/extra_check.py` | 6 | `union` |
| 平台 | `plateau/plateau_check.py` | 5 | `plateau` |
| 平台、端点与短窗 | `corners/corners_check.py` | 7 | `corners` |
| 上一行另加五个最多并列数 | `corners/count_check.py` | 7 | `counts` |
| 所有主题合并 | `full_check.py` | 13 | `full` |

另可用 `radius_check.py --mode radius` 只做 864 和 1664 等第一组半径结论。`joint_check.py --mode bounds` 做到 [MainJointBounds.lean](MainJointBounds.lean)。这些选项不各自附独立的发布记录。

~~~sh
python -B radius_check.py --mode radius --jobs 2 --replay
python -B joint_check.py --mode bounds --jobs 2 --replay
python -B full_check.py --mode sample
python -B full_check.py --mode proofs
python -B full_check.py --part RadiusNearPart00000
python -B full_check.py --part RadiusPortPart00000
~~~

`--list` 只列所选模块和规范化散列。`--extract DIR` 只导出源码。`--keep DIR` 在空目录构建并保留中间文件。未指定时使用独立临时目录，结束后自动清理。`--tmp-root DIR` 选择临时位置。`--part` 只跑所选分段及其必要依赖，分段名可由 `--mode all --list` 读取。要看原生工作的具体判据和调用关系，可先在一个新目录导出。

~~~sh
python -B full_check.py --mode all --extract materialized
~~~

## 有限计算与信任边界

1. 方框内规范形状恰有 57856 个，扩展补集有 9910 个。几何归约把任意平移分为不接触、直接回放、普通射线和特殊射线。直接回放证明到达无穷周期，射线另需验证可重复条带。近端和远端都以 Lean 定义的形状列表为准。程序对有限前缀和无穷后继分别证明。外部枚举到某个半径不构成这里的排除依据。
2. [parts.py](../lean-exclusion/parts.py) 生成分段脚本。近端每段至多 256 个形状，远端每段至多 1024 个。超过一百段时在 Lean 中用 `take_append_drop` 拼回列表并检查余段为空，其余组直接检查分段串接等于原列表。每段的实际遍历和拼接余项用 `native_decide`。由此分段总数和 Python 中的预测不作为额外假设。
3. [machines.py](machines.py) 从原有条带证明生成可替换历史寄存器的版本，Lean 重查 `Sensor.pump` 和 `Sensor.pumpRight`。预测费用 [PlusMenu.lean](PlusMenu.lean) 和 [候选放置](corners/cards.csv) 逐行在 Lean 中重放。命中和严格压倒的判据独立验证，候选表可以有冗余。普通端点之外的顶点仍须通过全域覆盖。
4. `kernel` 表述保留必要的原版定义和引理，裁去未使用的声明，并将原版 `MotifFive` 的导入限于所需的 `MotifCore`。`all` 保留原版依赖。完整核验需要信任 Lean 编译器、运行时及 `native_decide`。`leanchecker --fresh` 另行回放证明项，不能替代从源码执行原生计算。所有编译插件均从同一组 Lean 定义产生。
5. 每组 `ExAudit.lean` 对所选声明执行 `#print axioms`。除了 `propext`、`Quot.sound`、`Classical.choice`，每一项必须与约定的原生计算依赖名称集合精确一致，包括原版重用项。`*-AXIOMS.tsv` 分别记录标准公理、补充包与原版的原生项数量、原生名称排序后的 SHA-256。每个声明的集合可以重叠，不能把各行相加作为总项数。`verify.py` 无须 Lean 即可检查发布文件对应的代码闭包。不加参数时，脚本还逐项核对合并版与六个独立主题的源码和依赖，并重新解析[合并版原始回放记录](FULL-REPORT.txt.gz)。加 `--mode` 和 `--log` 可单独比对指定记录。

### 随包证据的范围

- **Lean 主结论。** 用于实际证明的原生判据、分段生成器、表项和形式化定理均在研究包中。分组重建不读取本机保留的 `.olean`、批次缓存或可执行文件。复现时保留相邻目录，基础模型和部分原版引理会从这些目录取源文件。`PlusMenu.lean` 和 `corners/cards.csv` 是候选数据的存档。最初怎样找出这些候选无需复现，Lean 从真实放置重验费用、可行性、全域覆盖以及相应的严格比较。
- **运行记录。** `*.tsv` 和 `*-AXIOMS.tsv` 是已完成运行的源码摘要与声明依赖摘要。摘要本身不能证明编译正确。独立主题只附这些摘要，不附每个编译进程的整段终端文本。合并版另存最后一次声明审计和回放的输出，仍须从源文件重建才能检验有限计算。记录中的秒数只描述此次执行。
- **普通数学与数据附件。** `corners` 内的长窗系数、对角平移、预算清单与半径补充使用普通证明及独立程序。压缩表为已算出的候选、极值或分段记录，查询器读表即可使用。重算上游枚举要按各说明另跑，未纳入本目录的 Lean 审计。`spotcheck.py` 和 `corners/check_short.py` 是抽查工具，不负责全域排除。
- **脚本与代码的边界。** Lean 证明卷中给出数学结论和经验证的优化判据。Python 查询器、文件解析器和最初的候选生成程序本身没有形式化。`verify.py` 检查重新生成的源文件和依赖记录，也可重新解析新运行的公理审计，仅执行它不会调用 Lean。

## 核验记录

| 复核记录 | 源文件 | 声明 | 含原生依赖的声明 | 原生项去重 | 大分段 | 模块秒 | fresh 秒 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [`kernel`](KERNEL.tsv) · [公理](KERNEL-AXIOMS.tsv) | 71 | 125 | 0 | 0 | 0 | 173.14 | 202.62 |
| [`joint-kernel`](JOINT-KERNEL.tsv) · [公理](JOINT-KERNEL-AXIOMS.tsv) | 81 | 141 | 0 | 0 | 0 | 236.87 | 280.00 |
| [`intervals`](INTERVALS.tsv) · [公理](INTERVALS-AXIOMS.tsv) | 7 | 57 | 0 | 0 | 0 | 26.57 | 139.50 |
| [`radius`](RADIUS.tsv) · [公理](RADIUS-AXIOMS.tsv) | 706 | 355 | 113 | 602 | 566 | 113028.55 | 236.38 |
| [`union`](extension/UNION.tsv) · [公理](extension/UNION-AXIOMS.tsv) | 765 | 391 | 130 | 655 | 615 | 124179.58 | 256.97 |
| [`joint`](JOINT.tsv) · [公理](JOINT-AXIOMS.tsv) | 1325 | 673 | 235 | 1184 | 1132 | 163240.67 | 242.69 |
| [`plateau`](plateau/PLATEAU.tsv) · [公理](plateau/PLATEAU-AXIOMS.tsv) | 815 | 673 | 229 | 667 | 623 | 117832.19 | 288.67 |
| [`corners`](corners/CORNERS.tsv) · [公理](corners/CORNERS-AXIOMS.tsv) | 1119 | 772 | 276 | 957 | 906 | 170889.14 | 308.09 |
| [`counts`](corners/COUNTS.tsv) · [公理](corners/COUNTS-AXIOMS.tsv) | 1127 | 814 | 298 | 960 | 906 | 170932.29 | 197.06 |
| [`full`](FULL.tsv) · [公理](FULL-AXIOMS.tsv) | 1772 | 981 | 388 | 1589 | 1521 | 231804.10 | 190.42 |

表中源文件数包括 `ExAudit.lean`。每个源文件都由已核对的 `.lean` 文本独立编译。每组原生分段在各自的空目录中构建。整合时按公开脚本重新生成目标闭包逐个比对源码 SHA-256，对重叠模块另查 `.olean` 文件字节一致，再编译所缺的最终定理和公理审计，最后对各主题及合并版各自以 `leanchecker --fresh` 回放。每个闭包都有一份源码 SHA-256 记录和一份公理摘要。合并版还有完整的终端审计输出。根据公开脚本和打包数据，可从空目录按组重建或一次性重建合并版，无需原工作目录中的分批缓存。比对时要求源码、退出状态和依赖匹配，耗时随机器变化。

合并版中有 593 个审计声明没有原生依赖。另用公开 `full_check.py --mode sample --jobs 1` 从空目录试跑合并构建入口，实测 583.28 秒，通过 619 项声明和 32 个原生依赖。此小型试跑仅用来检查构建、链接和声明审计。全域结论来自上表中相应的大批次。

模块秒为各模块独立构建时记录的经过秒数之和。合并版每个文件只计一次，合计约 64.39 小时。分段并行使合计模块秒可能大于实际经过时间。编译器探测、插件链接和最后的 `--fresh` 不计入该列，最后一项另列。各记录间有大量共用模块，不能把各行用时再相加。原生依赖总数与分段数也不同，另包含列表拼接和若干小型证书。

`--jobs` 只控制分段并行。串行证明和各分段默认的 Lean 分配限制为 2400、800 MiB，可用 `--memory` 和 `--worker-memory` 调整。操作系统报告的工作集与该参数含义不同。在本机 Windows x86-64 环境，运行近端分段的单个进程工作集通常为 410–495 MiB。一次耗时较长的回放进程工作集曾接近 2 GiB。建议串行复核至少留 4 GiB 空闲内存，以四个分段并行时至少留 6 GiB，并留出数 GiB 临时磁盘空间。实际占用受平台和编译器影响。如资源紧张可降低 `--jobs`，单独重跑所需闭包。

[基础排除的说明](../lean-exclusion/AUDIT.md) 另列第一组全域分类的独立复核记录。当前脚本共用其基本模型及归约，不把先前大批次的运行结果当作前提。

## Notes for reviewers

The [main statements](MainRadius.lean) quantify over all translations of normalized nonempty masks fitting in a four-by-four square. The two persistent cutoffs are 864 for the latest onset and 1664 for a common unique optimizer of the onset and every defect count of width at least five. In the twenty radii immediately before the second cutoff, the onset champion loses the width-six count by exactly one. The [extended domain](extension/MainExtension.lean) includes additional rectangles and connected supports only for the stated high-budget conclusions.

For a clean reconstruction with all shared computations performed once, use the two `full_check.py` and `verify.py` commands above. Preserve the project tree. Only Python 3.10+ and Lean 4.30.0 are required. The `kernel` and `intervals` checks have no native computation dependencies. The closed exhaustive theorems use `native_decide` and require the Lean compiler and runtime. Fresh replay checks proof terms. Rebuilding from source also reruns the finite computations. [FULL-AXIOMS.tsv](FULL-AXIOMS.tsv) records a separate digest of the native dependency set of every audited declaration.
