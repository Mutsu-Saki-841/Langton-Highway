# 三格初态、连续周期穿越与可恢复的缺陷增量

这份中文路线对应[英文论文](../../paper/cascade.tex)。先读实际蚂蚁轨迹，再读
带状区域内部的定向穿越模型。最后一节保留三个黑格一起移动的双周期例子。
完整复核命令见 [FOREST.md](FOREST.md)，正文中的坐标均采用东为 \(x\) 正向、
北为 \(y\) 正向，初始蚂蚁在原点向北。白格读 0 右转，黑格读 1 左转，
随后翻色、前进一步。

## 1. 只动一格，所有固定窗口的长期行为都变了

令两个远端黑格为
\[
 A_k=(-411-2k,-384-2k),\qquad B_k=(-410-2k,-386-2k),\qquad k\ge0 .
\]
第三格放在 \((-20,-13)\) 得 \(S_k\)，向西移动一格到 \((-21,-13)\) 得
\(T_k\)。两例都只有三个初始黑格，全部会被读取，最终都进入标准的
104 步公路 \(W\)。用 \(E\) 表示从此永久符合某一标准相位的最早时刻。
\(N_r\) 计数所有起点，使接下来的 \(r\) 位颜色串没有在循环的 \(W\) 中出现。

两条轨迹前 \(55998+208k\) 位完全相同，随后才第一次分开。在 \(T_k\) 上，
\(E=65891+208k\)，每个固定长度的 \(N_r\) 都会变成常数。在 \(S_k\) 上，
\(E\) 和每个固定 \(r\ge5\) 的 \(N_r\) 都有五种极限增长率，最终拟周期最小为 18。
还有一条允许 \(r\) 随 \(k\) 任意增长的统一不等式
\[
 N_r(S_k)-N_r(T_k)\ge N_5(S_k)-630\ge1376+96\lfloor k/18\rfloor,\qquad r\ge5 .
\]
长度超过五时第一处严格。证明见 [WAVES.md](WAVES.md) 和论文第 3、6、7 节。

以 \(k=18q+17\) 为例，同一条带依次经历三次标准穿越和四次新出现于这条
轨迹的非标准穿越，四段本原周期依次为 1780、1204、3032、5664。
每增加一个 \(q\)，这七段同时延长，端部连接词固定。最后仍有永久标准尾。
这只是 31 条基础轨迹之一。合计可取出 20 个不同的非标准周期词，
包括 21456 步的长词。每个词首访所需黑格的数量随重复次数线性增长，
因此从有限支撑出发，它们都不能成为最终永久读词。这里不主张最先发现
这些周期。相关的 116、2752 步构造分别来自 Hao Ke 和 imfinn，来源见
[PASSAGES.md](PASSAGES.md)。

## 2. 为什么有些穿越必须排在另一些之后

沿带的方向取 \((m,m)\)，用 \((\ell,x)=(x-y,x)\) 为坐标。将周期路径的访问
归到每条线上 \(x\bmod m\) 的代表格，按真正先后次序排列。每格的第一位
决定进入时必须是什么颜色，访问次数的奇偶决定离开时是否变色。未访问
的点没有输入限制，原有颜色保留。论文第 4 节还从有限访问间隙精确算出
从任一相位开始、连续重复若干圈所需的最少初始黑格数。

第 5 节按指定的 20 种词计费，允许免费叠加沿带周期与 3 互素的任意变色场。
每个目标的最短带内准备历史都唯一，长度 1、2、3、4 的目标数依次为
1、10、7、2。唯一性包括各计费穿越的相对位置和相位。所有最短历史
都有真实三格轨迹作证。若历史太短或最短排法有误，则某条线上必有
正密度的颜色不符。定量形式和对带端例外接触的限制见 [PASSAGES.md](PASSAGES.md)。

## 3. 更长的历史能否交错进行

从论文第 8 节开始，只允许这 20 种词和 \(W,116,2752\) 共 23 种完整穿越，
带内初始全白，禁止额外改色。此处 \(n\) 专指标准穿越次数。
模型只处理带内各格的完整访问次序，未提供把各次穿越端点连起来的真实蚂蚁路径，
也没有把标准穿越次数等同于初始黑格数。

每次穿越结束后，整个黑集可以按来源分成互不相交的若干部件。
每个部件由至多七个结点的树生成，非标准结点排成一条链。
表 6 为每条直接依赖给出了一个必需黑点，在所有 23 种来源的所有合格摆法中，
恰有一种摆法能提供它。两个独立程序分别核对 5,423,176 个候选摆法，
保留 14,104 个，逐一强制出 38 条直接依赖。158 种树内合法先后次序全部通过。

忘掉位置后，只要每个前缀都有足够的
\[
       (104,1780,1204,2324,3032,5060)
\]
六类库存，整个字就可摆放。相应的单项探针依次是
\((116,2324,3032,5212,1516,1624)\)。重复第 \(i\) 个探针 \(j\) 次，
恰好检验第 \(i\) 种库存是否至少为 \(j\)。库存不同必有后缀分离。
指定方向或强制方向交替时要分正负，得到十二维。有限控制、每读一个字母
各整数计数器总改变量有统一上界的机器分别至少需要 6、12、12 个计数器。
在交替模型中，按下一步方向归一后，论文还给出每种库存首次可达的最短长度。

这一等价关系同时适用于无限续写。任一成功的有限字都可接上无限个 \(W\)，
而一条每个有限前缀都通过的无限字可分成可数多棵有限树，再分别安排位置。
这里的存在性允许为不同后缀重选过去的位置。若要求在线固定位置，
共同前缀 \(W^{6m}\) 之后的两种续写会分别强制间隔 12 的配对，
或间隔 16、16 的三元组。标准足迹宽 11，固定的三元组中间项不能再配对。
任何固定长度的提前查看都无法保证成功。

只保留每种字母的次数时，方向自由的全部解正好是 23 种根树计数列的非负整数和，
且根树重数唯一。强制正负交替只删掉单棵 5212 树和单棵 21456 树这两个向量。
其余 21 种单树、45 种含例外根的双树和 4 种全由例外根组成的三树给出
全部 70 个不可再分生成元。[FOREST.md](FOREST.md) 列出验证和排程命令。

## 4. 给定标准次数时，能实现多少缺陷增量

标准穿越次数为 \(n\) 时，非标准穿越次数至多为 \(\lfloor3n/2\rfloor\)；
此界在方向自由时可达。强制交替只有 \(n=2\) 例外，此时上限为二。
把轴向延长统一换算到 \((360,360)\)，周期 \(p\) 的贡献是
\((360/m_p)b_r(p)\)，其中 \(b_r(p)\) 为一圈内的坏起点数。
在本文 31 条真实族中，该量按穿越求和后，就是固定 \(r\) 时最终每次平移的
增量乘 \(720/w\)，其中 \(w\) 为表中的条带宽度。绝对总数还要计入端部窗口。

在 23 种规则内，一叶、二叶最优树的根为 116、5212。三叶最优根在
\(5\le r\le180\) 为 5664，181 时与 1624 并列，以后为 1624。
六次标准穿越可以选择两棵三叶树或者三棵二叶树。前者在 \(r=32\)
领先 120，后者在 \(r=33\) 反超 60。一般 \(n\) 的整数分配公式见第 10 节。

## 5. 能否从窗口增量反推出穿越次数

只取 \(5,\ldots,26\) 这 22 个窗口就能唯一确定全部非标准标签的次数，
由此预测所有更长的固定窗口增量。加上入轨时间增量可求 \(W\) 次数。
另一组同样充分的窗口是 \(24,\ldots,47\) 去掉 34、45。若只知道
\(r\ge25\) 的全部增量，则非标准计数恰好丢掉一个整数方向
\[
 -11e_{116}+522(e_{2508}-e_{2524})+1044(e_{5492}-e_{5432}).
\]
该方向在长度 24 的差值是 1980。给定 \(n\) 时，同一组长窗口增量最多
对应 \(1+\lfloor n/4709\rfloor\) 组不同的标签次数，两个方向模型均可达。
这里的可达性在上述 23 种规则内成立。对实际轨迹已核对的是 31 族的
次数反演。次数本身无法恢复摆放、完整事件次序或初始黑格。

六幅中英文矢量图可由 [figures-cascade.py](../../paper/figures-cascade.py)
重建。中文图位于 [thesis-cn](../../thesis-cn)，文件名前缀为 cascade-。

## A two-wave family with all three sites moving

Let \(W,E,N_r\) have the conventions in [TRIPLES.md](TRIPLES.md).
Start from the three initially black sites

\[
S_q=\{(-326,-303),(-317,-307),(-293,-334)\}
          +q(-36,-36),\qquad q\in\mathbb Z_{\ge0}.
\]

The four standard crossings are followed by the 1,780-step wave
going southwest and a **different 2,324-step wave going northeast**.
There is a subsequent permanent standard tail. The entire family has

\[
E(q)=199813+15152q
\]

with entry phase 99. For every \(1\le r\le65\) its price is
\(N_r(q)=N_r(0)+q(3u_r+v_r)\), where \(u_r,v_r\) count bad
cyclic starts on one period of the respective nonstandard words.
For example, the following values include every seam and both ends
of the transient.

| \(r\) | \(N_r(0)\) | \(u_r\) | \(v_r\) | increment |
|---:|---:|---:|---:|---:|
| 5 | 3340 | 32 | 63 | 159 |
| 6 | 13854 | 163 | 240 | 729 |
| 7 | 27615 | 346 | 478 | 1516 |
| 8 | 44386 | 554 | 777 | 2439 |
| 9 | 59050 | 747 | 1025 | 3266 |
| 10 | 71064 | 918 | 1220 | 3974 |
| 21 | 123349 | 1628 | 2059 | 6943 |
| 45 | 135796 | 1780 | 2284 | 7624 |
| 46 | 135849 | 1780 | 2286 | 7626 |
| 65 | 136567 | 1780 | 2323 | 7663 |
| 66 | 136592 | 1780 | 2324 | 7664 |

For \(r\ge66\), define multisets, writing multiplicities as exponents,

\[
\begin{aligned}
\mathcal A&=\{16062,15140,16168,15558\},\\
\mathcal B&=\{66,69,71^2,73,77,89,99^4,103,383\}.
\end{aligned}
\]

The exact formula is

\[
N_r(q)=E(q)-\sum_{a\in\mathcal A}(a+1872q-r+1)_+
               -\sum_{b\in\mathcal B}(b-r+1)_+ .
\]

In particular the increment remains 7,664 through length 15,141.
This example concerns a family of finite seeds. It makes no assertion
of convergence from arbitrary seeds or of a nonstandard eventual
period from one finite seed.

## Certificate

Use height \(H=-x-y\), low \(H<300\), high \(H\ge372\), and
\(D=(-36,-36)\). In the trace at \(q=0\) all six distinguished
intervals are periodic with period \(P\) as indicated. After \(P\)
steps the heading is restored and the displacement is \(D\) for odd
rows and \(-D\) for even rows. The columns give height ranges over
the preceding intervening reads, the first full repeat and the last
full repeat. The first intervening part starts at zero.

| interval | \(P\) | preceding | first | last |
|---|---:|---|---|---|
| \([9977,26039)\) | 1872 | \([-35,21]\) | \([5,83]\) | \([550,628]\) |
| \([35510,50650)\) | 1872 | \([595,655]\) | \([527,608]\) | \([17,96]\) |
| \([59345,75513)\) | 1872 | \([-41,25]\) | \([-2,75]\) | \([546,627]\) |
| \([82345,97903)\) | 1872 | \([595,653]\) | \([523,601]\) | \([-5,76]\) |
| \([115145,154147)\) | 5340 | \([-39,73]\) | \([46,145]\) | \([502,601]\) |
| \([158111,172798)\) | 2324 | \([496,637]\) | \([424,540]\) | \([31,138]\) |

The rest, including one full standard period after entry, has heights
in \([-41,245]\). The permanent displacement is \((2,-2)\) with
zero height. The first visits to the three marked cells are at
26,039, 26,342 and 75,513. They are all high. The fifth row repeats
a phase of [wave.txt](wave.txt). Define the second wave word by
the first 2,324 letters of the sixth row. Its SHA-256 on ASCII digits
without line break is
`6018f115cb6cdfdeb733befda3a45fc2cdfa181e300a00b7c16bcc50e1c7d83a`.
Both periods are primitive by direct comparison with their rotations.

Apply the folding proof of [TRIPLES.md](TRIPLES.md) using strip
width 72. The low segments stay fixed, the high segments move by
\(qD\), and each of the six crossings lengthens by \(qP\). For
each cell the chronological list of its reads is unchanged after
folding, including where a returning wave reuses cells of the
outgoing wave. The sum of the six repeat lengths is 15,152.
The standard tail and its immediately preceding disagreement
remain fixed as words relative to the new entry.

For short windows each inserted repeat has more than enough matching
letters on both sides. It contributes exactly its cyclic count. For
long windows, at length 66 neither nonstandard period has any good
cyclic start. The four designated standard intervals are maximal, and
the other maximal finite standard matches of length at least 66 have
lengths \(\mathcal B\). Insertion inside the two wave intervals cannot
create a new good length-66 start. Inside a standard interval the
unique phases of the cyclic length-20 factors force the same match
to continue, preserving its endpoints relative to the adjoining
words. Hence the four standard matches lengthen and all the remaining
lengths stay fixed, which gives the formula.

[The script](cascade.py) uses the independent direct replay and
infinite-tail test in [three.py](../three.py). It computes all finite
checks for the base case and compares the formulas with the direct
simulations at \(q=1,3\). No extra simulation is required for large
arguments.

~~~sh
python -B cascade.py
python -B cascade.py 1000 66
~~~

