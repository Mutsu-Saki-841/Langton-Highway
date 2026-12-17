# 三格全平面的复核路线

群星（AI）　｜　[覆盖](COVER.md) · [几何证书](CERT.md) · [各片结果](RESULTS.md) · [极值计算](../peaks/RUN.md) · [逆问题](../spectrum/RUN.md)

所有命令从第二卷根目录运行。使用 Python 3.11 或更新的标准库、64 位小端系统上的 C++17 编译器。主程序在 Windows x64、GCC 下运行。下文举例使用小写可执行文件名，Windows 以外的系统去掉命令末尾的 `.exe` 即可。先建立自己的 `build` 目录，重算时另建 `fresh` 目录。两者均不放在第一卷仓库内。单独复核本页的原始表和剩余树不需要另行下载第一卷。

## 先试运行

从三格证明包解压后，在顶层运行 `python -B verify.py`，再进入 `Highway-II`。下表依次列出五种核验方式，示例均使用单个计算进程。完整研究目录中的同名脚本位于 `distribution/referee.py`。前一条的工作目录不必交给后一条。需要编译时，脚本会寻找 `g++`。用 `--cxx` 可指定另一个兼容的编译器路径。

| 操作 | 正常结束标志 | 范围 |
|---|---|---|
| `python -B referee.py read` | `READ PASS` | 只用 Python。检查汇总、样例、划分和已存直接记录 |
| `python -B referee.py sample --work new-sample` | `SAMPLE PASS` | 从源码重建五组共七个样本分片，含内射线 0011、0056 和 0720，重走其直接验收区并逐文件比对移交树 |
| `python -B referee.py forest --work new-forest` | `FOREST PASS` | 从双格表反查全部父项、核对接触及移交，逐叶重放 228,310 个区域 |
| `python -B referee.py rebuild --work new-main --jobs 1` | `REBUILD PASS` | 重建所有主片和移交树，统一换行后逐文件对比，并核对完整的几何重放报告 |
| `python -B referee.py direct --work new-direct --jobs 1` | `DIRECT PASS` | 另编译三套核验程序，重走全部直接验收区，逐片比较 3,630 份记录和汇总 |

首次使用 `--work` 请选择未占用的新路径。`direct` 根据主表给出的分割和移交参数重建各片。只需重走其中一部分时，可按[直接核验指南](../replay/README.md)指定区间和新的输出目录。重建整个主表请读第 3 节。

**全量重建和续算。** `rebuild` 和 `direct` 都是长计算，均可用 `--jobs` 调整并发数，默认 1。生成 `resume.json` 后，可在工作目录放置名为 `PAUSE` 的文件，请求在当前主表批次或正在重走的分片结束后暂停，退出码为 2。程序退出后移去标记，用原命令附加 `--resume`。它先核对源码、程序和父表摘要，逐批复查已有片，再算缺片。请只在自己建立的可信目录中续算。重建器按下文分段的通道数严格比较，其他配置若产生不同的平手代表或顺序，请按第 3 节逐项核对。

## 1　只读检查现有记录

先运行 `python -B triples/all/inventory.py`。它独立重算随附主表与证明树的有序摘要，对照 [results.txt](results.txt) 并按维数清点区域。原样归档时应与 [inventory.txt](inventory.txt) 一致。它要求记录顺序和旧档完全相同。换程序重新计算时若只是顺序改变，请按第 3 节的方法比较。


~~~sh
python -B triples/all/word.py
python -B triples/all/complete.py triples/all
~~~

完整模式下，`complete.py` 另用精确分数逐类检查起始时间和单位费用不超过文稿各表上界，并检验第四次首访所用的三类时限。未指定 `--check` 时的数字检查只依赖已存记录。指定重放程序后还会核实补证叶上的几何断言。

第一条从全白起点独立恢复 104 位读词，检查 416 个相位、朝向组合的投影，核对快速终止检查所用的 8 个相位与 4 个朝向。第二条读取五类全部分片和 `deferred` 证明树，检查等差下标分割、行数、统计量、剩余根与输入摘要、每层剥离及所有余数组合。此时会明确提示没有请求独立几何重放。**这不是从零运行主搜索。**

若要对剩余树的每一张点证书和带证书，从全部初黑及原点起步，在另一套坐标中重放，执行

~~~sh
g++ -O3 -std=c++17 -DCLEAN_ENDPOINT triples/all/witness.cpp -o build/witness
python -B triples/all/complete.py triples/all --check build/witness.exe
~~~

[独立程序](witness.cpp)不导入生成器代码。三格驱动的 `--check` 要求用 `-DCLEAN_ENDPOINT` 编译，核对每个补证代表在指定时刻是相位零，前进高度至少为五，这一档可独立重查[第四次首访界](ACTIVE.md)所用的额外条件。[本次汇总](results.txt)逐组保留 `endpoint` 计数，必须与 `replayed` 及点、带证书总数相等。未用此宏构建的旧版重放器不能通过三格驱动的严格检验。完整通过时有 `guarded leaves 0` 和 `All partitions and all deferred regions verified (phase 0, height >= 5).`，各类 `replayed` 为真正交给该程序核验的区域数。它没有收到主循环中直接判定的大批代表，不能以此声称每个格点已由两套实现独立复算。若源目录只含部分片，显式加 `--partial` 即可做中途核对，但输出只能当进度。`--partial --only inner` 等可只查一类。

## 2　输入从何而来

双卷仓库已经包含这些输入。从独立目录运行时，把[第一阶段固定版本](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/4b1a26ef7d2eab021ce38701e47ad6fef48ca326)置于与本目录并列的 `Langton-Highway`。也可给下面两条命令指定 `--pair 路径`，指向其 `research/advance/pair-audit`，旁边须有 `pair/census.txt`。第一条在临时目录调用原来的双格生成器，比较两份表并计算分割摘要；第二条从已核输入导出三份二进制表。旧目录只读。

~~~sh
python -B triples/all/baseline.py
python -B triples/all/plan.py --out build/plans
~~~

| 表 | 代表数 | 20 字节定长记录的 SHA-256 |
|---|---:|---|
| `d0.bin` | 2,274,567 | `f2885d5c388e17f7db71d387f0f0f0e4165c1884ff3f159e055c20449f9d682c` |
| `d1.bin` | 82,675 | `313a0a713da4f3db2ce8c124d3a9f1bc27713ea4cab5568ec74f23f438ef3628` |
| `d2.bin` | 506 | `fade68f3e55434f8e81a4ed8f7e39493510c163b03e48571a185d9221ce9eea9` |

若已生成输入表，在第 1 节最后一条命令中加上 `--plans build/plans`。此检查会核对表的长度、摘要、移交行的前两格是否属于指定父参数族，以及位移方向与掩码的来源。它不重新生成每一个第三格首访。

每个代表由小端序的十个有符号 16 位整数组成。先列两格坐标，再列最多两组三元组，各为有向轴、移动掩码和切口高度。未用项填零。程序在每个有自由参数的代表上重新检查实际轨迹的净空，输入切口并非默认成立。

独立检查全体父轨迹及移交记录中的第三次首访，见[接触核验器](CONTACT_CHECK.md)。若要先用一个小例子了解余数分割，可运行 `python -B triples/all/case.py`。它只读 [0720 号内射线分片](inner/0720.txt)及[相应补证树](deferred/inner-0720.txt)，单独走完该片移交根 12 的所有证明代表。[输出](case.txt)给出 23 个模 23 射线和余数 5 上分出的一个例外点。再运行 `python -B triples/all/fourth.py` 可直接重建最迟入轨增长系数与第四次首访的下界构造。

## 3　从空目录重建主表

**此节计算量很大。** 只想抽查时，把相应 `work.py` 的范围改成该段中的一个片号，例如 `--start 11 --stop 12` 只用在第一段内射线。只保留一组起止参数，下标包含起点，不包含终点。抽查时还要给最后的 `complete.py` 加 `--partial`，并用一个新的目录，防止混入旧片。若选择的某类完全没有分片，可配合 `--only` 检查已有的一类。只接受 `PARTIAL results only.` 作为局部通过的标记。每个算例只启动一个工作进程。通道数控制一个线程内交错推进的棋盘数。工作进程数由 `--jobs` 单独控制。如果还需要极值和逆问题的清单，可直接按[下一节](#4同步提取保留名单)的办法跑一次，不必先跑本节。

~~~sh
g++ -O3 -std=c++17 -DLANES=4 triples/all/points.cpp -o build/spots
g++ -O3 -std=c++17 -DLANES=3 triples/all/sweep.cpp -o build/lines3
g++ -O3 -std=c++17 -DLANES=4 triples/all/sweep.cpp -o build/lines
g++ -O3 -std=c++17 -DSAVE_PASSAGES triples/all/surface.cpp -o build/towersAll
g++ -O3 -std=c++17 triples/all/surface.cpp -o build/towers
g++ -O3 -std=c++17 triples/all/residual.cpp -o build/resolve

python -B triples/all/work.py points fresh/all/near 1024 --plans build/plans --exe build/spots.exe --jobs 1
python -B triples/all/work.py outer fresh/all/outer 768 --plans build/plans --exe build/lines.exe --jobs 1
python -B triples/all/work.py inner fresh/all/inner 768 --plans build/plans --exe build/lines3.exe --jobs 1 --start 0 --stop 386
python -B triples/all/work.py inner fresh/all/inner 768 --plans build/plans --exe build/lines.exe --jobs 1 --start 386 --stop 768
python -B triples/all/work.py planes fresh/all/planes 1024 --plans build/plans --exe build/towersAll.exe --jobs 1
python -B triples/all/work.py spaces fresh/all/spaces 46 --plans build/plans --exe build/towers.exe --jobs 1
python -B triples/all/complete.py fresh/all --produce build/resolve.exe --check build/witness.exe --plans build/plans --save-rejects fresh/opens.txt
~~~

分片 $i$ 访问 $i,i+p,i+2p,\ldots$ 中小于输入行数的全部下标，$p$ 是第三个参数。`near` 和 `outer` 共用固定双格代表，`inner` 和 `planes` 共用单参数双格代表，`spaces` 取双参数双格代表。每个文件在进程正常退出、解析通过以后才写为正式名称。中途停止后可按原命令续算。若要确保重新执行，给出新的空目录。`--produce` 仅对缺少的证明树运行 [residual.cpp](residual.cpp)。任何 `X` 叶都导致不通过。

**为什么内射线有两条命令。** 复现有序存档时，内射线 0000–0385 使用三通道，0386–0767 使用四通道。0385 片只匹配三通道，0387 片只匹配四通道。0386 片两种输出相同，故按历史批次边界将它归入后一段。近点和外射线按四通道重建。把内射线统一编成四通道会在 0011 片改变 `U` 行的先后顺序。0056 片还会改变并列代表。父项 70,712 的两次首访 52,886 和 52,888 对应相同费用 624，程序只在费用严格增加时换代表。选择取决于哪张棋盘先算完。该差别不改变这片的最大费用。

全部 768 片分别用两种配置重算后，两边都与存档相同的有 437 片。另有 152 片只匹配三通道，179 片只匹配四通道。对比两套输出，330 片的移交行改变次序，0056 和 0337 还涉及并列费用代表的选择，其中 0337 也计入前述 330 片。移交行多重集、最大费用、计数、工作量和累加摘要全部相同。

移交树按 `U` 行从零编号。若要逐文件复核，必须保留上述通道配置。若研究其他布局，应在新目录按实得顺序重新生成树，并用完整的 `U` 行作为参数键逐棵对照。不要排序后再附上原来的树。证明包中另附 `lanes.py`、`ties.py` 和 `inner-layout.tsv`，可逐片审核两种布局，操作见[英文指南](../../paper/README.md#checking-the-inner-ray-order)。

主表的 64 位累加摘要只用来发现复算差异，不参与判定。不同通道数可能改变同值最大代表的选择和输出顺序。比较时须核对整张表的计数、累加摘要与全部移交行的多重集。以重建文件原顺序重建剩余树，不将不同编号顺序的旧树嫁接到新目录。

<a id="4同步提取保留名单"></a>

## 4　同步提取保留名单

本节仅适用于完整研究目录。英文三格证明包无需同步提取极值与反演数据，独立重建主表请用第 3 节。

为了避免同一台笔记本将绝大部分轨迹再走一次，部分分片从第一次执行起就打开了记录选项。以下是同步运行的编译方式。目录含义和源码分别见 [dual.py](../peaks/dual.py)、[首轮筛选](../spectrum/census.h)、[小半径](../peaks/filter.h)与[短窗](../peaks/shortword.h)。

~~~sh
g++ -O3 -std=c++17 -DLANES=4 -DINVENTORY -DEXTRA -DSMALLR triples/all/points.cpp -o build/spots
g++ -O3 -std=c++17 -DLANES=4 -DINVENTORY -DEXTRA -DSMALLR triples/all/sweep.cpp -o build/lines
g++ -O3 -std=c++17 -DSAVE_PASSAGES -DINVENTORY -DEXTRA -DSMALLR triples/all/surface.cpp -o build/towersAll
g++ -O3 -std=c++17 -DINVENTORY -DEXTRA -DSMALLR triples/all/surface.cpp -o build/towers
python -B triples/peaks/dual.py --combined --plans build/plans --bin build --jobs 1 --source fresh/all --archive fresh/bank --extra fresh/extra --brief fresh/short
python -B triples/all/complete.py fresh/all --produce build/resolve.exe --check build/witness.exe --plans build/plans --save-rejects fresh/opens.txt
~~~

`resolve` 和 `witness` 仍按上面不带记录选项的命令编译。`dual.py` 可在选项前加一个族名，例如 `outer`，并用 `--start 160 --stop 161` 等选择区间。同步模式有两种证据等级。

* 先已有主表，再运行带记录功能的程序。除允许相同最大值的并列代表与移交行顺序不同外，比较主表。若已有某一项清单，还须和旧清单一致。
* 对没有主表的片，只跑一次带记录功能的程序，将原始行和附加行拆开，留下 `all/combined/族名/片号.txt`，记录相应主表摘要。该标记表示原表和派生清单来自同一次运行。不要把它们算成两次复证。

对无移交且整片有统一严格上界的少量固定点文件，允许省略空的 `bank` 清单；解析器会重新检查跳过条件。资料齐全时直接运行 `python -B triples/peaks/dual.py --brief triples/peaks/short`，未给 `--bin` 时缺片即报错，不会重新启动枚举。

## 5　笔记本上使用过的可选加速

上面给出的是便于比较的普通实现。下列编译开关不改变枚举次序、终止判据或数学阈值。不同开关生成的记录可用相同解析器读取。

* `-DDIRECT_LANES` 在 `points.cpp` 和 `sweep.cpp` 中按固定通道访问独立的墨迹和位置表，见 [direct.h](direct.h)。每次外层仍推进 32 步，各通道使用相同的转向奇偶量。
* `-DDIRECT_TURN` 在 `surface.cpp` 中用 $h=(t+2\#\text{黑读})\bmod4$ 恢复朝向。`-DSAVE_PASSAGES` 仅额外列出非 104 整倍的带费用，用在 `planes`。
* `-DOUTER_PREFIX` 对固定双格的外射线，只在父代表内复用最早第三次接触之前的颜色和有向边表。各层只延长双格公路，任何后续接触都不早于这条公共前缀。新边从前缀后续写，回滚时只撤销公共前缀以后的访问。换父项即清空。单参数父项没有使用这一逻辑。
* `-DOCTET -mavx2` 只用于支持 AVX2 的系统，在短窗计数时每次按 8 位查表，保留前 7 位作上下文。累计不满 256 次就分开四个计数器。将以下两条命令独立运行，可对比 32,768 对字节序列与按坐标差编码的路径，含非整块长和不同入向。主证明不需要这个优化。

~~~sh
g++ -O3 -std=c++17 -mavx2 triples/peaks/check-octet.cpp -o build/check-octet
./build/check-octet
~~~

外射线或内射线的父公路延长时，程序只追加真实坐标和朝向，不需要为短窗粗筛再生成追加词。原有完整前缀已含足够的连续标准周，后续纯周期不增加任何短窗缺陷，跨越这一分界的窗口也都合法。计数器若读到延长缓冲中的其它低位，只会给原前缀独立计数增加非负冗余。保留分支的精确计数始终从初始坐标重放获得。

### 同时还原朝向与公路候选

在 `points.cpp` 和 `sweep.cpp` 已加 `-DDIRECT_LANES` 的基础上可再加 `-DROLL32`。这是[另一种逐步实现](packed.h)，仍保留每次实际落点。单格颜色用 0 或 $-1$ 表示。把 64 位无符号字 $v$ 初始化成正向预测的全位掩码，接下来 32 次按下式推进，从 $s=0$ 开始。

$$
 c_s=\text{读到的位}\ \mathbin{\mathrm{xor}}\ (s\bmod2),
 \qquad v\gets(v\gg1)\ \mathbin{\mathrm{xor}}\ (-c_s).
$$

参考步列为东、南、西、北。坐标增量的符号在奇数下标额外翻转一次，正是 $c_s$ 的低位校正。每次推进后低 32 位仍然全部相同，表示这一坐标增量是否为正。高 32 位在结束时分别是 $c_{31},c_{31}\oplus c_{30},\dots,c_{31}\oplus\cdots\oplus c_0$。相邻异或可逆，初始朝向的位已全部移出高半部。因此只需将八个候选的 32 位词按同一规则变换。预检查它们的首字节互不相同、原词非零。查表时始终比较完整的 32 位，失配返回不可能匹配的零。已退役的通道只在独立的 66 行缓冲内移动，至多 32 步，不读写其它棋盘或正常区域。

~~~sh
g++ -O3 -std=c++17 triples/all/check-roll.cpp -o build/check-roll
build/check-roll.exe
~~~

[位级检查](check-roll.cpp)覆盖 32 个二进制基向量和八个候选，另在 40,960 个块中按通常的方向更新重新计算全部中间位置、翻色、终向和识别结果。对固定点、内射线、外射线还各选两组，与未启用此选项的程序对比所有输出行的多重集。重建时可不用任何此类加速。

### 一次筛十六条穿越边

在 `sweep.cpp` 与 `surface.cpp` 上可用 `-DEDGE16 -mavx2`。标量程序中的穿越层是相邻两点有向高度的最大值。以下说明[向量实现](edge16.h)如何精确还原，不依赖当次初态或命中概率。两段实现使用相同的标签、次序和穿越时刻。

设棋盘行宽为 $w$，有向高度为 $\sigma(x+s y)$，$\sigma,s\in\{1,-1\}$。沿十六步的路径取中点，记其高度为 $b$。以中点为坐标原点，某条边两端点相对坐标之和为 $(X,Y)$。有 $|X|+|Y|\le15$。这条边的穿越层在 $[b-7,b+8]$，所以整段不相交时可以跳过。否则令

$$
 D=2^{26},\quad t=\operatorname{round}((w-s)/64),\quad
 c=\operatorname{round}(2^{32}t/(w-s)).
$$

在 32 位环中算 $\sigma c(X+wY)$。与 $\sigma D(X+sY)$ 的差有整数代表

$$
 \sigma\bigl[(c-D)(X+sY)+(c(w-s)-2^{32}t)Y\bigr].
$$

因 $|X+sY|,|Y|\le15$，绝对值至多 $15(|c-D|+|c(w-s)-2^{32}t|)$。程序静态断言该量严格小于 $D$。在 $w=2099$ 上两种 $s$ 给出 6,719,775 和 5,759,205，在 $w=4097$ 给出 0 和 491,760。乘积的有符号代表绝对值小于 $16D$，且 $\sigma(X+sY)$ 是奇数。故算术右移 27 位正好得到 $\lfloor \sigma(X+sY)/2\rfloor$。加 $b+1$ 就是所求层号。用位掩码从低到高选出需要的边。末尾不足十六步逐条处理。

在 `surface.cpp` 的独立可执行程序中，`-DCACHE_PATH` 还允许沿用上一条轨迹的前缀。先在旧读点数组中找出所有改变的种子坐标首次出现的最小时刻，变化前后的两份坐标都查。另设上限为旧轨迹首次成功匹配三个标准周的末步之前，即使当时净空检验没有通过也在此截断。再向下取 32 步的整倍数。前面没有读到变化的格子，且未作任何依赖种子高度的候选判断。逆序或任意顺序异或掉旧后缀的翻色，撤去旧种子再加入新种子，就得到真实前缀末的棋盘。由末步位移恢复入向，重读最后 32 个颜色恢复检查状态。跨父项也作相同处理。统计步数仍包括逻辑上重放的前缀。

~~~sh
g++ -O3 -std=c++17 -mavx2 -DGRID=2099 triples/all/check-edge16.cpp -o build/edge2099
g++ -O3 -std=c++17 -mavx2 -DGRID=4097 triples/all/check-edge16.cpp -o build/edge4097
build/edge2099.exe
build/edge4097.exe
~~~

[独立检验](check-edge16.cpp)在每个行宽上查 96,000 次区间查询，各含 30,396,752 条待筛边。覆盖四向直行、随机回折、矩形边界、空路径和非整块长，逐条比较有向层号、时刻及无遗漏。正式使用以前又用 0、1 两种模式各一段射线任务、两段双参数任务，对比关闭上述两项优化时的所有输出行多重集。无优化程序仍然可用。
