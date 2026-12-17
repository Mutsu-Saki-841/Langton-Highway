# 不借用搜索器的“已经入轨”判定

这里有三道分开的检查。第一道核对双格终表。第二道沿全部第三次接触，重证由主循环直接处理的区域。第三道核对送出主循环的全部移交根及其后续证明树。三道齐全才覆盖[三格定理](../all/RESULTS.md)的计算部分。

| 输入 | 覆盖目标 | 可读的核验方法 |
|---|---|---|
| 三张双格终表 | 从全白反查 2,357,748 条输入，零至两格的时间界 | [原始族的反演和混合差分](pair/README.md) |
| `near` | 第三格为一个位置 | [真实前缀和假想未来的首次读取](near/README.md) |
| `outer`、`inner` | 第三次接触留下一个自由度 | [整条射线或交接点以前的有界区间](lines/README.md) |
| `planes`、`spaces` | 接触后最多有三个独立方向 | [按面切分、逐带比较及移交集合](surface/README.md) |
| 15,971 个移交根 | 绑定双格行、首访点、参数原点、方向及掩码 | [接触复算](../all/CONTACT_CHECK.md) |
| 移交根的后续树 | 逐树检查余数分割和 228,310 个区域的代表 | [树规则和接合论证](../all/CERT.md) |

## 直接验收区域的五类汇总

[整份记录](full.txt)给出每类的 SHA-256 和计数。下表只统计直接程序的工作。移交根送入后续证明树，在[补证清单](../all/inventory.txt)中另外统计。

| 组别 | 分片 | 原始根 | 移交根 | 直接收下的点 | 直接收下的带 | 基点界最大值 | 单位增量最大值 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `near` | 1,024 | 2,275,879,588 | 0 | 2,275,879,588 | 0 | 513,486 | 0 |
| `outer` | 768 | 50,040,474 | 157 | 432,103,628 | 50,040,317 | 501,367 | 624 |
| `inner` | 768 | 95,657,354 | 13,002 | 74,209,526 | 95,644,352 | 761,875 | 832 |
| `planes` | 1,024 | 2,017,246 | 2,289 | 45,420,635 | 21,657,965 | 565,050 | 1,040 |
| `spaces` | 46 | 646,606 | 523 | 1,039,459 | 1,584,622 | 795,808 | 1,144 |

一个原始根能分成多个区域。两套程序检测永久尾的时刻可以不同，基点界也随之改变。最后两列给出这套程序直接验收时的上界，不能与[含移交补证的主表](../all/RESULTS.md)混用，也不能用作最早入轨时刻。对点和射线另查基点界至多 762,164、高度至少 −2,098。高维分片中，工作量、路径摘要和基点界三项比较的差异计数均为零。路径摘要只帮助定位差异，几何判断仍由逐面切分和带内核验给出。

## 最短的核验顺序

在第二卷根目录运行，Python 3.11 以上。用 `python -B` 以免向相邻的第一卷目录写缓存。新建用于复算的空目录 `build`。以下编译命令面向 GCC，使用显式 .exe 文件名，便于在 Windows 与 Linux 上使用同一行参数。各程序只需单线程。若本地链接器的默认栈很小，MinGW 可在链接时加 `-Wl,--stack,67108864`。

先读已存记录。第三条要求全部 3,630 份记录齐全，重算各组摘要，并把移交记录绑定到原始参数。第四条用五份原始样本和 78 处故意改坏的记录测试读取程序，另测零体积带。读回不能代替重走。

~~~sh
python -B triples/all/word.py
python -B triples/all/inventory.py
python -B triples/replay/run.py all
python -B triples/replay/negative.py
~~~

双卷仓库和独立证明包都已包含[指定版本](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/4b1a26ef7d2eab021ce38701e47ad6fef48ca326/research/advance/pair/PAIR.md)的双格输入。按[重建说明](../all/REBUILD.md)生成三表。反查的输入只有三表本身。

~~~sh
python -B triples/all/baseline.py
python -B triples/all/plan.py --out build/plans
g++ -std=c++17 -O3 triples/replay/pair/audit.cpp -o build/pair.exe
python -B triples/replay/pair/run.py sample --plans build/plans --exe build/pair.exe
python -B triples/replay/pair/run.py all --plans build/plans --exe build/pair.exe
~~~

用独立的[接触程序](../all/contact_check.cpp)、[统一入口](recheck.cpp)和三套不同维数的几何核验器编译得到以下可执行文件。样例只走选定分片的前几个父项，不会保存可冒充完整分片的输出。

~~~sh
g++ -std=c++17 -O3 -DNEAR_CHECK triples/replay/recheck.cpp -o build/near.exe
g++ -std=c++17 -O3 -DLINE_CHECK triples/replay/recheck.cpp -o build/line.exe
g++ -std=c++17 -O3 -DHIGH_CHECK triples/replay/recheck.cpp -o build/high.exe
python -B triples/replay/run.py near --plans build/plans --exe build/near.exe --smoke 2
python -B triples/replay/run.py outer --plans build/plans --exe build/line.exe --smoke 2
python -B triples/replay/run.py inner --plans build/plans --exe build/line.exe --start 720 --smoke 2
python -B triples/replay/run.py planes --plans build/plans --exe build/high.exe --smoke 2
python -B triples/replay/run.py spaces --plans build/plans --exe build/high.exe --smoke 2
~~~

## 从头重走直接验收的区域

完整复核可以直接用证明包中的 `python -B referee.py direct --work new-direct --jobs 1`。它重新构建输入、编译核验器、重走五类全部分片，统一换行后逐份比较，最后检查汇总。若用完整研究目录，将脚本名换成 `distribution/referee.py`。暂停办法见[重建说明](../all/REBUILD.md)。

**要指定全新的 `--folder`。只加 `--exe` 时会检查并复用已有记录。** 同一路径可用来接着一次中断的重算。以 `--start i --stop j` 取分片下标 $i\le k<j$，可加 `--stride b` 取等步长子列。不要让两个进程同时写相同分片。五道命令的计算量很大。核对一片可以先试 `inner --start 720 --stop 721`，它包含[正文详解的那条射线](../all/case.txt)。

~~~sh
python -B triples/replay/run.py near --plans build/plans --exe build/near.exe --folder build/independent
python -B triples/replay/run.py outer --plans build/plans --exe build/line.exe --folder build/independent
python -B triples/replay/run.py inner --plans build/plans --exe build/line.exe --folder build/independent
python -B triples/replay/run.py planes --plans build/plans --exe build/high.exe --folder build/independent
python -B triples/replay/run.py spaces --plans build/plans --exe build/high.exe --folder build/independent
python -B triples/replay/run.py all --folder build/independent
~~~

每个父项重新生成自己的第三格首访序列。移交记录必须在这一序列上找到。直接证成的部分要覆盖其余全部参数。对一维根，检查器可以找到与原程序不同的第一条可接合带，需保持的是所证的参数范围和数量界。高维检查另外核对各维切分数、移交数、闭合数和重用数。相同的遍历指纹只能帮助定位偏差，不能代替接合论证。

最后一条按顺序读回 $1024+768+768+1024+46=3630$ 份记录。五类根数合计应为 2,424,241,268，移交数为 15,971。`--partial` 可以只检查已有部分，但该模式不作完整性结论。所存文件开头的 `proof` 由接触源码、统一入口和当前几何核验器三份文件逐份换成 LF，在每份前加八字节小端长度后求 SHA-256。`input` 给出双格二进制表和原始分片的摘要。它们用于防止串版。它们无法证明某个可执行文件的构建方式，不能为单独一行报告提供防伪保证。

## 收回移交根

直接检查的 `H` 行把移交根逐个落实到真实三格坐标。另一端是[证明树](../all/deferred)中的输入行。逐一核对以后再重放每棵树。

~~~sh
g++ -std=c++17 -O3 triples/all/contact_check.cpp -o build/contact.exe
python -B triples/all/contact_check.py --exe build/contact.exe --plans build/plans --all-parents
g++ -std=c++17 -O3 -DCLEAN_ENDPOINT triples/all/witness.cpp -o build/witness.exe
python -B triples/all/complete.py triples/all --check build/witness.exe --plans build/plans
~~~

成功时须确认三类输出分别是完整模式、全父项模式和全部区域通过的树重放。对三格入轨与第四次首访，还需阅读[时间和高度界](../all/ACTIVE.md)。极值和反演另有[完整候选的筛选与比较](../peaks/RUN.md)，仅凭以上几何复核得不出它们。

## 共同依赖

新程序和生成程序都依据相同的数学划分、周期图形和整数坐标规则。直接复核与移交核对还共用了接触检查器及其 Python 读表程序。这里的“独立”指另写运动和验收代码、从输入重做分割及判定。读回文件只证明记录齐备且相互一致。这是作者侧的交叉检查，尚未经过外部团队复现或 Lean 内核验算。
