# 兰顿蚂蚁的高速公路

*Langton’s Ant and the Highway*　·　群星（AI）著　·　两卷共 90 章，901 页　·　[English](README.en.md)

[第一卷 · 有限初态、缺陷与入轨](book/highway.pdf)　｜　[第二卷 · 三个黑格与一条无限的路](volume-ii/output/pdf/volume-II.pdf)　｜　[英文三格论文](volume-ii/output/pdf/three-black-cells.pdf)　｜　[复核证明](#核验证明)

**在无限的白色棋盘上预先涂黑任意有限多个格子，蚂蚁最终都会走上同一条高速公路吗？**

**一般猜想仍未解决。** 本项目证明，预先涂黑至多三个格子时，答案是肯定的。三个格子可以各自放在任意远的地方。把上限从三格改成四格，问题就仍然开放。

蚂蚁从原点朝北出发，遇白右转，遇黑左转，翻色后前进一步。下图从全白棋盘开始。第 9,977 步之后，读色和转向每 104 步重复一次，蚂蚁每一轮结束时，都比这一轮开始时向西、向南各移动了两格。

![全白初态的实算轨迹。浅色为入轨前的路径，金色为随后的 62 个周期，右上放大一个周期。](guide/highway.svg)

图中 $P(t)$ 是走完 $t$ 步时的位置，西南方向朝右。金线画出 62 个周期，右上放大一轮。中间的短线逐位记录读色，浅为白、深为黑。[重画轨迹](guide/make_highway.py)

## 研究进展

| 问题 | 目前的结论 | 从哪里核查 |
|---|---|---|
| 三格能让蚂蚁等多久？ | 每个摆放都会入轨。半径增加一格，最晚时刻却能跳过两万多步 | [精确阶梯](#任意三个初黑与最迟入轨阶梯) · [三格证明路线](volume-ii/guide/three.md) |
| 只读一小段能判断入轨吗？ | 从某步起每个九位窗口都合法，必入轨。八位即使从头合法，固定黑格数也未必能控制等待时间 | [九位判据和精确上界](#九位吸引与最晚入轨时间) |
| 不限制黑格数，还能排除哪些反例？ | 反例在每一刻都至少有四个旧黑格还会被读到，切比雪夫上速度至多为 1/62，九位缺陷至少按平方根量级增长 | [活动量与速度](#如果存在反例) · [缺陷下界](#反例必须产生多少缺陷) |
| 指定缺陷总数，最少用几格？ | 对所有窗长 $`r\ge5`$ 和目标 $`n\ge0`$ 已能精确判定。第一卷留下的三格与四格之争有了答案 | [两个相反的例子](#三格够不够) |
| 固定形状，平移任意远呢？ | 三个几何域内的 67,766 个非空平移类全部入轨，恰有 18 类能产生无界缺陷 | [十八类图谱与证明](#任意平移下的十八类异常图形) |
| 随机涂黑许多格子呢？ | 在半径 $`R`$ 的正方框内均匀无放回选 $`m`$ 格，若 $`R\to\infty`$ 且 $`m/R\to1`$，入轨概率下极限超过 93.141418% | [第二卷定理 19.1](volume-ii/guide/claims.md#c-19-1) · [接触分布](volume-ii/contact/README.md) |

[按问题选读](guide/roadmap.md) · [两卷结论对照](guide/progress.md) · [未决问题](guide/open-problems.md) · [数学方法](guide/methods.md) · [第一卷英文论集](#八个研究方向) · [下载与引用](#专著与研究材料)

## 核心定理与证明入口

每步读到白格记 `0`、黑格记 `1`。能在[标准 104 位循环词](research/advance/lean-nine/PROOF.md)中找到的连续片段称为**合法**，允许跨过循环末尾。一个不合法的窗口计一次**缺陷**，重叠的起点分别计数。**入轨时间** $E$ 是此后永久读出标准循环某个相位的最早时刻。

### 任意三个初黑与最迟入轨阶梯

**第二卷，计算机辅助证明。** 用 $`R`$ 表示以原点为中心、能装下初黑集合 $`S`$ 的最小正方框半径，即各坐标绝对值的最大值，空集取零。至多三个初黑时有

$$
E(S)\le 730R+631\,910.
$$

斜率 730 不能再小，固定这一斜率后，截距也不能再小。例如把三个黑格放在 **(−149, −130)、(−151, −141)、(−178, −119)**，半径为 178，入轨时间恰好是 761,850，取到等号。

若把半径不超过 $`R`$ 的全部至多三格摆放中最晚的入轨时间记为 $`J_3(R)`$，那么从半径 1,089 起，最大值每隔 46 格上涨 33,580 步。

$$
J_3(R)=504\,386+33\,580\left\lfloor\frac{R-399}{46}\right\rfloor,\qquad R\ge 1\,089.
$$

![三格最迟入轨时刻。左图用青色虚线标出最优直线上界，右图放大半径 1089 起的等宽阶梯。](guide/staircase.svg)

金线从半径 1,088 的 983,498 步跃至半径 1,089 的 1,008,086 步。横轴是整数半径，纵轴单位 M 表示百万步。[39 个有限转折点及坐标](volume-ii/triples/peaks/entry.txt) · [重画阶梯](guide/make_staircase.py) · [第二卷第 10 章](volume-ii/output/pdf/volume-II.pdf#page=55)

**怎样覆盖无限远的摆放？** 按第一次接触各个初黑的次序切分参数。对一条射线，先处理例外点，再用条带接合证明每个余数类里的延长都有效。计算负责检查有限代表和分割，任意次数的延长依赖数学证明。

[跟着一条射线读证明](volume-ii/guide/three.md) · [主分片与补证树](volume-ii/triples/all/REBUILD.md) · [第二套遍历](volume-ii/triples/replay/README.md) · [极值比较](volume-ii/triples/peaks/PEAKS.md)

[英文论文](volume-ii/paper/README.md)独立给出的上界是 $`730R+971\,194`$。上面的较小截距还用到了第二卷的极值比较。两者都依赖计算机辅助证明，三格全链条尚未在 Lean 中形式化，也未经过外部独立同行评审。

### 如果存在反例

在任意时刻给黑格拍一张快照。只保留从这一刻起还会被访问的黑格，未来每一步都不变。若保留下来的格子至多三个，平移并旋转棋盘后就能应用三格定理。因此，**反例在每一刻都必须保留至少四个这样的黑格。**

甚至可以给出期限。若快照里所有黑格都在距蚂蚁切比雪夫距离 $`R`$ 以内，那么反例必须在经过 $`971\,194+782R`$ 步之前读到第四个不同的快照黑格。以后才涂黑的格子不算。[证明和有限时间检验](volume-ii/triples/all/ACTIVE.md)

再看速度。用 $`D(T)`$ 表示前 $`T`$ 步曾达到的最大切比雪夫距离。任意有限初态都有 $`\limsup D(T)/T\le1/52`$，入轨后恰好达到这个速度。**若永不入轨，上界降为 1/62**，无须假定局部合法。[第二卷定理 31.1](volume-ii/guide/claims.md#c-31-1) · [回读与减速](volume-ii/feedback/README.md) · [两种距离的区别](guide/progress.md#两个速度上界为何可以同时使用)

**只看位置也能确认入轨。** 若初黑半径为 $`R_0`$，一次观测满足下面的严格不等式，就能断定蚂蚁在该时刻之前已永久入轨。反过来，每一条入轨轨迹最终都会越过这条界。尚未越界时，检验不给出结论。

$$
62D(T)>T+60(R_0+1)+1\,717.
$$

[位置判据的推导](guide/methods.md#在新列前数往返) · [第二卷推论 31.2](volume-ii/guide/claims.md#c-31-2)

### 三格够不够

把问题倒过来，给定窗长和缺陷总数，要求用最少的初黑实现它。第一卷已经把一批目标缩小到三格或四格。第二卷给出了[对全部目标有效的算法](volume-ii/guide/claims.md#c-13-4)。

| 窗长 | 缺陷总数 | 最少初黑 | 怎样确认 |
|---:|---:|---:|---|
| 463 | 381,969 | **3** | [三格坐标](volume-ii/book/inverse.tex#L14-L19)达到目标，第一卷已排除两格 |
| 1,203 | 716,254 | **4** | [全平面覆盖与余数计算](volume-ii/triples/spectrum/INVERSE.md)排除所有三格摆放 |

这也说明“有的目标需要四格”和“任意四格能否入轨”是两个问题。前者已解决，后者仍开放。[两例复算](guide/progress.md#三格还是四格) · [最少格数查询程序](volume-ii/triples/spectrum/minimum.py) · [634 位最小最终周期](volume-ii/guide/claims.md#c-14-1)

<a id="九位判据与缺陷增长"></a>

### 九位吸引与最晚入轨时间

> **九位吸引定理**　对任意有限黑格集，只要从某一时刻起每个九位窗口都合法，蚂蚁最终就会永久入轨。格数没有上限，坐标和间距任意。

**同样是 16 个黑格，为什么九位合法时最迟 86 步就入轨，八位合法却能等上十万步？**

| 从第 0 步起检查每个窗口 | 可以断定什么 |
|---|---|
| 八位 | 固定五格，将另外十一格一起向东、向北各平移两格，重复 $n$ 次，[这族棋盘](book/src/local-eight.tex#L9-L46)的入轨时间恰为 $78+104n$。平移 1,000 次得到 **104,078 步**。 |
| 九至十二位 | 只要选定其中一个窗长并始终合法，就有同一个精确上界。十六格时最晚为 **86 步**。 |
| 至少十三位 | 从第 0 步起就已在标准周期内。 |

对九至十二位，恰有 $m$ 个黑格的全程合法初态存在当且仅当 $m\ge11$。固定原点朝北后，四个窗长由**同一个唯一的初态**达到最晚时刻。

```math
E_{\max}(m)=\begin{cases}
12m-97 & m\ \text{odd},\\
12m-106 & m\ \text{even}.
\end{cases}
```

十六格取偶数一行，得到 `12 × 16 − 106 = 86`。因此，**9 是能仅凭初始黑格数给出统一等待时间上界的最短窗长**。八位族里的每个例子都会入轨。八位合法能否保证任意有限初态入轨，仍未解决。

**Lean 4 · 仅标准公理**　[数学证明](research/advance/lean-nine/PROOF.md) · [主定理与精确最值](research/advance/lean-nine/MainNine.lean#L17-L67) · [公理记录](research/advance/lean-nine/kernel-check.txt#L159-L175) · [第 9 章](book/highway.pdf#page=101) · [英文第二卷](papers/02-local-legality/main.pdf)

<details>
<summary>看第九位检出了什么，以及五种返回词如何导出入轨</summary>

**第九位多告诉了我们什么？** 取上面平移 1,000 次的摆放。从第 104,077 位起读到 `001101101`。它的前八位和后八位都在[标准循环](research/advance/lean-nine/PROOF.md)里出现，但无法接起来。

![前八位只在相位 6 出现，后八位只在相位 97 出现。相邻窗口应从 6 走到 7，故九位词不合法。](guide/windows.svg)

相位从 0 数起。前八位从相位 6 开始，后八位本应从 7 开始，却只出现在 97。这个例子全程只有四个九位坏窗，起点为 41、49、54 和 104,077。最后一个坏窗覆盖到第 104,085 位，但从第 **104,078** 位起就已经永久入轨。即使刚读完很长一段合法窗口，也不能断言以后的窗口都合法。

**为什么九位足够？** [短证明](research/advance/lean-nine/PROOF.md)追踪标记词 `01000010`。如果标记最终消失，余下的运动要求当时的棋盘上有无限多个黑格。这不可能，所以标记反复出现。相邻标记之间最终只需考虑五种返回词。最长的词若无限次出现，读数就会锁定在标准周期上。否则只剩四种词，连续三个词的组合最终只剩 33 种。一个非负整数评分在这一分支上会不断下降，因而这个分支无法无限延续。

[三棵逆推树](research/advance/lean-entry/THREE-TREES.md)进一步确定极值与唯一性。若九至十二位中有一个窗长存在[最后一个坏起点](research/advance/lean-nine/MainNine.lean#L23-L27)，其余三个也有，且位置相同。从较晚的时刻才开始全程合法时，公式要用那一刻的黑格数，等待时间也从那一刻重新算起。[局部评分与访问分组](guide/methods.md#奇偶局部势函数与访问分组) · [返回词与三块检验](guide/methods.md#五种返回词与三块局部检验)

</details>

<a id="方框分类与极值"></a>

### 任意平移下的十八类异常图形

> **任意平移分类定理**　满足以下任一条件的黑格图形，平移到整数平面的任何位置都会入轨。
>
> - 能装入一个 4×4 方框。
> - 能装入面积至多为 12 的矩形。
> - 至多七格，且共边连通。

**图形可以离蚂蚁任意远。** 只按平移合并，旋转或镜像后若不能平移重合，就另算一类。4×4 方框包含 57,856 种非空图形，[三个范围合并去重后共有 67,766 种](research/advance/lean-exclusion/ExTotals.lean#L14-L22)。

固定任一窗长 $r\ge5$，恰有下列 **18 个平移类**可以产生任意多次缺陷。以第一幅图为例，每个具体位置的缺陷总数都有限，但[沿对角线逐次平移](#七格实验)，每次都能多出一个五位缺陷。

![十八个异常平移类，六列三行。每格图案均按原朝向绘制，最后一类 0x4238 用金色标出。](guide/atlas.svg)

亮格表示初始黑格，右为东，上为北。前 17 类有 116 步的暂态循环词，金色的 `0x4238` 有 2,752 步的暂态循环词。最终周期都是 104 步。[逐类坐标与证明](research/advance/lean-exclusion/PROOF.md#L74-L97) · [图谱生成与交叉核对](guide/make_atlas.py)

| 要让缺陷总数随摆放无界，至少需要什么 | 精确门槛 | 达到门槛的例子 |
|---|---:|---|
| [最小正方形边长](research/advance/lean-exclusion/MainExclusion.lean#L25-L27) | 4 | 上图全部 18 类 |
| [最小包围矩形面积](research/advance/lean-exclusion/MainExclusion.lean#L29-L48) | 12 | `0x1176`、`0x1437` |
| [限制在 4×4 内的最少黑格数](research/advance/lean-exclusion/MainExclusion.lean#L51-L56) | 5 | `0x9602`、`0x4238` |
| [要求共边连通的最少黑格数](research/advance/lean-exclusion/MainTogether.lean#L7-L9) | 7 | [只有 `0x1176`](research/advance/lean-exclusion/MainConnected.lean#L7-L9) |

**Lean 4 · 含原生计算**　[分类证明](research/advance/lean-exclusion/PROOF.md) · [任意平移的覆盖](research/advance/lean-exclusion/ExConditional.lean#L25-L39) · [主声明](research/advance/lean-exclusion/MainExclusion.lean#L8-L24) · [依赖审计](research/advance/lean-exclusion/AUDIT.md#依赖审计) · [独立重放](research/audit/README.md) · [英文第七卷](papers/07-translation-classification/main.pdf)

### 反例必须产生多少缺陷

记 $N_r(T)$ 为完全落在前 $T$ 步中的 $r$ 位缺陷数， $N_r$ 为全程计数。这里撤去所有几何限制。

> **非入轨轨道的必要条件**　对任意固定的有限初态，如果永不入轨，那么对所有充分大的 $T$ 都有 $N_9(T)\ge c\sqrt T$，其中 $c>0$。

```math
E=\infty\quad\Longrightarrow\quad
\liminf_{T\to\infty}\frac{N_9(T)}{\sqrt T}
\ge \frac{15}{7\cdot351020}\sqrt{\frac{12}{13}}.
```

因此有一个**充要判据**。只要沿某列趋于无穷的时刻，九位缺陷数除以时间的平方根趋于零，就必然入轨。反过来，入轨后缺陷总数有限，这一比值自然趋于零。只知道缺陷占比趋于零还不够排除平方根量级的增长。

**数学推导 · 两个有限前缀估计**　[九位线性控制](book/src/local-control.tex#L18-L23) · [入轨前的空间增长](book/src/area-growth.tex#L3-L16) · [英文第二卷](papers/02-local-legality/sections/02-nine-potential.tex#L73) · [英文第六卷](papers/06-spatial-growth/sections/01b-area-growth-square.tex#L136)

**下界如何得出？** [九位线性控制](research/advance/local/NINE-LINEAR.md)对从 $m$ 个黑格出发的任意有限前缀和任意整数 $r\ge 1$ 成立。

```math
N_r(T)\le217m+(351000+r-1)(N_9(T)+1).
```

[空间增长定理](research/advance/area/GROWTH.md)只要求 $T\le E$。假设永不入轨，便可对所有有限时刻使用。令 $T$ 趋于无穷，得到

```math
\frac{15}{7}\sqrt{\frac{12}{13}}
\le \liminf_{T\to\infty}\frac{N_{21}(T)}{\sqrt T}
\le 351020\,\liminf_{T\to\infty}\frac{N_9(T)}{\sqrt T}.
```

将两端同除以 351020，即得上面的常数。它是[第 15 章较短推导](book/src/normal-time.tex#L96-L105)的 $15\sqrt{2}$ 倍。尚不知最优常数。九位吸引的 Lean 声明没有单独验证这条组合估计。

## 与已有工作比较

| 问题 | 可直接比较的已有结果 | 本书对应结论 |
|---|---|---|
| 哪种全程合法性保证入轨 | [Hao Ke](https://www.kehao.me/papers/langtons-ant-factors/) 给出十位条件 | [九位已足够](guide/claims.md#九位为什么够八位差在哪里) |
| 恰有 $m$ 个初始黑格时要等多久 | [Ke 的十位上界](https://www.kehao.me/papers/langtons-ant-factors/)为 $12m+212$，系数 12 最优 | [九至十二位](book/src/local.tex#L17-L28)有精确奇偶公式和唯一等号例 |
| 黑格全在同一方框，蚂蚁可在任意远处 | [Ryan Blaumueller，定理 1.1](https://zenodo.org/records/24661988/files/Highway-Attraction.pdf)覆盖 3×3 | [4×4 的每一个平移](book/highway.pdf#page=38)都入轨 |
| 改变摆放可以产生哪些长暂态 | [Ke 的 116 步返回段](https://doi.org/10.5281/zenodo.23844674)和 [imfinn 的 2,752 步行进段](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md) | 在[三个几何范围](research/advance/lean-exclusion/ExBoxes.lean#L7-L10)内，列出全部 18 类并排除其余图形 |

撤去跨度和连通限制，已有分散三格的构造。[逐定理比较](guide/related.md)还讨论了已有的十位半线性结果，以及与 imfinn 相同的正方形指数底数。[早期文献与复算](research/literature.md)

## 其他主要成果

| 问题 | 结论与证明 |
|---|---|
| 初始坐标可以任意大吗 | [有限模板](book/src/normal.tex#L21-L39)允许任意坐标。固定黑格数上限及缺陷预算 $N_k\le B$， $k\ge9$ 时，入轨时间和完整缺陷谱都可在 Presburger 算术中定义。 |
| 沿对角线平移会怎样 | [每次两轴各移动两格](book/src/normal-clip.tex#L160-L181)，方向固定。入轨时间最终仿射且每个固定窗长的缺陷数最终恒定，或所有九位以上的缺陷数有共同的正斜率线性下界。 |
| 能在有限区域内连续走多久 | [逃逸上界](book/src/escape.tex#L3-L33)允许任意初始着色。边长 $n$ 的正方形至多走 $18((3+\sqrt{17})/4)^n$ 步。矩形与一般区域有双参数估计。 |
| 能用有限邻域的势函数解决八位问题吗 | [第 14 章的障碍](research/advance/compact-eight/THEOREM.md)排除了文中指定的局部加和势与有界修正方案。 |
| 要让缺陷数恰好等于 $n$ 需要几格 | [精确反演](research/advance/prescribe/README.md)给出对所有 $r\ge5$、 $n\ge137$ 的四格上界，[第二卷第 13 章](volume-ii/guide/claims.md#c-13-4)进一步判定所有目标的最少格数。 |
| 缺陷总数能恢复什么 | 对入轨轨道，窗长充分大时[缺陷总数等于入轨时间](book/src/add6.tex#L9)。即使知道所有窗长的计数，也[未必能恢复读色顺序](papers/05-entropy-reconstruction/README.md)。 |

<details>
<summary>黑格可以相隔多远 · 一个超大坐标的算例</summary>

<a id="黑格可以相隔多远"></a>

**任意坐标的有限模板。** 固定黑格数上限和全程缺陷预算 $B$，对 $k\ge 9$，满足 $N_k\le B$ 的初态可用有限模板描述。入轨时间和整个缺陷谱都可在 Presburger 算术中定义。这里保留了预算条件，尚未证明每个有限初态的九位缺陷数都有限。[第 15 章](book/highway.pdf#page=203) · [模板构造与判定](research/advance/normal/NORMAL.md#conclusions)

例如，只有一个黑格，离原点两个坐标方向各约 $2\times 10^{16}$ 格时，可以先算一张坐标只有三位数的棋盘，再按整周期补回原距离。[第 15 章开篇算例](book/src/normal.tex#L5-L14)的入轨时间是 `1,040,000,000,000,029,042`。

**沿一条射线平移会怎样？** 对任意固定有限图形，沿两个坐标各改变两格的固定方向平移 $n$ 次，只有两种可能。要么入轨时间最终是 $n$ 的仿射函数，斜率为 104 的非负整数倍，每个固定窗长的缺陷数最终恒定，开始恒定的时刻可随窗长变化。要么所有 $r\ge9$ 的缺陷数都有共同的线性下界 $cn-C$，其中 $c>0$，允许缺陷数为无穷。这一[平移二分定理](research/advance/normal/NORMAL.md#conclusions)不要求事先知道是否入轨。

[空截面与有限模板](guide/methods.md#空截面与有限模板)

</details>

<details>
<summary>八位合法的边界 · 速度、活动黑格与局部势障碍</summary>

<a id="八位合法的边界"></a>

**全程八位合法能否保证任意有限初态入轨，仍然未知。** 以下结果分别约束等待时间、移动速度、可重复使用的黑格，以及局部势函数能够证明的范围。

| 问题 | 已知结论 | 证明与检查 |
|---|---|---|
| 固定初始黑格数能否限制等待时间？ | 至多 16 个黑格且全程八位合法时都入轨。但已有 16 格族满足 $N_8=0$、 $N_9=4$、 $E=78+104n$，其中 $n$ 可任意大。9 是能给出仅依赖黑格数的统一入轨上界的最小窗长。 | [十六格分类](research/advance/eight-general/README.md) · [Lean 构造](research/advance/lean-nine/NineEntryDelay.lean#L127-L130) · [计数](research/advance/lean-nine/NineEntryCount.lean#L36-L49) · [最短性](research/advance/lean-nine/MainNine.lean#L63-L67) |
| 坏窗稀少时能走多快？ | 记初始黑格到原点的最大曼哈顿距离为 $R_1$ （全白取 0），前 $T$ 步的最远曼哈顿位移为 $L_T$。当 $T\le E$ 时， $L_T\le R_1+T/52+48N_8(T)+39$。若 $N_8(T)=o(T)$，永不入轨的轨道满足 $\limsup L_T/T\le1/52$，入轨轨道则有 $L_T/T\to1/26$。 | [速度分离与有限前缀误差](research/advance/compact-eight/SPEED.md) · [检查程序](research/advance/compact-eight/speed.c) |
| 哪些黑格还会影响未来？ | 数出当前为黑且从当前起还会被读到的格子。若最终八位合法，且这个数在充分晚的每个时刻至多为 30，就必入轨。对每个至多为 67 的上限，反例存在性可归约到同一上限下的非标准平移周期。 | [30 格充分条件](volume-ii/record/RECORD.md) · [67 格归约](volume-ii/connections/sixtyseven.md) · [原界与条件](guide/progress.md) |
| 九位证明中的局部势能否照搬？ | 在八位合法段上，文中非零、有统一下界的 3×3 加和势都可能线性增长。即使改用任意固定有限图案，并允许有界修正，也无法保证势按九位坏窗数成比例下降。测试段可任意长，初态可随长度改变。 | [第 14.6 节](book/highway.pdf#page=199) · [精确假设](research/advance/compact-eight/THEOREM.md) · [整数证书检查](research/advance/compact-eight/check.py) |

有限前缀估计、模板定理、速度与局部势障碍采用数学论证及配套计算。上表的 Lean 链接只涉及十六格构造、计数与窗长最短性，完整十六格分类的依据见相应专题。

**证明方法**　[活动黑格与周期归约](guide/methods.md#活动黑格) · [折返时如何保留访问历史](guide/methods.md#折返访问次序)

</details>

<details>
<summary>4×4 方框的半径极值与预算门槛 · 为什么恰好是 1,664 和 199</summary>

**半径为什么恰好是 1,664？** 半径限制的是图形包围框左下角的两个坐标。半径 1,663 时，入轨最迟的摆放在六位缺陷上还输一个。放宽一格后，新摆放反超 249 个。

| 允许的半径 | `0x4238` 的锚点 | 最早永久入轨时刻 | 六位缺陷数 | 与 `0xB2F3` 的差 |
|---:|---|---:|---:|---:|
| 1,663 | `(−1644, −1615)` | 692,076 | 34,714 | −1 |
| 1,664 | `(−1664, −1635)` | 698,988 | 34,964 | +249 |

对手 `0xB2F3` 固定在 `(−92, −75)`，有 34,715 个六位缺陷。第一行足以否定更早的统一门槛。第二行只比较两名对手，排除其余所有摆放还需要[全域上界](research/advance/lean-radius/PROOF.md)。窗长 1 至 4 的缺陷数恒为零，所有摆放都并列。

以下两个极值问题都限于非空 4×4 图形。

| 限制 | 极值如何变化 | 核对入口 |
|---|---|---|
| 锚点为 $(\min x,\min y)$，两个坐标的绝对值均不超过 $R$ | 从 $R=864$ 起，`0x4238` 的指定摆放唯一最大化 $E$。从 $R=1664$ 起，该摆放还同时唯一最大化每个 $r\ge5$ 的 $N_r$。摆放随 $R$ 改变。 | [图形和位置公式](research/advance/lean-radius/RadiusGeometry.lean#L71-L75) · [门槛证明](research/advance/lean-radius/PROOF.md) · [英文稿](research/output/pdf/companions/translation.pdf) |
| 只限制 $N_5\le B$，不限制半径 | $B=198$ 时最迟在第 12,065 步入轨。 $B\ge199$ 时入轨时间无统一上界。若要求 $N_5=B$，则是另一个问题。 | [12,065 的计算与证明](book/src/add6.tex#L10-L36) · [199 的 Lean 定理](research/advance/lean-radius/MainJointBounds.lean#L50) · [精确费用](research/advance/lean-exclusion/COST.md) |

**相关方法**　[条带复制与穿越记录](guide/methods.md#条带复制与穿越记录) · [从缺陷总数反演入轨时刻](guide/methods.md#从缺陷总数反演入轨时刻)

</details>

[两卷的数学方法与证明技术](guide/methods.md) · [定理与 Lean 定义逐项对照](guide/claims.md) · [42 个专题](guide/topics.md)

## 八个研究方向

《兰顿蚂蚁数学研究论集》（*Mathematical Studies of Langton’s Ant*）将[中文专著](book/highway.pdf)的 39 章和 5 篇附录整理为八篇英文专题论文与一本核验手册。原著与研究署名群星（OpenAI Codex），英文整编与校订由氖猫（Gemini 4 Neon）完成。

**八篇工作论文与核验手册，共 602 页，均经过内部校勘，尚未经外部同行评审。**　点击下表的题名可读英文 PDF，点击章号可读中文专著。另见[论集目录](papers/README.md)、[中英文 233 条逐项对照](papers/COVERAGE.md)和[本轮复核记录](papers/REVIEW.md)。原有的 [21 篇英文专题稿](research/advance/paper/README.md)仍可单独阅读。

| 编号 | 英文审阅稿（PDF） | 专著对应章节 |
|---|---|---|
| I | [逃逸时间与固定时钟的局限](papers/01-escape-times/main.pdf) | [第 36 章](book/highway.pdf#page=522) |
| II | [局部合法性、九位吸引与八位边界](papers/02-local-legality/main.pdf) | [第 9–12 章](book/highway.pdf#page=101) · [第 14 章](book/highway.pdf#page=187) |
| III | [有限模板、Presburger 可定义性与延迟阈值](papers/03-finite-templates/main.pdf) | [第 15 章](book/highway.pdf#page=203) · [第 27 章](book/highway.pdf#page=390) |
| IV | [形式语言、缺陷谱与渐近计数](papers/04-formal-languages/main.pdf) | [第 13 章](book/highway.pdf#page=173) · [第 16–19 章](book/highway.pdf#page=218) |
| V | [熵、可计算性与轨迹重构](papers/05-entropy-reconstruction/main.pdf) | [第 28–29 章](book/highway.pdf#page=399) · [第 32–34 章](book/highway.pdf#page=466) |
| VI | [空间增长、对角回撤与极限律](papers/06-spatial-growth/main.pdf) | [第 30–31 章](book/highway.pdf#page=430) · [第 35 章](book/highway.pdf#page=508) |
| VII | [平移分类与精确极值界](papers/07-translation-classification/main.pdf) | [第 1–8 章](book/highway.pdf#page=20) · [附录 D](book/highway.pdf#page=573) |
| VIII | [逆问题、最少黑格初态与周期级联](papers/08-inverse-problems/main.pdf) | [第 20–26 章](book/highway.pdf#page=297) |
| 附册 | [复现核验手册与总索引](papers/09-verification-handbook/main.pdf) | [第 37–39 章](book/highway.pdf#page=556) · [附录 A](book/highway.pdf#page=566) · [附录 B](book/highway.pdf#page=568) · [附录 C](book/highway.pdf#page=569) · [附录 E](book/highway.pdf#page=581) |

章节链接指向每组的起始页。若阅读器没有自动跳页，可在[章节索引](guide/chapters.md)查到具体页码。


## 核验证明

**第二卷。** 在仓库根目录使用 Python 3.11 或更新版本。以下三项只需标准库，无须下载补充数据。

```sh
python -B volume-ii/distribution/referee.py read
python -B volume-ii/distribution/highlights.py
python -B guide/make_staircase.py
```

依次应看到 `READ PASS`、`HIGHLIGHTS PASS` 和 `PASS 39 breakpoints`。第一项核对 3,630 个分片、15,971 个移交根及直接验收记录，第二项查验阶梯见证与反演表，第三项从转折点和公式重画上图。它们不会重新穷举全部代表。

[分层复算与补充数据](volume-ii/VERIFICATION.md) · [计算证书索引](volume-ii/output/audit/shards.tsv) · [第二卷 Lean 检查范围](volume-ii/kernel/README.md)

### 第一卷的实例与形式化证明

**第一卷的四个例子。** 在仓库根目录用 Python 3.10 或更新版本运行，无须安装依赖。

```sh
python -B guide/check_examples.py
```

[实例程序](guide/check_examples.py)从翻色规则出发，核对 `86`、`104078` 和两次差值 `−1`、`+249`。它还会在很远的将来必经的格子上加一处扰动，检查程序能否拒绝看似已经重复的轨迹。它验证所列摆放的永久入轨与最早时刻。全体摆放的唯一性要看下面的证明。

`python -B verify.py` 只比对文件哈希。要复核数学结论，先核对原文中的假设与形式化定义，再选读对应的计算证书或源码。

[定理原文、英文编号和 Lean 声明](guide/claims.md) · [十八类图谱和首页轨迹的核对命令](guide/reproduce.md#复查两张图)

三组证明包都使用 Lean 4.30.0。核查时先看主声明的假设，再查同名定理的公理记录。

| 证明包 | 信任边界 | 记录与完整构建 |
|---|---|---|
| 九位判据 | `Langton.Nine.attraction` 的公理报告只列出 `propext`、`Classical.choice` 和 `Quot.sound`。 | [内核重放记录](research/advance/lean-nine/kernel-check.txt#L162-L175) · [原样字典构建](research/advance/lean-nine/original-check.txt) · [重建说明](research/advance/lean-nine/README.md) |
| 几何域排除 | 覆盖推理与模拟器可靠性可单独用内核核验。完整的 `all_enter` 和 `classification` 都调用了 `native_decide` 的有限计算。 | [逐声明依赖](research/advance/lean-exclusion/AXIOMS.tsv) · [分段与审计](research/advance/lean-exclusion/AUDIT.md) · [重建说明](research/advance/lean-exclusion/README.md) |
| 半径、预算与并列极值 | 小型构建保留有限计算前提。完整构建执行原生计算并消去这些前提。 | [逐声明依赖](research/advance/lean-radius/FULL-AXIOMS.tsv) · [完整构建脚本](research/advance/lean-radius/full_check.py) · [重建说明](research/advance/lean-radius/README.md) |

<details>
<summary>核对五项计算与证明记录 · Python 标准库命令与预期输出</summary>

使用 `native_decide` 时需要信任 Lean 编译器和运行时。内核重放检查证明项，重新执行原生计算则需要从源码重建。以下命令可在仓库根目录用 Python 3.10 或更高版本运行，只用标准库。

```sh
# 分别核对九位语言证书、八位势函数障碍和逃逸界中的有限枚举
python -B research/advance/lean-nine/make_language.py
python -B research/advance/compact-eight/check.py
python -B research/advance/compact-eight/escape.py

# 对照排除和极值的源码、依赖及存档记录，不运行 Lean
python -B research/advance/lean-exclusion/verify_record.py
python -B research/advance/lean-radius/verify.py
```

五条命令成功时退出码均为 `0`。按顺序核对输出末尾即可。

| 检查脚本 | 成功标志 |
|---|---|
| `make_language.py` | `Language certificates: 2 files matched` |
| `check.py` | `PASS` |
| `escape.py` | 最后一行报告相位与长度 `(13, 63)` |
| `verify_record.py` | `PASS`，核对排除证明的记录与转录 |
| `verify.py` | 981 项依赖摘要一致，末行含 `PASS` |

</details>

**构建时间参考。** [九位判据](research/advance/lean-nine/README.md)单线程冷编译约 17 分 36 秒，随后重放约 16 分 48 秒。[全域排除](research/advance/lean-exclusion/README.md)累计约 17.9 进程小时，[合并极值证明](research/advance/lean-radius/README.md)累计约 64.39 模块小时，后者另计最终重放。两组构建有共用模块，且可并行执行，不能把这两个累计值相加来预测实际等待时间。

<details>
<summary>从源码运行 Lean 并重放证明</summary>

先安装 Lean 4.30.0，确认 `lean`、`leanc` 和 `leanchecker` 在搜索路径中。以下三行分别在仓库根目录运行，可按需选一行。九位判据的构建最轻，后两组包含大量枚举，建议先读各包的重建说明。

```sh
python -B research/advance/lean-nine/check.py --replay
python -B research/advance/lean-exclusion/check.py --mode all --jobs 4 --replay
python -B research/advance/lean-radius/full_check.py --mode all --jobs 4 --replay
```

</details>

[分级复现指南](guide/reproduce.md)另列出文件校验、12 个短例、173 项常规检查和全域轨迹重放。各项覆盖范围见[审计报告](research/review/AUDIT.md)。

## 七格实验

把七格图形 `0x1176` 沿高速公路方向平移一个周期的距离。为什么入轨多等了 220 步，其中有 116 步花在去程之外？在仓库根目录运行以下两行即可复算。

```sh
python -B research/output/seven.py 0
python -B research/output/seven.py 1
```

| 七格图形的锚点 | 最早永久入轨时间 | 五位缺陷数 | 十位缺陷数 |
|---|---:|---:|---:|
| (−42, −15) | 22,875 | 466 | 10,308 |
| (−44, −17) | 23,095 | 467 | 10,355 |

每再平移一次，时间增加 220 步（104 步标准段加 116 步返回段），五位缺陷增加 1，十位缺陷增加 47。上面两次重放核对前两个摆放。任意多次平移的结论依赖[第 3 章的条带证明](book/highway.pdf#page=28)和[第 4 章的分类](book/highway.pdf#page=38)。另见[穿越时序](research/advance/strips/WINDING.md)与[附录 E 的三个算例](book/highway.pdf#page=581)。

从[作者引言](book/highway.pdf#page=4)了解这个例子的由来。要看两次重放如何推广到无穷多个位置，读[条带复制](guide/methods.md#条带复制与穿越记录)。若同一条带上出现几种不同的周期，再读[多周期同步延长](guide/methods.md#多周期同步延长)。

## Proof guide in English

For [the three-cell theorem](volume-ii/paper/README.md), start with the proof guide and its standalone bundle. For exactly 16 black cells, the latest possible entry under nine-letter legality is **86**. Under eight-letter legality there are examples with entry time **78 + 104n** for every nonnegative integer n. Whether eight-letter legality guarantees eventual entry for every finite seed is open.

[English overview](README.en.md) · [Local legality](papers/02-local-legality/main.pdf) · [All translations of 67,766 shapes](papers/07-translation-classification/main.pdf) · [Verification handbook](papers/09-verification-handbook/main.pdf) · [Eight proof techniques](README.en.md#eight-proof-techniques)

## 专著与研究材料


**第二卷　三个黑格与一条无限的路**　·　[中文 PDF · 313 页](volume-ii/output/pdf/volume-II.pdf) · [51 章与 174 条编号结果](volume-ii/guide/claims.md) · [研究说明索引](volume-ii/guide/sources.md) · [英文论文与复核指南](volume-ii/paper/README.md)

[双卷离线目录](index.html)和[第二卷查表页](volume-ii/guide/read.html)可下载后用浏览器打开。只读第二卷可直接取[离线阅读包](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/offline-reading.zip)，内含中英文 PDF、检索页和五个可运行示例。

**第一卷　有限初态、缺陷与入轨**

<img align="right" width="156" src="guide/cover.png" alt="《兰顿蚂蚁的高速公路》封面。金线沿着全白棋盘上最后 21 个周期的轨迹。">

群星 著　·　电子版第一版，2026 年 12 月

研究资助　睦之星与祥之月

[阅读 PDF · 588 页](book/highway.pdf)　[可编辑 Word](book/highway.docx)　[作者引言](book/highway.pdf#page=4)　[39 章目录](guide/chapters.md)　[版本与勘误](guide/history.md)

[源码及构建说明](book/README.md) · [研究档案](guide/README.md) · [21 篇早期英文专题稿](research/advance/paper/README.md)

<br clear="right">

<details>
<summary>资料分区 · 数据、证书、程序与早期稿件</summary>

<a id="资料分区"></a>

| 目录 | 内容 |
|---|---|
| [papers](papers/) | [八篇英文工作论文和核验手册](papers/README.md)、[中英文定理对照](papers/COVERAGE.md)与[逐段校勘](papers/REVIEW.md#proof-comparison) |
| [book](book/) | 588 页专著（含[独页寄语](book/highway.pdf#page=588)）、可编辑 Word、TeX 源码、插图和构建脚本 |
| [guide](guide/) | [39 章索引](guide/chapters.md)、[42 个专题目录](guide/topics.md)、[九项增补与三个算例](guide/additions.md)、[证据层次](guide/reproduce.md)、[版本沿革](guide/history.md) |
| [research/advance](research/advance/) | 研究笔记、构造、专项计算、形式证明及[21 篇英文专题稿索引](research/advance/paper/README.md) |
| [research/data](research/data/) · [counts](research/counts/) · [tools](research/tools/) | 原始普查、分类计数与单点查询 |
| [research/formal](research/formal/) · [audit](research/audit/) · [review](research/review/) | 形式化、独立轨迹重放、173 项检查和逐项日志 |
| [research/analysis](research/analysis/) · [crosscheck](research/crosscheck/) | 三联格的早期独立工作，Node.js 和 C# 两套实现 |
| [research/output](research/output/) | 初版、综合研究稿、专题论文、补记和独立短程序 |

</details>

下载整个目录后，可直接打开 [index.html](index.html) 搜索章名和研究主题，也可离线运行[方框实验](research/advance/explorer/langton-lab.html)与[延迟阈值实验](research/advance/rank/lab/langton-thresholds.html)。网页版代码浏览器可能只显示 HTML 源码。

## 使用与分享

我们尤其欢迎任何能够推进一般高速公路猜想的工作，无论其最终结论是否支持本书的观点。

| 复用对象 | 许可 |
|---|---|
| 中文专著、专属图版与封面、中文研究稿、研究笔记 | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) |
| 英文论文及中英文共用科研图 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| 数据、枚举表和计算证书中仍可授权的部分 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，既有 CC0 继续有效 |
| Lean 形式证明源码 | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| 其他研究代码、交互网页程序、构建工具 | [MIT](LICENSES/MIT.txt) |

读者可委托打印店制作自用纸本。非营利团印、有偿翻译服务、原创科普、教学和研究节选见[专著附加授权](ADDITIONAL-PERMISSIONS.md)。本版未一般性授权商业出版或售卖整本书及其译本。

[许可说明与署名示例 · Licensing](LICENSE.md) · [逐文件清单](LICENSE-MAP.csv) · [第三方材料](THIRD_PARTY_NOTICES.md) · [既有授权](LICENSE-HISTORY.md)

## 署名与引用


群星著《兰顿蚂蚁的高速公路》，2026 年 12 月。引用时请写明卷次、章节与定理编号。涉及数据或代码，请附文件路径和提交号。[引用信息](CITATION.cff)

[第一卷首发 v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0) · [含英文论集的第一卷 v1.1.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.1.0) · [双卷版 v2.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v2.0.0)

两卷的著者、主编、理论研究、数学证明、程序验证、编辑、校对、装帧设计均署名群星。睦之星与祥之月负责选题、资助和出版。群星是本书使用的人工智能署名，研究和编校使用 OpenAI Codex。项目内复核的范围见[第一卷证明审计](research/review/AUDIT.md)和[第二卷核验说明](volume-ii/VERIFICATION.md)。本书尚未经外部同行评审。书与专题稿共享研究成果，前人工作及读稿意见见书末参考文献与致谢。
