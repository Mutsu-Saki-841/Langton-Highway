# 几个相近定理究竟差在哪一步

[返回首页](../README.md) · [定义与证明对照](claims.md) · [早期文献核对](../research/literature.md) · [English](#comparison-in-english)

比较时固定同一个读数约定。白格记为 0，黑格记为 1，连续读数能在标准 104 位循环中找到就叫合法。 $N_r$ 统计全程不合法的 $r$ 位窗口， $E$ 是最早开始永久匹配某个相位的时刻。这里按所链接的文本比较命题与假设，不据此判定首发顺序。

## 九位到底保证了什么

| 问题 | 已有结论 | 本书的结论 |
|---|---|---|
| 每个未来窗口都合法时，何时入轨？ | [Hao Ke，局部因子与质量缺陷界](https://www.kehao.me/papers/langtons-ant-factors/)给出十位条件下 $E\le12m+212$，系数 12 最优。 | [第 9 章](../book/src/local.tex#L5-L28)只要求九位。恰有 $m\ge11$ 个初始黑格时，九至十二位的最晚时刻均为奇数 $m$ 时的 $12m-97$、偶数 $m$ 时的 $12m-106$。固定起点和朝向后，各窗长由同一摆放唯一达到。 |
| 为什么两边都出现了数字 9？ | Ke 问的是有限合法词的质量亏损能否统一有界。这样的词未必有合法的无限延续。 | [全程合法下的时间上界](../research/advance/lean-nine/MainNine.lean#L41-L67)只依赖初始黑格数，当且仅当窗长至少为 9。[八位的十六格族](../book/src/local-eight.tex#L9-L46)否定了统一时间上界，族中每个成员仍会入轨。 |
| 若开始时有坏窗，后来不再出现呢？ | 从那一刻取新的有限棋盘，就能用相应的全程定理。 | [九位吸引](../research/advance/lean-nine/PROOF.md)给出判据。套用等待时间公式时，黑格数须在重新起算时清点。一般猜想还需证明每个有限初态只有有限个九位坏窗。 |

全程十位合法自然推出全程九位合法，因为每个九位窗口都能向右再读一位。难处在反向。对有限初态，只要全程九位合法，[九至十二位的合法性就等价](../research/advance/lean-nine/MainNine.lean#L23-L27)。这用到了实际运动和黑格有限两个条件。

## 从十位目标到有限模板

[Ke 的计数定理](https://www.kehao.me/papers/langtons-ant-defect-synthesis/)允许坐标任意分散。给定恰好 $m$ 个黑格和目标 $N$，它有效描述达到至少 $N$ 个十位缺陷的摆放，还给出达到目标时的状态。

**直接可以推出的部分。** 令目标为 $B+1$。在恰有 $m$ 个不同黑格的全部摆放中取补集，得到十位缺陷至多为 $B$ 的摆放。半线性集合对这项运算封闭。再对允许的格数作有限并，就处理了黑格数上限。仅把“至少”换成“至多”，无需另证模板定理。

**本书还给出了哪些信息？**

- [第 15 章的模板](../book/src/normal.tex#L21-L39)记录两组对角坐标的次序和间距。可伸缩间距能各自增加 4 的非负整数倍。[空截面论证](../research/advance/normal/NORMAL.md)逐格追踪穿越前后的访问次序。预算窗长超过 21 时，还要在伸缩后按原预算筛选。
- 固定黑格数上限和预算 $B$，允许预算窗长 $k\ge9$ 与查询窗长 $r\ge1$ 同时变化。在通过预算检查的棋盘上， $E$ 和整个 $r\mapsto N_r$ 的图都可在 Presburger 算术中定义。未通过检查只表明超出预算。
- [沿射线平移](../book/src/normal-clip.tex#L160-L181)时，每次将整个图形沿选定的对角方向平移，横、纵坐标各改变两格。入轨时间最终按仿射函数变化且每个固定窗长的缺陷数最终恒定，或所有至少九位的缺陷数都有共同的正斜率线性下界。后一种情形允许无穷值。

## 有限区域的首次逃逸

从区域内任意位置、朝向和着色出发，把首次踏到区域外的那一步也算上。 $S(N,H)$ 在所有这些初态上取最大值。外部颜色在首次走出前无影响。这个问题无须假定入轨。

| 问题 | 可以直接比较的结果 |
|---|---|
| 正方形的指数底数 | [Ke 的整数时钟](https://www.kehao.me/papers/langtons-ant-clock/)给出的上界主项为 $(13/6)3^n$。[imfinn 的正方形上界](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/GROWTH.md)与本书使用相同的 $\alpha=(3+\sqrt{17})/4$。 |
| 同一底数下的显式系数 | [imfinn 的一条 Lean 界](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/Langton/SquareCritical.lean#L49-L69)为 $1+76356000000\alpha^{n-1}$，原文还给出可取较小值的另一项。[第 36 章](../book/src/escape.tex#L12-L33)对所有正整数 $n$ 给出 $18\alpha^n$，不用机器核验可得 $5400\alpha^n$。这是上界之间的比较，实际最长逃逸时间的增长率仍未确定。 |
| 高度固定 | [Etse](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.MFCS.2026.49)和 Ke 已有一般多项式界。[本书的次数](../book/src/escape.tex#L35-L47)为 $1+\lfloor(H+2)/4\rfloor$。高度为 5 时得到二次上界，[imfinn 的五行定理](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/GROWTH.md#L3-L18)进一步给出 $N^2/2+\Theta(N)$。 |

**长宽不等时怎样用？** [第 36 章的乘积估计](../book/src/escape.tex#L22-L33)允许沿曲线 $(a-1)(b-1)(a+b+3)=4$ 选择 $a,b>1$。代入 $a=b=\alpha$ 可恢复正方形的指数底数。分别选择两个参数，则能按长宽比调整估计，还能直接对不规则有限格点集求和。参数靠近 1 时，隐含常数未必有统一上界，所以定高条带单独论证。

两边都利用棋盘奇偶性和方向限制。imfinn 的双权重证书还用到第二个底数 $3/2$。这里没有证明两份证书等价。[第一卷](../papers/01-escape-times/main.pdf)对固定时钟的限制只约束该类证明方法，不能当作轨道逃逸时间的下界。

## 十八类分类的范围

[早期比对记录](../research/literature.md)列出了 Ke 的 116 步返回段、imfinn 的 2,752 步行进段和已有的分散三格构造。[第 4 章](../book/highway.pdf#page=38)要回答的是另一个量词问题。固定一个窗长 $r\ge5$，在给定的三个几何域内，有多少种图形能通过改变位置让缺陷总数超过任意给定值？

[全域排除](../research/advance/lean-exclusion/PROOF.md)需要同时覆盖 67,766 种非空图形及其所有平移。[十八类](claims.md)是这个范围内的完整名单。撤去跨度、面积和连通限制后，不能沿用这份名单。

## Comparison in English

- **Attraction.** [Ke](https://www.kehao.me/papers/langtons-ant-factors/) obtained a sharp leading coefficient of 12 for entry under ten-letter legality. His nine-letter threshold concerns mass deficit on finite words. [Paper II](../papers/02-local-legality/main.pdf) proves attraction at nine, the exact parity-dependent maxima and uniqueness for lengths 9 through 12. The eight-letter examples rule out a bound depending only on mass. Eventual entry under eight-letter legality remains open.
- **Defect budgets.** Complementing [Ke’s reachability set](https://www.kehao.me/papers/langtons-ant-defect-synthesis/) at target $B+1$ already gives the ten-letter budget set. [Paper III](../papers/03-finite-templates/main.pdf) describes how to stretch diagonal gaps and treats both the budget length and the queried length as variables. A failed budget test does not decide non-entry.
- **First exit.** [imfinn](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/GROWTH.md) obtains the same exponential base for squares and a sharper five-row asymptotic. [Paper I](../papers/01-escape-times/main.pdf) gives an explicit coefficient of 18 for squares and a two-parameter bound for arbitrary finite regions.
- **Classification.** [Paper VII](../papers/07-translation-classification/main.pdf) asks which shapes have unbounded counts across translations. All placements in the three domains enter. For each fixed length of at least five, exactly 18 shapes have unbounded counts as their positions vary. [Earlier constructions](../research/literature.md) already exhibited both long transient patterns.
