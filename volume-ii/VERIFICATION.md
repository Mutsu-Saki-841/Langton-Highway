# 第二卷怎样复核

[双卷首页](../README.md) · [第二卷](README.md) · [英文复核指南](paper/README.md) · [一条射线的全过程](guide/three.md) · [English](#english)

**要复核哪一个结论？** 英文论文证明任意至多三个初黑都入轨，并给出上界 730R + 971,194。第二卷第 10 章还求出最大值的精确阶梯，把这个上界的常数降到 631,910。重放英文论文的计算只覆盖前一个结论。

## 选择下载内容

| 需要什么 | 取哪些文件 | 适用范围 |
|---|---|---|
| 阅读、按半径查表 | [offline-reading.zip](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/offline-reading.zip) | 第二卷、英文三格论文、检索页和五个小例子，解压即读 |
| 在新目录复算三格论文 | [three-proof.zip](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/three-proof.zip) | 独立包内有计算源码、分片、补证树和第一卷五项输入。它不包含阶梯与反演的全部证据 |
| 读全系列、查结论和运行轻量核验 | [v2.0.0 源码快照](https://github.com/Mutsu-Saki-841/Langton-Highway/archive/refs/tags/v2.0.0.zip) | 两卷正文、证明、英文论文、核心计算记录和索引 |
| 进一步查极值、反演与活动量的中间数据 | 在同版源码上加 [volume-ii-data.zip](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/volume-ii-data.zip) | 20,772 个数据文件，解压共 653,162,736 字节。路径、长度、SHA-256 和许可见 [SUPPLEMENT.tsv](SUPPLEMENT.tsv) |

三件附件的整包摘要见 [SHA256SUMS.txt](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/SHA256SUMS.txt)。三格包和阅读包应分别解压到自己的空目录。只有补充数据包按仓库路径还原。

## 从双卷仓库开始

以下各组命令从**仓库根目录**出发，使用 Python 3.11 或更新版本。第一组只需标准库。

```sh
python -B verify.py
python -B volume-ii/distribution/referee.py read
python -B volume-ii/distribution/shards.py --verify volume-ii/output/audit/shards.tsv
python -B volume-ii/distribution/cartesian.py
python -B volume-ii/distribution/highlights.py
```

| 通过标志 | 实际检查的内容 |
|---|---|
| `PASS` | 基础文件与仓库 [SHA256SUMS](../SHA256SUMS) 一致。这里不检验数学证明 |
| `READ PASS` | 小例子、双格输入、主表、移交记录及五类直接遍历的记录相符 |
| `SHARD INDEX PASS` | [3,630 片索引](output/audit/shards.tsv)逐片对应主计算、直接遍历和移交树 |
| `CARTESIAN COMPARISON PASS` | 两次[阶梯公式实走核验](triples/peaks/cartcheck/README.md)的输入和计数相符。此命令只比较两份存档 |
| `HIGHLIGHTS PASS` | 43 个时刻见证、217,580 条等差数列的键、周期与部分反演结果通过检查 |

**亲自查询最少初黑数。** 两条命令的答案分别为 3 和 4。附加 `--replay` 可重走程序给出的见证，内存需求随入轨时间增长。排除更小初态需要阅读[反演证明](triples/spectrum/INVERSE.md)。

```sh
python -B volume-ii/triples/spectrum/minimum.py 463 381969
python -B volume-ii/triples/spectrum/minimum.py 1203 716254
```

## 三格证明的核验层次

在独立包的解压根目录先执行 `python -B verify.py`，再进入 `Highway-II`。保持旁边的 `Langton-Highway` 目录不动。若使用双卷仓库，则进入 `volume-ii`，将下表中的 `referee.py` 改成 `distribution/referee.py`。以下命令分别运行，工作目录名须未被占用。编译重放用支持 C++17 的 GCC，默认单进程。

| 命令 | 范围 | 研究阶段的运行记录 |
|---|---|---|
| `python -B referee.py read` | 读表、核对、小例子 | [read](output/audit/read.txt) |
| `python -B referee.py sample --work sample-new` | 重建双格表，抽查七个主分片、对应直接遍历和移交项 | [sample](output/audit/sample.txt) |
| `python -B referee.py forest --work forest-new` | 接触核验、全部移交根与补证树的几何重放 | [forest](output/audit/forest.txt) |
| `python -B referee.py rebuild --work main-new --jobs 1` | 重新运行全量主计算 | [rebuild](output/audit/rebuild.txt) |
| `python -B referee.py direct --work direct-new --jobs 1` | 重新运行直接验收区的另一套遍历 | [direct](output/audit/direct.txt) |

最后两项是长时间计算。各行有重叠，不能把分片数相加。3,630 个分片合计 2,424,241,268 个根，其中 15,971 个移交给后续证明树，树的末端共 228,310 个区域。两套遍历共享输入和部分代码。完整结论还需要[全平面覆盖](triples/all/RESULTS.md)、[接合及端点论证](triples/all/REBUILD.md)。第二卷的 [Lean 核验](kernel/README.md)只覆盖所列结果，尚未把三格全链条交给 Lean 内核核验。

[原计算复核记录](output/audit/reproduction.txt)中的包哈希对应研究阶段的封存版本。发行版调整了目录定位、阅读说明和许可材料。原有计算记录未重新署期。应按本版附件清单核对发行包，按[分片索引](output/audit/shards.tsv)核对数学输入和结果。

## 补充数据

将下载的 `volume-ii-data.zip` 放在仓库外，以下示例假设放在仓库的上一级。先逐个验证压缩成员，再解压到**干净的同版仓库根目录**。数据目录与源码目录合并，避免再套一层 `volume-ii`。已有自行复算文件时请另用空白副本。

```sh
python -B verify.py --supplement ../volume-ii-data.zip
python -B -m zipfile -e ../volume-ii-data.zip .
python -B verify.py --restored
```

解压后还可在仓库根目录执行 `python -B volume-ii/triples/peaks/cartcheck/run.py --summary`，从原始中间表重算 3,630 份输入指纹，与每片的来源和核验计数逐一对照。完整匹配时显示 `FULL CARTESIAN REPLAY VERIFIED`。这一步不重新模拟轨迹。

两种核验都应报告 `20772 supplement files`。补充数据包括三格合并表、极值和谱计算中间表，以及活动量计算中的大型角表和叶表。见[极值步骤](triples/peaks/RUN.md)、[缺陷谱步骤](triples/spectrum/RUN.md)和[活动量研究](connections/README.md)。原始指纹用到的 `project.py` 保持原样，在第二卷目录直接调用时指定 `--advance ../research/advance`。未完成的试算分片和本机二进制文件不在发行版中。

## English

For the theorem on three arbitrary cells, unpack [the self-contained proof bundle](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/three-proof.zip) in an empty folder. Run `python -B verify.py`, then `cd Highway-II` and `python -B referee.py read`. The [English guide](paper/README.md) explains the seven-shard sample, full proof-forest replay and the two expensive traversals. In the series checkout use `volume-ii/distribution/referee.py` from the repository root. Python 3.11 or later suffices for readback. Compiled runs need GCC with C++17 support.

The English paper proves entry and the bound 730R + 971,194. The sharp intercept and the inverse problem use additional work in Volume II. To restore intermediate data, use the three commands above in a clean v2.0.0 checkout. The supplemental ZIP is optional for the five quick checks. The authorship disclosure, [licenses](../LICENSE.md) and [prior grants](../LICENSE-HISTORY.md) apply across both volumes.
