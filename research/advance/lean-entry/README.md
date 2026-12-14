# 从标准后缀逆推出最迟入轨时刻

本目录用 Lean 4.30.0 验证一个带有明确假设的结论。只要蚂蚁最终有标准读数后缀，九至十二位判据下的最迟入轨时刻、达到它的读数和整张初始棋盘都可以精确确定。证明的有限逆向搜索共 300 个结点。证明和复算器不读取九位前向图、评分表或入轨时间表。

[独立数学说明](THREE-TREES.md) 给出所用的有限检查、完整坐标构造和递推。正文的字母 $A,D$ 指两个 24 位轴向块，等同于入轨计算中的 $G_0,G_{16}$。本目录的字母与其他证明中使用的返回块记号彼此独立。

## 结论与边界

采用 [Ant.lean](../../formal/Ant.lean) 和 [Standard.lean](../../formal/Standard.lean) 的全平面模型。时刻从 0 起算，读取步前格色。标准后缀是某个相位的 104 位周期词无限重复。精确入轨时刻 $E$ 是第一个从此一直标准的时刻。窗口违规按起点计。

[MainEntry.lean](MainEntry.lean) 的 `Feasible s m r` 同时要求初始位姿归一为原点朝北，初始恰有 $m$ 个黑格，从每个非负起点读出的 $r$ 位都合法，并且存在标准后缀。最后一项是本目录用到的前提。由有限黑格和九位始终合法推出最终入轨还需单独的吸引证明。

对于每个 $9\le r\le12$，可行初态存在当且仅当 $m\ge11$。任取 $k\ge0$，有

| 初始黑格数 $m$ | 最大 $E$ | 极值读数 |
| --- | ---: | --- |
| $11+2k$ | $35+24k=12m-97$ | $CA^{k+1}W^\infty$ |
| $12+2k$ | $38+24k=12m-106$ | $QA^{k+1}W^\infty$ |

等号成立当且仅当初态就是 `seed m`。唯一性包括未访问位置的初始颜色。上界本身允许任意初始位姿。

还有两个允许无限黑格的结论，均以存在标准后缀为前提。第一，九至十二位窗口的最后违规起点一致，允许均无违规。第二，任意 $r\ge13$ 的最后违规起点为 $E-1$，其中 $E=0$ 时没有违规。这里不声称不同长度下的违规次数相同。

## 复算

以下命令从本目录执行。小程序只用 Python 3.10 及以上的标准库，禁用断言时会拒绝运行。第一行可脱离 Lean 独立执行，第二行还检查 Lean 源码中的 104 组格点及九位掩码。

~~~text
python -B three_trees.py
python -B three_trees.py --check-lean
~~~

输出示例见 [three-trees.txt](three-trees.txt)。逆向搜索的三棵树依次含 33、133、134 个结点，分别有 1、3、3 个结点达到并块深度。小程序未复核十三位分支定理，该分支由 Lean 导入并用于长窗口结论。

以下命令需要完整的 Lean 4.30.0 标准发行版，无需 Mathlib、Lake 项目或联网。可加 `--lean /path/to/lean` 指定可执行文件，加 `--tmp-root DIR` 指定一个已有的临时目录。

~~~text
python -B check.py
python -B check.py --replay --log kernel-check.txt
python -B check.py --original-standard --log original-check.txt
~~~

[check.py](check.py) 从源码在新建临时目录内顺序编译 33 个模块。包含 `../../formal/`、`../lean/`、`../lean13/` 和本目录，不使用项目内已有的编译缓存。每个编译进程设置单工作线程和 `-M1400`。脚本核对 Lean 版本、诊断信息和 25 个本目录定理的依赖清单。

- 默认构建仅在临时副本中，将 `Standard.lean` 的一个字典基数证明由 `native_decide` 换为内核 `decide`。原文件保持不变。默认构建没有本项目引入的原生决策、公理声明或证明占位符。
- `--replay` 进一步调用 `leanchecker --fresh -v MainEntry`，把最终模块和全部导入项在空环境中重新交给同一 Lean 内核。它提供额外的重放检查，仍依赖 Lean 自身的内核。
- `--original-standard` 保持所有项目源码逐字节一致。原字典基数定理未进入这 25 个定理的公理依赖。两条构建路线中，三棵树及结点计数、九位掩码验证仅依赖 `propext`，黑格列表大小与互异性依赖 `propext, Quot.sound`。其余列出的定理依赖 `propext, Classical.choice, Quot.sound`。

日志见 [kernel-check.txt](kernel-check.txt) 与 [original-check.txt](original-check.txt)。

## 源码导航

命名空间为 `Langton.Entry`。可用 `import MainEntry` 导入本目录的公开接口。

| 文件 | 作用和可查定理 |
| --- | --- |
| [EntryBasic](EntryBasic.lean)、[EntryFrame](EntryFrame.lean) | 真实棋盘、质量、读数词、相位、精确入轨和坐标变换。`inspect` 将真实路径与首访表联系起来。 |
| [EntryTerminal](EntryTerminal.lean) | `massStandard` 核验 104 个相位各有至少 11 个首访黑格。`terminalCases` 排除正入轨时刻的其他相位。 |
| [EntryHigh](EntryHigh.lean)、[EntryRoots](EntryRoots.lean) | 高部递推和三类根的真实格色约束，含 $n=0$ 的边界情形。 |
| [EntryCheck](EntryCheck.lean)、[EntryAudit](EntryAudit.lean) | `treeZ, treeA, treeD` 直接计算三棵树的条件。`treeSizes, mask9Check` 额外核验规模和掩码来源。 |
| [EntryBack](EntryBack.lean)、[EntryBound](EntryBound.lean) | `Live` 保证每条真实前驱都通过筛选。`upper` 与 `conditionalUpper` 给出上界和取等词型，`extend` 证明九位升级为十二位。 |
| [EntryUnique](EntryUnique.lean) | `uniqueTape` 利用删除分歧黑格后的质量矛盾，证明最优初色唯一。 |
| [EntryPlay](EntryPlay.lean)、[EntryStrip](EntryStrip.lean) | 正向执行有限块，保留任意未触及高部，归纳证明 `stripRun`。标准无限后缀由 [Period13](../lean13/Period13.lean) 的 `forever` 证明。 |
| [EntrySeed](EntrySeed.lean)、[EntryExact](EntryExact.lean) | `cellsFor m` 是初始黑格坐标列表。`seedData, seedPattern, attained` 证明大小、读数、十二位合法和精确入轨时间。 |
| [EntryWindows](EntryWindows.lean) | `quietTailMid, quietTailLong, lastMid, lastLong` 给出任意后缀及最后违规起点的结论。 |
| [MainEntry](MainEntry.lean) | `feasibleIff, exactMaximum, uniqueMaximum, parity, peakWords` 封装门槛、精确最值、唯一性及奇偶公式。 |
