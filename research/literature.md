# 兰顿蚂蚁的有限初态与无界平移

## 查重结论

核对至 2026 年 12 月 13 日。以下讨论经典方格规则，白格右转、黑格左转，然后翻色并前进一步。蚂蚁初始在原点，朝北，纵坐标向北增大。整体旋转和平移可恢复任意初始姿态。

**任意平移的三格连通图形已有文献覆盖。** Ryan Blaumueller 的 [2026 年 11 月预印本](https://doi.org/10.5281/zenodo.24661988) 定理 1.1 允许所有初始黑格放进同一个任意平移的 $3\times3$ 方框，头的位置和朝向任意。该文的定理 9.1 还报告了这一类的十字母窗口缺陷总数的精确最大值 124,042。直线形和 L 形三黑格都在这个范围内。重做三格试验有复核价值，不能作为独立的首创结果。

**边长 4 时有两个不同的问题。** [oliverboersma 的 Lean 项目](https://github.com/oliverboersma/langtons-ant-4x4/blob/5294c4ba3ab203abddeab4a8d3f7552e7d1423b0/lean/README.md) 要求蚂蚁和黑格处在同一个 $4\times4$ 方框中。给黑格加框、允许蚂蚁在框外任意远，得到的是另一类无限多的相对位置。本轮没有检索到已覆盖后一整类的定理，亦未查到此前给出缺陷无界所需最小方框边长的结果。此判断受公开资料与检索覆盖限制。

**两种长程暂态都有明确先例。** 116 步的返回段见 Hao Ke，2,752 步的行进段见 imfinn。二者的波形、时间增量和每轮新增的缺陷数均有先例。imfinn 的[最小禁词表](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/MARKERS.md)也已经给出最短禁词 01010、长度至十的 36 个最小禁词及其在长暂态中的出现。本项目把这些现象放在一个覆盖所有平移的分类问题中，证明包围框和连通大小的锐界，并求出同一个摆放从何时起在全部窗口长度上占优。

## 要比较的命题

用 $Q$ 表示初始黑格集， $p$ 表示初始头位置。用 $W$ 表示空白轨道的标准 104 字转向词。时间 $t$ 指已走完 $t$ 步、即将读取下一个格子的时刻。

- 最早永久入口 $E$ 是此后所有转向均与 $W$ 的某个循环相位相同的最早时刻。它给出位置及朝向的平移重复。早期遗留在别处的黑格可保持原样。仅观测到几次连续重复不够。
- $N_{10}$ 计从 $t=0$ 开始的所有连续十次转向中，缺席于 $W$ 循环十字母因子集的起点数，允许重叠。该因子集有 84 个不同词。若已知 $E$，只需检查起点 $0,\dots,E-1$，因此要读取到下标 $E+8$。见 [Ke 的局部因子论文](https://doi.org/10.5281/zenodo.23844669) 和 [Blaumueller 的正文 §9](https://zenodo.org/records/24661988/files/Highway-Attraction.pdf#page=10)。Ke 另定义了向初始时刻以前延伸九次读取的计数 $J_{10}$，数值可能不同。
- 对非空 $Q$，令 $b=(\min x,\min y)$， $S=Q-b$。允许 $S\subseteq\{0,\dots,m-1\}^2$，允许 $b$ 在全平面任取。定义 $H_m(R)$ 时只把锚点限制在 $\|b\|_\infty\le R$ 内，再取最坏的最早永久入口。Blaumueller 采用这一规范化方式。 $b$ 本身不必是黑格。
- 对每个放置单独证明 $E<\infty$，与对全部放置证明 $\sup N_{10}<\infty$ 是不同命题。一族轨道即使各自都有永久入口，仍可能出现任意多次暂态缺陷。

## 直接相关的原始资料

| 来源 | 已覆盖的范围和核对要点 |
|---|---|
| Gajardo、Moreira、Goles，[Complexity of Langton’s ant](https://doi.org/10.1016/S0166-218X%2800%2900334-6)，2002 年，§1.2。[公开稿](https://arxiv.org/abs/nlin/0306022) | 明确陈述有限支撑的高速公路猜想。轨迹无界与进入标准高速公路是两项不同性质。 |
| Hao Ke，[单黑格证明](https://doi.org/10.5281/zenodo.23844645)，v0.2.2，[证明导读](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/one_black/PROOF.md) | 单黑格位置无限制。空白轨迹首次接触分为有限近端和 22 类无界通道，包括一类折返。 |
| imfinn，[双黑格稿件](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/paper/TWO_BLACK_CELLS_REVISED.md)，修订 5，[合并定理](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/exact_two_black/ExactTwoBlack.lean) | 初始最多两个黑格，间距不限。原稿只证明 104 步平移重复，后续合并定理另证明精确标准词和最小周期。 |
| Blaumueller，[Highway attraction and remote perturbations for Langton’s ant](https://zenodo.org/records/24661988/files/Highway-Attraction.pdf)，2026 年 11 月 29 日存档 | 定理 1.1 和 §3–4 覆盖任意平移 $3\times3$，报告 400 个非空规范图形、11,168 条无界射线、896,643 个直接检查点及 $H_3(R)=208R+O(1)$。定理 8.1 覆盖以头为中心的 $3\times3$ 再加一个任意远的黑格。定理 9.1 分别报告两个域的 $N_{10}$ 最大值 124,042 和 91,264。 |
| oliverboersma，[同框 $4\times4$ 定理与证明假设](https://github.com/oliverboersma/langtons-ant-4x4/blob/5294c4ba3ab203abddeab4a8d3f7552e7d1423b0/lean/README.md) | 要求 $\{p\}\cup Q$ 能放进同一个 $4\times4$。最坏入口 152,597。[达到上界的七格例子](https://github.com/oliverboersma/langtons-ant-4x4/blob/5294c4ba3ab203abddeab4a8d3f7552e7d1423b0/lean/Sweep/Worst.lean) 在本项目坐标下对应掩码 0x5E41 和 $b=(-2,0)$。 |
| Joshua Kersh，[实心长条定理 1、2](https://github.com/joshkersh2000-wq/Solid-bars-langtons-ant/blob/4b3393ef8310e031d93fa12c8138a1f781803f34/PAPER.md)，2026 年 10 月 25 日。Hao Ke，[受保护的矩形结构](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/four_cell_port/PROOF.md) | Kersh 允许长条厚度至多 4、长度任意，要求头在实心黑条上。Ke 的矩形定理包括指定角位朝向的所有实心矩形。这些条件允许很长图形，却未覆盖任意图样与任意相对头位的组合。 |
| [whosedreams 的 $6\times6$ 核验](https://github.com/elder-plinius/V3R1T4S/pull/613)、[Mira 的另一种 $6\times6$ 摆放](https://github.com/prestonericson7-lang/miras-ant)、Kenichi Osaki 的 [11×11 稀疏核验](https://github.com/To-marigi/langtons-ant-highway/blob/79c22acf35069629cd587ce01bcd54fb9f717ea7/docs/NOTE.md) | 各项目都固定了头相对于方框的位置。Osaki 报告了头在中央朝北且至多六黑格的全部 $11\times11$ 摆放。框的标称边长更大，但相对平移仍有界。 |

## 116 步和 2,752 步的既有构造

### Ke 的返回段

Hao Ke 的 [Counting Defects: Semilinear Reachability and Resource Bounds for Langton’s Ant](https://doi.org/10.5281/zenodo.23844674) v0.2.1 定理 5.1（第 6–8 页）给出六黑格族

\[
\{(-87,-55),(-87,-52),(-84,-55),(-82,-61),(-81,-55),(-80,-60)\}+k(-2,-2).
\]

其最小轴对齐包围框是 $8\times10$。第一段碰撞前每增加一级深度多走 104 步，返回段再增加 116 步。该文得到

\[
 E=18743+220k,\qquad N_{10}=6702+47k,\qquad J_{10}=6706+47k.
\]

[证明说明](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/defect_synthesis/PROOF.md) 和 [证书原词 reverse_V](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/defect_synthesis/verification/six_cell_feedback/witness.json) 可直接复核。[六格证书所在提交](https://github.com/kehao95/langtons-ant-core/commit/acccda3d5f96aa8f3dd579d01ced11bad652fc22) 的 UTC 日期为 2026 年 10 月 30 日。较早的作者网页仅展示部分内容，引用六格构造时应锁定带 §5 的版本。

本项目的五格例子 $\{(1,0),(1,2),(2,2),(0,3),(3,3)\}+(-141,-124)+n(-2,-2)$ 使用了相同的返回词。独立复跑 $n=0,1,10,41$，从下标 $18367+104n$ 读到连续 $59+n$ 个原词。该有限比对用于辨认已知机制，所有 $n$ 的结论需以项目的参数归纳为准。

### imfinn 的长暂态

imfinn 在 [A long detour from three black cells](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md) 中固定了三个相隔很远的黑格

\[
\{(-399,-372),(-600,-579),(-200,-217)\}+j(-20,-20),\qquad j\ge0.
\]

这一族只沿指定方向平移，三格的最小轴对齐包围框为 $401\times363$。[引入该构造及形式证明的提交](https://github.com/imfinn/langton-two-black/commit/d886683b1dd3a10d4122b6aff1236c74b60a87c4) 的 UTC 日期为 2026 年 12 月 9 日。见 [WaveFamily.lean](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/Langton/WaveFamily.lean) 和 [WaveCounts.lean](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/Langton/WaveCounts.lean)。

- 从 $167037+4160j$ 开始，在 $(-13,-50)$ 朝西进入暂态。该段有 $j+8$ 个完整的 2,752 步块，另加 587 步。
- 从暂态首字母起计的 $2752(j+8)$ 个窗口起点中恰有 $1324(j+8)$ 个缺陷。这个数字只统计该范围。该族的全程缺陷数至少如此。
- 该项目证明从 $229376+6912j$ 起永久遵循标准高速公路。这里是充分时刻。原文没有声称这是最早入口。
- 证明记录两条平行切线上的有序穿越历史，并按平移复制中间空带。本文的条带方法借鉴了 [WaveCut.lean](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/Langton/WaveCut.lean) 及其有限计算证明，另在穿越记录中跟踪永久周期的相位和先前读数。

按位号 $x+4y$ 逐行编码，0x4238 表示 $\{(3,0),(0,1),(1,1),(1,2),(2,3)\}$。独立复跑锚点 $(-146,-117)+n(-2,-2)$ 上的 $n=0,\ldots,19$ 及 $50,100,350$。在这些样本中，下标 $109193+416n$ 开始读到与 [MarkersWord.lean](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/Langton/MarkersWord.lean) 逐位相同的 2,752 字母词，首坐标与朝向也相同。位串按整数最低位先读取。以上有限样本只能确认证据来源，不能代替全射线证明。

用 ASCII 字符 0 表示白格右转，1 表示黑格左转，无换行。下面的校验值针对来源指定的起始相位，任意循环移位会改变哈希。

| 来源 | 长度 | 每个循环的非法十字母窗口数 | SHA-256 |
|---|---:|---:|---|
| Ke，reverse_V | 116 | 47 | 5d30ae8fbbd6493d7e9d5e45f80696a455a910305b5760ccd0f56f191096b6e0 |
| imfinn，wavePacked | 2,752 | 1,324 | 167c586f1ac289ba6b64699d58ee15790013730ec7fc269f3d237a298a3b0318 |

## 贡献的边界

1. [论文](output/pdf/langton.pdf)重新核对了 $3\times3$ 的一致有界性，列出 $4\times4$ 中的 18 个无界平移族，再穷举满足面积或连通大小限制的其他长宽比。对每个固定的 $r\ge5$，三个最小值分别是正方形边长 4、包围矩形面积 12、共边连通黑格数 7。
2. imfinn 的分散三格例子已经给出无界缺陷。本文的五格下界只适用于装得进 $4\times4$ 的图形。
3. [覆盖表](data/results.json)区分普通射线和拆出的模 10 分支。[长窗口推导](LONGWINDOWS.md)和[精确阈值证明](SHARP.md)给出五格图形的完整公式和竞争上界。对照查阅的版本，未见此前已有同样的全分类或统一极值结论。此判断不保证首创性。
4. 比较随机放置时应区分抽样方式。Blaumueller §13 抽取方框内均匀 $m$ 元子集，估计未进入高速公路的概率。固定形状再均匀抽其锚点，研究首次接触和永久入口的分布，是另一个问题。均匀抽全部位掩码还会按图形能在框内平移多少次改变权重。

## 检索记录与证据强度

本轮查阅 [DataCite 题录](https://api.datacite.org/dois?query=titles.title%3A%28Langton%2A%20AND%20ant%2A%29&page%5Bsize%5D=100&sort=-created)、Zenodo 附件、[arXiv 摘要目录](https://export.arxiv.org/api/query?search_query=abs%3Alangton%20AND%20%28abs%3Aant%20OR%20abs%3Aants%29&max_results=100)、OpenAlex、Crossref、GitHub 公开仓库及议题。网页检索用英、中、日、法、西、德、意、俄、韩等关键词，交叉查找边长 4、任意平移、有限支撑、紧凑图形、无界缺陷、116 步及 2,752 步。文章未被搜索引擎收录、同一题名有多个版本，以及代码尚未公开，都会造成漏检。

Blaumueller 的 [Zenodo 记录](https://zenodo.org/records/24661988) 标注版本 0.10，PDF 首页标为 0.1.0，2026 年 11 月 28 日。实查文件 Highway-Attraction.pdf 为 603,415 字节，SHA-256 为 7e0842f016ca2383b8723f02b40135e39938a07fab34b0a92b30e4d7a46951c9。[作者的审计记录](https://zenodo.org/records/24661988/files/Audit.md) 列出了尚待完整重跑的计算。已有的公开结果足以构成首创性冲突，独立核验时仍应逐项复算。

本项目的独立对照也复现了同框 $4\times4$ 的最迟入轨时间 152,597，掩码 0x5E41，锚点 $(-2,0)$。可取归档 `data/units.json.gz` 中 16 个 `direct/chunk` 摘要的 `same box` 最大值。任意平移的 $3\times3$ 子域复现了 400 种图形、11,168 条射线和 $N_{10}$ 最大值 124,042。近端与远端的划分依赖具体截断方式，近端数量无需与其他计算相同。

本备忘录核对了命题、适用范围、原始证书字串和部分样本。未代替作者重建所有 Lean 项目或穷举程序。预印本与代码仓库按公开研究记录引用，不据此推断同行评审状态。
